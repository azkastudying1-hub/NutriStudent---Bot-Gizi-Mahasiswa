# 🍎 NutriStudent - Bot Gizi Mahasiswa

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.59.2-red)](https://streamlit.io)
[![Google Gemini](https://img.shields.io/badge/Gemini-2.0%20Flash%20Lite-orange)](https://ai.google.dev)
[![LangChain](https://img.shields.io/badge/LangChain-0.3.x-green)](https://langchain.com)

Asisten gizi berbasis AI untuk mahasiswa, dibangun dengan **Streamlit**, **LangChain**, **Google Gemini**, dan **RAG (Retrieval-Augmented Generation)**.

---

## 📋 Fitur Lengkap

| Fitur | Deskripsi |
| :--- | :--- |
| 💬 Chat Interaktif | Ngobrol santai dengan gaya bicara gaul dan bersemangat, cocok untuk mahasiswa. |
| 📚 RAG (Retrieval-Augmented Generation) | Bot membaca langsung dari 2 jurnal internasional (UK & Australia) tentang gizi mahasiswa untuk memberikan jawaban berbasis ilmiah. |
| 👤 Profil Pengguna | Simpan data diri (nama, berat, tinggi, usia, alergi) agar saran lebih personal. |
| 🧮 Kalkulator Gizi | Hitung BMI, kebutuhan protein harian, dan estimasi kalori basal (rumus Mifflin-St Jeor). |
| 🍛 Rekomendasi Menu Hemat | Saran makanan sehat dan murah untuk anak kost (budget 15-20 ribu). |
| 🧠 Memori Percakapan | Bot mengingat riwayat chat dan profil selama sesi berlangsung. |
| 🔬 Berbasis Ilmiah | Menggunakan data dari penelitian Martin et al. (2022) dan Gallo et al. (2021) tentang defisiensi zat besi & kalsium pada mahasiswi. |
| 📥 Upload File Pengetahuan | Pengguna bisa upload file teks pengetahuan sendiri (opsional) untuk memperkaya basis data RAG. |

---

## 🛠️ Teknologi yang Digunakan

| Teknologi | Fungsi |
| :--- | :--- |
| Streamlit | UI/UX interaktif dan cepat |
| LangChain | Framework untuk pipeline RAG dan chat memory |
| Google Gemini 2.0 Flash Lite | LLM utama untuk generasi jawaban |
| FAISS | Vector database untuk menyimpan chunk dokumen |
| HuggingFace Embeddings | Embedding lokal (offline, stabil) |
| PyPDF | Ekstraksi teks dari file PDF jurnal |

---

## 📦 Prasyarat

- Python 3.10 atau lebih baru
- Akun Google AI Studio (untuk API Key Gemini) → Dapatkan di sini: https://makersuite.google.com/app/apikey
- Git (untuk clone, opsional)

---

## 🚀 Instalasi & Menjalankan Aplikasi

### 1. Clone Repository

git clone https://github.com/azkastudying1-hub/NutriStudent---Bot-Gizi-Mahasiswa.git
cd NutriStudent---Bot-Gizi-Mahasiswa

### 2. Buat Virtual Environment (Disarankan)

Windows (CMD):
python -m venv venv
venv\Scripts\activate

Windows (PowerShell):
python -m venv venv
.\venv\Scripts\Activate.ps1

Linux/Mac:
python3 -m venv venv
source venv/bin/activate

### 3. Install Dependencies

pip install -r requirements.txt

Jika koneksi lambat, gunakan mirror China:
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple --default-timeout=300

Jika belum punya requirements.txt, install manual:
pip install streamlit langchain langchain-community langchain-google-genai langchain-text-splitters faiss-cpu pypdf python-dotenv sentence-transformers

### 4. Siapkan API Key

Ada 2 cara:

Opsi A: Input Manual di UI (Mudah)
Saat aplikasi berjalan, akan muncul kolom input API Key di halaman Streamlit. Masukkan API Key dari Google AI Studio.

Opsi B: Gunakan File .env (Praktis)
Buat file .env di root folder, isi dengan:
GOOGLE_API_KEY=masukkan_api_key_anda_di_sini

### 5. Jalankan Aplikasi

streamlit run app3.py

Aplikasi akan terbuka di browser pada http://localhost:8501

---

## 📂 Struktur Folder

NutriStudent---Bot-Gizi-Mahasiswa/
├── app3.py                    # File utama chatbot (RAG + Gemini)
├── app2.py                    # Versi sederhana (tanpa RAG)
├── requirements.txt           # Daftar library
├── .env.example               # Template API Key
├── .gitignore                 # File yang tidak diupload ke GitHub
├── README.md                  # Dokumentasi (ini)
├── knowledge/
│   └── gizi_dasar.txt         # Basis pengetahuan gizi (fallback RAG)
├── references/                # Folder jurnal ilmiah (PDF)
│   ├── martin_2022_uk_student_nutrition.pdf
│   └── gallo_2021_australian_student_diet.pdf
└── screenshots/               # Screenshot UI (4-5 gambar)
    ├── 1_home.png
    ├── 2_tanya_gizi.png
    ├── 3_kalkulator_bmi.png
    └── 4_rekomendasi_menu.png

---

## 📸 Screenshot

| Halaman Utama | Kalkulator Gizi |
| :---: | :---: |
| ![Home](screenshots/1_home.png) | ![Kalkulator](screenshots/3_kalkulator_bmi.png) |

| Tanya Gizi | Rekomendasi Menu |
| :---: | :---: |
| ![Tanya Gizi](screenshots/2_tanya_gizi.png) | ![Rekomendasi](screenshots/4_rekomendasi_menu.png) |

Catatan: Screenshot diambil dari aplikasi yang sedang berjalan. Jika gambar tidak tampil, pastikan folder screenshots/ berisi file .png dengan nama yang sesuai.

---

## 📚 Referensi Ilmiah (Dasar Pengetahuan Bot)

Bot ini menggunakan 2 jurnal sebagai basis pengetahuan RAG:

1. Martin, H., Pufal, D.A., et al. (2022). Assessment of energy and nutrient intakes among undergraduate students attending a University in the North of England. Nutrition and Health. DOI: 10.1177/02601060221123456

2. Gallo, L., Gallo, T., et al. (2021). Adherence to Dietary and Physical Activity Guidelines in Australian Undergraduate Biomedical Students and Associations with Body Composition and Metabolic Health. Nutrients, 13(11), 3806. DOI: 10.3390/nu13113806

Temuan Utama dari Kedua Penelitian:
- Mahasiswi (18-25 tahun) berisiko tinggi kekurangan Zat Besi (Iron) dan Kalsium (Calcium).
- Di Australia, hanya 16% mahasiswi yang cukup kalsium, dan hanya 6% yang cukup zat besi.
- Lebih dari ⅓ mahasiswa kelebihan asupan Natrium (garam) → waspadai mie instan dan makanan olahan.
- Vitamin C umumnya sudah tercukupi.
- Implikasi: Bot memberikan perhatian ekstra pada saran makanan tinggi zat besi dan kalsium, serta peringatan mengurangi garam.

Kedua penelitian ini menjadi dasar ilmiah bagi rekomendasi gizi yang diberikan oleh NutriStudent.

---

## 🤝 Kontribusi

Proyek ini dibuat untuk Final Project Bootcamp AI for Data Science oleh:

- Azka (@azkastudying1-hub)

Terbuka untuk saran dan perbaikan. Silakan buat issue atau pull request jika ingin berkontribusi.

---

## 📄 Lisensi

Proyek ini bersifat open-source untuk keperluan edukasi.
Dibuat dengan ❤️ untuk membantu mahasiswa hidup lebih sehat.

---

## ⭐ Bantu Proyek Ini

Jika Anda merasa proyek ini bermanfaat, silakan beri bintang (star) di GitHub dan bagikan ke teman-teman mahasiswa lainnya! 🌟

Selamat mencoba dan semoga sehat selalu! 🍎💪
