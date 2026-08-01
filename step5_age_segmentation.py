import pandas as pd
import re
import sys
import os

def classify_by_keyword(text):
    text_lower = str(text).lower()
    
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
    
    for kategori, pola_list in rules.items():
        for pola in pola_list:
            if re.search(pola, text_lower):
                return kategori
                
    return None

def run_step_5(input_file, output_file):
    print("--- Tahap 5: Segmentasi Umur Wisatawan (Hibrida: Keyword + AI) ---")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} tidak ditemukan.")
        return False
        
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    
    print("Memuat model Zero-Shot Classification... (Ini mungkin memakan waktu)")
    
    try:
        from transformers import pipeline
        # device=-1 for CPU
        classifier = pipeline(
            "zero-shot-classification", 
            model="MoritzLaurer/mDeBERTa-v3-base-mnli-xnli", 
            device=-1
        )
    except Exception as e:
        print(f"Error memuat model AI: {e}")
        print("Pastikan pustaka 'transformers' dan 'torch' terinstal.")
        return False

    hf_labels = [
        "cocok untuk remaja dan anak muda", 
        "cocok untuk wisata keluarga dan anak-anak", 
        "cocok untuk orang dewasa", 
        "cocok untuk lansia dan orang tua"
    ]
    
    label_mapping = {
        "cocok untuk remaja dan anak muda": "Remaja / Anak Muda",
        "cocok untuk wisata keluarga dan anak-anak": "Keluarga (Membawa Anak)",
        "cocok untuk orang dewasa": "Dewasa / Pasangan",
        "cocok untuk lansia dan orang tua": "Lansia / Orang Tua"
    }

    THRESHOLD = 0.60
    
    # Try importing tqdm for progress bar
    try:
        from tqdm import tqdm
        tqdm.pandas(desc="Segmentasi Umur")
        use_tqdm = True
    except ImportError:
        print("Pustaka 'tqdm' tidak ditemukan. Progress bar tidak akan ditampilkan.")
        use_tqdm = False

    def predict_age_segment(text):
        if pd.isna(text) or str(text).strip() == "":
            return "Umum / Semua Umur"
            
        kategori_keyword = classify_by_keyword(text)
        if kategori_keyword:
            return kategori_keyword
            
        # Fallback to AI
        try:
            hasil = classifier(str(text), hf_labels)
            label_tertinggi = hasil['labels'][0]
            skor_tertinggi = hasil['scores'][0]
            
            if skor_tertinggi >= THRESHOLD:
                return label_mapping[label_tertinggi]
        except Exception:
            pass
            
        return "Umum / Semua Umur"

    print(f"Memproses {len(df)} ulasan untuk memprediksi segmen umur...")
    
    if use_tqdm:
        df['segmen_umur_dominan'] = df['teks ulasan'].progress_apply(predict_age_segment)
    else:
        df['segmen_umur_dominan'] = df['teks ulasan'].apply(predict_age_segment)

    # Simpan hasil
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    # Update juga file ulasan_final_untuk_persona jika dipanggil sebagai pipeline utama
    persona_file = "output/ulasan_final_untuk_persona.xlsx"
    if os.path.exists(persona_file):
        try:
            df.to_excel(persona_file, index=False)
            print(f"Berhasil memperbarui {persona_file} dengan segmen umur.")
        except Exception as e:
            print(f"Warning: Gagal menyimpan ke {persona_file}: {e}")

    print(f"Berhasil menambahkan segmentasi umur. Hasil disimpan di: {output_file}\n")
    return True

if __name__ == "__main__":
    run_step_5(
        input_file="output/step4_output.csv",
        output_file="output/step5_output.csv"
    )
