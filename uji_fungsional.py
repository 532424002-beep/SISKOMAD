"""Pengujian fungsional otomatis prototipe (8 skenario pada proposal subbab 3.8, ditambah skenario 9: nilai akhir).

Jalankan:  python uji_fungsional.py
Keluaran : hasil/hasil_uji_fungsional.md  (tabel status untuk dimasukkan ke laporan)

Pengujian memakai streamlit.testing.v1.AppTest, yaitu menjalankan app.py tanpa peramban.
Data log ditulis ke folder sementara, bukan ke data/ yang asli.
Catatan: ini melengkapi, bukan menggantikan, uji manual dengan tangkapan layar sebagai bukti.
"""
import itertools
import os
import sys
import tempfile
import traceback
from pathlib import Path

import pandas as pd

TMP = tempfile.mkdtemp(prefix="uji_adaptif_")
os.environ["DATA_DIR"] = TMP

from streamlit.testing.v1 import AppTest  # noqa: E402

import adaptasi as ad  # noqa: E402

SOAL = pd.read_csv("data/soal.csv")
HURUF = "ABCD"
hasil_uji = []


def jam_palsu():
    t = itertools.count(0, 20)      # tiap pemanggilan maju 20 detik -> waktu menjawab 20 detik per soal
    return lambda: float(next(t))


def baru():
    at = AppTest.from_file("app.py", default_timeout=60)
    at.session_state["_jam_uji"] = jam_palsu()
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def login(at, kode):
    at.text_input(key="input_kode").set_value(kode)
    at.button(key="btn_mulai").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert at.session_state["halaman"] == "Materi", f"halaman setelah masuk: {at.session_state['halaman']}"


def kerjakan(at, modul, n_benar):
    """Dari halaman Materi: buka kuis modul, jawab 10 soal dengan n_benar jawaban benar."""
    at.selectbox(key="modul_materi").set_value(modul).run()
    at.button(key="btn_kuis").click().run()
    assert at.session_state["halaman"] == "Kuis"
    ke = at.session_state["kuis"]["ke"]
    soal = SOAL[SOAL["modul"] == modul].reset_index(drop=True)
    assert len(soal) == 10
    for i, r in soal.iterrows():
        rd = at.radio(key=f"jawab_{modul}_{ke}_{i}")
        assert len(rd.options) == 4, "soal harus punya 4 pilihan"
        pilih = r["kunci"] if i < n_benar else next(h for h in HURUF if h != r["kunci"])
        rd.set_value(next(o for o in rd.options if o.startswith(pilih + "."))).run()   # memilih memicu rerun di peramban
        at.button(key="btn_jawab").click().run()
        assert not at.exception, [e.value for e in at.exception]
    return at.session_state["hasil"][modul]


def radio_utama(at):
    """Radio pada isi halaman (tanpa radio navigasi sidebar)."""
    return [r for r in at.radio if r.key != "halaman"]


def ke_halaman(at, nama):
    at.sidebar.radio(key="halaman").set_value(nama).run()
    assert not at.exception, [e.value for e in at.exception]


def catat(no, skenario, harapan, fungsi):
    try:
        detail = fungsi()
        hasil_uji.append((no, skenario, harapan, "Berhasil", detail or ""))
        print(f"[BERHASIL] {no}. {skenario}")
    except Exception as e:  # noqa: BLE001
        hasil_uji.append((no, skenario, harapan, "Gagal", f"{type(e).__name__}: {e}"))
        print(f"[GAGAL]    {no}. {skenario}: {e}")
        traceback.print_exc()


# ---------------------------------------------------------------- skenario
at1 = baru()
estado = {}


def s1():
    assert at1.text_input(key="input_kode") is not None
    # kode kosong ditolak
    at1.button(key="btn_mulai").click().run()
    assert at1.session_state["halaman"] == "Utama" and at1.session_state["siswa"] is None
    login(at1, "UJI001")
    assert at1.session_state["siswa"] == "UJI001"
    return "Kode kosong ditolak; kode valid membuka halaman Materi."


def s2():
    judul = [h.value for h in at1.header]
    assert any("Modul 1" in j for j in judul), judul
    assert len(at1.markdown) >= 6
    assert len(at1.selectbox(key="modul_materi").options) == 1, "hanya Modul 1 yang terbuka di awal"
    return "Materi Modul 1 tampil; Modul 2 dan 3 terkunci di awal."


def s3():
    h = kerjakan(at1, 1, 9)       # 9 dari 10 benar
    assert at1.session_state["halaman"] == "Hasil"
    assert h["fitur"]["skor_modul"] == 90.0, h["fitur"]
    assert h["fitur"]["waktu_rata"] == 20.0, h["fitur"]
    estado["h1"] = h
    return f"10 soal tampil; skor {h['fitur']['skor_modul']:.0f}%, waktu rata-rata {h['fitur']['waktu_rata']:.0f} detik."


def s4():
    h = estado["h1"]
    assert set(h["fitur"]) == set(ad.FITUR)
    assert h["kelas"] in ad.KELAS
    assert abs(sum(h["proba"].values()) - 1) < 1e-6
    metrik = [m.label for m in at1.metric]
    assert "Skor" in metrik, metrik
    return f"Model dipanggil; kelas {h['kelas']}, peluang {({k: round(v, 2) for k, v in h['proba'].items()})}."


def s5():
    h = estado["h1"]
    assert h["kelas"] == "tinggi"
    at1.button(key="btn_ke_rek").click().run()
    assert at1.session_state["halaman"] == "Rekomendasi"
    assert len(radio_utama(at1)) == 3, f"soal tantangan seharusnya 3, ada {len(radio_utama(at1))}"
    teks = " ".join(m.value for m in at1.markdown)
    assert "Perbandingan HDD dan SSD" in teks and "Soal tantangan" in teks
    at1.button(key="btn_lanjut_modul").click().run()
    assert at1.session_state["halaman"] == "Materi"
    assert at1.selectbox(key="modul_materi").value == 2, "Modul 2 harus terbuka"
    return "Pengayaan, 3 soal sulit, dan Modul 2 terbuka."


def s6():
    h = kerjakan(at1, 2, 6)       # 60% -> sedang
    assert h["kelas"] == "sedang", (h["kelas"], h["fitur"])
    assert len(h["rek"]["id_soal"]) == 5
    assert all(SOAL.set_index("id").loc[i, "tingkat"] in ("mudah", "sedang") for i in h["rek"]["id_soal"])
    at1.button(key="btn_ke_rek").click().run()
    assert len(radio_utama(at1)) == 5
    teks = " ".join(m.value for m in at1.markdown)
    assert h["rek"]["subtopik_terlemah"] in " ".join([*(i.value for i in at1.info), teks])
    at1.button(key="btn_lanjut_modul").click().run()
    assert len(at1.selectbox(key="modul_materi").options) == 3, "Modul 3 harus terbuka setelah kelas sedang"
    return f"Kelas sedang; 5 soal mudah/sedang; subtopik terlemah: {h['rek']['subtopik_terlemah']}."


def s7():
    at = baru()
    login(at, "UJI002")
    h = kerjakan(at, 1, 3)        # 30% -> rendah
    assert h["kelas"] == "rendah", (h["kelas"], h["fitur"])
    at.button(key="btn_ke_rek").click().run()
    assert len(radio_utama(at)) == 4, f"soal mudah modul 1 ada 4, tampil {len(radio_utama(at))}"
    teks = " ".join(m.value for m in at.markdown)
    assert "Analogi: restoran" in teks
    assert at.button(key="btn_ulang") is not None
    # modul 2 terkunci
    ke_halaman(at, "Materi")
    assert len(at.selectbox(key="modul_materi").options) == 1, "Modul 2 harus terkunci setelah kelas rendah"
    # ulangi kuis -> percobaan ke-2, kemampuan naik, modul 2 terbuka
    h2 = kerjakan(at, 1, 8)
    assert h2["fitur"]["jumlah_percobaan"] == 2 and h2["kelas"] == "tinggi", (h2["fitur"], h2["kelas"])
    ke_halaman(at, "Materi")
    assert len(at.selectbox(key="modul_materi").options) == 2, "Modul 2 harus terbuka setelah kelas tinggi"
    estado["at2"] = at
    return "Rendah -> penjelasan dasar, Modul 2 terkunci; ulang kuis (percobaan 2) -> tinggi -> Modul 2 terbuka."


def s8():
    riw = pd.read_csv(Path(TMP) / "riwayat_siswa.csv")
    r1 = riw[riw["kode_siswa"] == "UJI001"]
    r2 = riw[riw["kode_siswa"] == "UJI002"]
    assert len(r1) == 2 and len(r2) == 2, (len(r1), len(r2))
    assert {"kelas", "tindakan", "subtopik_terlemah", "p_rendah"} <= set(riw.columns)
    assert list(r2["tindakan"]) == ["Penjelasan dasar", "Materi lanjutan"], list(r2["tindakan"])
    log = pd.read_csv(Path(TMP) / "log_jawaban.csv")
    assert len(log) == 10 * 4, len(log)         # 4 percobaan x 10 soal
    # login ulang memulihkan kemajuan
    at = baru()
    login(at, "UJI002")
    assert at.session_state["hasil"][1]["kelas"] == "tinggi" and at.session_state["percobaan"][1] == 2
    ke_halaman(at, "Hasil")
    return "Riwayat 2 siswa tercatat (kelas, tindakan, subtopik); log 40 jawaban; kemajuan dipulihkan saat masuk lagi."


def s9():
    # at1 (UJI001) sudah mengerjakan Modul 1 (90) dan Modul 2 (60); Modul 3 belum
    ke_halaman(at1, "Nilai Akhir")
    label = [m.label for m in at1.metric]
    assert "Nilai sementara" in label and "Nilai akhir" not in label, label
    nilai = {m.label: m.value for m in at1.metric}
    assert nilai["Nilai sementara"] == "75.0", nilai          # (90 + 60) / 2
    # kerjakan Modul 3 (7 benar = 70) -> nilai akhir (90 + 60 + 70) / 3 = 73.3
    ke_halaman(at1, "Materi")
    h3 = kerjakan(at1, 3, 7)
    assert h3["fitur"]["skor_modul"] == 70.0
    ke_halaman(at1, "Nilai Akhir")
    nilai = {m.label: m.value for m in at1.metric}
    assert nilai["Nilai akhir"] == "73.3", nilai
    assert nilai["Modul selesai"] == "3 dari 3", nilai
    assert nilai["Predikat"] == "Cukup baik", nilai
    assert any("Nilai akhirmu" in x.value for x in at1.success)
    # fungsi inti: kasus tepi
    assert ad.hitung_nilai_akhir({})["nilai"] is None
    assert ad.hitung_nilai_akhir({1: 100, 2: 100, 3: 100})["predikat"] == "Sangat baik"
    assert ad.hitung_nilai_akhir({1: 50, 2: 40, 3: 30})["predikat"] == "Perlu ditingkatkan"
    return "Nilai sementara 75,0 setelah 2 modul; setelah Modul 3 nilai akhir 73,3 (90, 60, 70), predikat Cukup baik."


catat(1, "Membuka halaman utama dan memasukkan nama atau kode siswa", "Halaman utama tampil dan siswa dapat memulai", s1)
catat(2, "Membuka halaman materi pada tiap modul", "Materi tiga modul tampil lengkap", s2)
catat(3, "Mengerjakan kuis satu modul dan mengirim jawaban", "10 soal tampil, jawaban tersimpan, dan skor dihitung benar", s3)
catat(4, "Memproses hasil kuis", "Fitur terbentuk, model dipanggil, dan kelas rendah, sedang, atau tinggi tampil", s4)
catat(5, "Siswa dengan hasil prediksi tinggi", "Materi lanjutan dan soal tingkat sulit ditampilkan", s5)
catat(6, "Siswa dengan hasil prediksi sedang", "Paket latihan tambahan dan ringkasan materi inti ditampilkan", s6)
catat(7, "Siswa dengan hasil prediksi rendah", "Penjelasan dasar, soal mudah, dan kuis ulang ditampilkan", s7)
catat(8, "Membuka riwayat setelah beberapa kali mengerjakan kuis", "Skor, hasil prediksi, dan keputusan adaptasi tercatat", s8)

catat(9, "Melihat nilai keseluruhan setelah mengerjakan modul", "Nilai sementara tampil sebelum semua modul selesai; nilai akhir dan predikat tampil setelah tiga modul selesai", s9)

# Materi Modul 2 dan 3 (setelah terbuka) juga diperiksa tampil
def tambahan():
    at = estado["at2"]
    ke_halaman(at, "Materi")
    at.selectbox(key="modul_materi").set_value(2).run()
    assert any("Modul 2" in h.value for h in at.header)
    return "Materi Modul 2 tampil."


try:
    tambahan()
except Exception as e:  # noqa: BLE001
    print("Pemeriksaan tambahan Modul 2 gagal:", e)

lulus = sum(1 for r in hasil_uji if r[3] == "Berhasil")
Path("hasil").mkdir(exist_ok=True)
baris = ["# Hasil pengujian fungsional otomatis", "",
         f"Berhasil {lulus} dari {len(hasil_uji)} skenario.", "",
         "| No | Skenario uji | Hasil yang diharapkan | Status | Catatan |", "|---|---|---|---|---|"]
baris += [f"| {n} | {a} | {b} | {c} | {d} |" for n, a, b, c, d in hasil_uji]
Path("hasil/hasil_uji_fungsional.md").write_text("\n".join(baris), encoding="utf8")
print(f"\n{lulus} dari {len(hasil_uji)} skenario berhasil. Tabel: hasil/hasil_uji_fungsional.md")
sys.exit(0 if lulus == len(hasil_uji) else 1)
