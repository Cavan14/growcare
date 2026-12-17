# GrowCare

Skrining dini risiko stunting, dashboard prevalensi, dan asisten gizi untuk kader posyandu.

## Struktur folder

```
growcare/
├── app.py                      <- halaman utama (form skrining)
├── pages/
│   ├── 1_Dashboard.py          <- dashboard prevalensi per wilayah
│   └── 2_Chatbot.py            <- chatbot agentic
├── utils/                      <- logika (z-score WHO, model, gizi, agen)
├── models/
│   └── best_model.joblib       <- TARUH HASIL NOTEBOOK DI SINI
├── data/
│   ├── who_lhfa_lms.csv                       (tabel WHO, sudah ada)
│   └── prevalensi_stunting_jateng_2024.csv    (sudah ada)
├── .streamlit/secrets.toml.example
└── requirements.txt
```

Dari `hasil_growcare.zip` (output notebook), yang dipakai aplikasi hanya `best_model.joblib`.
File lain (`data_bersih.csv`, gambar .png, `perbandingan_model.csv`) tidak dibutuhkan aplikasi,
simpan untuk laporan.

## Cara menjalankan (Windows)

1. Unzip, buka folder `growcare` di VS Code atau Command Prompt.
2. (Disarankan) buat environment:
   `python -m venv .venv` lalu `.venv\Scripts\activate`
3. `pip install -r requirements.txt`
4. Taruh `best_model.joblib` ke folder `models/`.
5. `streamlit run app.py`  -> browser terbuka di http://localhost:8501

Tanpa `best_model.joblib`, aplikasi tetap jalan tetapi hanya memakai hitungan z-score WHO.

## Chatbot

Buka halaman Chatbot, pilih penyedia (gemini/openai/anthropic), tempel API key di sidebar.
Atau salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml` dan isi key-nya.
Jangan upload `secrets.toml` ke GitHub (sudah ada di `.gitignore`).

## Deploy (Streamlit Community Cloud)

Upload folder ke GitHub (termasuk `models/best_model.joblib`, 11 MB masih aman), lalu buat app di
share.streamlit.io dengan file utama `app.py`. Isi `LLM_PROVIDER` dan `LLM_API_KEY` di menu Secrets.

## Catatan untuk laporan

- Label dataset berasal dari rumus WHO, sehingga akurasi tinggi wajar. Aplikasi menampilkan z-score WHO
  sebagai acuan utama dan prediksi model sebagai pembanding beserta penjelasan SHAP.
- Isi `utils/gizi.py` adalah ringkasan panduan umum, cocokkan dengan dokumen sumber sebelum dipublikasikan.
- Aplikasi ini alat bantu skrining, bukan alat diagnosis.
