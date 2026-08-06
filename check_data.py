import pandas as pd

df5 = pd.read_csv('c:/Processing_Data/output/step5_output.csv')
df6 = pd.read_csv('c:/Processing_Data/output/step6_output.csv')

print("Rasio Edukasi Describe:")
print(df6['rasio_edukasi'].describe())

# Check topics
topics = df5['topik_dibahas'].dropna().unique()
print("\nSample Topics:")
print(topics[:20])

# check if we can parse sentiment from topics
def get_akses_fasilitas_score(row):
    topics_str = str(row['topik_dibahas'])
    if pd.isna(topics_str):
        return None
    
    score = []
    if 'Akses & Lokasi' in topics_str or 'Fasilitas' in topics_str:
        if '(Positif)' in topics_str:
            score.append(5)
        if '(Negatif)' in topics_str:
            score.append(1)
        if '(Netral)' in topics_str:
            score.append(3)
            
    if score:
        return sum(score)/len(score)
    return None

df5['akses_score'] = df5.apply(get_akses_fasilitas_score, axis=1)
print("\nAkses Score Describe:")
print(df5['akses_score'].describe())
