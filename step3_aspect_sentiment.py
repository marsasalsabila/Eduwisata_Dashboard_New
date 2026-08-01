import pandas as pd
import os
import re
import nltk
from nltk.tokenize import sent_tokenize
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

# Memastikan resources NLTK diunduh
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab', quiet=True)


EDU_KEYWORDS = [
    # 1. HERITAGE, HISTORY, CULTURE, & ARTS (Budaya, Sejarah, Seni)
    'history', 'historical', 'historic', 'heritage', 'culture', 'cultural', 'tradition', 'traditional',
    'museum', 'monument', 'temple', 'shrine', 'ruins', 'artifact', 'architecture', 'ancient', 'antique',
    'art', 'arts', 'artistic', 'dance', 'dancing', 'performance', 'performing', 'craft', 'crafting', 
    'handicraft', 'workshop', 'batik', 'weaving', 'carving', 'pottery', 'sculpture', 'painting', 
    'indigenous', 'local wisdom', 'folklore', 'myth', 'legend', 'ritual', 'ceremony', 'custom', 
    'customs', 'tribe', 'tribal', 'ethnic', 'ethnicity', 'dynasty', 'kingdom', 'royal', 'palace',
    'relic', 'archaeology', 'archaeological', 'fossil', 'prehistoric', 'gallery', 'exhibition',
    'puppet', 'wayang', 'gamelan', 'angklung', 'music', 'musical', 'instrument', 'traditional music', 
    'theater', 'theatre', 'drama', 'poetry', 'literature', 'literary', 'manuscript', 'calligraphy', 
    'textile', 'songket', 'ulos', 'tenun', 'keraton', 'candi', 'pendopo', 'joglo', 'keris', 'anyaman',
    'heritage site', 'unesco', 'world heritage', 'historical site', 'antiquity', 'ancestor', 'ancestral',

    # 2. NATURE, ENVIRONMENT, & CONSERVATION (Alam, Lingkungan, Konservasi)
    'nature', 'natural', 'environment', 'environmental', 'conservation', 'ecology', 'ecosystem',
    'animal', 'animals', 'wildlife', 'fauna', 'flora', 'plant', 'plants', 'botanical', 'botany',
    'forest', 'forestry', 'jungle', 'woods', 'rainforest', 'mangrove', 'marine', 'coral', 'reef',
    'ocean', 'sea', 'river', 'lake', 'waterfall', 'mountain', 'volcano', 'geology', 'geological',
    'sanctuary', 'reserve', 'national park', 'sustainability', 'sustainable', 'green', 'eco', 
    'ecotourism', 'organic', 'habitat', 'biodiversity', 'species', 'endemic', 'endangered', 
    'protect', 'protection', 'reforestation', 'recycle', 'recycling', 'waste management', 'clean energy',
    'birdwatching', 'bird', 'birds', 'insect', 'insects', 'reptile', 'mammal', 'amphibian', 'fish',
    'turtle', 'orangutan', 'komodo', 'rhino', 'tiger', 'elephant', 'orchid', 'rafflesia', 'tree',
    'trees', 'leaf', 'leaves', 'flower', 'flowers', 'seedling', 'nursery', 'climate', 'weather',
    'geography', 'topography', 'landscape', 'cave', 'caving', 'stalactite', 'stalagmite', 'spring',

    # 3. AGRICULTURE, FARMING, & RURAL LIFE (Pertanian, Peternakan, Desa)
    'agriculture', 'agricultural', 'farming', 'farm', 'farmer', 'planting', 'plant', 'harvest', 
    'harvesting', 'agro', 'agrotourism', 'agritourism', 'garden', 'gardening', 'greenhouse', 
    'plantation', 'fishery', 'fishing', 'livestock', 'cattle', 'cow', 'sheep', 'goat', 'poultry',
    'chicken', 'duck', 'dairy', 'milk', 'milking', 'crop', 'crops', 'rice', 'paddy', 'field',
    'tractor', 'plow', 'plowing', 'seed', 'seeding', 'fertilizer', 'compost', 'composting',
    'hydroponic', 'aquaponic', 'orchard', 'fruit', 'vegetable', 'herbs', 'spice', 'spices',
    'coffee', 'tea', 'cacao', 'cocoa', 'rubber', 'sugar', 'sugarcane', 'rural', 'village',
    'irrigation', 'subak', 'terracing', 'terrace', 'harvesting', 'cultivation', 'cultivate',
    'breed', 'breeding', 'hatchery', 'pond', 'soil', 'earth', 'tractor', 'barn', 'pasture',

    # 4. SCIENCE, TECHNOLOGY, & ACTIVE LEARNING (Sains, Teknologi, Pembelajaran Aktif)
    'learn', 'learning', 'learned', 'study', 'studying', 'education', 'educational', 'educate',
    'knowledge', 'knowledgeable', 'understand', 'understanding', 'explore', 'exploring', 'exploration',
    'science', 'scientific', 'scientist', 'planetarium', 'aquarium', 'zoo', 'safari', 'experiment', 
    'observe', 'observation', 'observatory', 'discover', 'discovery', 'insight', 'insightful', 
    'interactive', 'demonstration', 'demo', 'practice', 'practical', 'skill', 'skills', 'training',
    'physics', 'chemistry', 'biology', 'astronomy', 'space', 'technology', 'technological',
    'engineering', 'math', 'mathematics', 'innovation', 'innovative', 'invention', 'robotics',
    'simulation', 'simulator', 'virtual reality', 'vr', 'augmented reality', 'ar', 'lab', 'laboratory',
    'microscope', 'telescope', 'hands-on', 'participate', 'participation', 'engage', 'engaging',
    'outbound', 'teamwork', 'leadership', 'survival', 'camping', 'navigation', 'compass', 'knot',
    'puzzle', 'problem solving', 'logic', 'critical thinking', 'creative', 'creativity', 'maker',

    # 5. FACILITATORS, GUIDES, & EDUCATIONAL MATERIALS (Pemandu & Fasilitas Belajar)
    'guide', 'guides', 'guided', 'tour guide', 'instructor', 'teacher', 'teach', 'teaching',
    'inform', 'informative', 'information', 'explain', 'explanation', 'tour', 'guided tour', 
    'school', 'student', 'students', 'class', 'classes', 'course', 'courses', 'lesson', 'lessons',
    'story', 'storytelling', 'storyteller', 'expert', 'specialist', 'briefing', 'presentation',
    'presenter', 'speaker', 'lecture', 'lecturer', 'seminar', 'workshop', 'symposium', 'conference',
    'book', 'books', 'library', 'literature', 'brochure', 'pamphlet', 'signboard', 'signage',
    'information board', 'plaque', 'documentary', 'video', 'film', 'movie', 'audio guide',
    'multimedia', 'map', 'maps', 'atlas', 'globe', 'curator', 'docent', 'educator', 'facilitator',
    'museum guide', 'ranger', 'park ranger', 'interpreter', 'interpretation', 'exhibit', 'display',
    'fact', 'facts', 'did you know', 'trivia', 'quiz', 'test', 'exam', 'certification', 'certificate'
]

def calculate_edu_score(text, analyzer):
    if not isinstance(text, str):
        return 0
        
    sentences = sent_tokenize(text)
    poin_edukasi = 0
    
    for sentence in sentences:
        sentence_lower = sentence.lower()
        # Cek keyword sebagai kata utuh (word boundary)
        if any(re.search(r'\b' + keyword + r'\b', sentence_lower) for keyword in EDU_KEYWORDS):
            sentiment_scores = analyzer.polarity_scores(sentence)
            # Jika sentimen positif
            if sentiment_scores['compound'] >= 0.05:
                poin_edukasi += 1
                
    return poin_edukasi

def run_step_3(input_file, output_file):
    print("--- Tahap 3: Sentimen Aspek Edukasi (Aspect-Based Sentiment) ---")
    
    if not os.path.exists(input_file):
        print(f"Error: File {input_file} tidak ditemukan.")
        return False
        
    df = pd.read_csv(input_file, encoding='utf-8-sig')
    analyzer = SentimentIntensityAnalyzer()
    
    print("Menghitung Poin Edukasi menggunakan VADER (ini mungkin memakan waktu beberapa saat)...")
    df['poin_edukasi'] = df['teks ulasan en'].apply(lambda x: calculate_edu_score(x, analyzer))
    
    df['skor_edu_final'] = df['poin_edukasi'] * df['bobot_waktu']
    
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    df.to_csv(output_file, index=False, encoding='utf-8-sig')
    
    print(f"Berhasil menghitung skor edukasi. Hasil disimpan di: {output_file}\n")
    return True

if __name__ == "__main__":
    run_step_3(
        input_file="output/step2_output.csv",
        output_file="output/step3_output.csv"
    )
