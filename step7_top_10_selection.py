import pandas as pd
import os

def run_step_7(input_file, output_file):
    print("--- Tahap 7: Penentuan Top 10 Desa Eduwisata (Output 1) ---")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} tidak ditemukan.")
        return False
        
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    
    # Filter validitas: minimal 30 ulasan
    df_filtered = df[df['total_ulasan_valid'] >= 30].copy()
    
    # Urutkan berdasarkan Skor Keseluruhan tertinggi
    df_sorted = df_filtered.sort_values(by='skor_keseluruhan', ascending=False)
    
    # Ambil 10 teratas
    top_10 = df_sorted.head(10).copy()
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    top_10.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"Berhasil menyeleksi Top 10 Desa. Hasil disimpan di: {output_file}\n")
    return True

if __name__ == "__main__":
    run_step_7(
        input_file="output/step6_output.csv",
        output_file="output/step7_top_10_villages.csv"
    )
