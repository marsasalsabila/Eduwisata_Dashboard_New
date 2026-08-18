import pandas as pd
from langdetect import detect

df = pd.read_csv('cleaned_reviews_en.csv')
en_reviews = []
other_reviews = []

for text in df['teks ulasan'].dropna():
    text_str = str(text).strip()
    if len(text_str) > 20: # filter out very short texts to reduce false positives
        try:
            lang = detect(text_str)
            if lang == 'en':
                en_reviews.append(text_str)
            elif lang not in ['id', 'en', 'tl', 'so', 'sw', 'fi', 'da', 'no']: 
                # ignore languages that are commonly misclassified from short ID slang
                other_reviews.append((lang, text_str))
        except:
            pass

print("=== ENGLISH REVIEWS (Sample) ===")
for r in en_reviews[:5]:
    print("-", r)

print("\n=== OTHER LANGUAGES (Sample) ===")
for r in other_reviews[:5]:
    print(f"- [{r[0]}] {r[1]}")
