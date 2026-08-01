import pandas as pd
import os

def calculate_weight(year):
    try:
        year = int(year)
    except:
        return 1.0 # default weight jika tahun tidak valid
        
    if 2025 <= year <= 2026:
        return 1.5
    elif 2023 <= year <= 2024:
        return 1.2
    elif 2021 <= year <= 2022:
        return 1.0
    elif year <= 2020:
        return 0.5
    else:
        return 1.0 # future years or other cases

def run_step_2(input_file, output_file):
    print("--- Tahap 2: Penerapan Bobot Waktu (Time-Decay Weighting) ---")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} tidak ditemukan. Jalankan step 1 terlebih dahulu.")
        return False
        
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    
    # Pastikan kolom 'tahun' ada
    if 'tahun' not in df.columns:
        print("Error: Kolom 'tahun' tidak ditemukan dalam dataset.")
        return False
        
    df['bobot_waktu'] = df['tahun'].apply(calculate_weight)
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"Berhasil menerapkan bobot waktu. Hasil disimpan di: {output_file}\n")
    return True

if __name__ == "__main__":
    run_step_2(
        input_file="output/step1_output.csv",
        output_file="output/step2_output.csv"
    )
