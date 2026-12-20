"""Melatih model Random Forest dari log jawaban dan menyimpannya ke model.pkl.

Contoh:
  python train_model.py                                   # memakai data/log_jawaban.csv (data asli)
  python train_model.py --log data/dummy/log_jawaban_dummy.csv --sumber dummy

Satu baris data = satu responden pada satu modul (percobaan terakhir). Evaluasi dipisah per
responden agar baris responden yang sama tidak berada di data latih dan data uji sekaligus.
"""
import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import StratifiedGroupKFold

import adaptasi as ad

ap = argparse.ArgumentParser()
ap.add_argument("--log", default="data/log_jawaban.csv")
ap.add_argument("--keluar", default="model.pkl")
ap.add_argument("--sumber", default="responden", help="'responden' untuk data asli, 'dummy' untuk simulasi")
ap.add_argument("--folder_hasil", default="hasil")
args = ap.parse_args()


def bangun_dataset(path):
    log = pd.read_csv(path)
    perlu = {"kode_responden", "modul", "percobaan", "id_soal", "benar", "waktu_detik"}
    if not perlu.issubset(log.columns):
        sys.exit(f"Kolom log kurang: {sorted(perlu - set(log.columns))}")
    baris = []
    for (kode, modul), g in log.groupby(["kode_responden", "modul"]):
        terakhir = g["percobaan"].max()
        jw = g[g["percobaan"] == terakhir]
        if len(jw) < 10:   # percobaan tidak lengkap dilewati
            continue
        f = ad.hitung_fitur(jw, jumlah_percobaan=int(terakhir))
        f.update(kode_responden=kode, modul=int(modul), label=ad.label_dari_skor(f["skor_modul"]))
        baris.append(f)
    return pd.DataFrame(baris)


data = bangun_dataset(args.log)
if data.empty:
    sys.exit("Tidak ada data lengkap untuk dilatih.")

hitung = data["label"].value_counts().reindex(ad.KELAS, fill_value=0)
n_resp = data["kode_responden"].nunique()
laporan = [f"Sumber data     : {args.log} ({args.sumber})",
           f"Responden       : {n_resp}", f"Baris (responden x modul): {len(data)}",
           "Sebaran label   : " + ", ".join(f"{k}={v}" for k, v in hitung.items())]
if (hitung < 2).any():
    sys.exit("\n".join(laporan) + "\nBerhenti: setiap kelas butuh minimal 2 contoh. Tambah responden.")

# buang fitur konstan (mis. jumlah_percobaan selalu 1)
fitur = [f for f in ad.FITUR if data[f].nunique() > 1]
dibuang = [f for f in ad.FITUR if f not in fitur]
laporan.append("Fitur dipakai   : " + ", ".join(fitur))
if dibuang:
    laporan.append("Fitur dibuang (nilai sama di semua baris): " + ", ".join(dibuang))

X, y, grup = data[fitur], data["label"], data["kode_responden"]
rf = lambda: RandomForestClassifier(n_estimators=200, max_features=None, random_state=42)

# evaluasi: validasi silang dipisah per responden
n_split = 5 if hitung.min() >= 5 else (3 if hitung.min() >= 3 else 2)
cv = StratifiedGroupKFold(n_splits=n_split, shuffle=True, random_state=42)
pred = pd.Series(index=data.index, dtype=object)
for tr, te in cv.split(X, y, grup):
    m = rf().fit(X.iloc[tr], y.iloc[tr])
    pred.iloc[te] = m.predict(X.iloc[te])
akurasi = accuracy_score(y, pred)
cm = confusion_matrix(y, pred, labels=ad.KELAS)
laporan += ["", f"Evaluasi: validasi silang {n_split} lipatan, dipisah per responden",
            f"Akurasi: {akurasi:.3f}", "", classification_report(y, pred, labels=ad.KELAS, zero_division=0),
            "Confusion matrix (baris = sebenarnya, kolom = prediksi; urutan rendah, sedang, tinggi):",
            str(cm)]

# model akhir dilatih dari seluruh data
final = rf().fit(X, y)
penting = dict(zip(fitur, final.feature_importances_.round(3)))
laporan += ["", "Kepentingan fitur: " + json.dumps(penting),
            "", "CATATAN: label diturunkan dari aturan ambang skor_modul (60 dan 80), sedangkan skor_modul juga",
            "menjadi fitur. Akurasi tinggi sebagian mencerminkan kemampuan model menirukan aturan itu.",
            "Laporkan keterbatasan ini apa adanya."]
if penting.get("skor_modul", 0) >= 0.95:
    laporan.append("PERHATIAN: model hampir seluruhnya bergantung pada skor_modul, sehingga perilakunya setara dengan "
                   "aturan ambang. Waktu menjawab dan jumlah percobaan belum berperan.")
if args.sumber == "dummy":
    laporan += ["", "PERINGATAN: model ini dilatih dari DATA SIMULASI, bukan responden. Hanya untuk mencoba aplikasi."]

info = dict(sumber=args.sumber, responden=int(n_resp), baris=int(len(data)),
            akurasi_cv=round(float(akurasi), 3), tanggal=datetime.now().isoformat(timespec="seconds"),
            fitur_dibuang=dibuang)
joblib.dump(dict(model=final, fitur=fitur, kelas=ad.KELAS, info=info), args.keluar)

Path(args.folder_hasil).mkdir(exist_ok=True)
fig, ax = plt.subplots(figsize=(4, 3.6))
ax.imshow(cm, cmap="Blues")
ax.set_xticks(range(3), ad.KELAS); ax.set_yticks(range(3), ad.KELAS)
ax.set_xlabel("Prediksi"); ax.set_ylabel("Sebenarnya"); ax.set_title("Confusion matrix")
for i in range(3):
    for j in range(3):
        ax.text(j, i, cm[i, j], ha="center", va="center", color="black")
fig.tight_layout(); fig.savefig(Path(args.folder_hasil) / "confusion_matrix.png", dpi=150)
(Path(args.folder_hasil) / "laporan_evaluasi.txt").write_text("\n".join(laporan), encoding="utf8")
print("\n".join(laporan))
print(f"\nModel disimpan ke {args.keluar}")
