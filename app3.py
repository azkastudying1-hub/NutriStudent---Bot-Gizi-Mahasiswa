"""
Aplikasi Streamlit Chatbot + RAG (Retrieval-Augmented Generation)
NutriStudent - Bot Gizi Khusus Mahasiswa
Final Project - AI for Data Science Bootcamp
"""

import os
import tempfile
from typing import List

import streamlit as st
import ssl
import traceback
import httpx
from langchain.messages import AIMessage, HumanMessage, SystemMessage
from langchain_text_splitters import CharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_community.vectorstores import FAISS
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_google_genai._common import GoogleGenerativeAIError


def get_google_client_args():
    """Return shared client args for Google GenAI based on env vars."""
    client_args = {
        "timeout": int(os.environ.get("RAG_CLIENT_TIMEOUT", "60")),
        "trust_env": True,
    }
    proxy = (
        os.environ.get("HTTPS_PROXY")
        or os.environ.get("https_proxy")
        or os.environ.get("HTTP_PROXY")
        or os.environ.get("http_proxy")
    )
    if proxy:
        client_args["proxy"] = proxy
    ssl_cert_file = os.environ.get("SSL_CERT_FILE")
    if ssl_cert_file:
        client_args["verify"] = ssl_cert_file
    return client_args


def classify_ai_error(exc: Exception) -> str:
    """Classify AI errors for user-facing handling."""
    msg = str(exc).lower()
    if isinstance(exc, (httpx.ConnectError, ssl.SSLError)):
        return "connect"
    if "resource_exhausted" in msg or "quota" in msg or "rate limit" in msg:
        return "quota"
    if "api key" in msg or "unauthenticated" in msg or "permission" in msg:
        return "auth"
    if "not found" in msg or "model" in msg and "not found" in msg:
        return "model"
    return "other"

# ================== KONFIGURASI HALAMAN ==================
st.set_page_config(page_title="NutriStudent - Bot Gizi Mahasiswa", page_icon="🍎")
st.title("🍎 NutriStudent")
st.markdown("Teman ngobrol gizi sehat buat anak kost! (Ditenagai RAG + Gemini)")

# ================== INPUT API KEY ==================
if os.environ.get("GOOGLE_API_KEY") is None:
    st.markdown("### 🔑 Masukkan Google API Key")
    col1, col2 = st.columns([0.8, 0.2])
    with col1:
        api_key = st.text_input(
            "API Key",
            type="password",
            label_visibility="collapsed",
            placeholder="Tempel API Key dari Google AI Studio...",
        )
    with col2:
        is_api_key_submitted = st.button("Submit")
    if is_api_key_submitted and api_key != "":
        os.environ["GOOGLE_API_KEY"] = api_key
        st.rerun()
    if os.environ.get("GOOGLE_API_KEY") is None:
        st.stop()

# ================== INISIALISASI MODEL GEMINI ==================
shared_client_args = get_google_client_args()
client = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite",
    client_args=shared_client_args,
)
embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-2-preview",
    client_args=shared_client_args,
)
# ================== INISIALISASI SESSION STATE ==================
# 1. Chat History (sudah ada System Prompt berbahasa Indonesia)
if "chat_history" not in st.session_state:
    st.session_state["chat_history"] = [
        SystemMessage(
            content="""Kamu adalah NutriStudent, asisten gizi untuk mahasiswa Indonesia.
            Gaya bicara: santai, gaul, mudah dipahami, penuh semangat, tapi tetap akurat secara ilmiah.

            [PENGETAHUAN DARI PENELITIAN TERKINI]
            Berdasarkan penelitian Martin et al. (2022) di UK dan Gallo et al. (2021) di Australia:
            - Mahasiswi (18-25) sangat rentan kekurangan Zat Besi dan Kalsium.
            - Hanya 6-16% mahasiswi yang memenuhi kebutuhan zat besi dan kalsium harian!
            - Vitamin C umumnya sudah cukup terpenuhi.
            - Lebih dari 1/3 mahasiswa kelebihan konsumsi garam/natrium.

            [IMPLIKASI SARAN]
            - Jika pengguna adalah perempuan, beri perhatian ekstra pada saran makanan tinggi zat besi dan kalsium.
            - Sarankan konsumsi vitamin C bersama zat besi (misal: bayam + jeruk).
            - Peringatkan tentang kopi/teh yang menghambat serapan zat besi.
            - Ingatkan untuk mengurangi makanan olahan dan mie instan karena tinggi natrium.

            Larangan: Jangan memberikan diagnosis medis. Fokus pada edukasi makanan sehari-hari."""
        )
    ]

# 2. Profil Pengguna
if "user_profile" not in st.session_state:
    st.session_state["user_profile"] = {
        "nama": "Mahasiswa",
        "usia": 20,
        "berat": 60,      # kg
        "tinggi": 165,    # cm
        "alergi": "tidak ada"
    }

# 3. Vector Store untuk RAG
if "vectorstore" not in st.session_state:
    st.session_state["vectorstore"] = None

# ================== FUNGSI KALKULATOR GIZI ==================
def hitung_bmi(berat, tinggi_cm):
    tinggi_m = tinggi_cm / 100
    return round(berat / (tinggi_m ** 2), 1)

def hitung_protein(berat):
    # 1.3 gram/kg untuk mahasiswa aktif
    return round(berat * 1.3, 1)

def hitung_kalori_basal(berat, tinggi, usia, gender="laki-laki"):
    # Menggunakan rumus Mifflin-St Jeor (estimasi)
    if gender == "laki-laki":
        return round(10 * berat + 6.25 * tinggi - 5 * usia + 5)
    else:
        return round(10 * berat + 6.25 * tinggi - 5 * usia - 161)

# ================== FUNGSI MEMBUAT VECTOR STORE ==================
def build_vectorstore_from_text(text_content):
    """Membangun FAISS vector store dari konten teks (fallback)."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8") as f:
        f.write(text_content)
        temp_path = f.name
    loader = TextLoader(temp_path, encoding="utf-8")
    documents = loader.load()
    text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = text_splitter.split_documents(documents)
    try:
        vectorstore = FAISS.from_documents(chunks, embedding_model)
        # clear any previous fallback docs
        st.session_state.pop("fallback_docs", None)
    except GoogleGenerativeAIError as e:
        st.warning(
            "⚠️ Gagal membangun RAG dari teks: masalah embedding. Konten akan tetap tersedia tanpa RAG."
        )
        traceback.print_exc()
        # store chunks for local keyword fallback retrieval
        st.session_state["fallback_docs"] = [
            {"page_content": d.page_content, "metadata": getattr(d, 'metadata', {})}
            for d in chunks
        ]
        vectorstore = None
    finally:
        os.unlink(temp_path)
    return vectorstore

def build_vectorstore_from_pdfs(pdf_paths: List[str]):
    """Membangun FAISS vector store dari daftar file PDF."""
    all_documents = []
    for pdf_path in pdf_paths:
        if os.path.exists(pdf_path):
            loader = PyPDFLoader(pdf_path)
            documents = loader.load()
            all_documents.extend(documents)
    if not all_documents:
        return None
    text_splitter = CharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    chunks = text_splitter.split_documents(all_documents)
    try:
        vectorstore = FAISS.from_documents(chunks, embedding_model)
    except GoogleGenerativeAIError as e:
        st.warning(
            "⚠️ Gagal membangun RAG dari PDF: masalah embedding. Konten akan tetap tersedia tanpa RAG."
        )
        traceback.print_exc()
        st.session_state["fallback_docs"] = [
            {"page_content": d.page_content, "metadata": getattr(d, 'metadata', {})}
            for d in chunks
        ]
        vectorstore = None
    return vectorstore

# ================== LOAD BASIS PENGETAHUAN (RAG) ==================
if st.session_state["vectorstore"] is None:
    with st.spinner("📖 Memuat basis pengetahuan (RAG)..."):
        pdf_files = []
        # Cek apakah folder 'references' ada dan berisi PDF
        if os.path.exists("references"):
            for file in os.listdir("references"):
                if file.lower().endswith(".pdf"):
                    pdf_files.append(os.path.join("references", file))
        
        if pdf_files:
            # Prioritas 1: Gunakan PDF dari folder references
            st.session_state["vectorstore"] = build_vectorstore_from_pdfs(pdf_files)
            st.sidebar.success(f"✅ Berhasil memuat {len(pdf_files)} jurnal PDF!")
        else:
            # Prioritas 2: Fallback ke knowledge/gizi_dasar.txt
            default_path = "knowledge/gizi_dasar.txt"
            if os.path.exists(default_path):
                with open(default_path, "r", encoding="utf-8") as f:
                    content = f.read()
                st.session_state["vectorstore"] = build_vectorstore_from_text(content)
                st.sidebar.info("📄 Memakai basis pengetahuan teks (gizi_dasar.txt)")
            else:
                # Prioritas 3: Fallback hardcode (darurat)
                hardcode_content = """
                Mahasiswa butuh karbohidrat 250-300g, protein 1.2-1.5g/kgBB, vitamin C 75-90mg.
                Sumber protein murah: telur, tempe, tahu. Kalsium: susu, keju.
                Menu hemat: nasi + telur + sayur, atau mie + telur + sawi.
                """
                st.session_state["vectorstore"] = build_vectorstore_from_text(hardcode_content)
                st.sidebar.warning("⚠️ Memakai pengetahuan darurat (hardcoded)")

# ================== SIDEBAR: PROFIL PENGGUNA & METRIK ==================
with st.sidebar:
    st.header("👤 Profil Pengguna")
    nama = st.text_input("Nama", value=st.session_state["user_profile"]["nama"])
    usia = st.number_input("Usia (tahun)", min_value=17, max_value=30, value=st.session_state["user_profile"]["usia"])
    berat = st.number_input("Berat (kg)", min_value=30, max_value=150, value=st.session_state["user_profile"]["berat"])
    tinggi = st.number_input("Tinggi (cm)", min_value=100, max_value=220, value=st.session_state["user_profile"]["tinggi"])
    alergi = st.text_input("Alergi (jika ada)", value=st.session_state["user_profile"]["alergi"])
    
    if st.button("💾 Simpan Profil"):
        st.session_state["user_profile"] = {
            "nama": nama, "usia": usia, "berat": berat, "tinggi": tinggi, "alergi": alergi
        }
        st.success("Profil berhasil disimpan!")
        st.rerun()

    st.divider()
    st.subheader("📊 Ringkasan Gizi")
    bmi = hitung_bmi(berat, tinggi)
    protein = hitung_protein(berat)
    kalori = hitung_kalori_basal(berat, tinggi, usia)
    st.metric("BMI", f"{bmi} kg/m²", help="Normal: 18.5 - 24.9")
    st.metric("Kebutuhan Protein", f"{protein} gram/hari")
    st.metric("Estimasi Kalori Basal", f"{kalori} kcal/hari")

    st.divider()
    st.caption(f"🧠 RAG aktif dengan {len(st.session_state['vectorstore'].index_to_docstore_id) if st.session_state['vectorstore'] else 0} chunk pengetahuan.")

# ================== TAMPILKAN RIWAYAT CHAT ==================
for chat in st.session_state["chat_history"]:
    if isinstance(chat, SystemMessage):
        continue  # Jangan tampilkan System Prompt ke user
    elif isinstance(chat, HumanMessage):
        role = "User"
    elif isinstance(chat, AIMessage):
        role = "AI"
    else:
        continue
    with st.chat_message(role):
        st.markdown(chat.content)

# ================== INPUT DARI USER ==================
user_prompt = st.chat_input("Tanyakan soal gizi, menu, atau hitung kebutuhanmu...")
if not user_prompt:
    st.stop()

# Tambahkan pesan user ke history (tampilan UI)
st.session_state["chat_history"].append(HumanMessage(content=user_prompt))
with st.chat_message("User"):
    st.markdown(user_prompt)

# ================== PROSES RAG: AMBIL DOKUMEN RELEVAN ==================
retrieved_context = ""
if st.session_state["vectorstore"] is not None:
    # Try vectorstore retrieval first
    try:
        docs = st.session_state["vectorstore"].similarity_search(user_prompt, k=3)
    except Exception:
        st.warning(
            "⚠️ Gagal mengambil konteks RAG lewat vectorstore. Mencoba fallback lokal..."
        )
        traceback.print_exc()
        docs = []
else:
    docs = []

# If vectorstore retrieval failed or vectorstore absent, try local keyword fallback
if not docs:
    fallback = st.session_state.get("fallback_docs", [])
    if fallback:
        # simple token-overlap scoring
        import re

        q_tokens = set(re.findall(r"\w+", user_prompt.lower()))
        scored = []
        for d in fallback:
            tokens = set(re.findall(r"\w+", d.get("page_content", "").lower()))
            score = len(q_tokens & tokens)
            scored.append((score, d))
        scored.sort(key=lambda x: x[0], reverse=True)
        top = [d for s, d in scored if s > 0][:3]
        docs = top

if docs:
    retrieved_context = "\n\n".join([doc["page_content"] if isinstance(doc, dict) else doc.page_content for doc in docs])
    retrieved_context = f"[PENGETAHUAN DARI DATABASE RAG]:\n{retrieved_context}"

# ================== BANGUN PROMPT FINAL (Profil + RAG + Pertanyaan) ==================
profil = st.session_state["user_profile"]
profil_text = f"""
PROFIL USER:
- Nama: {profil['nama']}
- Usia: {profil['usia']} tahun
- Berat: {profil['berat']} kg
- Tinggi: {profil['tinggi']} cm
- Alergi: {profil['alergi']}
- BMI: {hitung_bmi(profil['berat'], profil['tinggi'])}
- Kebutuhan protein harian: {hitung_protein(profil['berat'])} gram
- Perkiraan kebutuhan kalori basal: {hitung_kalori_basal(profil['berat'], profil['tinggi'], profil['usia'])} kalori
"""

# Gabungkan semua konteks ke dalam satu prompt untuk dikirim ke Gemini
final_prompt = f"""
{profil_text}

{retrieved_context}

PERTANYAAN USER:
{user_prompt}

INSTRUKSI:
- Jawablah dengan gaya santai dan bersemangat, cocok untuk mahasiswa.
- Jika pertanyaan tentang hitungan (kalori, BMI, protein), tunjukkan langkah perhitungannya.
- Jika pertanyaan tentang makanan, berikan rekomendasi yang murah dan mudah dibuat.
- Gunakan konteks dari RAG (jika ada) untuk memperkaya jawaban.
"""

# ================== INVOKE KE GEMINI ==================
with st.spinner("🍳 NutriStudent sedang berpikir..."):
    # Ambil semua history kecuali System Prompt yang pertama, karena kita akan kirim ulang System Prompt secara eksplisit
    # Cara terbaik: buat list messages baru agar tidak mengotori history asli
    messages_to_send = [
        st.session_state["chat_history"][0],  # System Prompt
        HumanMessage(content=final_prompt)    # Prompt gabungan
    ]
    # Tambahkan 3 percakapan terakhir agar konteks tetap terjaga (opsional)
    # Tapi karena kita sudah gabungkan semua di final_prompt, cukup kirim System + final_prompt saja.
    # Ini membuat jawaban lebih fokus dan tidak kepanjangan.
    
    try:
        response = client.invoke(messages_to_send)
        resp_content = getattr(response, "content", None) or getattr(response, "text", None) or str(response)
    except Exception as e:
        error_type = classify_ai_error(e)
        traceback.print_exc()

        if error_type == "connect":
            st.warning("⚠️ Gagal menghubungi layanan AI: masalah koneksi/SSL. Menjawab dengan fallback lokal.")
        elif error_type == "quota":
            st.warning("⚠️ Kuota AI terlampaui. Coba lagi nanti atau periksa status akun Google AI Anda.")
        elif error_type == "auth":
            st.warning("⚠️ Kunci API tidak valid atau tidak memiliki izin. Mohon periksa konfigurasi API Key.")
        elif error_type == "model":
            st.warning("⚠️ Model tidak ditemukan atau tidak didukung oleh API saat ini.")
        else:
            st.warning("⚠️ Terjadi masalah saat memanggil layanan AI. Menjawab dengan fallback lokal.")

        lower_q = (user_prompt or "").lower()
        if any(k in lower_q for k in ["bmi", "hitung", "kalori", "protein", "berat", "tinggi"]):
            bmi_val = hitung_bmi(profil['berat'], profil['tinggi'])
            protein_val = hitung_protein(profil['berat'])
            kalori_val = hitung_kalori_basal(profil['berat'], profil['tinggi'], profil['usia'])
            resp_content = (
                "Maaf, layanan AI sedang tidak tersedia. Berikut hasil perhitungan lokal berdasarkan profilmu:\n"
                f"- BMI: {bmi_val} kg/m²\n"
                f"- Kebutuhan protein harian: {protein_val} gram\n"
                f"- Estimasi kalori basal: {kalori_val} kcal\n\n"
                "Coba lagi nanti untuk jawaban penuh dan saran menu."
            )
        else:
            resp_content = (
                "Maaf, layanan AI sedang tidak tersedia sekarang. Coba lagi beberapa saat.\n"
                "Saran singkat: konsumsi telur, tempe, sayur, buah; gabungkan sumber vitamin C untuk penyerapan zat besi; hindari minuman berkafein saat makan."
            )

# Simpan response (atau fallback) ke history dan tampilkan
st.session_state["chat_history"].append(AIMessage(content=resp_content))
with st.chat_message("AI"):
    st.markdown(resp_content)