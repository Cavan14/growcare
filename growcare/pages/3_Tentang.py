import streamlit as st

st.set_page_config(page_title="Tentang & Panduan", page_icon="ℹ️", layout="wide")
st.title("Tentang GrowCare & panduan penggunaan")

st.info("Halaman ini menjelaskan cara pakai tiap bagian aplikasi untuk kader posyandu yang baru pertama kali mencoba.")

st.subheader("1️⃣ Halaman utama - Cek status gizi")
st.markdown(
    "- Isi **nama anak** (opsional, hanya untuk catatan riwayat), **jenis kelamin**, **umur** (0-60 bulan), "
    "dan **tinggi/panjang badan**.\n"
    "- Umur **di bawah 24 bulan** diukur berbaring (panjang badan), **24 bulan ke atas** diukur berdiri (tinggi badan).\n"
    "- Klik **Cek status gizi** untuk melihat z-score TB/U, status menurut standar WHO, kurva pertumbuhan, "
    "dan (bila tersedia) prediksi model machine learning beserta penjelasannya (SHAP).\n"
    "- Setiap hasil cek otomatis tersimpan ke **Riwayat pemeriksaan sesi ini** di bagian bawah halaman, "
    "bisa diunduh sebagai file CSV untuk arsip posyandu."
)

st.subheader("2️⃣ Dashboard - Prevalensi per wilayah")
st.markdown(
    "- Menampilkan data prevalensi stunting per kabupaten/kota di Jawa Tengah tahun 2024.\n"
    "- Gunakan filter di sidebar (jenis wilayah, prevalensi minimal) untuk mempersempit tampilan.\n"
    "- Garis putus-putus pada grafik menandai target nasional (14%)."
)

st.subheader("3️⃣ Chatbot - Asisten gizi")
st.markdown(
    "- Tanyakan status gizi atau saran makanan dalam bahasa sehari-hari, misalnya: "
    "*\"Anak perempuan umur 18 bulan, tinggi 72 cm, bagaimana statusnya?\"*\n"
    "- Perlu diisi **API key** LLM (Gemini/OpenAI/Anthropic) di sidebar halaman Chatbot agar bisa dipakai.\n"
    "- Chatbot ini alat bantu komunikasi, bukan pengganti pemeriksaan tenaga kesehatan."
)

st.divider()
st.subheader("❓ Pertanyaan umum")
with st.expander("Apakah hasil aplikasi ini sama dengan diagnosis dokter?"):
    st.write("Tidak. GrowCare adalah alat bantu skrining awal. Untuk anak dengan status "
             "**sangat pendek (severely stunted)** atau bila ragu, selalu arahkan ke puskesmas.")
with st.expander("Kenapa prediksi model ML tidak muncul?"):
    st.write("Fitur ini hanya aktif bila file `models/best_model.joblib` tersedia. Bila belum ada, "
             "aplikasi tetap bisa dipakai dengan perhitungan z-score WHO saja.")
with st.expander("Apakah data anak yang saya masukkan disimpan di server?"):
    st.write("Tidak. Riwayat pemeriksaan hanya tersimpan sementara di sesi browser kamu sendiri "
             "(hilang saat halaman ditutup/refresh), tidak dikirim atau disimpan di server mana pun.")
with st.expander("Dari mana sumber rujukan gizi dan standar pertumbuhannya?"):
    st.write("Standar Antropometri Anak (Permenkes No. 2 Tahun 2020), WHO Child Growth Standards, dan "
             "panduan PMBA/Isi Piringku Kemenkes RI. Rincian lengkap ada di `utils/gizi.py`.")

st.divider()
st.caption("GrowCare - alat bantu skrining dini risiko stunting untuk kader posyandu. Bukan alat diagnosis.")
