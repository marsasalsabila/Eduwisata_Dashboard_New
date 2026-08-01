import pandas as pd
import ftfy

df = pd.read_csv('cleaned_reviews_en.csv', encoding='utf-8')

def fix_text(text):
    if isinstance(text, str):
        return ftfy.fix_text(text)
    return text

for col in df.select_dtypes(include=['object']):
    df[col] = df[col].apply(fix_text)

df.to_csv('cleaned_reviews_en.csv', index=False, encoding='utf-8-sig')
print("ftfy applied to cleaned_reviews_en.csv")
