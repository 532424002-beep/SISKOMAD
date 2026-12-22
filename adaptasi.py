"""Logika inti: fitur, label, prediksi model, dan aturan adaptasi.

Fungsi yang sama dipakai oleh train_model.py (saat pelatihan) dan app.py (saat aplikasi berjalan),
sehingga cara menghitung fitur tidak berbeda di kedua tempat.
"""
from pathlib import Path

import joblib
import pandas as pd

KELAS = ["rendah", "sedang", "tinggi"]
AMBANG_SEDANG = 60   # skor < 60            -> rendah
AMBANG_TINGGI = 80   # 60 <= skor < 80      -> sedang ; skor >= 80 -> tinggi
FITUR = ["skor_modul", "waktu_rata", "jumlah_percobaan"]
JUMLAH_MODUL = 3

PREDIKAT = {
    "tinggi": "Sangat baik",
    "sedang": "Cukup baik",
    "rendah": "Perlu ditingkatkan",
}

TINDAKAN = {
    "tinggi": "Materi lanjutan",
    "sedang": "Latihan tambahan",
    "rendah": "Penjelasan dasar",
}


# ---------------------------------------------------------------- fitur dan label
def hitung_fitur(jawaban: pd.DataFrame, jumlah_percobaan: int) -> dict:
    """Hitung fitur untuk satu percobaan kuis satu modul.

    jawaban: DataFrame berkolom `benar` (0/1) dan `waktu_detik`, satu baris per soal.
    """
    if len(jawaban) == 0:
        raise ValueError("Tidak ada jawaban untuk dihitung.")
    return {
        "skor_modul": round(float(jawaban["benar"].mean()) * 100, 2),
        "waktu_rata": round(float(jawaban["waktu_detik"].mean()), 2),
        "jumlah_percobaan": int(jumlah_percobaan),
    }


def label_dari_skor(skor: float) -> str:
    """Aturan pelabelan data latih berdasarkan ambang skor 60 dan 80."""
    if skor < AMBANG_SEDANG:
        return "rendah"
    if skor < AMBANG_TINGGI:
        return "sedang"
    return "tinggi"


def hitung_nilai_akhir(skor_per_modul: dict, jumlah_modul: int = JUMLAH_MODUL) -> dict:
    """Nilai keseluruhan siswa dari skor tiap modul (skala 0-100).

    skor_per_modul: {nomor_modul: skor_modul}. Pakai skor percobaan terakhir tiap modul.
    Nilai akhir = rata-rata skor modul. Karena tiap modul berisi 10 soal, hasilnya sama dengan
    total jawaban benar dibagi total soal. Jika belum semua modul dikerjakan, hasilnya
    berstatus sementara (lengkap = False) dan dihitung dari modul yang sudah selesai.
    """
    selesai = len(skor_per_modul)
    if selesai == 0:
        return {"selesai": 0, "jumlah_modul": jumlah_modul, "lengkap": False, "nilai": None,
                "predikat": None, "modul_terendah": None, "belum": list(range(1, jumlah_modul + 1))}
    nilai = round(sum(skor_per_modul.values()) / selesai, 1)
    return {
        "selesai": selesai,
        "jumlah_modul": jumlah_modul,
        "lengkap": selesai >= jumlah_modul,
        "nilai": nilai,
        "predikat": PREDIKAT[label_dari_skor(nilai)],
        "modul_terendah": min(skor_per_modul, key=lambda m: (skor_per_modul[m], m)),
        "belum": [m for m in range(1, jumlah_modul + 1) if m not in skor_per_modul],
    }


# ---------------------------------------------------------------- model
def muat_model(path="model.pkl") -> dict:
    """Muat paket model: {'model', 'fitur', 'kelas', 'info'}."""
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(
            f"Berkas model '{path}' tidak ditemukan. Jalankan train_model.py terlebih dahulu."
        )
    paket = joblib.load(p)
    for kunci in ("model", "fitur", "kelas", "info"):
        if kunci not in paket:
            raise ValueError(f"Paket model tidak lengkap: kunci '{kunci}' hilang.")
    return paket


def prediksi(paket: dict, fitur: dict):
    """Panggil model Random Forest. Mengembalikan (kelas, {kelas: probabilitas})."""
    x = pd.DataFrame([[fitur[f] for f in paket["fitur"]]], columns=paket["fitur"])
    model = paket["model"]
    kelas = str(model.predict(x)[0])
    proba = {str(k): float(p) for k, p in zip(model.classes_, model.predict_proba(x)[0])}
    return kelas, proba


# ---------------------------------------------------------------- aturan adaptasi
def subtopik_terlemah(soal_modul: pd.DataFrame, jawaban: pd.DataFrame) -> str:
    """Subtopik dengan persentase benar terendah pada percobaan terakhir.

    Jika seri, dipilih subtopik dengan jumlah salah lebih banyak, lalu urutan kemunculan.
    """
    gabung = soal_modul[["id", "subtopik"]].merge(
        jawaban[["id_soal", "benar"]], left_on="id", right_on="id_soal", how="left"
    )
    gabung["benar"] = gabung["benar"].fillna(0)
    ringkas = gabung.groupby("subtopik", sort=False)["benar"].agg(["mean", "count", "sum"])
    ringkas["salah"] = ringkas["count"] - ringkas["sum"]
    ringkas = ringkas.sort_values(["mean", "salah"], ascending=[True, False], kind="stable")
    return str(ringkas.index[0])


def paket_latihan(soal_modul: pd.DataFrame, jawaban: pd.DataFrame, subtopik: str, n: int = 5) -> list:
    """Pilih hingga n id soal mudah dan sedang untuk latihan tambahan (kemampuan sedang).

    Prioritas: soal pada subtopik terlemah yang dijawab salah, lalu soal lain pada subtopik itu,
    lalu soal mudah/sedang lain pada modul yang sama.
    """
    salah = set(jawaban.loc[jawaban["benar"] == 0, "id_soal"])
    kandidat = soal_modul[soal_modul["tingkat"].isin(["mudah", "sedang"])].copy()
    kandidat["p_sub"] = (kandidat["subtopik"] != subtopik).astype(int)
    kandidat["p_salah"] = (~kandidat["id"].isin(salah)).astype(int)
    kandidat["p_tingkat"] = (kandidat["tingkat"] != "mudah").astype(int)
    kandidat = kandidat.sort_values(["p_sub", "p_salah", "p_tingkat", "id"], kind="stable")
    return list(kandidat["id"].head(n))


def pilih_rekomendasi(kelas: str, soal_modul: pd.DataFrame, jawaban: pd.DataFrame) -> dict:
    """Petakan kelas hasil prediksi ke tindakan adaptasi.

    tinggi -> materi lanjutan : pengayaan, soal tantangan (sulit), modul berikutnya dibuka
    sedang -> latihan tambahan: ringkasan subtopik terlemah + paket 5 soal mudah/sedang
    rendah -> penjelasan dasar: analogi, soal mudah, kuis ulang sebelum modul berikutnya
    """
    if kelas not in KELAS:
        raise ValueError(f"Kelas tidak dikenal: {kelas}")
    sub = subtopik_terlemah(soal_modul, jawaban)
    rek = {
        "kelas": kelas,
        "tindakan": TINDAKAN[kelas],
        "subtopik_terlemah": sub,
        "modul_berikutnya_terbuka": kelas in ("sedang", "tinggi"),
        "wajib_ulang": kelas == "rendah",
    }
    if kelas == "tinggi":
        rek["id_soal"] = list(soal_modul.loc[soal_modul["tingkat"] == "sulit", "id"])
    elif kelas == "sedang":
        rek["id_soal"] = paket_latihan(soal_modul, jawaban, sub)
    else:
        rek["id_soal"] = list(soal_modul.loc[soal_modul["tingkat"] == "mudah", "id"])
    return rek


def konsep_keliru(soal_modul: pd.DataFrame, jawaban: pd.DataFrame) -> list:
    """Daftar konsep dari soal yang dijawab salah (umpan balik spesifik)."""
    salah = set(jawaban.loc[jawaban["benar"] == 0, "id_soal"])
    return list(soal_modul.loc[soal_modul["id"].isin(salah), "konsep"])
