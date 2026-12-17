from datetime import datetime

import pandas as pd
import streamlit as st
from matplotlib.figure import Figure

from utils import model as ml
from utils import who

st.set_page_config(page_title="GrowCare", page_icon="🩺", layout="wide")

st.title("GrowCare")
st.caption("Skrining dini risiko stunting untuk kader posyandu. Hasil ini alat bantu, bukan diagnosis.")

if not ml.tersedia():
    st.warning("File `models/best_model.joblib` belum ada, jadi prediksi model ML dinonaktifkan. "
               "Hasil z-score WHO tetap berjalan.")

kiri, kanan = st.columns([1, 2], gap="large")

with kiri:
    with st.form("form_balita"):
        st.subheader("Data balita")
        nama = st.text_input("Nama anak (opsional)", placeholder="Untuk catatan riwayat pemeriksaan")
        jk_txt = st.radio("Jenis kelamin", ["Laki-laki", "Perempuan"], horizontal=True)
        umur = st.number_input("Umur (bulan)", min_value=0, max_value=60, value=24, step=1)
        tinggi = st.number_input("Tinggi / panjang badan (cm)", min_value=40.0, max_value=130.0,
                                 value=80.0, step=0.1, format="%.1f")
        st.caption("Umur di bawah 24 bulan diukur berbaring (panjang badan), 24 bulan ke atas berdiri (tinggi badan).")
        kirim = st.form_submit_button("Cek status gizi", type="primary", width="stretch")

st.session_state.setdefault("riwayat", [])

if kirim:
    jk = 1 if jk_txt == "Laki-laki" else 0
    z = who.hitung_zscore(jk, int(umur), float(tinggi))
    kelas = who.kelas_who(z)
    median = who.median_who(jk, int(umur))
    b2 = who.tinggi_pada_sd(jk, int(umur), -2)
    b3 = who.tinggi_pada_sd(jk, int(umur), -3)

    st.session_state["riwayat"].append({
        "Waktu": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "Nama": nama.strip() or "-",
        "Jenis kelamin": jk_txt,
        "Umur (bulan)": int(umur),
        "Tinggi (cm)": float(tinggi),
        "Z-score TB/U": round(z, 2),
        "Status WHO": who.LABEL_ID[kelas],
    })

    with kanan:
        st.subheader("Hasil")
        pesan = f"{who.LABEL_ID[kelas]} (z-score TB/U = {z:.2f})"
        {"severely stunted": st.error, "stunted": st.warning, "normal": st.success, "tinggi": st.info}[kelas](pesan)

        c1, c2, c3 = st.columns(3)
        c1.metric("Z-score TB/U", f"{z:.2f}")
        c2.metric("Median WHO usia ini", f"{median:.1f} cm", f"{tinggi - median:+.1f} cm", delta_color="off")
        c3.metric("Batas pendek (-2 SD)", f"{b2:.1f} cm")

        if kelas in who.BERISIKO:
            kurang = b2 - tinggi
            st.write(f"Anak berisiko stunting: tinggi badan {kurang:.1f} cm di bawah batas normal (-2 SD) untuk umurnya."
                     if kurang > 0 else "Anak berisiko stunting.")
            if kelas == "severely stunted":
                st.write("**Tindak lanjut:** arahkan ke puskesmas untuk pemeriksaan tenaga kesehatan.")
        else:
            st.write(f"Tinggi badan berada di atas batas pendek (-2 SD = {b2:.1f} cm).")

        if ml.tersedia():
            p = ml.prediksi(int(umur), jk, float(tinggi))
            st.markdown("**Prediksi model ML**")
            st.write(f"Model ({ml.muat_paket()['nama']}) memprediksi: **{who.LABEL_ID[p['label']]}**")
            st.bar_chart({who.LABEL_ID[k]: v for k, v in sorted(p["peluang"].items(), key=lambda kv: -kv[1])},
                         horizontal=True, height=180)
            if p["label"] != kelas:
                st.info("Prediksi model berbeda dari hitungan WHO langsung. Pakai hasil WHO (di atas) sebagai acuan.")

        # kurva pertumbuhan
        kurva = who.kurva_referensi(jk)
        fig = Figure(figsize=(7, 4))
        ax = fig.subplots()
        for kol in kurva.columns:
            ax.plot(kurva.index, kurva[kol], lw=1, label=kol, ls="--" if kol != "+0 SD" else "-")
        ax.scatter([umur], [tinggi], color="red", zorder=5, s=60, label="Anak ini")
        ax.set_xlabel("Umur (bulan)")
        ax.set_ylabel("Tinggi (cm)")
        ax.set_title("Kurva TB/U WHO")
        ax.legend(fontsize=7, ncol=3)
        fig.tight_layout()
        st.pyplot(fig)

        if ml.tersedia():
            with st.expander("Penjelasan model (SHAP)"):
                st.caption("Menunjukkan fitur mana yang mendorong prediksi model. Dihitung saat dibuka.")
                if st.toggle("Tampilkan grafik SHAP"):
                    with st.spinner("Menghitung SHAP..."):
                        st.pyplot(ml.grafik_shap(int(umur), jk, float(tinggi)))

        ringkasan_txt = (
            f"GrowCare - Hasil skrining gizi\n"
            f"Waktu: {datetime.now().strftime('%Y-%m-%d %H:%M')}\n"
            f"Nama anak: {nama.strip() or '-'}\n"
            f"Jenis kelamin: {jk_txt}\n"
            f"Umur: {int(umur)} bulan\n"
            f"Tinggi/panjang badan: {tinggi:.1f} cm\n"
            f"Z-score TB/U: {z:.2f}\n"
            f"Status WHO: {who.LABEL_ID[kelas]}\n"
            f"Median WHO usia ini: {median:.1f} cm\n"
            f"Batas pendek (-2 SD): {b2:.1f} cm\n"
            f"Batas sangat pendek (-3 SD): {b3:.1f} cm\n"
            "\nCatatan: hasil ini alat bantu skrining, bukan diagnosis."
        )
        st.download_button("⬇️ Unduh hasil ini (.txt)", ringkasan_txt,
                           file_name=f"hasil_growcare_{(nama.strip() or 'anak').replace(' ', '_')}.txt",
                           width="stretch")
else:
    with kanan:
        st.info("Isi data balita di sebelah kiri, lalu klik **Cek status gizi**.")

if st.session_state["riwayat"]:
    st.divider()
    with st.expander(f"📋 Riwayat pemeriksaan sesi ini ({len(st.session_state['riwayat'])})", expanded=False):
        st.caption("Riwayat ini hanya tersimpan selama sesi browser berjalan (hilang kalau halaman di-refresh atau ditutup).")
        df_riwayat = pd.DataFrame(st.session_state["riwayat"])
        st.dataframe(df_riwayat, hide_index=True, width="stretch")
        c1, c2 = st.columns(2)
        c1.download_button("⬇️ Unduh semua riwayat (.csv)", df_riwayat.to_csv(index=False).encode("utf-8"),
                           file_name="riwayat_growcare.csv", mime="text/csv", width="stretch")
        if c2.button("🗑️ Hapus riwayat", width="stretch"):
            st.session_state["riwayat"] = []
            st.rerun()
