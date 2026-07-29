# Rancangan Deployment Dashboard Eduwisata (Publik & Auto-Update)

Untuk membuat *dashboard* Anda bisa diakses oleh publik (siapa saja melalui internet) dan otomatis ter-*update* ketika Anda mengubah kodenya, arsitektur terbaik, termudah, dan **gratis** adalah menggunakan kombinasi **GitHub** dan **Streamlit Community Cloud**.

## 🏗️ Arsitektur Deployment (CI/CD)
Proses kerja sistem (Continuous Deployment) akan berjalan seperti ini:
1. Anda mengedit `dashboard.py` atau memperbarui data di komputer Anda.
2. Anda melakukan *Push* (unggah) perubahan tersebut ke **GitHub**.
3. **Streamlit Cloud** yang sudah terhubung dengan GitHub Anda akan secara otomatis mendeteksi perubahan tersebut dan langsung memperbarui *dashboard* publik Anda dalam hitungan detik.

---

## 📋 Langkah-Langkah Eksekusi (Roadmap)

### Langkah 1: Persiapan File Lokal
Server di *cloud* perlu tahu *library* apa saja yang harus di-install agar `dashboard.py` bisa berjalan. Oleh karena itu, kita harus membuat file `requirements.txt`.
*   **Aksi:** Membuat file `requirements.txt` di folder `c:\Processing_Data` yang berisi daftar *library* (streamlit, pandas, plotly, dll).

### Langkah 2: Mengamankan Data (Folder Output)
Secara standar (*best practice*), hasil olahan data (`output/`) tidak selalu diunggah ke *cloud*. Namun, karena *dashboard* ini membutuhkan file data csv untuk dirender, kita harus memastikan file-file spesifik tersebut siap untuk diunggah.

### Langkah 3: Mengunggah ke GitHub (Version Control)
*   **Aksi:** Anda perlu membuat akun di [GitHub](https://github.com/).
*   Buat sebuah repositori baru (misal: `dashboard-eduwisata`).
*   Unggah file `dashboard.py`, `requirements.txt`, dan folder `output/` beserta isinya ke repositori tersebut.
*   *(Jika Anda belum familiar dengan Git via terminal, Anda bisa langsung mengunggah/drag-and-drop file-file tersebut melalui halaman web GitHub).*

### Langkah 4: Deployment di Streamlit Community Cloud
Ini adalah mesin yang akan menjalankan *dashboard* Anda 24/7 dan memberikan URL publik (misal: `https://eduwisata.streamlit.app`).
*   **Aksi:** Buka [share.streamlit.io](https://share.streamlit.io/) dan *login* menggunakan akun GitHub Anda.
*   Klik **"New app"**.
*   Pilih repositori `dashboard-eduwisata` yang baru Anda buat.
*   Tentukan *Main file path* dengan `dashboard.py`.
*   Klik **Deploy!**

---

## 🎯 Kesimpulan & Tindakan Selanjutnya
Dengan skema ini, **Anda hanya perlu melakukan satu hal setiap kali ada perubahan:** yaitu mengunggah ulang file yang berubah ke GitHub. Sisanya akan diurus secara otomatis oleh Streamlit Cloud.

**Apakah Anda setuju dengan rancangan ini?**
Jika setuju, silakan beri tahu saya agar saya bisa langsung membantu membuatkan file `requirements.txt`-nya sebagai langkah teknis pertama di komputer Anda!
