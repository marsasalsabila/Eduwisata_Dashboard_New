import pandas as pd
import sys
import re
from transformers import pipeline

# Memastikan print tidak error karena emoji/karakter spesial di Windows
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8')

def classify_by_keyword(text):
    text_lower = str(text).lower()
    
    # Kamus Keyword
    rules = {
        "Keluarga (Membawa Anak)": [
            r"\bkeluarga\b", r"\banak-anak\b", r"\banak saya\b", r"\bistri\b", r"\bsuami\b", 
            r"\bbocil\b", r"\bkids\b", r"\bbalita\b", r"\bfamily\b", r"\bbayi\b", r"\bbawa anak\b"
        ],
        "Remaja / Anak Muda": [
            r"\bremaja\b", r"\banak muda\b", r"\bkampus\b", r"\bsekolah\b", r"\bmahasiswa\b", 
            r"\bmakrab\b", r"\bstudy tour\b", r"\btemen\b", r"\bteman\b", r"\bnongkrong\b", 
            r"\bpelajar\b", r"\bstudy\b", r"\boskis\b", r"\bosis\b", r"\bkuliah\b"
        ],
        "Lansia / Orang Tua": [
            r"\borang tua\b", r"\blansia\b", r"\bnenek\b", r"\bkakek\b", r"\bmertua\b",
            r"\bbapak\b", r"\bibu\b", r"\bortu\b"
        ],
        "Dewasa / Pasangan": [
            r"\bpasangan\b", r"\bpacar\b", r"\bhoneymoon\b", r"\bbulan madu\b", r"\bberdua\b"
        ]
    }
    
    # Cek setiap kategori dan regex-nya
    for kategori, pola_list in rules.items():
        for pola in pola_list:
            if re.search(pola, text_lower):
                return kategori, "Keyword Matching" # Mengembalikan kategori dan metode
                
    return None, None

def test_age_segmentation(csv_path="output/step1_output.csv", sample_size=30):
    print(f"Membaca data dari {csv_path}...")
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"File {csv_path} tidak ditemukan. Pastikan path benar.")
        return

    # Ambil sampel acak
    if len(df) > sample_size:
        df_sample = df.sample(n=sample_size, random_state=42)
    else:
        df_sample = df.copy()

    print(f"Mengambil {len(df_sample)} sampel ulasan...")
    print("Memuat model Zero-Shot Classification (mDeBERTa-v3-base-mnli-xnli)...")
    
    classifier = pipeline(
        "zero-shot-classification", 
        model="MoritzLaurer/mDeBERTa-v3-base-mnli-xnli", 
        device=-1 # CPU
    )

    # Label untuk AI
    hf_labels = [
        "cocok untuk remaja dan anak muda", 
        "cocok untuk wisata keluarga dan anak-anak", 
        "cocok untuk orang dewasa", 
        "cocok untuk lansia dan orang tua"
    ]
    
    # Mapping dari label HF ke kategori final kita
    label_mapping = {
        "cocok untuk remaja dan anak muda": "Remaja / Anak Muda",
        "cocok untuk wisata keluarga dan anak-anak": "Keluarga (Membawa Anak)",
        "cocok untuk orang dewasa": "Dewasa / Pasangan",
        "cocok untuk lansia dan orang tua": "Lansia / Orang Tua"
    }

    THRESHOLD = 0.60 # Batas minimal skor AI (60%)

    print("\nMulai memproses prediksi Hibrida (Keyword + AI)...\n")
    print("=" * 80)
    
    for index, row in df_sample.iterrows():
        ulasan_asli = str(row['teks ulasan'])
        
        # 1. Cek pakai Rule-based (Keyword) terlebih dahulu
        kategori_final, metode = classify_by_keyword(ulasan_asli)
        skor_info = "-"
        
        # 2. Jika tidak ketemu kata kunci, gunakan AI (Zero-Shot)
        if not kategori_final:
            hasil = classifier(ulasan_asli, hf_labels)
            label_tertinggi = hasil['labels'][0]
            skor_tertinggi = hasil['scores'][0]
            
            # 3. Cek Threshold
            if skor_tertinggi >= THRESHOLD:
                kategori_final = label_mapping[label_tertinggi]
                metode = "AI (Zero-Shot)"
                skor_info = f"{skor_tertinggi:.2f}"
            else:
                kategori_final = "Umum / Semua Umur"
                metode = "AI (Skor Rendah -> Default)"
                skor_info = f"{skor_tertinggi:.2f} (< {THRESHOLD})"

        # Formatting Output
        ulasan_potong = ulasan_asli[:120] + "..." if len(ulasan_asli) > 120 else ulasan_asli
        # Menghapus newlines agar rapi di konsol
        ulasan_potong = ulasan_potong.replace('\n', ' ').replace('\r', '') 

        print(f"Ulasan   : {ulasan_potong}")
        print(f"Prediksi : [{kategori_final}]")
        print(f"Metode   : {metode} | Skor AI: {skor_info}")
        print("-" * 80)

if __name__ == "__main__":
    test_age_segmentation()
