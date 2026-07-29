# Panduan Visualisasi Data: Analisis Ulasan Desa Eduwisata

Dokumen ini berisi panduan rancangan visualisasi (*dashboard*) untuk mempresentasikan hasil analisis teks ulasan desa wisata. Setiap visualisasi dirancang khusus untuk menjawab 3 tujuan utama proyek: Penentuan Top 10 Desa, Strategi Pemasaran, dan *Gap Analysis*.

---

## 1. Radar Chart (Bagan Laba-laba)
**Fungsi Utama:** Melakukan *Gap Analysis* berbasis konsumen (Importance-Performance) pada dimensi 4A + Value.

*   **Data yang Digunakan:** 
    *   Sumbu Sudut (Kategori): 5 Topik Utama (Fasilitas, Pelayanan, Harga, Suasana, Akses).
    *   Nilai (Metrik): Persentase skor sentimen positif untuk masing-masing topik di suatu desa.
*   **Cara Membaca (Insight):** 
    Grafik ini sangat visual dan intuitif. Semakin lebar jaring laba-labanya, semakin bagus performa desa tersebut. Jika jaringnya "penyok" atau tertarik ke dalam pada titik **Fasilitas**, maka secara instan pengambil keputusan tahu bahwa *gap* terbesar desa tersebut (yang harus segera didanai/diperbaiki) adalah fasilitas dasar seperti toilet atau tempat parkir.
*   **Penggunaan Terbaik:** Membandingkan 2 hingga 3 desa secara bersamaan (misal: membandingkan desa A dengan desa pesaingnya).

## 2. Diverging Stacked Bar Chart
**Fungsi Utama:** Membedah proporsi sentimen (Positif vs Negatif) secara sangat rinci pada setiap topik bahasan.

*   **Data yang Digunakan:**
    *   Sumbu Y: 5 Topik Utama (Fasilitas, Pelayanan, Harga, Suasana, Akses).
    *   Sumbu X: Persentase ulasan (0% di tengah, memanjang ke kiri untuk Negatif, memanjang ke kanan untuk Positif).
    *   Warna: Hijau (Positif), Merah (Negatif), Abu-abu (Netral).
*   **Cara Membaca (Insight):**
    Visualisasi ini memungkinkan kita melihat kontradiksi dalam satu desa. Misalnya, baris "Suasana & Alam" mungkin 90% hijau memanjang ke kanan (sangat dipuji), tetapi baris "Akses & Lokasi" 70% merah memanjang ke kiri (banyak dikeluhkan karena jalan rusak). Ini sangat krusial untuk evaluasi internal manajemen desa.

## 3. 100% Stacked Bar Chart (Kategori Persona)
**Fungsi Utama:** Memetakan demografi dan target pasar dominan untuk masing-masing desa (Dasar pembuatan Output 2: Strategi Promosi).

*   **Data yang Digunakan:**
    *   Sumbu Y: Nama-nama Desa (Top 10).
    *   Sumbu X: Persentase (0 - 100%).
    *   Warna/Segmen: Gen Z, Millennial (Keluarga), Gen X/Boomer, Umum.
*   **Cara Membaca (Insight):**
    Visualisasi ini menjawab pertanyaan: *"Siapa sebenarnya pengunjung terbanyak kita?"*. Jika batang Desa A didominasi warna biru (Millennial/Keluarga) hingga 65%, maka anggaran iklan atau konten promosi desa tersebut mutlak harus diarahkan pada promosi edukasi anak dan liburan keluarga, bukan tren viral yang dicari Gen Z.

## 4. Word Cloud (Awan Kata) yang Difilter berdasarkan Sentimen Positif
**Fungsi Utama:** Menemukan *Unique Selling Proposition* (USP) atau daya tarik unik desa wisata untuk bahan *copywriting* promosi.

*   **Data yang Digunakan:**
    *   Sumber: Kata-kata hasil ekstraksi (menggunakan TF-IDF) HANYA dari ulasan yang berlabel sentimen "Positif".
    *   Ukuran Kata: Frekuensi kemunculan (semakin sering disebut, teks semakin besar).
*   **Cara Membaca (Insight):**
    *Word Cloud* memberikan ide instan untuk materi promosi. Jika pada Desa B kata yang paling besar adalah *"Coffee"*, *"Harvest"*, dan *"Friendly"*, maka *tagline* promosinya bisa berbunyi: *"Rasakan hangatnya keramahtamahan warga sambil memanen kopi terbaik di Desa B."*

## 5. Horizontal Bar Chart (Leaderboard)
**Fungsi Utama:** Menjawab Output 1 secara langsung (Menampilkan Top 10 Desa Eduwisata).

*   **Data yang Digunakan:**
    *   Sumbu Y: Nama Desa.
    *   Sumbu X: Rasio Edukasi (Gabungan skor edukasi berbobot dibagi total ulasan).
    *   Tooltip tambahan saat di-hover: Rata-rata Rating Bintang.
*   **Cara Membaca (Insight):**
    Ini adalah grafik paling dasar namun paling penting untuk presentasi eksekutif. Menggunakan format horizontal memudahkan audiens membaca nama desa yang panjang. Batang terpanjang di urutan teratas adalah desa paling potensial untuk dijadikan program *flagship* eduwisata.


## 🛠️ Rekomendasi Eksekusi (Python Tools)
Jika kamu memprogram visualisasi ini menggunakan Python, sangat disarankan tidak hanya membuat gambar statis, tetapi menjadikannya interaktif:
1.  **Plotly:** Pustaka grafik (menggantikan Matplotlib/Seaborn) yang secara otomatis membuat grafik bisa di-hover, di-zoom, dan difilter. Sangat bagus untuk grafik Radar dan Bar Chart.
2.  **Streamlit / Dash:** Pustaka untuk menyulap file Python menjadi *dashboard website* interaktif. Kamu bisa menambahkan *dropdown* (tombol pilih) agar kepala desa bisa memilih nama desanya dan melihat semua grafik di atas berubah secara *real-time* sesuai data desa tersebut.