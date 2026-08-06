import pandas as pd
import os

def run_step_1(input_file, output_file):
    print("--- Tahap 1: Filter Kualitas Data (Quality Control) ---")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} tidak ditemukan.")
        return False
        
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    print(f"Jumlah baris awal: {len(df)}")
    
    # Penyesuaian penamaan lokasi (Standardization)
    location_mapping = {
        "Desa Wisata Hijau Bilebante": "Desa Wisata Bilebante",
        "Blue Lagoon Jogja": "Desa Wisata Blue Lagoon Tirta Budi",
        "Kampung Wisata Cokrodiningratan (KASANINGRAT)": "Desa Wisata Cokrodiningratan",
        "JAKA GARONG EDUPARK": "Desa Wisata Garongan",
        "Desa Wisata Gubugklakah ꦒꦸꦧꦸꦏ꧀ꦏ꧀ꦭꦏꦃ": "Desa Wisata Gubugklakah",
        "Huta Siallagan": "Desa Wisata Hutatinggi",
        "Janti Park": "Desa Wisata Janti",
        "Kampoeng Heritage Kajoetangan": "Desa Wisata Kampoeng Heritage Kajoetangan",
        "Kampung Wisata Purbayan": "Desa Wisata Kamwis Purbayan",
        "Wisata Kayu Putih": "Desa Wisata Kayuputih",
        "Desa Wisata Kebonagung Imogiri": "Desa Wisata Kebonagung",
        "Desa Wisata Plempoh": "Desa Wisata Kebondalem Kidul",
        "Wisata Pulau Kelapa": "Desa Wisata Pulau Kelapa",
        "Desa Wisata Krebet Pajangan": "Desa Wisata Krebet",
        "Tour waterfall ,lakes, caves and trekking,Bird Watching , And overland flores": "Desa Wisata Liang Ndara",
        "Agro Eduwisata Organik Mulyaharja": "Desa Wisata Mulyaharja",
        "Desa Ekowisata Pancoh": "Desa Wisata Ekowisata Pancoh",
        "Gede cooking class": "Desa Wisata Pemuteran",
        "Unit Pengelola Kawasan Perkampungan Budaya Betawi Setu Babakan": "Desa Wisata Perkampungan Budaya Betawi",
        "Umbul Ponggok": "Desa Wisata Ponggok",
        "Kampung Wisata Prenggan": "Desa Wisata Prenggan",
        "Kampung Wisata Prenggan Kotagede": "Desa Wisata Prenggan",
        "Desa Wisata Pujonkidul": "Desa Wisata Pujon Kidul",
        "Kampung Wisata Rejowinangun": "Desa Wisata Rejowinangun",
        "Sembalun Village": "Desa Wisata Sembalun",
        "Senaru Crater Rim": "Desa Wisata Senaru The Crown Of Lombok",
        "kampoeng kopi sumberdem": "Desa Wisata Sumberdem",
        "DESA WISATA KREATIF TERONG": "Desa Wisata Kreatif Terong",
        "Pasar Tematik Manado": "Desa Wisata Kampoeng Wisata Tongkaina",
        "Mangrove Park Bahowo": "Desa Wisata Kampoeng Wisata Tongkaina",
        "Rap-Rap Ekowisata Tongkaina": "Desa Wisata Kampoeng Wisata Tongkaina",
        "Kampung Wisata Warungboto": "Desa Wisata Kampung Warto Wisata Warungboto",
        "Taman Edelweiss Desa Wonokitri": "Desa Wisata Edelweiss Wonokitri",
        "Taman Wisata Keluarga - Gerbang Banyu Langit": "Desa Wisata Dewi Mulia"
    }
    if 'nama lokasi' in df.columns:
        df['nama lokasi'] = df['nama lokasi'].replace(location_mapping)
        df['nama lokasi'] = df['nama lokasi'].replace({"DESA WISATA PLEMPOH": "Desa Wisata Kebondalem Kidul"})
    
    # Filter by year 2023 - 2026
    if 'tahun' in df.columns:
        df['tahun'] = pd.to_numeric(df['tahun'], errors='coerce')
        df = df[(df['tahun'] >= 2023) & (df['tahun'] <= 2026)]
    
    # Pastikan kolom 'teks ulasan en' bertipe string, tangani NaN
    df['teks ulasan en'] = df['teks ulasan en'].fillna('')
    
    # Hitung jumlah kata
    df['word_count'] = df['teks ulasan en'].apply(lambda x: len(str(x).split()))
    
    # Filter baris dengan jumlah kata >= 10
    df_filtered = df[df['word_count'] >= 10].copy()
    
    print(f"Jumlah baris setelah difilter (>= 10 kata): {len(df_filtered)}")
    
    # Buat direktori output jika belum ada
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    
    df_filtered.to_csv(output_file, index=False, encoding='utf-8-sig')
    print(f"Hasil disimpan di: {output_file}\n")
    return True

if __name__ == "__main__":
    run_step_1(
        input_file="cleaned_reviews_en.csv",
        output_file="output/step1_output.csv"
    )
