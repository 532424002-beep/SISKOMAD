# Belajar Adaptif – Sistem Komputer Kelas X SMA

Aplikasi pembelajaran sederhana berbasis Streamlit. Siswa mempelajari tiga modul, mengerjakan kuis, melihat hasil, lalu memperoleh saran belajar sesuai hasil evaluasi.

Tampilan dibuat sederhana agar mudah dibaca: latar terang, teks gelap, tombol jelas, dan tanpa efek transparan atau gradasi berlebihan.

## Isi aplikasi

- **Utama** – masuk menggunakan nama atau kode siswa dan melihat progres.
- **Materi** – membaca tiga modul Sistem Komputer dan Perangkat Keras.
- **Kuis** – mengerjakan 10 soal pilihan ganda pada setiap modul.
- **Hasil** – melihat skor, waktu rata-rata, prediksi model, dan pembahasan jawaban.
- **Rekomendasi** – memperoleh penguatan dasar, latihan tambahan, atau materi pengayaan.

## Menjalankan di komputer

Pastikan Python sudah terpasang. Buka terminal pada folder proyek, lalu jalankan:

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Mengunggah ke GitHub dan Streamlit Community Cloud

1. Unggah seluruh isi folder proyek ke satu repository GitHub.
2. Pastikan `app.py`, `adaptasi.py`, `materi.py`, `penyimpanan.py`, `model.pkl`, `requirements.txt`, `soal.csv`, dan folder `data` ikut terunggah. Bank soal utama berada di `data/soal.csv`; `soal.csv` di folder utama merupakan salinan cadangan.
3. Buka Streamlit Community Cloud dan pilih **Create app**.
4. Pilih repository, branch `main`, dan file utama `app.py`.
5. Klik **Deploy** dan tunggu sampai proses selesai.

Jangan hanya mengunggah `app.py`. Aplikasi membutuhkan file pendukung dan data soal.

## Cara kerja rekomendasi

Aplikasi menghitung tiga fitur: skor modul, rata-rata waktu menjawab, dan jumlah percobaan. Fitur tersebut dikirim ke model Random Forest pada `model.pkl`. Hasil prediksi digunakan untuk memilih tindak lanjut:

- **Rendah** – penjelasan dasar, latihan mudah, dan kuis ulang.
- **Sedang** – ringkasan subtopik yang perlu diperkuat dan latihan tambahan.
- **Tinggi** – materi pengayaan dan soal tantangan.

Modul berikutnya dibuka setelah siswa memperoleh kategori sedang atau tinggi pada modul sebelumnya.

## Catatan tentang model

Model `model.pkl` pada paket awal dibuat dari data simulasi. Karena itu, aplikasi menampilkan pemberitahuan bahwa model masih menggunakan data simulasi. Hasil ini cocok untuk demonstrasi alur aplikasi, bukan untuk menyimpulkan kemampuan siswa secara nyata.

Untuk penggunaan penelitian, kumpulkan data responden yang sesuai, lalu latih ulang model menggunakan `train_model.py`. Perhatikan keterbatasan pada laporan evaluasi: label latihan saat ini diturunkan dari ambang skor, sehingga model dapat sangat bergantung pada skor.

## File penting

| File | Kegunaan |
|---|---|
| `app.py` | Halaman dan alur aplikasi Streamlit |
| `adaptasi.py` | Perhitungan fitur, prediksi, dan pemilihan rekomendasi |
| `materi.py` | Materi, pengayaan, dan penguatan tiga modul |
| `penyimpanan.py` | Penyimpanan jawaban dan riwayat siswa |
| `model.pkl` | Model Random Forest |
| `data/soal.csv` | Bank soal 30 butir (utama) |
| `soal.csv` | Salinan cadangan bank soal jika folder data tidak ikut terunggah |
| `train_model.py` | Pelatihan dan evaluasi model |
| `uji_fungsional.py` | Pengujian alur aplikasi |
