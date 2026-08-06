import pandas as pd
import os
import re

def get_most_positive_topic(series):
    pos_counts = {}
    for text in series:
        if not isinstance(text, str) or text == "Tidak Ada Topik Spesifik": 
            continue
        for t in text.split(", "):
            if "(Positif)" in t:
                topic = t.replace(" (Positif)", "").strip()
                pos_counts[topic] = pos_counts.get(topic, 0) + 1
    if not pos_counts: 
        return "Tidak Ada"
    return max(pos_counts, key=pos_counts.get)
    
def get_most_negative_topic(series):
    neg_counts = {}
    for text in series:
        if not isinstance(text, str) or text == "Tidak Ada Topik Spesifik": 
            continue
        for t in text.split(", "):
            if "(Negatif)" in t:
                topic = t.replace(" (Negatif)", "").strip()
                neg_counts[topic] = neg_counts.get(topic, 0) + 1
    if not neg_counts: 
        return "Tidak Ada"
    return max(neg_counts, key=neg_counts.get)

def calculate_dimension_scores(group):
    dims = {
        "Pelayanan & Staf": [],
        "Fasilitas & Kebersihan": [],
        "Akses & Lokasi": [],
        "Suasana & Alam": [],
        "Harga & Nilai": []
    }
    
    for text in group['topik_dibahas']:
        if not isinstance(text, str) or text == "Tidak Ada Topik Spesifik":
            continue
        for t in text.split(", "):
            for d in dims.keys():
                if d in t:
                    if "(Positif)" in t:
                        dims[d].append(5)
                    elif "(Netral)" in t:
                        dims[d].append(3)
                    elif "(Negatif)" in t:
                        dims[d].append(1)
    
    # Calculate averages, fallback to average rating if missing
    avg_rating = group['rating'].mean()
    result = {}
    for d, scores in dims.items():
        col_name = f"skor_{d.lower().replace(' & ', '_').replace(' ', '_')}"
        if len(scores) > 0:
            result[col_name] = sum(scores) / len(scores)
        else:
            result[col_name] = avg_rating
            
    return pd.Series(result)

def run_step_6(input_file, output_file):
    print("--- Tahap 6: Agregasi Level Desa (Grouping & Ratio) ---")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} tidak ditemukan.")
        return False
        
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    
    print("Mengelompokkan data berdasarkan nama lokasi...")
    
    # Fungsi untuk agregasi dasar
    agg_df = df.groupby('nama lokasi').agg(
        total_ulasan_valid=('nama lokasi', 'count'),
        total_skor_edukasi=('skor_edu_final', 'sum'),
        rata_rata_rating=('rating', 'mean')
    ).reset_index()
    
    # Hitung topik paling positif dan negatif serta skor tiap dimensi
    if 'topik_dibahas' in df.columns:
        topic_agg = df.groupby('nama lokasi').agg(
            kekuatan_utama=('topik_dibahas', get_most_positive_topic),
            kelemahan_utama=('topik_dibahas', get_most_negative_topic)
        ).reset_index()
        
        dim_scores = df.groupby('nama lokasi').apply(calculate_dimension_scores).reset_index()
        
        agg_df = pd.merge(agg_df, topic_agg, on='nama lokasi')
        agg_df = pd.merge(agg_df, dim_scores, on='nama lokasi')
    else:
        agg_df['kekuatan_utama'] = "Tidak Ada"
        agg_df['kelemahan_utama'] = "Tidak Ada"
    
    # Persentase segmen umur
    if 'segmen_umur_dominan' in df.columns:
        segment_counts = pd.crosstab(df['nama lokasi'], df['segmen_umur_dominan'])
        segment_pct = segment_counts.div(segment_counts.sum(axis=1), axis=0) * 100
        
        # Rapikan nama kolom (misal: "pct_remaja__anak_muda")
        def clean_col_name(c):
            c = c.lower().replace(" / ", "_").replace(" ", "_")
            c = re.sub(r"[()]", "", c)
            return f"pct_{c}"
            
        segment_pct.columns = [clean_col_name(c) for c in segment_pct.columns]
        segment_pct = segment_pct.reset_index()
        
        agg_df = pd.merge(agg_df, segment_pct, on='nama lokasi', how='left')
        
        # Isi NaN dengan 0 jika ada desa yang tidak memiliki ulasan di segmen tertentu
        for col in segment_pct.columns:
            if col != 'nama lokasi':
                agg_df[col] = agg_df[col].fillna(0)
    
    # Hitung rasio edukasi
    agg_df['rasio_edukasi'] = agg_df['total_skor_edukasi'] / agg_df['total_ulasan_valid']
    
    # Standarisasi Edukasi menjadi skala 1-5
    def convert_rasio(val):
        if val < 0.3: return 1
        elif val < 0.6: return 2
        elif val < 0.9: return 3
        elif val < 1.2: return 4
        else: return 5
        
    def convert_volume(val):
        if val < 20: return 1
        elif val < 50: return 2
        elif val < 100: return 3
        elif val < 200: return 4
        else: return 5
        
    agg_df['skor_sinyal_edukasi'] = agg_df['rasio_edukasi'].apply(convert_rasio)
    agg_df['skor_volume_edukasi'] = agg_df['total_skor_edukasi'].apply(convert_volume)
    
    # Edukasi gabungan (skala 1-5) - Bobot 3:2 (Sinyal:Volume) sesuai porsi asli (15%:10% dari 25%)
    agg_df['skor_edukasi_gabungan'] = (agg_df['skor_sinyal_edukasi'] * 3 + agg_df['skor_volume_edukasi'] * 2) / 5
    
    # Hitung Skor Keseluruhan (Maks 100)
    # Bobot: Edukasi 25%, Pelayanan 15%, Fasilitas 15%, Akses 15%, Suasana 15%, Harga 15%
    if 'skor_pelayanan_staf' in agg_df.columns:
        agg_df['skor_keseluruhan'] = (
            agg_df['skor_edukasi_gabungan'] * 0.25 +
            agg_df['skor_pelayanan_staf'] * 0.15 +
            agg_df['skor_fasilitas_kebersihan'] * 0.15 +
            agg_df['skor_akses_lokasi'] * 0.15 +
            agg_df['skor_suasana_alam'] * 0.15 +
            agg_df['skor_harga_nilai'] * 0.15
        ) * 20
    else:
        # Fallback jika kolom topik tidak ada
        agg_df['skor_keseluruhan'] = agg_df['skor_edukasi_gabungan'] * 20
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    agg_df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"Berhasil mengagregasi data. Hasil disimpan di: {output_file}\n")
    return True

if __name__ == "__main__":
    run_step_6(
        input_file="output/step5_output.csv",
        output_file="output/step6_output.csv"
    )
