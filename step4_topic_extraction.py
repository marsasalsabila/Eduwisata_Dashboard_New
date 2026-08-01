import pandas as pd
import os
import re
from nltk.tokenize import sent_tokenize
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# 1. Definisi Kamus Topik (Aspect Dictionary)
TOPIC_DICTIONARY = {
    'Fasilitas & Kebersihan': ['toilet', 'bathroom', 'parking', 'clean', 'dirty', 'facility', 'room', 'trash', 'rubbish', 'mosque'],
    'Pelayanan & Staf': ['staff', 'guide', 'service', 'friendly', 'rude', 'people', 'help', 'helpful'],
    'Harga & Nilai': ['price', 'ticket', 'cheap', 'expensive', 'cost', 'money', 'worth', 'pay'],
    'Suasana & Alam': ['view', 'nature', 'scenery', 'weather', 'beautiful', 'atmosphere', 'vibes', 'mountain', 'air'],
    'Akses & Lokasi': ['road', 'access', 'far', 'location', 'stairs', 'walk', 'distance', 'steep']
}

def extract_topics_and_sentiment(text, analyzer):
    """
    Membedah teks ulasan, mencari topik apa yang dibahas, 
    dan menilai sentimen KHUSUS untuk topik tersebut.
    """
    if not isinstance(text, str):
        return "{}" 
        
    sentences = sent_tokenize(text)
    topic_results = {topic: {'Positif': 0, 'Negatif': 0, 'Netral': 0} for topic in TOPIC_DICTIONARY}
    
    for sentence in sentences:
        sentence_lower = sentence.lower()
        
        # Cek setiap topik
        for topic, keywords in TOPIC_DICTIONARY.items():
            # Jika kalimat mengandung keyword dari topik tertentu
            if any(re.search(r'\b' + keyword + r'\b', sentence_lower) for keyword in keywords):
                # Hitung sentimen khusus kalimat itu
                scores = analyzer.polarity_scores(sentence)
                compound = scores['compound']
                
                # Kategorikan sentimen
                if compound >= 0.05:
                    topic_results[topic]['Positif'] += 1
                elif compound <= -0.05:
                    topic_results[topic]['Negatif'] += 1
                else:
                    topic_results[topic]['Netral'] += 1
                    
    # Format output menjadi string agar mudah disimpan di CSV
    # Contoh output: "Suasana & Alam (Positif), Fasilitas & Kebersihan (Negatif)"
    summary = []
    for topic, sentiments in topic_results.items():
        total_mentions = sum(sentiments.values())
        if total_mentions > 0:
            # Ambil sentimen mayoritas untuk topik ini di ulasan ini
            dominant_sentiment = max(sentiments, key=sentiments.get)
            summary.append(f"{topic} ({dominant_sentiment})")
            
    return ", ".join(summary) if summary else "Tidak Ada Topik Spesifik"

def run_step_4(input_file, output_file_csv, output_file_excel):
    print("--- Tahap 4: Ekstraksi Topik & Sentimen Aspek (ABSA) ---")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} tidak ditemukan.")
        return False
        
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    analyzer = SentimentIntensityAnalyzer()
    
    print("Mengekstraksi topik dan sentimen dari setiap ulasan...")
    df['topik_dibahas'] = df['teks ulasan en'].apply(lambda x: extract_topics_and_sentiment(x, analyzer))
    
    # Tambahkan kolom kosong untuk persona tagging manual nanti
    df['segmen_umur_dominan'] = ""
    
    os.makedirs(os.path.dirname(output_file_csv), exist_ok=True)
    df.to_csv(output_file_csv, index=False, encoding='utf-8-sig')
    
    # Export juga ke Excel untuk kemudahan pengisian manual
    try:
        df.to_excel(output_file_excel, index=False)
        print(f"Berhasil mengekstraksi topik. Hasil disimpan di:")
        print(f" - CSV: {output_file_csv}")
        print(f" - Excel: {output_file_excel}\n")
    except Exception as e:
        print(f"Gagal menyimpan ke Excel (pastikan openpyxl terinstall): {e}")
        print(f"Hasil CSV tersimpan di: {output_file_csv}\n")
        
    return True

if __name__ == "__main__":
    run_step_4(
        input_file="output/step3_output.csv",
        output_file_csv="output/step4_output.csv",
        output_file_excel="output/ulasan_final_untuk_persona.xlsx"
    )
