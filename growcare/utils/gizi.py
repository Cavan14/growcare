"""Basis pengetahuan rekomendasi gizi (tool #2 chatbot).

Isinya ringkasan panduan umum Kemenkes RI / WHO untuk kader posyandu. Ini BUKAN diagnosis dan bukan
pengganti pemeriksaan tenaga kesehatan. Tim sebaiknya mencocokkan isi dengan dokumen sumber sebelum
dipublikasikan (lihat SUMBER di bawah).
"""

SUMBER = [
    "Permenkes No. 2 Tahun 2020 tentang Standar Antropometri Anak",
    "WHO Child Growth Standards (length/height-for-age)",
    "Kemenkes RI - panduan pemberian makan bayi dan anak (PMBA) & Isi Piringku",
]

_UMUM = [
    "Timbang dan ukur anak setiap bulan di posyandu, lalu catat di buku KIA.",
    "Pastikan imunisasi dasar lengkap dan anak mendapat vitamin A sesuai jadwal posyandu (Februari dan Agustus).",
    "Jaga kebersihan: cuci tangan pakai sabun, air minum aman, dan jamban sehat untuk mencegah diare dan infeksi.",
]

_PER_UMUR = {
    "0-5": [
        "Berikan ASI eksklusif tanpa makanan atau minuman lain sampai usia 6 bulan.",
        "Bila ibu kesulitan menyusui, arahkan ke bidan atau konselor menyusui di puskesmas.",
    ],
    "6-23": [
        "Lanjutkan ASI sampai usia 2 tahun atau lebih, dan mulai MPASI tepat di usia 6 bulan.",
        "Frekuensi makan mengikuti panduan WHO: usia 6-8 bulan 2-3 kali makan; usia 9-23 bulan 3-4 kali makan ditambah 1-2 kali selingan.",
        "Tekstur makanan dinaikkan bertahap (halus, lumat, cincang, makanan keluarga).",
    ],
    "24-60": [
        "Makan utama 3 kali sehari dengan selingan sehat; terapkan gizi seimbang (Isi Piringku).",
        "Batasi jajanan manis dan makanan ultra-proses yang menggantikan makanan bergizi.",
    ],
}

_PROTEIN = ("Berikan protein hewani setiap kali makan (telur, ikan, ayam, daging, hati ayam), "
            "dilengkapi sayur, buah, dan sumber karbohidrat serta lemak yang cukup.")

_STATUS = {
    "normal": {
        "ringkasan": "Pertumbuhan tinggi badan sesuai umur. Pertahankan pola makan dan pemantauan rutin.",
        "rekomendasi": [_PROTEIN],
        "rujukan": False,
    },
    "tinggi": {
        "ringkasan": "Tinggi badan di atas standar umur. Umumnya bukan masalah gizi, sering dipengaruhi faktor keturunan.",
        "rekomendasi": ["Tidak perlu intervensi gizi khusus; lanjutkan makan bergizi seimbang dan pemantauan rutin.",
                        "Bila ada kekhawatiran (misalnya pertumbuhan terlalu cepat), konsultasikan ke tenaga kesehatan."],
        "rujukan": False,
    },
    "stunted": {
        "ringkasan": "Anak pendek menurut umur (z-score TB/U antara -3 dan -2). Perlu perhatian gizi dan pemantauan lebih ketat.",
        "rekomendasi": [
            _PROTEIN,
            "Ikuti program pemberian makanan tambahan (PMT) berbahan pangan lokal bila tersedia di posyandu.",
            "Pantau berat dan tinggi badan tiap bulan; waspadai anak yang sering sakit atau diare.",
            "Konsultasikan ke bidan/puskesmas untuk mencari penyebab (asupan kurang, infeksi berulang, riwayat lahir).",
        ],
        "rujukan": False,
    },
    "severely stunted": {
        "ringkasan": "Anak sangat pendek menurut umur (z-score TB/U di bawah -3). Perlu pemeriksaan tenaga kesehatan.",
        "rekomendasi": [
            "Segera arahkan ke puskesmas untuk pemeriksaan oleh dokter/ahli gizi (cari penyebab seperti infeksi kronis atau gangguan gizi).",
            _PROTEIN,
            "Ikuti PMT dan pendampingan gizi dari puskesmas; pantau pertumbuhan lebih sering sesuai arahan tenaga kesehatan.",
        ],
        "rujukan": True,
    },
}


def _kelompok_umur(umur_bulan: int) -> str:
    if umur_bulan < 6:
        return "0-5"
    if umur_bulan < 24:
        return "6-23"
    return "24-60"


def rekomendasi_gizi(status: str, umur_bulan: int) -> dict:
    status = status.strip().lower()
    if status not in _STATUS:
        return {"error": f"Status tidak dikenal: '{status}'. Pilih salah satu dari {list(_STATUS)}."}
    d = _STATUS[status]
    return {
        "status": status,
        "ringkasan": d["ringkasan"],
        "perlu_rujukan_puskesmas": d["rujukan"],
        "rekomendasi": d["rekomendasi"] + _PER_UMUR[_kelompok_umur(int(umur_bulan))] + _UMUM,
        "catatan": "Ini panduan umum, bukan diagnosis. Keputusan akhir ada pada tenaga kesehatan.",
        "sumber": SUMBER,
    }
