import streamlit as st
import requests

# URL dari Google Apps Script Anda (Sudah otomatis terisi)
APPS_SCRIPT_URL = 'https://script.google.com/macros/s/AKfycbyTw_EC9yMA4y6_-JZWJnSPp3jQfaF2GMKC1lNivtV2y94j6zldT0PkE0kvW-SSLeSW/exec'

# --- KONFIGURASI HALAMAN ---
st.set_page_config(page_title="Self-Assessment Kesehatan Mental", page_icon="🧠", layout="centered")

# --- CSS HACK: PERBAIKAN TUMPANG TINDIH & GRADASI WARNA ---
st.markdown("""
    <style>
    /* Mengatur gaya teks pertanyaan dengan aksen garis & indentasi */
    .pertanyaan-judul {
        font-weight: bold;
        font-size: 1.175rem;
        margin-top: 30px;
        margin-bottom: 15px;
        padding-left: 15px; 
        border-left: 4px solid #ff4b4b; 
    }
    hr { margin-top: 1.5em; margin-bottom: 1.5em; }
    
    div[role="radiogroup"] {
        flex-direction: row;
        flex-wrap: wrap;
        justify-content: space-between; 
        gap: 10px; 
        padding-left: 15px; 
        padding-right: 15px;
    }

    div[role="radiogroup"] label[data-baseweb="radio"] {
        flex-direction: column !important;
        align-items: center !important;
        justify-content: flex-start;
        cursor: pointer;
        min-width: 60px; 
    }

    div[role="radiogroup"] label[data-baseweb="radio"] > div:last-child {
        opacity: 0;
        max-height: 0px;
        overflow: hidden;
        transition: all 0.3s ease-in-out;
        margin: 0px !important;
        padding: 0px !important;
        font-size: 0.4rem;
        text-align: center;
        white-space: normal; 
        width: 75px; 
        line-height: 1.2;
    }

    div[role="radiogroup"] label[data-baseweb="radio"]:has(input:checked) > div:last-child {
        max-height: 60px; 
        opacity: 1;
        margin-top: 8px !important; 
        font-weight: bold;
    }

    div[role="radiogroup"] label[data-baseweb="radio"]:nth-child(1):has(input:checked) > div:last-child { color: #28a745; }
    div[role="radiogroup"] label[data-baseweb="radio"]:nth-child(2):has(input:checked) > div:last-child { color: #8bc34a; }
    div[role="radiogroup"] label[data-baseweb="radio"]:nth-child(3):has(input:checked) > div:last-child { color: #ffc107; }
    div[role="radiogroup"] label[data-baseweb="radio"]:nth-child(4):has(input:checked) > div:last-child { color: #fd7e14; }
    div[role="radiogroup"] label[data-baseweb="radio"]:nth-child(5):has(input:checked) > div:last-child { color: #ff4b4b; }
    div[role="radiogroup"] label[data-baseweb="radio"]:nth-child(6):has(input:checked) > div:last-child { color: #dc3545; }
    
    </style>
""", unsafe_allow_html=True)

# --- HEADER WEB ---
st.title("Self-Assessment: Depresi & Kecemasan (GAD)")
st.write("""
Silakan baca setiap pernyataan di bawah ini dengan cermat. Pilih satu jawaban yang paling menggambarkan kondisi yang Anda rasakan selama **2 minggu terakhir**. 
""")
st.info("💡 **Tips:** Klik pada lingkaran kosong di bawah setiap pertanyaan untuk melihat dan memilih skala jawaban (0 - 5).")
st.markdown("---")

# --- STRUKTUR PERTANYAAN INTERAKTIF & PEMETAAN SKALA ---
skala_labels = {
    0: "Tidak Pernah",
    1: "Jarang",
    2: "Kadang-kadang",
    3: "Sering",
    4: "Sangat Sering",
    5: "Selalu"
}

# Mapping Pertanyaan Form
pertanyaan_form = {
    "C1": "Saya memiliki pikiran untuk menyakiti diri sendiri atau mengakhiri hidup.",
    "C2": "Saya merasa sangat sedih, murung, putus asa, atau merasa 'kosong'.",
    "C3": "Saya kehilangan minat atau kesenangan untuk melakukan aktivitas sehari-hari.",
    "C10": "Nafsu makan saya berubah drastis (jadi sangat kurang atau sangat berlebih).",
    "C11": "Saya merasa diri saya tidak berharga, gagal, atau bersalah terus-menerus.",
    "C12": "Saya cenderung menarik diri dari pergaulan sosial, teman, atau keluarga.",
    "C13": "Gerakan atau bicara saya terasa melambat, atau sebaliknya, saya merasa sangat resah dan gelisah.",
    "C4": "Saya merasa khawatir yang berlebihan dan tidak terkendali mengenai berbagai hal.",
    "C5": "Saya mudah merasa tegang, gelisah, 'di ujung tanduk', atau tidak bisa santai.",
    "C6": "Saya sering merasakan otot-otot tubuh terasa kaku atau tegang.",
    "C14": "Saya sulit mengendalikan pikiran negatif yang muncul terus-menerus (overthinking).",
    "C15": "Saya sering merasa panik secara tiba-tiba tanpa pemicu yang jelas.",
    "C16": "Saya sering merasakan jantung berdebar kencang tanpa alasan medis.",
    "C17": "Saya mengalami gangguan pencernaan (seperti mual/sakit perut) akibat stres.",
    "C18": "Saya merasakan tangan gemetar atau sering berkeringat dingin.",
    "C20": "Saya merasa seolah-olah sesuatu yang buruk atau bencana akan segera terjadi.",
    "C7": "Saya mengalami gangguan tidur (susah tidur, terbangun tengah malam, atau tidur terlalu lama).",
    "C8": "Saya merasa kelelahan yang sangat besar atau kehilangan energi.",
    "C9": "Saya sulit berkonsentrasi pada hal-hal yang sedang dikerjakan atau saat membaca/menonton.",
    "C19": "Saya sering mengalami sakit kepala tegang yang berkepanjangan."
}

# --- FORM INPUT KUESIONER ---
with st.form("kuesioner_form"):
    st.subheader("Identitas Diri")
    nama = st.text_input("Nama Lengkap Anda:", placeholder="Contoh: Budi Santoso")
    
    st.markdown("---")
    st.subheader("Kuesioner Kesehatan Mental")
    
    jawaban_raw = {}
    
    for key, teks_pertanyaan in pertanyaan_form.items():
        st.markdown(f"<div class='pertanyaan-judul'>{teks_pertanyaan}</div>", unsafe_allow_html=True)
        
        jawaban_raw[key] = st.radio(
            label=f"Skala untuk {key}", 
            options=[0, 1, 2, 3, 4, 5], 
            format_func=lambda x: skala_labels.get(x),
            key=key,
            label_visibility="collapsed",
            horizontal=True
        )
        st.markdown("<hr style='border:0.5px solid #f0f2f6; opacity: 0.1;'>", unsafe_allow_html=True)
        
    st.markdown("<br>", unsafe_allow_html=True)
    submit_button = st.form_submit_button("Analisis Hasil Sekarang")

if "hasil_diagnosis" not in st.session_state:
    st.session_state.hasil_diagnosis = None

if submit_button:
    if not nama.strip():
        st.warning("⚠️ Mohon isi nama Anda terlebih dahulu sebelum melihat hasil.")
    else:
        with st.spinner('Menyimpan data dan menganalisis hasil Anda...'):
            payload = {"Nama": nama.strip()}
            payload.update(jawaban_raw)
            
            try:
                response = requests.post(APPS_SCRIPT_URL, json=payload, timeout=30)

                st.session_state.hasil_diagnosis = response.json()
            except requests.exceptions.Timeout:
                st.error("Waktu tunggu habis (Timeout). Server Google Sheets terlalu lama merespons. Silakan coba lagi.")
            except Exception as e:
                st.error(f"Terjadi kesalahan sistem: {e}")

if st.session_state.hasil_diagnosis:
    hasil = st.session_state.hasil_diagnosis
    
    st.markdown("---")
    st.subheader("📊 Hasil Assessment Anda")
    st.write(f"Berikut adalah hasil analisis dini untuk Sdr/i **{nama}**:")
    st.markdown("### 💡 Rekomendasi Tindak Lanjut")
    tingkat_depresi = hasil.get('Tingkat_Depresi', 'Normal')
    tingkat_gad = hasil.get('Tingkat_GAD', 'Normal')
    
    if "Berat" in tingkat_depresi or "Berat" in tingkat_gad:
        st.error("🚨 **INTERVENSI DARURAT DIBUTUHKAN**")
        st.write("Kondisi Anda saat ini memerlukan perhatian medis segera. Anda tidak sendirian, bantuan selalu tersedia.")
        st.markdown("[📞 Hubungi Hotline Kesehatan Mental (119 ext 8)](tel:119)")
        st.markdown("[🏥 Cari IGD Psikiatri Terdekat](https://www.google.com/maps/search/IGD+Psikiatri+Terdekat)")
    elif "Sedang" in tingkat_depresi or "Sedang" in tingkat_gad:
        st.warning("⚠️ **Dianjurkan Konseling Profesional**")
        st.write("Skor Anda menunjukkan gejala menengah. Sangat disarankan untuk berdiskusi dengan profesional.")
        st.button("📅 Jadwalkan Konseling dengan Psikolog")
    else:
        st.success("🌱 **Kondisi Stabil**")
        st.write("Kondisi mental Anda relatif stabil. Lanjutkan kebiasaan baik Anda. Berikut beberapa modul yang bisa dipelajari:")
        st.markdown("- [Membaca Artikel Manajemen Stres](#)")
        st.markdown("- [Mulai Jurnal Bersyukur (Gratitude Journaling)](#)")