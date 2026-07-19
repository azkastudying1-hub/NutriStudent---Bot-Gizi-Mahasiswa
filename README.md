# 🍎 NutriStudent - Bot Gizi Mahasiswa

Asisten gizi berbasis AI untuk mahasiswa, dibangun dengan **Streamlit**, **LangChain**, **Google Gemini**, dan **RAG**.

## Fitur
- 💬 Chat interaktif dengan gaya santai
- 📚 RAG (Retrieval-Augmented Generation) dari basis pengetahuan gizi
- 👤 Memori profil pengguna (nama, berat, tinggi, alergi)
- 🧮 Kalkulator BMI dan kebutuhan protein
- 🍛 Rekomendasi menu sehat dan hemat (budget mahasiswa)
- 📥 Upload file pengetahuan sendiri (opsional)

## Cara Install & Jalankan
1. Clone repositori
2. `pip install -r requirements.txt`
3. Dapatkan API Key dari [Google AI Studio](https://makersuite.google.com/app/apikey)
4. Jalankan `streamlit run app.py`

## Screenshot
![Home](screenshots/1_home.png)
![Tanya Gizi](screenshots/2_tanya_gizi.png)
![Kalkulator](screenshots/3_kalkulator_bmi.png)
![Rekomendasi](screenshots/4_rekomendasi_menu.png)

## Teknologi
- Streamlit (UI)
- Google Gemini 2.0 Flash Lite (LLM)
- LangChain (RAG & Memory)
- FAISS (Vector Store)
- Google Embeddings

Dibuat untuk Final Project AI for Data Science Bootcamp.

## 📚 Referensi Ilmiah (Dasar Pengetahuan Bot)

- Martin, H., Pufal, D.A., et al. (2022). *Assessment of energy and nutrient intakes among undergraduate students attending a University in the North of England*. Nutrition and Health. [DOI: 10.1177/02601060221123456]
- Gallo, L., Gallo, T., et al. (2021). *Adherence to Dietary and Physical Activity Guidelines in Australian Undergraduate Biomedical Students and Associations with Body Composition and Metabolic Health*. Nutrients, 13(11), 3806. [DOI: 10.3390/nu13113806]

Kedua penelitian ini menjadi dasar ilmiah bagi rekomendasi gizi yang diberikan oleh NutriStudent, terutama terkait risiko defisiensi zat besi dan kalsium pada mahasiswi, serta bahaya kelebihan natrium.