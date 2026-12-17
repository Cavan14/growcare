"""Pemuat model hasil notebook (models/best_model.joblib) + penjelasan SHAP."""
from functools import lru_cache

import joblib
import numpy as np
import pandas as pd

from .paths import MODELS

FITUR = ["umur", "jk", "tinggi"]


@lru_cache(maxsize=1)
def muat_paket():
    """Mengembalikan dict paket dari notebook, atau None bila file model belum ada."""
    p = MODELS / "best_model.joblib"
    if not p.exists():
        return None
    paket = joblib.load(p)
    if paket.get("pakai_fitur_turunan"):
        raise RuntimeError("Aplikasi ini mengharapkan model dengan 3 fitur asli (umur, jk, tinggi).")
    return paket


def tersedia() -> bool:
    return muat_paket() is not None


def _x(umur: int, jk: int, tinggi: float) -> pd.DataFrame:
    return pd.DataFrame([[umur, jk, tinggi]], columns=FITUR)


def prediksi(umur: int, jk: int, tinggi: float) -> dict:
    paket = muat_paket()
    model, le = paket["model"], paket["label_encoder"]
    proba = model.predict_proba(_x(umur, jk, tinggi))[0]
    kelas = le.inverse_transform(np.asarray(model.classes_, dtype=int))
    peluang = dict(zip(kelas, proba))
    return {"label": max(peluang, key=peluang.get), "peluang": peluang}


@lru_cache(maxsize=1)
def _explainer():
    import shap  # impor lambat, hanya saat dibutuhkan
    return shap.TreeExplainer(muat_paket()["model"])


def grafik_shap(umur: int, jk: int, tinggi: float):
    """Waterfall SHAP untuk satu balita, pada kelas yang diprediksi."""
    import matplotlib.pyplot as plt
    import shap

    paket = muat_paket()
    model, le = paket["model"], paket["label_encoder"]
    x = _x(umur, jk, tinggi)
    idx = int(model.predict(x)[0])
    kelas = int(np.where(np.asarray(model.classes_, dtype=int) == idx)[0][0])
    exp = _explainer()
    sv = exp.shap_values(x)
    sv = np.stack(sv, axis=-1) if isinstance(sv, list) else sv
    base = np.atleast_1d(exp.expected_value)[kelas]
    e = shap.Explanation(values=sv[0, :, kelas], base_values=base,
                         data=x.iloc[0].values, feature_names=FITUR)
    plt.figure()
    shap.plots.waterfall(e, show=False)
    fig = plt.gcf()
    fig.suptitle(f"Pengaruh fitur terhadap prediksi: {le.classes_[idx]}", y=1.02, fontsize=10)
    return fig
