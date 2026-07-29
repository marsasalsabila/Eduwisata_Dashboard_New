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

def run_step_5(input_file, output_file):
    print("--- Tahap 5: Agregasi Level Desa (Grouping & Ratio) ---")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} tidak ditemukan.")
        return False
        
    df = pd.read_csv(input_file)
    
    print("Mengelompokkan data berdasarkan nama lokasi...")
    
    # Fungsi untuk agregasi dasar
    agg_df = df.groupby('nama lokasi').agg(
        total_ulasan_valid=('nama lokasi', 'count'),
        total_skor_edukasi=('skor_edu_final', 'sum'),
        rata_rata_rating=('rating', 'mean')
    ).reset_index()
    
    # Hitung topik paling positif dan negatif
    if 'topik_dibahas' in df.columns:
        topic_agg = df.groupby('nama lokasi').agg(
            kekuatan_utama=('topik_dibahas', get_most_positive_topic),
            kelemahan_utama=('topik_dibahas', get_most_negative_topic)
        ).reset_index()
        agg_df = pd.merge(agg_df, topic_agg, on='nama lokasi')
    else:
        agg_df['kekuatan_utama'] = "Tidak Ada"
        agg_df['kelemahan_utama'] = "Tidak Ada"
    
    # (Dihapus: Persentase segmen umur karena tidak ada persona tagging)
    
    # Hitung rasio edukasi
    agg_df['rasio_edukasi'] = agg_df['total_skor_edukasi'] / agg_df['total_ulasan_valid']
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    agg_df.to_csv(output_file, index=False)
    
    print(f"Berhasil mengagregasi data. Hasil disimpan di: {output_file}\n")
    return True

if __name__ == "__main__":
    run_step_5(
        input_file="output/step4_output.csv",
        output_file="output/step5_output.csv"
    )
