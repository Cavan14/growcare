"""Perhitungan z-score TB/U (tinggi/panjang badan menurut umur) memakai tabel LMS WHO.

Umur 0-23 bulan memakai tabel panjang badan (berbaring), 24-60 bulan memakai tinggi badan (berdiri).
Klasifikasi mengikuti Permenkes No. 2 Tahun 2020 (Standar Antropometri Anak).
"""
from functools import lru_cache

import numpy as np
import pandas as pd

from .paths import DATA

LABEL_ID = {
    "severely stunted": "Sangat pendek (severely stunted)",
    "stunted": "Pendek (stunted)",
    "normal": "Normal",
    "tinggi": "Tinggi",
}
BERISIKO = {"severely stunted", "stunted"}


@lru_cache(maxsize=1)
def _tabel() -> pd.DataFrame:
    return pd.read_csv(DATA / "who_lhfa_lms.csv")


def _lms(jk: int, umur_bulan: int):
    t = _tabel()
    t = t[t.jk == jk].set_index("bulan")
    r = t.loc[int(np.clip(umur_bulan, 0, 60))]
    return float(r.L), float(r.M), float(r.S)


def hitung_zscore(jk: int, umur_bulan: int, tinggi_cm: float) -> float:
    """jk: 1 = laki-laki, 0 = perempuan."""
    L, M, S = _lms(jk, umur_bulan)
    if L == 0:
        return float(np.log(tinggi_cm / M) / S)
    return float(((tinggi_cm / M) ** L - 1) / (L * S))


def kelas_who(z: float) -> str:
    if z < -3:
        return "severely stunted"
    if z < -2:
        return "stunted"
    if z <= 3:
        return "normal"
    return "tinggi"


def tinggi_pada_sd(jk: int, umur_bulan: int, sd: float) -> float:
    """Tinggi (cm) yang sesuai dengan z-score tertentu pada umur tsb."""
    L, M, S = _lms(jk, umur_bulan)
    if L == 0:
        return float(M * np.exp(S * sd))
    return float(M * (1 + L * S * sd) ** (1 / L))


def median_who(jk: int, umur_bulan: int) -> float:
    return _lms(jk, umur_bulan)[1]


def kurva_referensi(jk: int, sds=(-3, -2, 0, 2, 3)) -> pd.DataFrame:
    bulan = np.arange(0, 61)
    return pd.DataFrame({f"{sd:+d} SD": [tinggi_pada_sd(jk, int(b), sd) for b in bulan] for sd in sds},
                        index=bulan)
