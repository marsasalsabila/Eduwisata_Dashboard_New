# Pipeline Pemrosesan Data: Rekomendasi Desa Eduwisata & Strategi Pemasaran

Dokumen ini berisi alur pemrosesan data (data processing pipeline) terstruktur untuk mengekstraksi rekomendasi 10 desa eduwisata terbaik beserta strategi pemasarannya, menggunakan dataset ulasan pelanggan berbahasa Inggris.

---

## Tahap 1: Filter Kualitas Data (Quality Control)
Membersihkan data dari ulasan yang terlalu pendek dan minim konteks.
* Fokus pada kolom `teks ulasan en`.
* Hitung jumlah kata pada setiap baris ulasan.
* **Hapus** semua baris yang jumlah katanya kurang dari **10 kata** (misal: hanya berisi "very good place" atau "nice").

## Tahap 2: Penerapan Bobot Waktu (Time-Decay Weighting)
Memberikan nilai lebih pada ulasan terbaru agar rekomendasi tetap relevan dengan kondisi desa saat ini. Buat kolom `bobot_waktu` berdasarkan kolom `tahun`:
* **2025-2026:** Bobot 1.5
* **2023-2024:** Bobot 1.2
* **2021-2022:** Bobot 1.0
* **<= 2020:** Bobot 0.5

## Tahap 3: Sentimen Aspek Edukasi (Aspect-Based Sentiment)
Menganalisis apakah komponen edukasi di desa tersebut mendapat pujian atau kritikan.
* Pecah teks ulasan menjadi kalimat-kalimat terpisah.
* Deteksi keberadaan *Edu-Keywords* (misal: guide, museum, learn, culture, history) pada setiap kalimat.
* Jika ditemukan, hitung skor sentimen kalimat tersebut menggunakan VADER.
* Jika sentimen **Positif**, ulasan mendapat "Poin Edukasi".
* Kalikan "Poin Edukasi" dengan `bobot_waktu`. Simpan hasilnya di kolom `skor_edu_final`.

## Tahap 4: Klasifikasi Segmen Umur (Persona Tagging)
Memperkirakan demografi pengulas berdasarkan gaya bahasa.
* Cocokkan isi ulasan dengan 3 kamus persona:
  * **Gen Z:** aesthetic, instagrammable, vibes, cheap, hidden gem.
  * **Millennial / Keluarga:** family, kids, comfortable, clean, stroller, safe.
  * **Gen X / Boomer:** quiet, peaceful, history, group, accessible.
* Labeli baris ulasan tersebut dengan segmen umur yang skor kemunculan katanya paling tinggi. Simpan di kolom `segmen_umur_dominan`.

## Tahap 5: Agregasi Level Desa (Grouping & Ratio)
Mengelompokkan (*group by*) dataset berdasarkan kolom `nama lokasi` untuk menghitung metrik performa tiap desa.
* **Total Ulasan Valid:** Jumlah ulasan yang tersisa setelah filter Tahap 1.
* **Total Skor Edukasi:** Penjumlahan `skor_edu_final` dari Tahap 3.
* **Rasio Edukasi:** Total Skor Edukasi dibagi Total Ulasan Valid.
* **Rata-rata Rating:** Rata-rata bintang dari kolom `rating`.
* **Segmen Umur Terbanyak:** Persona dominan yang paling sering muncul.

## Tahap 6: Penentuan Top 10 Desa Eduwisata (Output 1)
Menyeleksi desa terbaik berdasarkan rasio edukasi.
* **Filter Validitas:** Hapus desa yang memiliki Total Ulasan Valid di bawah 30.
* **Ranking:** Urutkan desa berdasarkan **Rasio Edukasi** dari yang tertinggi ke terendah.
* **Seleksi:** Ambil 10 baris teratas.

## Tahap 7: Ekstraksi Strategi Pemasaran (Output 2)
Merumuskan strategi promosi berbasis data ulasan untuk 10 desa terpilih.
* Terapkan algoritma TF-IDF pada teks ulasan 10 desa tersebut untuk menemukan *Unique Selling Point* (kata kunci dominan yang khas).
* Gabungkan *Unique Selling Point* dengan **Segmen Umur Terbanyak** untuk merancang materi promosi yang tepat sasaran.

---

## Ilustrasi Output Akhir
Tabel yang dihasilkan dari pipeline di atas akan memiliki struktur seperti berikut:

| Nama Lokasi | Total Ulasan (Valid) | Rasio Edukasi (Berbobot) | Rating | Segmen Dominan | Kata Kunci Unik (USP) | Strategi Promosi (Contoh) |
|---|---|---|---|---|---|---|
| **Desa Budaya A** | 450 | 42.5% | 4.6 | Millennial (Keluarga) | guide, clean, traditional dance | Paket Edukasi Tari Ramah Anak. |
| **Desa Alam B** | 310 | 38.2% | 4.8 | Gen Z | aesthetic, heritage, cheap | Konten Tiktok Sejarah Estetik & Murah. |
| **Desa Candi C** | 520 | 31.0% | 4.3 | Boomer / Rombongan | history, quiet, accessible | Paket Tur Rombongan Napak Tilas. |