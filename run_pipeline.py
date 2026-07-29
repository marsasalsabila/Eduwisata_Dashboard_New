import step1_quality_control
import step2_time_decay_weighting
import step3_aspect_sentiment
import step4_topic_extraction
import step5_village_aggregation
import step6_top_10_selection
import sys
import os

def main():
    print("=== Memulai Pipeline Pemrosesan Data Eduwisata ===")
    
    # Pastikan folder output ada
    os.makedirs("output", exist_ok=True)
    
    if not step1_quality_control.run_step_1("cleaned_reviews_en.csv", "output/step1_output.csv"): sys.exit(1)
    if not step2_time_decay_weighting.run_step_2("output/step1_output.csv", "output/step2_output.csv"): sys.exit(1)
    if not step3_aspect_sentiment.run_step_3("output/step2_output.csv", "output/step3_output.csv"): sys.exit(1)
    
    # Tahap 4: ABSA & Output kosong Persona Tagging
    if not step4_topic_extraction.run_step_4(
        "output/step3_output.csv", 
        "output/step4_output.csv",
        "output/ulasan_final_untuk_persona.xlsx"
    ): sys.exit(1)
    
    if not step5_village_aggregation.run_step_5("output/step4_output.csv", "output/step5_output.csv"): sys.exit(1)
    if not step6_top_10_selection.run_step_6("output/step5_output.csv", "output/step6_top_10_villages.csv"): sys.exit(1)
    
    print("\n=== Pipeline Selesai dengan Sukses! ===")
    print("Silakan periksa folder 'output' untuk melihat hasil akhirnya:")
    print("- Top 10 Desa Eduwisata: output/step6_top_10_villages.csv")
    print("- Ulasan lengkap (termasuk kolom segmen_umur_dominan kosong): output/ulasan_final_untuk_persona.xlsx")

if __name__ == "__main__":
    main()
