import pandas as pd
import os

def run_step_1(input_file, output_file):
    print("--- Tahap 1: Filter Kualitas Data (Quality Control) ---")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} tidak ditemukan.")
        return False
        
    df = pd.read_csv(input_file)
    print(f"Jumlah baris awal: {len(df)}")
    
    # Pastikan kolom 'teks ulasan en' bertipe string, tangani NaN
    df['teks ulasan en'] = df['teks ulasan en'].fillna('')
    
    # Hitung jumlah kata
    df['word_count'] = df['teks ulasan en'].apply(lambda x: len(str(x).split()))
    
    # Filter baris dengan jumlah kata >= 10
    df_filtered = df[df['word_count'] >= 10].copy()
    
    print(f"Jumlah baris setelah difilter (>= 10 kata): {len(df_filtered)}")
    
    # Buat direktori output jika belum ada
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    df_filtered.to_csv(output_file, index=False)
    print(f"Hasil disimpan di: {output_file}\n")
    return True

if __name__ == "__main__":
    run_step_1(
        input_file="cleaned_reviews_en.csv",
        output_file="output/step1_output.csv"
    )
