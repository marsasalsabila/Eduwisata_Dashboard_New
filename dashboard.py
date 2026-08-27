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
            
    # ------ NEW CODE FOR COUNTS ------
    aspect_mapping = {
        'Fasilitas (15%)': 'Fasilitas & Kebersihan',
        'Pelayanan (15%)': 'Pelayanan & Staf',
        'Harga & Nilai (15%)': 'Harga & Nilai',
        'Suasana (15%)': 'Suasana & Alam',
        'Akses (15%)': 'Akses & Lokasi'
    }
    
    count_cols = {
        'Edukasi (25%)': 'count_Edukasi',
        'Pelayanan (15%)': 'count_Pelayanan',
        'Fasilitas (15%)': 'count_Fasilitas',
        'Akses (15%)': 'count_Akses',
        'Suasana (15%)': 'count_Suasana',
        'Harga & Nilai (15%)': 'count_Harga_Nilai'
    }
    
    for df in [df_all, df_top10]:
        for col in count_cols.values():
            df[col] = 0
            
    # Calculate counts from df_reviews
    for desa, group in df_reviews.groupby('nama lokasi'):
        # Edukasi uses skor_edu_final > 0
        edu_count = group[group['skor_edu_final'] > 0].shape[0] if 'skor_edu_final' in group.columns else 0
        
        aspect_counts = {k: 0 for k in aspect_mapping.keys()}
        for topic_str in group['topik_dibahas']:
            if isinstance(topic_str, str) and topic_str != "Tidak Ada Topik Spesifik":
                for k, v in aspect_mapping.items():
                    if v in topic_str:
                        aspect_counts[k] += 1
                        
        for df in [df_all, df_top10]:
            idx = df['nama lokasi'] == desa
            if idx.any():
                df.loc[idx, count_cols['Edukasi (25%)']] = edu_count
                for k in aspect_mapping.keys():
                    df.loc[idx, count_cols[k]] = aspect_counts[k]
    # ---------------------------------
            
    return df_all, df_top10, df_reviews

@st.cache_data
def load_ai_usp():
    ai_path = "output/step8_ai_usp_interpretation.csv"
    if os.path.exists(ai_path):
        return pd.read_csv(ai_path, encoding='utf-8-sig')
    return None

@st.cache_data
def load_top10_potensial():
    skor_path = "output/Skor_Lengkap_10_Besar.csv"
    ranking_path = "output/Ranking_10.csv"
    if os.path.exists(skor_path) and os.path.exists(ranking_path):
        df_ranking = pd.read_csv(ranking_path, sep=';', skiprows=1)
        df_skor = pd.read_csv(skor_path, sep=';', skiprows=1)
        
        col_sinyal = df_skor.columns[5]
        col_sentimen = df_skor.columns[6]
        col_kelembagaan = df_skor.columns[7]
        col_akses = df_skor.columns[8]
        col_diversitas = df_skor.columns[9]
        
        df_merged = pd.merge(df_ranking.head(10), df_skor, on="Nama Desa Wisata", how="left")
        
        df_final = pd.DataFrame()
        df_final["Rank"] = df_merged["Peringkat_x"]
        df_final["Nama Desa Wisata"] = df_merged["Nama Desa Wisata"]
        df_final["Provinsi"] = df_merged["Provinsi_x"]
        df_final["Sinyal Edukasi"] = df_merged[col_sinyal]
        df_final["Sentimen Edukasi"] = df_merged[col_sentimen]
        df_final["Kelembagaan"] = df_merged[col_kelembagaan]
        df_final["Akses & Amenitas"] = df_merged[col_akses]
        df_final["Diversitas Wisatawan"] = df_merged[col_diversitas]
        df_final["Skor Akhir"] = df_merged["Skor Tertimbang"]
        df_final["Keterangan Tambahan"] = df_merged["Alasan Tertimbang"].fillna("-")
        
        for col in ["Sinyal Edukasi", "Sentimen Edukasi", "Kelembagaan", "Akses & Amenitas", "Diversitas Wisatawan"]:
            df_final[col] = pd.to_numeric(df_final[col].astype(str).str.replace(',', '.'), errors='coerce').fillna(0)
            
        return df_final
    return None

df_all, df_top10, df_reviews = load_data()
df_ai_usp = load_ai_usp()
df_top10_potensial = load_top10_potensial()

if df_all is None or df_top10 is None:
    st.error("Data tidak ditemukan! Pastikan Anda sudah menjalankan run_pipeline.py hingga selesai.")
    st.stop()

tab_analisis, tab_dataset = st.tabs(["📊 Analisis & Visualisasi", "📁 Dataset Ulasan (Step 5)"])

with tab_analisis:
    # --- 2. LEADERBOARD SEMUA DESA ---
    st.header("Leaderboard Semua Desa Eduwisata")
    st.markdown("Berikut adalah gambaran keseluruhan penilaian desa wisata dari berbagai aspek - aspek topik yang sering dibahas berdasarkan ulasan dari sumber Google Maps. Pilih kategori untuk mengurutkan desa.")

    # Filter minimal 30 ulasan
    df_all_filtered = df_all[df_all["total_ulasan_valid"] >= 30].copy()

    sort_options = {
        "Total Skor Keseluruhan": "skor_keseluruhan",
        "Edukasi": "Edukasi (25%)",
        "Pelayanan": "Pelayanan (15%)",
        "Fasilitas": "Fasilitas (15%)",
        "Akses": "Akses (15%)",
        "Suasana": "Suasana (15%)",
        "Harga & Nilai": "Harga & Nilai (15%)"
    }
    sort_by_all = st.selectbox("Urutkan berdasarkan kategori (Semua Desa):", list(sort_options.keys()), key="sort_all")
    
    # Ambil Top 15 berdasarkan urutan yang dipilih, lalu sort ascending agar grafik plotly menampilkannya dari atas ke bawah
    df_all_sorted = df_all_filtered.nlargest(15, sort_options[sort_by_all]).sort_values(by=sort_options[sort_by_all], ascending=True)

    fig_all = px.bar(
        df_all_sorted,
        x='skor_keseluruhan',
        y='nama lokasi',
        orientation='h',
        hover_data={
            'skor_keseluruhan': ':.2f',
            'rata_rata_rating': ':.2f',
            'total_ulasan_valid': True,
            'Edukasi (25%)': ':.2f',
            'Pelayanan (15%)': ':.2f',
            'Fasilitas (15%)': ':.2f',
            'Akses (15%)': ':.2f',
            'Suasana (15%)': ':.2f',
            'Harga & Nilai (15%)': ':.2f',
            'nama lokasi': False
        },
        labels={
            'skor_keseluruhan': 'Total Skor', 
            'rata_rata_rating': 'Rating Keseluruhan', 
            'total_ulasan_valid': 'Total Ulasan',
            'Edukasi (25%)': 'Skor Edukasi',
            'Pelayanan (15%)': 'Skor Pelayanan',
            'Fasilitas (15%)': 'Skor Fasilitas',
            'Akses (15%)': 'Skor Akses',
            'Suasana (15%)': 'Skor Suasana',
            'Harga & Nilai (15%)': 'Skor Harga & Nilai'
        },
        height=600,
        color_discrete_sequence=['#1f77b4']
    )
    
    fig_all.update_layout(
        yaxis=dict(tickfont=dict(size=15))
    )

    col_chart, col_info = st.columns([3, 1])
    
    with col_chart:
        st.plotly_chart(fig_all, use_container_width=True)
        
    with col_info:
        st.markdown("#### Keterangan Bobot")
        st.info(
            "Persentase bobot setiap aspek untuk Total Skor:\n\n"
            "- **Edukasi**: 25%\n"
            "- **Pelayanan**: 15%\n"
            "- **Fasilitas**: 15%\n"
            "- **Akses**: 15%\n"
            "- **Suasana**: 15%\n"
            "- **Harga & Nilai**: 15%"
        )

    st.divider()

    # --- 3. TOP 10 DESA EDUWISATA POTENSIAL ---
    if df_top10_potensial is not None:
        st.header("Top 10 Desa Wisata Berpotensi Eduwisata")
        st.markdown(
            "Top 10 desa wisata dengan aspek penilaian edukasi, kelembagaan, akses dan amenitas, serta diversitas wisatawan yang didasarkan pada landasan teori berikut:\n"
            "1. **Anugerah Desa Wisata Indonesia (ADWI)**: Standar kelayakan dasar desa wisata (Kelembagaan & Aksesibilitas).\n"
            "2. **Community-Based Tourism (CBT)**: Partisipasi masyarakat lokal sebagai pengelola utama untuk keberlanjutan edukasi.\n"
            "3. **Educational Tourism**: Wisata berbasis pembelajaran aktif (*experiential learning*) sebagai motivasi kunjungan.\n"
            "4. **Destination Competitiveness Model**: Keberagaman asal wisatawan sebagai indikator daya saing destinasi nasional.\n"
            "5. **Model 4A (Attraction, Accessibility, Amenity, Ancillary)**: Kerangka kelayakan dasar kelengkapan destinasi wisata."
        )
        
        st.dataframe(
            df_top10_potensial, 
            use_container_width=True,
            hide_index=True,
            column_config={
                "Rank": st.column_config.NumberColumn("Rank", format="%d"),
                "Sinyal Edukasi": st.column_config.ProgressColumn("Sinyal Edukasi", min_value=0, max_value=5, format="%d"),
                "Sentimen Edukasi": st.column_config.ProgressColumn("Sentimen Edukasi", min_value=0, max_value=5, format="%d"),
                "Kelembagaan": st.column_config.ProgressColumn("Kelembagaan", min_value=0, max_value=5, format="%d"),
                "Akses & Amenitas": st.column_config.ProgressColumn("Akses & Amenitas", min_value=0, max_value=5, format="%d"),
                "Diversitas Wisatawan": st.column_config.ProgressColumn("Diversitas Wisatawan", min_value=0, max_value=5, format="%d"),
                "Keterangan Tambahan": st.column_config.TextColumn("Keterangan", width="large")
            }
        )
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

            col_wc, col_list = st.columns([2, 1])
            
            with col_wc:
                fig_wc, ax = plt.subplots(figsize=(10, 5))
                ax.imshow(wordcloud, interpolation='bilinear')
                ax.axis("off")
                st.pyplot(fig_wc)
                
            with col_list:
                st.markdown("**Top 10 USP (Kata Kunci Positif):**")
                top_words = list(wordcloud.words_.keys())[:10]
                for i, word in enumerate(top_words, 1):
                    st.markdown(f"{i}. {word.title()}")
                    
            st.markdown("---")
            st.markdown("**🤖 Interpretasi Analisis (USP):**")
            
            # Membaca hasil interpretasi cerdas dari AI Google Gemini
            if df_ai_usp is not None and selected_village in df_ai_usp['nama lokasi'].values:
                interpretasi_ai = df_ai_usp[df_ai_usp['nama lokasi'] == selected_village]['ai_usp'].values[0]
                st.info(interpretasi_ai)
            else:
                st.warning("Silakan jalankan script AI (step8_generate_ai_usp.py) terlebih dahulu untuk memunculkan interpretasi cerdas dan personal dari AI Google Gemini untuk desa wisata ini.")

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
