import os

import streamlit as st

from utils import agent

st.set_page_config(page_title="Asisten Gizi", page_icon="💬")
st.title("Asisten gizi GrowCare")
st.caption("Tanya status gizi atau saran makanan. Asisten memakai 2 tool: hitung z-score WHO dan rekomendasi gizi.")


def rahasia(k, default=""):
    try:
        return st.secrets.get(k, default)
    except Exception:
        return os.environ.get(k, default)


with st.sidebar:
    st.subheader("Pengaturan LLM")
    opsi = ["gemini", "openai", "anthropic"]
    awal = rahasia("LLM_PROVIDER", "gemini")
    provider = st.selectbox("Penyedia", opsi, index=opsi.index(awal) if awal in opsi else 0)
    api_key = st.text_input("API key", value=rahasia("LLM_API_KEY"), type="password",
                            help="Tidak disimpan. Bisa juga diisi lewat .streamlit/secrets.toml")
    model = st.text_input("Model", value=rahasia("LLM_MODEL", agent.MODEL_DEFAULT[provider]))
    if st.button("Hapus percakapan"):
        st.session_state.pop("chat", None)
        st.rerun()
    if st.session_state.get("chat"):
        teks_riwayat = "\n\n".join(
            f"{'Kader' if m['role'] == 'user' else 'Asisten'}: {m['content']}"
            for m in st.session_state["chat"]
        )
        st.download_button("⬇️ Unduh percakapan (.txt)", teks_riwayat,
                           file_name="percakapan_growcare.txt", width="stretch")

chat = st.session_state.setdefault("chat", [])
if not chat:
    st.info("Contoh: *\"Anak laki-laki umur 24 bulan, tinggi 78 cm. Bagaimana statusnya dan apa sarannya?\"*")

for m in chat:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if m.get("jejak"):
            with st.expander("Langkah agen (tool yang dipanggil)"):
                for j in m["jejak"]:
                    st.markdown(f"**{j['tool']}**")
                    st.json({"input": j["input"], "output": j["output"]}, expanded=False)

if pesan := st.chat_input("Tulis pertanyaan..."):
    chat.append({"role": "user", "content": pesan})
    with st.chat_message("user"):
        st.markdown(pesan)
    with st.chat_message("assistant"):
        if not api_key:
            jawab, jejak = "Isi API key di sidebar dulu ya.", []
            st.markdown(jawab)
        else:
            riwayat = [{"role": m["role"], "content": m["content"]} for m in chat[:-1]]
            try:
                with st.spinner("Berpikir..."):
                    jawab, jejak = agent.tanya(provider, api_key, model, riwayat, pesan)
            except Exception as e:
                jawab, jejak = f"Gagal menghubungi LLM: {type(e).__name__}. Cek API key, nama model, dan koneksi internet.", []
            st.markdown(jawab)
            if jejak:
                with st.expander("Langkah agen (tool yang dipanggil)"):
                    for j in jejak:
                        st.markdown(f"**{j['tool']}**")
                        st.json({"input": j["input"], "output": j["output"]}, expanded=False)
    chat.append({"role": "assistant", "content": jawab, "jejak": jejak})
