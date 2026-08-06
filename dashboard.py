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
    all_path = "output/step6_output.csv"
    top10_path = "output/step7_top_10_villages.csv"
    reviews_path = "output/step5_output.csv"
    
    if not os.path.exists(top10_path) or not os.path.exists(reviews_path) or not os.path.exists(all_path):
        return None, None, None
        
    df_all = pd.read_csv(all_path, encoding='utf-8-sig')
    df_top10 = pd.read_csv(top10_path, encoding='utf-8-sig')
    df_reviews = pd.read_csv(reviews_path, encoding='utf-8-sig')
    
    # Calculate weighted scores for plotting
    for df in [df_all, df_top10]:
        if 'skor_edukasi_gabungan' in df.columns:
            df['Edukasi (25%)'] = df['skor_edukasi_gabungan'] * 0.25 * 20
            df['Pelayanan (15%)'] = df['skor_pelayanan_staf'] * 0.15 * 20
            df['Fasilitas (15%)'] = df['skor_fasilitas_kebersihan'] * 0.15 * 20
            df['Akses (15%)'] = df['skor_akses_lokasi'] * 0.15 * 20
            df['Suasana (15%)'] = df['skor_suasana_alam'] * 0.15 * 20
            df['Harga & Nilai (15%)'] = df['skor_harga_nilai'] * 0.15 * 20
            
    return df_all, df_top10, df_reviews

df_all, df_top10, df_reviews = load_data()

if df_all is None or df_top10 is None:
    st.error("Data tidak ditemukan! Pastikan Anda sudah menjalankan run_pipeline.py hingga selesai.")
    st.stop()

tab_analisis, tab_dataset = st.tabs(["📊 Analisis & Visualisasi", "📁 Dataset Ulasan (Step 5)"])

with tab_analisis:
    # --- 2. LEADERBOARD SEMUA DESA ---
    st.header("Leaderboard Semua Desa Eduwisata")
    st.markdown("Perbandingan Rasio Edukasi dari desa yang terdata (minimal 30 ulasan valid).")

    # Filter minimal 30 ulasan dan urutkan untuk semua desa
    df_all_filtered = df_all[df_all["total_ulasan_valid"] >= 30]
    df_all_sorted = df_all_filtered.sort_values(by="skor_keseluruhan", ascending=True)

    kategori_plot = ["Edukasi (25%)", "Pelayanan (15%)", "Fasilitas (15%)", "Akses (15%)", "Suasana (15%)", "Harga & Nilai (15%)"]
    
    fig_all = px.bar(
        df_all_sorted,
        x=kategori_plot,
        y="nama lokasi",
        orientation="h",
        hover_data={
            "skor_keseluruhan": ":.2f",
            "rata_rata_rating": ":.2f", 
            "total_ulasan_valid": True
        },
        labels={
            "value": "Skor Kontribusi",
            "variable": "Kategori Penilaian",
            "skor_keseluruhan": "Total Skor", 
            "nama lokasi": "Nama Desa", 
            "rata_rata_rating": "Rating", 
            "total_ulasan_valid": "Total Ulasan"
        },
        height=max(400, len(df_all_sorted) * 25) # Auto height agar tidak berdesakan
    )
    st.plotly_chart(fig_all, use_container_width=True)

    st.divider()

    # --- 3. TOP 10 DESA EDUWISATA POTENSIAL ---
    st.header("Top 10 Desa Eduwisata Potensial")
    st.markdown("Berikut adalah 10 desa terbaik berdasarkan Skor Keseluruhan tertinggi.")

    # Urutkan dari rasio terendah ke tertinggi untuk chart horizontal Plotly
    df_leaderboard = df_top10.sort_values(by="skor_keseluruhan", ascending=True)

    fig_leaderboard = px.bar(
        df_leaderboard,
        x=kategori_plot,
        y="nama lokasi",
        orientation="h",
        hover_data={
            "skor_keseluruhan": ":.2f",
            "rata_rata_rating": ":.2f", 
            "total_ulasan_valid": True
        },
        labels={
            "value": "Skor Kontribusi",
            "variable": "Kategori Penilaian",
            "skor_keseluruhan": "Total Skor", 
            "nama lokasi": "Nama Desa", 
            "rata_rata_rating": "Rating", 
            "total_ulasan_valid": "Total Ulasan"
        }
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

    st.divider()

    # --- 5B. DEMOGRAFI UMUR PENGUNJUNG ---
    st.subheader("Demografi Umur Pengunjung")
    if 'segmen_umur_dominan' in df_desa.columns:
        umur_counts = df_desa['segmen_umur_dominan'].value_counts().reset_index()
        umur_counts.columns = ['Segmen Umur', 'Jumlah Ulasan']
        fig_pie = px.pie(
            umur_counts, 
            values='Jumlah Ulasan', 
            names='Segmen Umur', 
            hole=0.4,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_pie, use_container_width=True)
    
    st.divider()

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

    # --- 8. ANALISIS SENTIMEN & ACTION PLAN ---
    st.header("Analisis Sentimen & Action Plan (Bidang Pemasaran)")
    st.markdown("Rincian komentar positif dan negatif pada berbagai aspek beserta rekomendasi tindakan pemasaran yang dapat diambil.")

    current_year = 2026
    has_feedback = False

    for t in topic_categories:
        pos_count = sentiment_counts[t]['Positif']
        neg_count = sentiment_counts[t]['Negatif']
        
        if pos_count > 0 or neg_count > 0:
            has_feedback = True
            # Filter ulasan positif dan negatif untuk topik ini
            # Menggunakan regex=False agar karakter seperti '&' dan tanda kurung tidak dianggap regex
            pos_reviews = df_desa[df_desa['topik_dibahas'].fillna("").str.contains(f"{t} (Positif)", regex=False)]
            neg_reviews = df_desa[df_desa['topik_dibahas'].fillna("").str.contains(f"{t} (Negatif)", regex=False)]

            title_parts = []
            if len(pos_reviews) > 0:
                title_parts.append(f"{len(pos_reviews)} Positif")
            if len(neg_reviews) > 0:
                title_parts.append(f"{len(neg_reviews)} Negatif")
            title_suffix = ", ".join(title_parts)

            with st.expander(f"Aspek: {t} ({title_suffix})"):
                col_pos, col_neg = st.columns(2)
                
                with col_pos:
                    if not pos_reviews.empty:
                        st.success(f"**Sisi Positif ({t})**")
                        semua_pujian = pos_reviews['teks ulasan'].tolist()
                        for pujian in semua_pujian:
                            st.markdown(f"- \"*{pujian}*\"")

                        st.markdown("---")
                        st.markdown("**Action Plan (Positif):**")
                        st.info(f"Aspek **{t}** merupakan salah satu kekuatan dan ciri khas desa wisata ini. **Action Plan:** Jadikan aspek ini sebagai materi utama (highlight) dalam kampanye promosi dan pemasaran. Dorong pengunjung untuk membagikan pengalaman positif mereka terkait hal ini di media sosial.")
                    else:
                        st.info(f"Belum ada ulasan positif spesifik untuk aspek {t}.")
                
                with col_neg:
                    if not neg_reviews.empty:
                        st.error(f"**Sisi Negatif / Keluhan ({t})**")
                        # Ambil semua keluhan
                        semua_keluhan = neg_reviews['teks ulasan'].tolist()
                        for keluhan in semua_keluhan:
                            st.markdown(f"- \"*{keluhan}*\"")

                        st.markdown("---")
                        # Cek umur ulasan untuk Action Plan
                        avg_year = neg_reviews['tahun'].mean()
                        if (current_year - avg_year) >= 2:
                            st.markdown("**Action Plan (Negatif):**")
                            st.warning("Oleh karena ulasan-ulasan ini sudah **lebih dari 2 tahun yang lalu**, kemungkinan besar kondisinya sudah berubah. **Action Plan:** Lakukan komunikasi atau koordinasi dengan lembaga/instansi/pemerintah daerah terkait yang berwenang menangani fasilitas/aspek ini untuk memastikan kondisinya saat ini, mengingat peran utama kita berada di Bidang Pemasaran Pariwisata Nusantara Kementerian Pariwisata.")
                        else:
                            st.markdown("**Action Plan (Negatif):**")
                            st.error(f"Ulasan ini **relatif baru**. **Action Plan:** Segera koordinasikan temuan ini ke pihak pengelola desa wisata untuk melakukan evaluasi dan perbaikan pada aspek **{t}** sebelum kampanye pemasaran besar-besaran dilakukan.")
                    else:
                        st.success(f"Luar biasa! Tidak ada keluhan untuk aspek {t}.")

    if not has_feedback:
        st.info("Belum ada ulasan positif maupun negatif yang spesifik untuk desa wisata ini pada kategori topik yang ada.")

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
    st.markdown("Ini adalah data mentah hasil segmentasi umur (Tahap 5) yang digunakan sebagai dasar visualisasi di halaman analisis.")
    
    # Tambahkan filter untuk melihat dataset
    filter_desa = st.selectbox("Filter Dataset Berdasarkan Desa:", ["Semua Desa"] + semua_desa)
    
    if filter_desa == "Semua Desa":
        st.dataframe(df_reviews, use_container_width=True)
    else:
        df_filtered = df_reviews[df_reviews["nama lokasi"] == filter_desa]
        st.dataframe(df_filtered, use_container_width=True)
