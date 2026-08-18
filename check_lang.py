import pandas as pd
from langdetect import detect

def main():
    try:
        df = pd.read_csv('cleaned_reviews_en.csv')
        non_id = []
        errors = 0
        for idx, text in enumerate(df['teks ulasan']):
            if pd.isna(text): 
                continue
            try:
                # Sometimes short texts or emojis fail to detect language
                if len(str(text).strip()) < 3:
                    continue
                lang = detect(str(text))
                if lang != 'id':
                    non_id.append((idx, lang, text))
            except Exception as e:
                errors += 1
                pass
        
        print(f"Analyzed {len(df)} rows.")
        print(f"Errors in detection: {errors}")
        print(f"Found {len(non_id)} reviews that might not be Indonesian.")
        
        # Count by language
        lang_counts = {}
        for _, lang, _ in non_id:
            lang_counts[lang] = lang_counts.get(lang, 0) + 1
        
        print("\nLanguage counts for non-ID reviews:")
        for lang, count in sorted(lang_counts.items(), key=lambda x: x[1], reverse=True):
            print(f"- {lang}: {count}")
            
        print("\nSample of non-ID reviews:")
        for idx, lang, text in non_id[:20]:
            print(f"Row {idx} (Detected: {lang}): {repr(text)}")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
