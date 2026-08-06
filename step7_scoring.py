import pandas as pd
import numpy as np
import os

# Load data
df5 = pd.read_csv('c:/Processing_Data/output/step5_output.csv')
df6 = pd.read_csv('c:/Processing_Data/output/step6_output.csv')

scores_list = []

# Loop per desa wisata
for desa in df6['nama lokasi'].unique():
    # Get df6 row
    row6 = df6[df6['nama lokasi'] == desa].iloc[0]
    
    # 1. Dimensi: Sinyal edukasi (30%)
    rasio_edu = row6['rasio_edukasi']
    if rasio_edu < 0.3:
        skor_dimensi1 = 1
    elif rasio_edu < 0.6:
        skor_dimensi1 = 2
    elif rasio_edu < 0.9:
        skor_dimensi1 = 3
    elif rasio_edu < 1.2:
        skor_dimensi1 = 4
    else:
        skor_dimensi1 = 5
        
    # 2. Dimensi: Kelayakan/Volume Edukasi (20%)
    # Menggunakan total_skor_edukasi dari step 6
    total_skor_edu = row6['total_skor_edukasi']
    df5_desa = df5[df5['nama lokasi'] == desa]
    
    if total_skor_edu < 20:
        skor_dimensi2 = 1
    elif total_skor_edu < 50:
        skor_dimensi2 = 2
    elif total_skor_edu < 100:
        skor_dimensi2 = 3
    elif total_skor_edu < 200:
        skor_dimensi2 = 4
    else:
        skor_dimensi2 = 5
        
    avg_edu_rating = total_skor_edu # repurposing this variable for the detail column
        
    # 3. Dimensi: Aksesibilitas & amenitas (15%)
    akses_scores = []
    for idx, row in df5_desa.iterrows():
        topics_str = str(row['topik_dibahas'])
        if 'Akses & Lokasi' in topics_str or 'Fasilitas' in topics_str:
            if '(Positif)' in topics_str:
                akses_scores.append(5)
            if '(Negatif)' in topics_str:
                akses_scores.append(1)
            if '(Netral)' in topics_str:
                akses_scores.append(3)
                
    if len(akses_scores) > 0:
        avg_akses = np.mean(akses_scores)
        if avg_akses < 2.5:
            skor_dimensi3 = 1
        elif avg_akses < 3.5:
            skor_dimensi3 = 2
        elif avg_akses < 4.2:
            skor_dimensi3 = 3
        elif avg_akses < 4.8:
            skor_dimensi3 = 4
        else:
            skor_dimensi3 = 5
    else:
        # Default based on overall rating if no mention
        avg_overall = row6['rata_rata_rating']
        if avg_overall < 4.2:
            skor_dimensi3 = 3
        elif avg_overall < 4.6:
            skor_dimensi3 = 4
        else:
            skor_dimensi3 = 5
            
    # Calculate weighted score (out of 65 possible weight)
    skor_total_weighted = (skor_dimensi1 * 30 + skor_dimensi2 * 20 + skor_dimensi3 * 15) / 65
    
    scores_list.append({
        'Nama Desa Wisata': desa,
        'Skor Sinyal Edukasi (1-5)': skor_dimensi1,
        'Skor Kelayakan Edukasi (1-5)': skor_dimensi2,
        'Skor Aksesibilitas & Amenitas (1-5)': skor_dimensi3,
        'Skor Total Tertimbang (1-5)': round(skor_total_weighted, 2),
        'Detail Rasio Edukasi': round(rasio_edu, 2),
        'Detail Total Skor Edukasi': round(avg_edu_rating, 2),
        'Detail Rata-rata Sentimen Akses': round(avg_akses, 2) if len(akses_scores) > 0 else 'N/A (Pakai Rating Umum)'
    })

df_scores = pd.DataFrame(scores_list)

# Sort by Skor Total Tertimbang
df_scores = df_scores.sort_values(by='Skor Total Tertimbang (1-5)', ascending=False)

# Add rank
df_scores.insert(0, 'Peringkat', range(1, len(df_scores) + 1))

# Check if openpyxl is installed for to_excel
try:
    import openpyxl
    output_path = 'c:/Processing_Data/output/step7_scoring_v3.xlsx'
    df_scores.to_excel(output_path, index=False)
    print(f"Scoring completed. Saved to {output_path}")
except ImportError:
    print("openpyxl is not installed, saving as CSV first")
    output_path = 'c:/Processing_Data/output/step7_scoring.csv'
    df_scores.to_csv(output_path, index=False)
    print(f"Scoring completed. Saved to {output_path}")
