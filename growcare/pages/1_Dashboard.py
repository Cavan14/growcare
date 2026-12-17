import altair as alt
import pandas as pd
import streamlit as st

from utils.paths import DATA

st.set_page_config(page_title="Dashboard Prevalensi", page_icon="📊", layout="wide")
st.title("Dashboard prevalensi stunting per wilayah")
st.caption("Sumber: Portal Data Jawa Tengah, Dinas Kesehatan Provinsi Jawa Tengah (Prevalensi Stunting Tahun 2024), "
           "lisensi CC-BY.")

TARGET = 14.0  # target nasional 2024 (%)


@st.cache_data
def muat():
    d = pd.read_csv(DATA / "prevalensi_stunting_jateng_2024.csv")
    d["jenis"] = d.kabupaten_kota.str.startswith("Kota").map({True: "Kota", False: "Kabupaten"})
    d["wilayah"] = d.kabupaten_kota.str.replace(r"^(Kab\.|Kota )\s*", "", regex=True)
    d["balita_diukur_est"] = d.jumlah_stunting / (d.prevalensi_stunting / 100)
    return d


d = muat()
jenis = st.sidebar.multiselect("Jenis wilayah", ["Kabupaten", "Kota"], default=["Kabupaten", "Kota"])
batas = st.sidebar.slider("Tampilkan prevalensi minimal (%)", 0.0, 20.0, 0.0, 0.5)
f = d[d.jenis.isin(jenis) & (d.prevalensi_stunting >= batas)].sort_values("prevalensi_stunting", ascending=False)

if f.empty:
    st.warning("Tidak ada wilayah yang cocok dengan filter.")
    st.stop()

prov = d.jumlah_stunting.sum() / d.balita_diukur_est.sum() * 100
c1, c2, c3, c4 = st.columns(4)
c1.metric("Estimasi prevalensi Jateng", f"{prov:.1f}%", f"{prov - TARGET:+.1f} poin dari target {TARGET:.0f}%", delta_color="inverse")
c2.metric("Total balita stunting", f"{int(d.jumlah_stunting.sum()):,}".replace(",", "."))
c3.metric("Tertinggi", f.iloc[0].wilayah, f"{f.iloc[0].prevalensi_stunting:.2f}%", delta_color="off")
c4.metric("Terendah", f.iloc[-1].wilayah, f"{f.iloc[-1].prevalensi_stunting:.2f}%", delta_color="off")

f = f.assign(status=lambda x: x.prevalensi_stunting.apply(lambda v: f"Di atas target {TARGET:.0f}%" if v > TARGET else "Memenuhi target"))
bar = alt.Chart(f).mark_bar().encode(
    y=alt.Y("wilayah:N", sort="-x", title=None),
    x=alt.X("prevalensi_stunting:Q", title="Prevalensi stunting (%)"),
    color=alt.Color("status:N", scale=alt.Scale(domain=[f"Di atas target {TARGET:.0f}%", "Memenuhi target"],
                                                range=["#d9534f", "#5cb85c"]), legend=alt.Legend(title=None, orient="bottom")),
    tooltip=["kabupaten_kota", alt.Tooltip("prevalensi_stunting:Q", format=".2f"), "jumlah_stunting"],
)
garis = alt.Chart(pd.DataFrame({"t": [TARGET]})).mark_rule(strokeDash=[4, 4], color="gray").encode(x="t:Q")
st.altair_chart((bar + garis).properties(height=max(300, 22 * len(f))), width="stretch")

with st.expander("Tabel data"):
    st.dataframe(f[["kabupaten_kota", "prevalensi_stunting", "jumlah_stunting"]]
                 .rename(columns={"kabupaten_kota": "Wilayah", "prevalensi_stunting": "Prevalensi (%)",
                                  "jumlah_stunting": "Balita stunting"}), hide_index=True, width="stretch")

st.caption("Catatan: estimasi prevalensi provinsi dihitung dari jumlah balita stunting dibagi estimasi balita diukur "
           "(jumlah stunting / prevalensi), sehingga hanya perkiraan. Garis putus-putus = target nasional 14% (2024). "
           "Data Sumatera Selatan di portal opendata.sumselprov.go.id berformat tingkat provinsi (tanpa kabupaten/kota), "
           "jadi tidak ditampilkan di sini.")
