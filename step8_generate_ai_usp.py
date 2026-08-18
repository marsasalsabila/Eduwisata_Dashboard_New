import pandas as pd
import google.generativeai as genai
import os
import time

# ==========================================
# 1. KONFIGURASI API KEY GEMINI
# ==========================================
# Ganti teks di bawah ini dengan API Key Anda yang asli jika dijalankan lokal,
# atau gunakan environment variable agar aman saat di-push ke GitHub.
API_KEY = os.getenv("GEMINI_API_KEY", "MASUKKAN_API_KEY_GEMINI_ANDA_DI_SINI")

genai.configure(api_key=API_KEY)
# Menggunakan model yang diminta oleh pengguna
model = genai.GenerativeModel('gemini-3.5-flash-lite')

def generate_interpretation(nama_desa, ulasan_positif):
    prompt = f"""
Anda adalah seorang konsultan pariwisata dan pakar pemasaran destinasi.
Berikut adalah kumpulan ulasan dan kata kunci positif dari pengunjung untuk desa wisata: "{nama_desa}".

Ulasan Positif:
{ulasan_positif}

Tugas Anda:
Buatlah SATU paragraf singkat (maksimal 3-4 kalimat) yang sangat persuasif, unik, dan personal mengenai Unique Selling Proposition (USP) atau kekuatan utama dari desa wisata ini berdasarkan ulasan tersebut. 
Jelaskan mengapa wisatawan harus datang ke sini. Gunakan bahasa Indonesia yang menarik, profesional, dan mengundang orang untuk berwisata. 
PENTING: Jangan gunakan format list (daftar), cukup satu paragraf narasi saja.
"""
    max_retries = 3
    for attempt in range(max_retries):
        try:
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception as e:
            error_msg = str(e).lower()
            if '429' in error_msg or 'quota' in error_msg or 'rate' in error_msg:
                print(f"[{attempt+1}/{max_retries}] Terkena limit API (429) untuk {nama_desa}. Menunggu 60 detik...")
                time.sleep(60)
            else:
                print(f"Error saat memproses {nama_desa}: {e}")
                return "Gagal menghasilkan interpretasi AI."
    
    return "Gagal menghasilkan interpretasi AI karena batas kuota/limit terus terpenuhi."

def main():
    print("Memulai proses pembuatan interpretasi AI USP untuk tiap desa wisata...")
    
    input_path = "output/step5_output.csv"
    output_path = "output/step8_ai_usp_interpretation.csv"
    
    if not os.path.exists(input_path):
        print(f"File {input_path} tidak ditemukan! Pastikan Anda sudah menjalankan pipeline sebelumnya.")
        return
        
    df = pd.read_csv(input_path, encoding='utf-8-sig')
    
    interpretations = []
    desas = df['nama lokasi'].unique()
    
    for i, desa in enumerate(desas):
        print(f"[{i+1}/{len(desas)}] Menganalisis menggunakan AI: {desa}")
        
        # Ambil ulasan positif saja
        df_desa = df[df['nama lokasi'] == desa]
        positive_reviews = []
        for idx, row in df_desa.iterrows():
            topik_str = str(row.get('topik_dibahas', ''))
            if "(Positif)" in topik_str:
                positive_reviews.append(str(row['cleaned_text']))
                
        if len(positive_reviews) == 0:
            hasil = "Desa ini memiliki potensi, namun belum ada ulasan positif spesifik yang cukup untuk dianalisis lebih dalam oleh AI saat ini."
        else:
            # Ambil maksimal 50 review positif agar tidak melebihi batas token
            sample_reviews = " ".join(positive_reviews[:50])
            if len(sample_reviews) > 4000:
                sample_reviews = sample_reviews[:4000] # Batasi panjang teks
            
            hasil = generate_interpretation(desa, sample_reviews)
            # Jeda 5 detik agar lebih aman dari limit 15 request per menit (RPM)
            time.sleep(5) 
            
        interpretations.append({
            'nama lokasi': desa,
            'ai_usp': hasil
        })
        
    df_ai = pd.DataFrame(interpretations)
    df_ai.to_csv(output_path, index=False, encoding='utf-8-sig')
    print(f"\nSelesai! Hasil interpretasi AI berhasil disimpan di: {output_path}")
    print("Silakan buka kembali Dashboard Streamlit Anda.")

if __name__ == "__main__":
    main()
