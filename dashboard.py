import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import os
import re
from sklearn.feature_extraction.text import TfidfVectorizer

st.set_page_config(page_title="Dashboard Desa Eduwisata", layout="wide")

st.title("Dashboard Analisis Ulasan Desa Eduwisata")
st.markdown("Visualisasi berbasis analisis NLP (Sentiment Analysis & ABSA) untuk memetakan kekuatan, kelemahan, dan potensi desa eduwisata.")

# --- 1. LOAD DATA ---
@st.cache_data
def load_data():
    all_path = "output/step5_output.csv"
    top10_path = "output/step6_top_10_villages.csv"
    reviews_path = "output/step4_output.csv"
    
    if not os.path.exists(top10_path) or not os.path.exists(reviews_path) or not os.path.exists(all_path):
        return None, None, None
        
    df_all = pd.read_csv(all_path)
    df_top10 = pd.read_csv(top10_path)
    df_reviews = pd.read_csv(reviews_path)
    return df_all, df_top10, df_reviews

df_all, df_top10, df_reviews = load_data()

if df_all is None or df_top10 is None:

tab_analisis, tab_dataset = st.tabs(["📊 Analisis & Visualisasi", "📁 Dataset Ulasan (Step 4)"])

with tab_analisis:
        st.error("Data tidak ditemukan! Pastikan Anda sudah menjalankan run_pipeline.py hingga selesai.")
        st.stop()

    # --- 2. LEADERBOARD SEMUA DESA ---
    st.header("Leaderboard Semua Desa Eduwisata")
    st.markdown("Perbandingan Rasio Edukasi dari seluruh desa yang terdata.")

    # Urutkan untuk semua desa
    df_all_sorted = df_all.sort_values(by="rasio_edukasi", ascending=True)

    fig_all = px.bar(
        df_all_sorted,
        x="rasio_edukasi",
        y="nama lokasi",
        orientation="h",
        hover_data={"rata_rata_rating": ":.2f", "total_ulasan_valid": True},
        labels={"rasio_edukasi": "Rasio Edukasi", "nama lokasi": "Nama Desa", "rata_rata_rating": "Rating", "total_ulasan_valid": "Total Ulasan"},
        color="rasio_edukasi",
        color_continuous_scale="Blues",
        height=max(400, len(df_all_sorted) * 25) # Auto height agar tidak berdesakan
    )
    st.plotly_chart(fig_all, use_container_width=True)

    st.divider()

    # --- 3. TOP 10 DESA EDUWISATA POTENSIAL ---
    st.header("Top 10 Desa Eduwisata Potensial")
    st.markdown("Berikut adalah 10 desa terbaik berdasarkan Rasio Edukasi tertinggi.")

    # Urutkan dari rasio terendah ke tertinggi untuk chart horizontal Plotly
    df_leaderboard = df_top10.sort_values(by="rasio_edukasi", ascending=True)

    fig_leaderboard = px.bar(
        df_leaderboard,
        x="rasio_edukasi",
        y="nama lokasi",
        orientation="h",
        hover_data={"rata_rata_rating": ":.2f", "total_ulasan_valid": True},
        labels={"rasio_edukasi": "Rasio Edukasi", "nama lokasi": "Nama Desa", "rata_rata_rating": "Rating", "total_ulasan_valid": "Total Ulasan"},
        color="rasio_edukasi",
        color_continuous_scale="Viridis"
    )
    st.plotly_chart(fig_leaderboard, use_container_width=True)

    st.divider()

    # --- 4. PEMILIHAN DESA (DROPDOWN) ---
    st.header("Analisis Mendalam (Deep-Dive) per Desa")
    st.markdown("Pilih desa mana saja dari daftar keseluruhan untuk melihat rincian kekuatannya.")
    # Menggunakan df_all agar SEMUA desa masuk ke dropdown, diurutkan abjad
    semua_desa = sorted(df_all["nama lokasi"].tolist())
    selected_village = st.selectbox("Pilih Desa untuk Dianalisis:", semua_desa)

    # Filter ulasan berdasarkan desa terpilih
    df_desa = df_reviews[df_reviews["nama lokasi"] == selected_village].copy()

    # --- 5. PARSING ABSA (TOPIK & SENTIMEN) ---
    # Kamus kategori topik
    topic_categories = ['Fasilitas & Kebersihan', 'Pelayanan & Staf', 'Harga & Nilai', 'Suasana & Alam', 'Akses & Lokasi']
    sentiment_counts = {t: {'Positif': 0, 'Negatif': 0, 'Netral': 0} for t in topic_categories}

    for topik_str in df_desa['topik_dibahas']:
        if not isinstance(topik_str, str) or topik_str == "Tidak Ada Topik Spesifik":
            continue
        # Contoh format: "Suasana & Alam (Positif), Fasilitas & Kebersihan (Negatif)"
        items = topik_str.split(", ")
        for item in items:
            match = re.match(r"(.*) \((.*)\)", item)
            if match:
                t_name = match.group(1).strip()
                t_sent = match.group(2).strip()
                if t_name in sentiment_counts and t_sent in ['Positif', 'Negatif', 'Netral']:
                    sentiment_counts[t_name][t_sent] += 1

    # Siapkan data untuk grafik
    radar_data = []
    div_data = []

    for t in topic_categories:
        pos = sentiment_counts[t]['Positif']
        neg = sentiment_counts[t]['Negatif']
        net = sentiment_counts[t]['Netral']
        total = pos + neg + net

        pct_pos = (pos / total * 100) if total > 0 else 0
        pct_neg = (neg / total * 100) if total > 0 else 0
        pct_net = (net / total * 100) if total > 0 else 0

        radar_data.append(pct_pos)
        div_data.append({'Topik': t, 'Positif (%)': pct_pos, 'Netral (%)': pct_net, 'Negatif (%)': -pct_neg}) # Negatif dibuat minus untuk diverging

    df_div = pd.DataFrame(div_data)

    col1, col2 = st.columns(2)

    # --- 6. RADAR CHART ---
    with col1:
        st.subheader("Radar Chart: Analisis Gap")
        st.markdown("Semakin lebar jaring pada suatu titik, semakin baik performa sentimen positifnya. Titik yang tertarik ke dalam adalah area prioritas untuk diperbaiki.")

        fig_radar = go.Figure()
        fig_radar.add_trace(go.Scatterpolar(
            r=radar_data,
            theta=topic_categories,
            fill='toself',
            name=selected_village,
            line_color='green'
        ))
        fig_radar.update_layout(
            polar=dict(
                radialaxis=dict(visible=True, range=[0, 100])
            ),
            showlegend=False
        )
        st.plotly_chart(fig_radar, use_container_width=True)

    # --- 7. DIVERGING STACKED BAR CHART ---
    with col2:
        st.subheader("Rincian Sentimen per Topik")
        st.markdown("Melihat proporsi ulasan positif (hijau), netral (abu-abu), dan negatif (merah) pada tiap topik.")

        fig_div = go.Figure()
        # Negatif (menghadap kiri)
        fig_div.add_trace(go.Bar(
            y=df_div['Topik'], x=df_div['Negatif (%)'], name='Negatif', 
            orientation='h', marker_color='red'
        ))
        # Netral
        fig_div.add_trace(go.Bar(
            y=df_div['Topik'], x=df_div['Netral (%)'], name='Netral', 
            orientation='h', marker_color='gray'
        ))
        # Positif (menghadap kanan)
        fig_div.add_trace(go.Bar(
            y=df_div['Topik'], x=df_div['Positif (%)'], name='Positif', 
            orientation='h', marker_color='green'
        ))

        fig_div.update_layout(barmode='relative', xaxis_title="Persentase (%)", yaxis_title="")
        st.plotly_chart(fig_div, use_container_width=True)

    st.divider()

    # --- 8. ANALISIS KELUHAN & ACTION PLAN ---
    st.header("Analisis Keluhan & Action Plan (Bidang Pemasaran)")
    st.markdown("Rincian masalah pada aspek yang mendapat sentimen negatif beserta rekomendasi tindakan yang harus diambil.")

    current_year = 2026
    has_complaints = False

    for t in topic_categories:
        if sentiment_counts[t]['Negatif'] > 0:
            has_complaints = True
            # Filter ulasan negatif untuk topik ini
            # Menggunakan regex=False agar karakter seperti '&' tidak dianggap regex
            neg_reviews = df_desa[df_desa['topik_dibahas'].fillna("").str.contains(f"{t} (Negatif)", regex=False)]

            if not neg_reviews.empty:
                with st.expander(f"Aspek: {t} ({len(neg_reviews)} Keluhan)"):
                    st.markdown("**Keypoints (Contoh Keluhan Pengunjung):**")
                    # Ambil maksimal 3 keluhan teratas
                    contoh_keluhan = neg_reviews['teks ulasan'].head(3).tolist()
                    for keluhan in contoh_keluhan:
                        st.markdown(f"- \"*{keluhan}*\"")

                    st.markdown("---")
                    # Cek umur ulasan untuk Action Plan
                    avg_year = neg_reviews['tahun'].mean()
                    if (current_year - avg_year) >= 2:
                        st.markdown("**Action Plan:**")
                        st.info("Oleh karena ulasan-ulasan ini sudah **lebih dari 2 tahun yang lalu**, kemungkinan besar kondisinya sudah berubah. **Action Plan:** Lakukan komunikasi atau koordinasi dengan lembaga/instansi/pemerintah daerah terkait yang berwenang menangani fasilitas/aspek ini untuk memastikan kondisinya saat ini, mengingat peran utama kita berada di Bidang Pemasaran Pariwisata Nusantara Kementerian Pariwisata.")
                    else:
                        st.markdown("**Action Plan:**")
                        st.warning(f"Ulasan ini **relatif baru**. **Action Plan:** Segera koordinasikan temuan ini ke pihak pengelola desa wisata untuk melakukan evaluasi dan perbaikan pada aspek **{t}** sebelum kampanye pemasaran besar-besaran dilakukan.")

    if not has_complaints:
        st.success("Luar biasa! Tidak ada keluhan signifikan pada desa wisata ini berdasarkan ulasan pengunjung.")

    st.divider()

    # --- 9. WORD CLOUD ---
    st.subheader("Word Cloud: Unique Selling Proposition (USP)")
    st.markdown("Kata-kata yang paling sering dibicarakan dalam ulasan bernada **Positif**.")

    # Kumpulkan hanya teks dari kalimat positif
    positive_texts = []
    for idx, row in df_desa.iterrows():
        topik_str = str(row.get('topik_dibahas', ''))
        if "(Positif)" in topik_str:
            # Jika desa ini memiliki sentimen positif di topik apa pun, ambil reviewnya
            # (Lebih ideal menggunakan tf-idf seperti di kode awal, tapi wordcloud butuh raw text)
            positive_texts.append(str(row['cleaned_text']))

    if positive_texts:
        combined_text = " ".join(positive_texts)
        try:
            # Hapus kata-kata umum (stopwords tambahan jika perlu)
            wordcloud = WordCloud(width=800, height=400, background_color="white", colormap="viridis", max_words=100).generate(combined_text)

            fig_wc, ax = plt.subplots(figsize=(10, 5))
            ax.imshow(wordcloud, interpolation='bilinear')
            ax.axis("off")
            st.pyplot(fig_wc)
        except Exception as e:
            st.warning(f"Tidak dapat menghasilkan wordcloud: {e}")
    else:
        st.info("Tidak ada ulasan bersentimen positif yang cukup untuk membentuk Word Cloud.")

with tab_dataset:
    st.header("Dataset Ulasan Pengunjung")
    st.markdown("Ini adalah data mentah hasil ekstraksi topik (Tahap 4) yang digunakan sebagai dasar visualisasi di halaman analisis.")
    st.dataframe(df_reviews, use_container_width=True)
