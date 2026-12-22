"""Prototipe sistem pembelajaran adaptif: Sistem Komputer dan Perangkat Keras (kelas X SMA).

Jalankan:  streamlit run app.py
Alur: Utama -> Materi -> Kuis -> Hasil (prediksi model) -> Rekomendasi (adaptasi) -> Nilai Akhir
"""
import os
import time
from pathlib import Path

import pandas as pd
import streamlit as st

import adaptasi as ad
import penyimpanan as db
from materi import MATERI, RINGKASAN_SUBTOPIK

BASE_DIR = Path(__file__).resolve().parent

os.chdir(BASE_DIR)

st.set_page_config(page_title="Belajar Adaptif - Sistem Komputer", page_icon="💻", layout="wide", initial_sidebar_state="expanded")

HALAMAN = ["Utama", "Materi", "Kuis", "Hasil", "Rekomendasi", "Nilai Akhir"]
WAKTU_MAKS = 180  # detik; waktu menjawab per soal dibatasi agar jeda panjang tidak merusak fitur

# ------------------------------------------------------------------ visual system
def gaya_visual():
    """Tampilan sederhana dengan kontras tinggi dan tanpa efek transparan."""
    st.markdown("""
    <style>
    :root {
        --ink: #172033;
        --muted: #5b6472;
        --blue: #2457a7;
        --blue-soft: #edf3fb;
        --line: #dce3ec;
        --surface: #ffffff;
        --page: #f5f7fa;
    }

    .stApp {
        background: var(--page) !important;
        color: var(--ink) !important;
    }

    [data-testid="stHeader"] {
        background: #f5f7fa !important;
    }

    [data-testid="stSidebar"] {
        background: #182b49 !important;
    }

    [data-testid="stSidebar"] * {
        color: #f4f7fb !important;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #d5deeb !important;
    }

    [data-testid="stSidebar"] hr {
        border-color: #40516c !important;
    }

    h1, h2, h3, h4 {
        color: #172033 !important;
        letter-spacing: -0.02em;
    }

    p, li, label, [data-testid="stMarkdownContainer"] {
        color: #263244;
    }

    [data-testid="stMetric"] {
        background: #ffffff !important;
        border: 1px solid var(--line) !important;
        border-radius: 10px !important;
        padding: 14px !important;
        box-shadow: none !important;
    }

    [data-testid="stMetricLabel"], [data-testid="stMetricValue"] {
        color: #172033 !important;
    }

    .stButton > button, .stFormSubmitButton > button {
        border-radius: 8px !important;
        border: 1px solid #cbd5e1 !important;
        font-weight: 600 !important;
        min-height: 2.6rem;
    }

    .stButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {
        background: #2457a7 !important;
        color: #ffffff !important;
        border: 1px solid #2457a7 !important;
        box-shadow: none !important;
    }

    .stTextInput input, .stSelectbox div[data-baseweb="select"] {
        background: #ffffff !important;
        color: #172033 !important;
    }

    [data-testid="stExpander"] {
        background: #ffffff !important;
        border: 1px solid var(--line) !important;
        border-radius: 9px !important;
    }

    [data-testid="stProgress"] > div > div {
        background: #2d6a9f !important;
    }

    .page-intro {
        padding: 22px 24px;
        background: #eaf0f7;
        border-left: 4px solid #2457a7;
        border-radius: 8px;
        margin: 4px 0 22px;
    }

    .page-intro .eyebrow {
        color: #38577c;
        font-size: .76rem;
        font-weight: 700;
        letter-spacing: .08em;
        text-transform: uppercase;
        margin-bottom: 8px;
    }

    .page-intro h1 {
        margin: 0 0 8px 0;
        font-size: 2rem;
        color: #172033 !important;
    }

    .page-intro p {
        margin: 0;
        color: #465468;
        max-width: 780px;
        line-height: 1.6;
    }

    .simple-card {
        background: #ffffff;
        border: 1px solid #dce3ec;
        border-radius: 9px;
        padding: 17px;
        min-height: 120px;
    }

    .simple-card h4 {
        margin: 0 0 7px 0;
        font-size: 1rem;
    }

    .simple-card p {
        color: #5b6472;
        font-size: .9rem;
        margin: 0;
        line-height: 1.5;
    }

    @media (max-width: 700px) {
        .page-intro { padding: 18px; }
        .page-intro h1 { font-size: 1.55rem; }
    }
    </style>
    """, unsafe_allow_html=True)

def judul_halaman(kicker, judul, deskripsi=""):
    st.markdown(
        f'<div class="page-intro"><div class="eyebrow">{kicker}</div>'
        f'<h1>{judul}</h1><p>{deskripsi}</p></div>',
        unsafe_allow_html=True,
    )


def kartu_fitur(ikon, judul, deskripsi):
    st.markdown(
        f'<div class="simple-card"><h4>{ikon} &nbsp; {judul}</h4>'
        f'<p>{deskripsi}</p></div>',
        unsafe_allow_html=True,
    )


# ------------------------------------------------------------------ sumber data
@st.cache_data
def muat_soal() -> pd.DataFrame:
    """Muat bank soal dari lokasi proyek, baik folder data/ maupun root."""
    kandidat = [BASE_DIR / "data" / "soal.csv", BASE_DIR / "soal.csv"]
    for lokasi in kandidat:
        if lokasi.is_file():
            data = pd.read_csv(lokasi)
            kolom_wajib = {"id", "modul", "tingkat", "subtopik", "konsep", "soal", "A", "B", "C", "D", "kunci", "pembahasan"}
            kurang = kolom_wajib.difference(data.columns)
            if kurang:
                raise ValueError(
                    "Kolom pada bank soal belum lengkap: " + ", ".join(sorted(kurang))
                )
            return data

    raise FileNotFoundError(
        "Bank soal belum ditemukan. Pastikan file 'soal.csv' diunggah ke folder "
        "'data' pada repository GitHub. File cadangan di root proyek juga dapat "
        "digunakan."
    )


@st.cache_resource
def muat_paket() -> dict:
    lokasi_model = BASE_DIR / "model.pkl"
    return ad.muat_model(lokasi_model)


def soal_modul(m: int) -> pd.DataFrame:
    s = muat_soal()
    return s[s["modul"] == m].reset_index(drop=True)


# ------------------------------------------------------------------ state
def jam() -> float:
    """Sumber waktu. uji_fungsional.py memasang jam palsu lewat session_state agar waktu menjawab terkendali."""
    return st.session_state.get("_jam_uji", time.time)()


def init_state():
    s = st.session_state
    s.setdefault("halaman", "Utama")
    s.setdefault("siswa", None)
    s.setdefault("hasil", {})
    s.setdefault("percobaan", {1: 0, 2: 0, 3: 0})
    s.setdefault("kuis", None)
    s.setdefault("modul_materi", 1)
    s.setdefault("pesan", "")


def modul_terbuka() -> set:
    """Modul 1 selalu terbuka. Modul berikutnya terbuka jika kelas modul sebelumnya sedang atau tinggi."""
    terbuka = {1}
    for m in (1, 2):
        h = st.session_state.hasil.get(m)
        if h and h["kelas"] in ("sedang", "tinggi"):
            terbuka.add(m + 1)
    return terbuka


def bangun_hasil(modul: int, percobaan: int, jw: pd.DataFrame, kelas: str, proba: dict) -> dict:
    sm = soal_modul(modul)
    return {
        "modul": modul, "percobaan": percobaan, "jawaban": jw,
        "fitur": ad.hitung_fitur(jw, percobaan), "kelas": kelas, "proba": proba,
        "rek": ad.pilih_rekomendasi(kelas, sm, jw), "konsep": ad.konsep_keliru(sm, jw),
    }


def nilai_akhir_siswa() -> dict:
    """Nilai keseluruhan dari skor terakhir tiap modul yang sudah dikerjakan."""
    skor = {m: h["fitur"]["skor_modul"] for m, h in st.session_state.hasil.items()}
    return ad.hitung_nilai_akhir(skor)


# ------------------------------------------------------------------ callback
def pindah(halaman: str):
    st.session_state.halaman = halaman


def masuk():
    s = st.session_state
    kode = (s.get("input_kode") or "").strip()
    if not kode:
        s.pesan = "Isi nama atau kode siswa terlebih dahulu."
        return
    s.pesan = ""
    s.siswa = kode[:30]
    s.hasil, s.percobaan, s.kuis = {}, {1: 0, 2: 0, 3: 0}, None
    riwayat = db.baca_riwayat(s.siswa)   # memulihkan kemajuan siswa yang pernah belajar
    for m in (1, 2, 3):
        rm = riwayat[riwayat["modul"] == m]
        if rm.empty:
            continue
        akhir = rm.iloc[-1]
        p = int(rm["percobaan"].max())
        s.percobaan[m] = p
        jw = db.baca_jawaban(s.siswa, m, p)
        if jw.empty:
            continue
        proba = {k: float(akhir[f"p_{k}"]) for k in ad.KELAS}
        s.hasil[m] = bangun_hasil(m, p, jw, str(akhir["kelas"]), proba)
    s.modul_materi = 1
    s.halaman = "Materi"


def keluar():
    for k in ["siswa", "hasil", "percobaan", "kuis", "input_kode"]:
        st.session_state.pop(k, None)
    st.session_state.halaman = "Utama"


def mulai_kuis(m: int):
    s = st.session_state
    s.kuis = {"modul": m, "idx": 0, "jawaban": [], "t_soal": None, "ke": s.percobaan[m] + 1}
    s.halaman = "Kuis"


def buka_modul(m: int):
    st.session_state.modul_materi = m
    st.session_state.halaman = "Materi"


def kirim_jawaban():
    s = st.session_state
    k = s.kuis
    soal = soal_modul(k["modul"])
    row = soal.iloc[k["idx"]]
    pilihan = s.get(f"jawab_{k['modul']}_{k['ke']}_{k['idx']}")
    if pilihan is None:
        return
    huruf = pilihan[0]
    waktu = min(jam() - k["t_soal"], WAKTU_MAKS) if k["t_soal"] is not None else 0.0
    k["jawaban"].append({
        "id_soal": row["id"], "jawaban": huruf,
        "benar": int(huruf == row["kunci"]), "waktu_detik": round(float(waktu), 1),
    })
    k["idx"] += 1
    k["t_soal"] = None
    if k["idx"] >= len(soal):
        selesai_kuis()


def selesai_kuis():
    """Hitung fitur -> panggil model -> pilih rekomendasi -> catat riwayat."""
    s = st.session_state
    k = s.kuis
    m = k["modul"]
    s.percobaan[m] += 1
    p = s.percobaan[m]
    jw = pd.DataFrame(k["jawaban"])
    fitur = ad.hitung_fitur(jw, p)
    kelas, proba = ad.prediksi(muat_paket(), fitur)      # pemanggilan model Random Forest
    h = bangun_hasil(m, p, jw, kelas, proba)
    s.hasil[m] = h
    db.simpan_jawaban(s.siswa, m, p, jw)
    db.simpan_riwayat(s.siswa, m, p, fitur, h["rek"], proba)
    s.kuis = None
    s["sel_Hasil"] = m
    s["sel_Rekomendasi"] = m
    s.halaman = "Hasil"


# ------------------------------------------------------------------ komponen
def pilih_hasil(nama: str):
    """Pilih modul yang hasilnya ditampilkan. Mengembalikan dict hasil atau None."""
    s = st.session_state
    ada = sorted(s.hasil)
    if not ada:
        st.info("Belum ada hasil. Kerjakan kuis salah satu modul terlebih dahulu.")
        st.button("Ke halaman Materi", on_click=pindah, args=("Materi",), key=f"ke_materi_{nama}")
        return None
    if f"sel_{nama}" not in s or s[f"sel_{nama}"] not in ada:
        s[f"sel_{nama}"] = ada[-1]
    if len(ada) > 1:
        st.selectbox("Modul", ada, key=f"sel_{nama}", format_func=lambda m: MATERI[m]["judul"])
    return s.hasil[s[f"sel_{nama}"]]


def tampilkan_latihan(ids: list, prefix: str):
    soal = muat_soal().set_index("id")
    with st.form(prefix):
        pil = {}
        for n, i in enumerate(ids, 1):
            r = soal.loc[i]
            st.markdown(f"**{n}. {r['soal']}**")
            pil[i] = st.radio("Jawaban", [f"{h}. {r[h]}" for h in "ABCD"], index=None,
                              key=f"{prefix}_{i}", label_visibility="collapsed")
        kirim = st.form_submit_button("Periksa jawaban")
    if kirim:
        benar = 0
        for n, i in enumerate(ids, 1):
            r = soal.loc[i]
            if pil[i] is None:
                st.info(f"Soal {n}: belum dijawab. Jawaban yang benar: {r['kunci']}. {r['pembahasan']}")
            elif pil[i][0] == r["kunci"]:
                benar += 1
                st.success(f"Soal {n}: benar. {r['pembahasan']}")
            else:
                st.error(f"Soal {n}: belum tepat. Jawaban yang benar: {r['kunci']}. {r['pembahasan']}")
        st.markdown(f"**Skor latihan: {benar} dari {len(ids)}**")


def tampilkan_bagian(bagian: list):
    for judul, isi in bagian:
        st.markdown(f"#### {judul}")
        st.markdown(isi)


# ------------------------------------------------------------------ halaman
def halaman_utama():
    s = st.session_state
    judul_halaman(
        "Sistem Komputer • Kelas X SMA",
        "Belajar Sistem Komputer",
        "Materi, kuis, dan saran belajar disusun dalam satu tempat. Hasil kuis digunakan untuk membantu menentukan materi yang perlu dipelajari berikutnya.",
    )

    if s.siswa:
        st.subheader(f"Selamat datang, {s.siswa}")
        na = nilai_akhir_siswa()
        selesai = na["selesai"]
        c1, c2, c3 = st.columns(3)
        c1.metric("Modul selesai", f"{selesai} dari 3")
        label_nilai = "Nilai akhir" if na["lengkap"] else "Nilai sementara"
        c2.metric(label_nilai, f"{na['nilai']:.1f}" if selesai else "Belum ada")
        c3.metric("Status", "Berjalan" if selesai < 3 else "Selesai")
        st.progress(selesai / 3, text=f"Progres belajar: {selesai} dari 3 modul")
        st.button("Buka materi", on_click=pindah, args=("Materi",), key="btn_lanjut", type="primary")
        if selesai:
            st.button("Lihat nilai keseluruhan", on_click=pindah, args=("Nilai Akhir",), key="btn_utama_nilai")
        return

    kiri, kanan = st.columns([1.15, 0.85], gap="large")
    with kiri:
        with st.container(border=True):
            st.subheader("Mulai belajar")
            st.write("Masukkan nama atau kode siswa. Gunakan kode yang sama jika ingin melanjutkan progres sebelumnya.")
            st.text_input("Nama atau kode siswa", key="input_kode", max_chars=30, placeholder="Contoh: SISWA01")
            if s.pesan:
                st.warning(s.pesan)
            st.button(
                "Masuk ke ruang belajar",
                on_click=masuk,
                key="btn_mulai",
                type="primary",
                use_container_width=True,
            )
    with kanan:
        with st.container(border=True):
            st.subheader("Alur pembelajaran")
            st.markdown(
                "1. Baca materi pada modul.\n"
                "2. Kerjakan 10 soal kuis.\n"
                "3. Lihat hasil dan pembahasan.\n"
                "4. Ikuti saran belajar berdasarkan hasil kuis."
            )

    st.subheader("Materi yang tersedia")
    a, b, c = st.columns(3)
    with a:
        kartu_fitur("01", "Perangkat komputer", "Mengenal perangkat input, output, dan penyimpanan.")
    with b:
        kartu_fitur("02", "CPU dan memori", "Mempelajari prosesor, RAM, ROM, dan hierarki memori.")
    with c:
        kartu_fitur("03", "Cara kerja sistem", "Memahami hubungan perangkat keras, perangkat lunak, dan pengguna.")

def halaman_materi():
    s = st.session_state
    terbuka = sorted(modul_terbuka())
    judul_halaman("Perpustakaan digital", "Materi pembelajaran", "Pelajari konsep secara bertahap. Modul berikutnya terbuka setelah capaian belajarmu memenuhi kriteria.")
    if s.get("modul_materi") not in terbuka:
        s.modul_materi = terbuka[0]
    m = st.selectbox("Pilih modul", terbuka, key="modul_materi", format_func=lambda x: MATERI[x]["judul"])
    mat = MATERI[m]
    st.header(mat["judul"])
    st.caption("Tujuan belajar: " + mat["tujuan"])
    tampilkan_bagian(mat["materi"])
    st.divider()
    st.button("Kerjakan kuis modul ini (10 soal)", on_click=mulai_kuis, args=(m,), key="btn_kuis", type="primary")
    if m < 3 and (m + 1) not in terbuka:
        st.caption(f"Modul {m+1} terbuka setelah kamu menyelesaikan kuis modul ini dengan kemampuan sedang atau tinggi.")


def halaman_kuis():
    s = st.session_state
    k = s.kuis
    judul_halaman("Uji pemahaman", "Kuis interaktif", "Jawab setiap pertanyaan dengan teliti. Hasil kuis digunakan untuk menentukan rekomendasi belajar.")
    if k is None:
        terbuka = sorted(modul_terbuka())
        st.header("Kuis")
        st.write("Setiap modul berisi 10 soal pilihan ganda. Waktu menjawab tiap soal dicatat sebagai bagian dari penilaian.")
        m = st.selectbox("Pilih modul", terbuka, key="modul_kuis", format_func=lambda x: MATERI[x]["judul"])
        st.button("Mulai kuis", on_click=mulai_kuis, args=(m,), key="btn_mulai_kuis", type="primary")
        return
    soal = soal_modul(k["modul"])
    i = k["idx"]
    row = soal.iloc[i]
    if k["t_soal"] is None:
        k["t_soal"] = jam()
    st.caption(MATERI[k["modul"]]["judul"] + (f" (percobaan ke-{k['ke']})" if k["ke"] > 1 else ""))
    st.progress(i / len(soal), text=f"Soal {i+1} dari {len(soal)}")
    st.markdown(f"### {row['soal']}")
    key = f"jawab_{k['modul']}_{k['ke']}_{i}"
    pilihan = st.radio("Pilih satu jawaban", [f"{h}. {row[h]}" for h in "ABCD"], index=None, key=key)
    terakhir = i == len(soal) - 1
    st.button("Selesai dan lihat hasil" if terakhir else "Jawab dan lanjut", on_click=kirim_jawaban,
              disabled=pilihan is None, key="btn_jawab", type="primary")


def halaman_hasil():
    s = st.session_state
    judul_halaman("Analisis capaian", "Hasil pembelajaran", "Lihat capaianmu dan pahami bagian materi yang masih perlu ditingkatkan.")
    h = pilih_hasil("Hasil")
    if h is None:
        return
    m, f = h["modul"], h["fitur"]
    benar = int(h["jawaban"]["benar"].sum())
    st.subheader(MATERI[m]["judul"])
    c1, c2, c3 = st.columns(3)
    c1.metric("Skor", f"{benar} dari {len(h['jawaban'])}")
    c2.metric("Rata-rata waktu per soal", f"{f['waktu_rata']:.0f} detik")
    c3.metric("Percobaan", f"{f['jumlah_percobaan']}")
    st.markdown(f"### Tingkat kemampuan (hasil prediksi model): **{h['kelas'].upper()}**")
    for kls in ad.KELAS:
        st.progress(float(h["proba"].get(kls, 0.0)), text=f"Peluang {kls}: {h['proba'].get(kls, 0.0):.0%}")
    st.caption("Prediksi dihasilkan oleh model Random Forest dari skor modul, waktu menjawab, dan jumlah percobaan.")
    if h["konsep"]:
        st.warning("Konsep yang masih perlu diperkuat:\n\n" + "\n".join(f"- {c}" for c in h["konsep"]))
    else:
        st.success("Semua jawabanmu benar.")
    st.button("Lihat rekomendasi belajar", on_click=pindah, args=("Rekomendasi",), key="btn_ke_rek", type="primary")
    st.button("Lihat nilai keseluruhan", on_click=pindah, args=("Nilai Akhir",), key="btn_hasil_nilai")

    soal = soal_modul(m).set_index("id")
    with st.expander("Tinjau jawaban"):
        for n, (_, j) in enumerate(h["jawaban"].iterrows(), 1):
            r = soal.loc[j["id_soal"]]
            status = "benar" if j["benar"] else "salah"
            st.markdown(f"**Soal {n} ({status}).** {r['soal']}")
            st.markdown(f"Jawabanmu: {j['jawaban']}. {r[j['jawaban']]}")
            if not j["benar"]:
                st.markdown(f"Jawaban benar: {r['kunci']}. {r[r['kunci']]}")
            st.caption(r["pembahasan"])
    with st.expander("Riwayat belajar dan keputusan adaptasi"):
        riw = db.baca_riwayat(s.siswa)
        if riw.empty:
            st.write("Belum ada riwayat.")
        else:
            tampil = riw[["waktu_catat", "modul", "percobaan", "skor_modul", "kelas", "tindakan", "subtopik_terlemah"]]
            st.dataframe(tampil, hide_index=True, use_container_width=True)


def halaman_rekomendasi():
    judul_halaman("Jalur belajar personal", "Rekomendasi untukmu", "Sistem memilih aktivitas berikutnya berdasarkan hasil evaluasi modul.")
    h = pilih_hasil("Rekomendasi")
    if h is None:
        return
    m, rek, kelas = h["modul"], h["rek"], h["kelas"]
    prefix = f"lat_{m}_{h['percobaan']}_{kelas}"
    st.subheader(f"{rek['tindakan']} untuk {MATERI[m]['judul']}")

    if kelas == "tinggi":
        st.success("Kemampuanmu tinggi pada modul ini. Kamu mendapat materi lanjutan dan soal tantangan.")
        tampilkan_bagian(MATERI[m]["pengayaan"])
        st.markdown("#### Soal tantangan")
        tampilkan_latihan(rek["id_soal"], prefix)
    elif kelas == "sedang":
        st.info(f"Kemampuanmu sedang. Latihan tambahan difokuskan pada subtopik terlemahmu: **{rek['subtopik_terlemah']}**.")
        st.markdown("#### Ringkasan materi inti")
        for butir in RINGKASAN_SUBTOPIK[rek["subtopik_terlemah"]]:
            st.markdown(f"- {butir}")
        st.markdown("#### Latihan tambahan (5 soal)")
        tampilkan_latihan(rek["id_soal"], prefix)
    else:
        st.warning("Kamu perlu memperkuat dasar modul ini dulu. Baca penjelasan berikut, kerjakan soal mudah, lalu ulangi kuis.")
        tampilkan_bagian(MATERI[m]["penguatan"])
        st.markdown("#### Soal latihan dasar")
        tampilkan_latihan(rek["id_soal"], prefix)

    st.divider()
    if rek["wajib_ulang"]:
        st.button("Ulangi kuis modul ini", on_click=mulai_kuis, args=(m,), key="btn_ulang", type="primary")
        if m < 3:
            st.caption(f"Modul {m+1} masih terkunci sampai kamu mencapai kemampuan sedang atau tinggi pada modul ini.")
    elif m < 3:
        st.button(f"Lanjut ke Modul {m+1}", on_click=buka_modul, args=(m + 1,), key="btn_lanjut_modul", type="primary")
    else:
        st.success("Kamu sudah menyelesaikan seluruh modul. Terima kasih sudah belajar.")
        st.button("Lihat nilai akhir", on_click=pindah, args=("Nilai Akhir",), key="btn_nilai_akhir", type="primary")


def halaman_nilai_akhir():
    s = st.session_state
    judul_halaman(
        "Rangkuman capaian",
        "Nilai keseluruhan",
        "Gabungan skor dari ketiga modul. Nilai akhir muncul setelah semua modul selesai dikerjakan.",
    )
    na = nilai_akhir_siswa()
    if na["selesai"] == 0:
        st.info("Belum ada hasil. Kerjakan kuis minimal satu modul terlebih dahulu.")
        st.button("Ke halaman Materi", on_click=pindah, args=("Materi",), key="ke_materi_nilai")
        return

    c1, c2, c3 = st.columns(3)
    c1.metric("Nilai akhir" if na["lengkap"] else "Nilai sementara", f"{na['nilai']:.1f}")
    c2.metric("Predikat", na["predikat"])
    c3.metric("Modul selesai", f"{na['selesai']} dari {na['jumlah_modul']}")

    if na["lengkap"]:
        st.success(f"Kamu sudah menyelesaikan seluruh modul. Nilai akhirmu **{na['nilai']:.1f}** dengan predikat **{na['predikat']}**.")
    else:
        belum = ", ".join(MATERI[m]["judul"] for m in na["belum"])
        st.info(f"Ini nilai sementara dari {na['selesai']} modul. Nilai akhir muncul setelah modul berikut dikerjakan: {belum}.")

    baris, grafik = [], {}
    for m in range(1, na["jumlah_modul"] + 1):
        h = s.hasil.get(m)
        if h is None:
            baris.append({"Modul": MATERI[m]["judul"], "Jawaban benar": "-", "Nilai": None,
                          "Percobaan": "-", "Waktu rata-rata": "-", "Tingkat kemampuan": "Belum dikerjakan"})
            continue
        f = h["fitur"]
        benar = int(h["jawaban"]["benar"].sum())
        baris.append({"Modul": MATERI[m]["judul"], "Jawaban benar": f"{benar} dari {len(h['jawaban'])}",
                      "Nilai": f["skor_modul"], "Percobaan": str(f["jumlah_percobaan"]),
                      "Waktu rata-rata": f"{f['waktu_rata']:.0f} detik", "Tingkat kemampuan": h["kelas"].capitalize()})
        grafik[f"Modul {m}"] = f["skor_modul"]
    tabel = pd.DataFrame(baris)
    st.markdown("#### Rincian nilai per modul")
    st.dataframe(tabel, hide_index=True, use_container_width=True)
    st.bar_chart(pd.Series(grafik, name="Nilai"), y_label="Nilai", x_label="Modul")

    if na["selesai"] > 1:
        m = na["modul_terendah"]
        st.markdown(f"**Perlu diperkuat:** nilai terendah ada pada {MATERI[m]['judul']} ({grafik[f'Modul {m}']:.0f}). "
                    "Pelajari lagi materinya atau ulangi kuis modul tersebut.")
        st.button(f"Buka materi Modul {m}", on_click=buka_modul, args=(m,), key="btn_nilai_ke_modul")
    st.caption("Nilai akhir = rata-rata nilai ketiga modul (setara total jawaban benar dibagi 30 soal). "
               "Jika kamu mengulang kuis, yang dihitung adalah nilai percobaan terakhir pada modul tersebut.")

    laporan = tabel.copy()
    laporan.insert(0, "Siswa", s.siswa)
    laporan["Nilai akhir"] = na["nilai"] if na["lengkap"] else ""
    st.download_button("Unduh rangkuman nilai (CSV)", laporan.to_csv(index=False).encode("utf-8-sig"),
                       file_name=f"nilai_{s.siswa}.csv", mime="text/csv", key="unduh_nilai")


# ------------------------------------------------------------------ sidebar dan alur utama
def sidebar(paket: dict):
    s = st.session_state
    with st.sidebar:
        st.markdown("## Belajar Adaptif")
        st.caption("Sistem Komputer • Kelas X SMA")
        st.markdown("---")
        if s.siswa:
            st.caption(f"Siswa: {s.siswa}")
        st.radio("Halaman", HALAMAN, key="halaman")
        if s.siswa:
            st.markdown("**Kemajuan**")
            terbuka = modul_terbuka()
            for m in (1, 2, 3):
                h = s.hasil.get(m)
                status = h["kelas"] if h else ("belum dikerjakan" if m in terbuka else "terkunci")
                st.caption(f"Modul {m}: {status}")
            na = nilai_akhir_siswa()
            if na["selesai"]:
                st.caption(("Nilai akhir: " if na["lengkap"] else "Nilai sementara: ") + f"{na['nilai']:.1f}")
            st.button("Ganti siswa", on_click=keluar, key="btn_keluar")
        if paket["info"].get("sumber") == "dummy":
            st.warning("Model ini dilatih dari data simulasi untuk mencoba aplikasi. Latih ulang dengan data responden.")


def main():
    gaya_visual()
    init_state()
    try:
        paket = muat_paket()
    except (FileNotFoundError, ValueError) as e:
        st.error(str(e))
        st.stop()
    sidebar(paket)
    h = st.session_state.halaman
    if h != "Utama" and not st.session_state.siswa:
        st.info("Masukkan nama atau kode siswa di halaman Utama terlebih dahulu.")
        return
    {"Utama": halaman_utama, "Materi": halaman_materi, "Kuis": halaman_kuis,
     "Hasil": halaman_hasil, "Rekomendasi": halaman_rekomendasi, "Nilai Akhir": halaman_nilai_akhir}[h]()


main()
