"""Penyimpanan sederhana berbasis CSV (student model dalam bentuk berkas data).

Folder data dapat diubah lewat variabel lingkungan DATA_DIR (dipakai oleh uji_fungsional.py
agar pengujian tidak mencemari data asli).
"""
import os
from datetime import datetime
from pathlib import Path

import pandas as pd

KOLOM_LOG = ["kode_responden", "modul", "percobaan", "id_soal", "jawaban", "benar", "waktu_detik", "waktu_catat"]
KOLOM_RIWAYAT = [
    "waktu_catat", "kode_siswa", "modul", "percobaan", "skor_modul", "waktu_rata",
    "kelas", "tindakan", "subtopik_terlemah", "p_rendah", "p_sedang", "p_tinggi",
]


def folder_data() -> Path:
    p = Path(os.environ.get("DATA_DIR", "data"))
    p.mkdir(parents=True, exist_ok=True)
    return p


def _tambah(path: Path, df: pd.DataFrame):
    df.to_csv(path, mode="a", header=not path.exists(), index=False)


def sekarang() -> str:
    return datetime.now().isoformat(timespec="seconds")


def simpan_jawaban(kode: str, modul: int, percobaan: int, jawaban: pd.DataFrame):
    """Catat tiap jawaban. Format sama dengan masukan train_model.py."""
    df = jawaban.copy()
    df["kode_responden"] = kode
    df["modul"] = modul
    df["percobaan"] = percobaan
    df["waktu_catat"] = sekarang()
    _tambah(folder_data() / "log_jawaban.csv", df[KOLOM_LOG])


def simpan_riwayat(kode: str, modul: int, percobaan: int, fitur: dict, rek: dict, proba: dict):
    """Catat keputusan adaptasi tiap siswa."""
    baris = {
        "waktu_catat": sekarang(),
        "kode_siswa": kode,
        "modul": modul,
        "percobaan": percobaan,
        "skor_modul": fitur["skor_modul"],
        "waktu_rata": fitur["waktu_rata"],
        "kelas": rek["kelas"],
        "tindakan": rek["tindakan"],
        "subtopik_terlemah": rek["subtopik_terlemah"],
        "p_rendah": round(proba.get("rendah", 0.0), 4),
        "p_sedang": round(proba.get("sedang", 0.0), 4),
        "p_tinggi": round(proba.get("tinggi", 0.0), 4),
    }
    _tambah(folder_data() / "riwayat_siswa.csv", pd.DataFrame([baris])[KOLOM_RIWAYAT])


def baca_riwayat(kode: str) -> pd.DataFrame:
    p = folder_data() / "riwayat_siswa.csv"
    if not p.exists():
        return pd.DataFrame(columns=KOLOM_RIWAYAT)
    df = pd.read_csv(p)
    return df[df["kode_siswa"].astype(str) == str(kode)].reset_index(drop=True)


def baca_jawaban(kode: str, modul: int, percobaan: int) -> pd.DataFrame:
    p = folder_data() / "log_jawaban.csv"
    if not p.exists():
        return pd.DataFrame(columns=KOLOM_LOG)
    df = pd.read_csv(p)
    m = (df["kode_responden"].astype(str) == str(kode)) & (df["modul"] == modul) & (df["percobaan"] == percobaan)
    return df[m].reset_index(drop=True)
