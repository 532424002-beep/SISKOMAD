"""Membuat data SIMULASI untuk mencoba train_model.py dan app.py.

PERINGATAN: ini bukan data responden. Jangan dilaporkan sebagai data penelitian.
Keluaran: data/dummy/log_jawaban_dummy.csv (format sama dengan data/log_jawaban.csv).
"""
import argparse
from pathlib import Path

import numpy as np
import pandas as pd

ap = argparse.ArgumentParser()
ap.add_argument("--n", type=int, default=48, help="jumlah responden simulasi")
ap.add_argument("--seed", type=int, default=2026)
args = ap.parse_args()

rng = np.random.default_rng(args.seed)
soal = pd.read_csv("data/soal.csv")
tingkat_b = {"mudah": -1.0, "sedang": 0.0, "sulit": 1.0}
tingkat_t = {"mudah": 18, "sedang": 30, "sulit": 45}

baris = []
for i in range(args.n):
    kode = f"DMY{i+1:03d}"
    theta0 = rng.normal(0.0, 1.1)      # kemampuan dasar responden
    cepat = rng.uniform(0.6, 1.4)       # kecepatan membaca responden
    for m in (1, 2, 3):
        theta = theta0 + rng.normal(0, 0.5)
        sm = soal[soal["modul"] == m]
        percobaan = 1
        while True:
            for _, s in sm.iterrows():
                p = 1 / (1 + np.exp(-1.4 * (theta - tingkat_b[s["tingkat"]])))
                benar = int(rng.random() < p)
                waktu = float(np.clip(rng.lognormal(np.log(tingkat_t[s["tingkat"]] * cepat), 0.35), 4, 180))
                pilih = s["kunci"] if benar else rng.choice([x for x in "ABCD" if x != s["kunci"]])
                baris.append(dict(kode_responden=kode, modul=m, percobaan=percobaan, id_soal=s["id"],
                                  jawaban=pilih, benar=benar, waktu_detik=round(waktu, 1),
                                  waktu_catat="simulasi"))
            skor = np.mean([b["benar"] for b in baris[-10:]]) * 100
            # sebagian responden dengan skor rendah mengulang kuis modul
            if skor < 60 and percobaan < 2 and rng.random() < 0.55:
                percobaan += 1
                theta += 0.6
                continue
            break

df = pd.DataFrame(baris)
Path("data/dummy").mkdir(parents=True, exist_ok=True)
df.to_csv("data/dummy/log_jawaban_dummy.csv", index=False)
print(f"{args.n} responden simulasi, {len(df)} baris -> data/dummy/log_jawaban_dummy.csv")
