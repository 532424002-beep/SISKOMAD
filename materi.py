"""Isi materi tiga modul Sistem Komputer dan Perangkat Keras.

Struktur tiap modul:
  judul      : judul modul
  tujuan     : tujuan belajar singkat
  materi     : daftar (judul bagian, isi markdown) untuk halaman Materi
  pengayaan  : konten untuk siswa berkemampuan TINGGI (materi lanjutan)
  penguatan  : konten untuk siswa berkemampuan RENDAH (penjelasan dasar + analogi)
"""

MATERI = {
    1: {
        "judul": "Modul 1: Perangkat Input, Output, dan Penyimpanan",
        "tujuan": "Mengelompokkan perangkat komputer menurut fungsinya dan membedakan HDD dengan SSD.",
        "materi": [
            ("Sistem komputer dan alur data",
             "Komputer bekerja dengan pola **input → proses → output**, dan hasilnya dapat **disimpan**. "
             "Perangkat keras dikelompokkan menurut perannya dalam pola ini."),
            ("Perangkat input",
             "Perangkat input **memasukkan data** ke komputer.\n\n"
             "- Contoh: keyboard, mouse, scanner, webcam, mikrofon, pemindai barcode.\n"
             "- Scanner mengubah dokumen fisik menjadi data digital, jadi termasuk input."),
            ("Perangkat output",
             "Perangkat output **menampilkan atau mengeluarkan hasil** pengolahan.\n\n"
             "- Contoh: monitor, printer, speaker, proyektor.\n"
             "- Printer di kantor kelurahan mengeluarkan hasil dalam bentuk cetak, jadi termasuk output.\n"
             "- Layar sentuh (touchscreen) adalah contoh perangkat yang **input sekaligus output**: "
             "menerima sentuhan dan menampilkan gambar."),
            ("Perangkat penyimpanan",
             "Perangkat penyimpanan **menyimpan data dan program agar tidak hilang** walau komputer dimatikan.\n\n"
             "- **HDD (hard disk drive)**: memakai piringan magnetik yang berputar. Kapasitas besar dan "
             "harga per gigabyte lebih murah, tetapi umumnya lebih lambat.\n"
             "- **SSD (solid state drive)**: memakai memori flash tanpa bagian bergerak. Umumnya lebih cepat.\n"
             "- **Flash disk**: penyimpanan portabel yang mudah dibawa.\n"
             "- Sistem operasi dan aplikasi dimuat dari penyimpanan, sehingga penyimpanan yang lebih cepat "
             "membuat komputer menyala dan membuka aplikasi lebih singkat."),
            ("Contoh sehari-hari",
             "Pada kasir toko, pemindai barcode memasukkan data barang (**input**), layar menampilkan harga "
             "(**output**), dan SSD menyimpan data transaksi (**penyimpanan**)."),
        ],
        "pengayaan": [
            ("Perbandingan HDD dan SSD",
             "| Aspek | HDD | SSD |\n|---|---|---|\n"
             "| Cara kerja | Piringan magnetik berputar dan kepala baca/tulis | Memori flash, tanpa bagian bergerak |\n"
             "| Kecepatan | Lebih lambat | Umumnya jauh lebih cepat |\n"
             "| Harga per gigabyte | Lebih murah | Lebih mahal |\n"
             "| Ketahanan terhadap guncangan | Lebih rentan karena ada bagian bergerak | Lebih tahan |\n"
             "| Cocok untuk | Arsip berkapasitas besar | Sistem operasi dan aplikasi yang sering dibuka |\n\n"
             "Catatan: SSD punya beberapa jenis. SSD jenis NVMe umumnya lebih cepat daripada SSD jenis SATA."),
            ("Studi kasus: memilih penyimpanan untuk laboratorium sekolah",
             "Sebuah sekolah punya 20 komputer lama yang lambat dan ingin menyimpan arsip video pembelajaran "
             "dalam jumlah besar dengan anggaran terbatas.\n\n"
             "Pertimbangan: ganti HDD dengan **SSD kecil** untuk sistem operasi dan aplikasi agar komputer cepat "
             "menyala, lalu pakai **HDD berkapasitas besar** untuk arsip video karena harga per gigabyte lebih murah. "
             "Pembagian tugas ini memanfaatkan kelebihan masing-masing."),
        ],
        "penguatan": [
            ("Analogi: restoran",
             "Bayangkan komputer sebagai sebuah restoran.\n\n"
             "- **Input** = pelayan yang menerima pesanan (keyboard, mouse, scanner memasukkan data).\n"
             "- **Proses** = koki yang memasak.\n"
             "- **Output** = makanan yang dihidangkan ke meja (monitor, printer, speaker menampilkan hasil).\n"
             "- **Penyimpanan** = gudang dan lemari arsip tempat bahan dan catatan disimpan agar tidak hilang."),
            ("Cara cepat mengingat",
             "- Tanya: *apakah perangkat ini memasukkan data atau mengeluarkan hasil?*\n"
             "- Memasukkan data → **input**. Mengeluarkan hasil → **output**. Menyimpan → **penyimpanan**.\n"
             "- **HDD** = ada piringan berputar (seperti piringan hitam). **SSD** = tidak ada bagian bergerak, lebih cepat.\n"
             "- Layar sentuh itu dua-duanya: disentuh (input) dan menampilkan gambar (output)."),
        ],
    },
    2: {
        "judul": "Modul 2: Prosesor (CPU) dan Memori",
        "tujuan": "Menjelaskan cara kerja CPU dan membedakan jenis memori menurut kecepatan dan sifatnya.",
        "materi": [
            ("CPU",
             "CPU (central processing unit) adalah komponen yang **memproses instruksi** program, sering disebut "
             "\"otak\" komputer.\n\n"
             "- **ALU** (arithmetic logic unit) melakukan operasi aritmetika dan logika, misalnya membandingkan dua angka.\n"
             "- **Control Unit** mengoordinasikan jalannya instruksi.\n"
             "- **Register** adalah memori sangat kecil di dalam CPU."),
            ("Siklus instruksi CPU",
             "CPU menjalankan instruksi dalam tiga langkah berulang: **fetch** (mengambil instruksi), "
             "**decode** (menerjemahkan), lalu **execute** (mengerjakan)."),
            ("Kecepatan dan jumlah inti",
             "- Kecepatan clock CPU dinyatakan dalam **GHz** (gigahertz), yaitu jumlah siklus per detik.\n"
             "- **Inti (core)** adalah unit pemroses di dalam CPU. Lebih banyak inti membantu mengerjakan beberapa "
             "tugas berat sekaligus."),
            ("Memori dan sifatnya",
             "- **RAM**: memori kerja yang menampung program dan data yang sedang dipakai. Sifatnya **volatile**, "
             "isinya hilang saat komputer dimatikan.\n"
             "- **ROM**: menyimpan instruksi dasar (firmware) yang tersimpan tetap, **non-volatile**.\n"
             "- **Penyimpanan (SSD/HDD)**: tempat data permanen. File tugas yang harus tetap ada disimpan di sini.\n"
             "- RAM yang lebih besar membuat lebih banyak program dan data dapat berada di memori kerja sekaligus, "
             "sehingga komputer tidak mudah lambat saat banyak aplikasi dibuka."),
            ("Hierarki memori",
             "Urutan dari yang paling cepat ke paling lambat: **register → cache → RAM → penyimpanan (SSD/HDD)**.\n\n"
             "Semakin dekat ke CPU, memori semakin cepat tetapi semakin kecil kapasitasnya."),
        ],
        "pengayaan": [
            ("Arsitektur von Neumann",
             "Pada arsitektur von Neumann, **program dan data disimpan di memori yang sama**. CPU mengambil "
             "instruksi dari memori (fetch), menerjemahkannya (decode), lalu mengerjakannya (execute). "
             "Hampir semua komputer umum memakai prinsip ini. Karena CPU harus sering menunggu memori, "
             "ada cache dan register untuk mempercepat akses."),
            ("Studi kasus: memilih spesifikasi komputer",
             "Siswa jurusan multimedia ingin mengedit video beresolusi tinggi. Pilihan A: CPU 2 inti 2,5 GHz dan RAM 4 GB. "
             "Pilihan B: CPU 8 inti 3,5 GHz dan RAM 16 GB.\n\n"
             "Pengeditan video membutuhkan banyak pemrosesan dan data besar di memori kerja, sehingga pilihan B "
             "lebih sesuai. Untuk kebutuhan ringan seperti mengetik dokumen, pilihan A sudah cukup. "
             "Jadi spesifikasi dipilih sesuai kebutuhan, dan angka GHz bukan satu-satunya penentu kinerja."),
        ],
        "penguatan": [
            ("Analogi: dapur",
             "Bayangkan komputer sebagai dapur.\n\n"
             "- **CPU** = koki yang mengerjakan resep (instruksi).\n"
             "- **RAM** = meja kerja: bahan yang sedang dipakai ditaruh di sini. Kalau meja kecil, koki kewalahan "
             "saat memasak banyak menu. Setelah dapur ditutup (komputer mati), meja dibersihkan (data RAM hilang).\n"
             "- **SSD/HDD** = lemari arsip dan gudang: resep dan bahan disimpan permanen.\n"
             "- **Register dan cache** = tempat bahan di dekat tangan koki, sangat cepat tetapi muat sedikit."),
            ("Cara cepat mengingat",
             "- CPU memproses, RAM menampung sementara, SSD/HDD menyimpan tetap.\n"
             "- Urutan siklus CPU: **F**etch, **D**ecode, **E**xecute (ambil, terjemahkan, kerjakan).\n"
             "- **RAM** hilang saat mati (volatile). **ROM** tetap ada (menyimpan instruksi dasar).\n"
             "- ALU = menghitung dan membandingkan. Control Unit = mengatur jalannya instruksi."),
        ],
    },
    3: {
        "judul": "Modul 3: Cara Kerja Sistem Komputer",
        "tujuan": "Menjelaskan unsur sistem komputer, peran sistem operasi, dan proses saat komputer dinyalakan.",
        "materi": [
            ("Unsur sistem komputer",
             "- **Hardware** (perangkat keras): komponen yang dapat disentuh.\n"
             "- **Software** (perangkat lunak): sistem operasi dan aplikasi.\n"
             "- **Brainware**: manusia yang mengoperasikan komputer.\n"
             "- **Firmware**: program tetap yang tertanam pada perangkat keras, misalnya untuk memulai komputer."),
            ("Alur kerja komputer",
             "Data masuk lewat **input**, diproses oleh **CPU dan RAM**, hasilnya ditampilkan lewat **output**, "
             "dan menjadi permanen setelah **ditulis ke penyimpanan**.\n\n"
             "Contoh: siswa mengetik surat. Keyboard (input) memasukkan huruf, CPU dan RAM memproses, "
             "monitor (output) menampilkan, dan surat baru tersimpan permanen di SSD saat tombol simpan ditekan."),
            ("Sistem operasi dan aplikasi",
             "- **Sistem operasi** (Windows, Linux, Android) adalah perantara antara pengguna dan aplikasi dengan "
             "perangkat keras. Ia mengelola perangkat keras dan menyediakannya bagi aplikasi.\n"
             "- **Aplikasi** (misalnya Microsoft Word dan peramban web) berjalan di atas sistem operasi.\n"
             "- **Driver** adalah program yang membuat sistem operasi dapat mengenali dan mengendalikan perangkat, "
             "misalnya printer baru."),
            ("Proses saat komputer dinyalakan",
             "1. Tombol power ditekan.\n"
             "2. **Firmware** berjalan lebih dulu dan menguji perangkat (POST).\n"
             "3. Sistem operasi **dimuat dari penyimpanan ke RAM**.\n"
             "4. Komputer siap dipakai.\n\n"
             "Firmware diperlukan karena saat baru menyala RAM kosong, sehingga CPU butuh program awal yang "
             "tersimpan tetap untuk menyiapkan perangkat dan memuat sistem operasi."),
        ],
        "pengayaan": [
            ("Mengapa data yang belum disimpan bisa hilang?",
             "Saat mengetik, isi dokumen berada di **RAM** yang bersifat volatile. Jika listrik padam sebelum "
             "tombol simpan ditekan, isi RAM hilang karena belum ditulis ke SSD atau HDD. "
             "Karena itu menyimpan berkas secara berkala adalah kebiasaan penting."),
            ("Studi kasus: komputer tidak mau menyala",
             "Gunakan urutan proses menyala untuk menelusuri masalah:\n\n"
             "- Tidak ada tanda kehidupan sama sekali: periksa sumber daya listrik dan tombol power.\n"
             "- Perangkat menyala tetapi sistem operasi tidak muncul: kemungkinan masalah pada penyimpanan "
             "atau sistem operasinya, karena tahap pemuatan ke RAM tidak berhasil.\n\n"
             "Dengan memahami urutan firmware → pemuatan sistem operasi → siap, kerusakan dapat dipersempit "
             "ke tahap yang bermasalah."),
        ],
        "penguatan": [
            ("Analogi: membuka toko di pagi hari",
             "- **Firmware** = pemilik toko yang lebih dulu membuka kunci dan memeriksa lampu serta kasir (menguji perangkat).\n"
             "- **Sistem operasi** = manajer toko yang kemudian mengatur pegawai dan peralatan. Manajer \"dipanggil\" ke "
             "ruang kerja (RAM) dari kantor arsip (penyimpanan).\n"
             "- **Aplikasi** = pegawai dengan tugas tertentu, bekerja di bawah arahan manajer.\n"
             "- **Driver** = buku petunjuk alat baru, supaya manajer tahu cara memakainya."),
            ("Cara cepat mengingat",
             "- Alur kerja: **Input → Proses → Output**, lalu **simpan** agar permanen.\n"
             "- Tiga unsur sistem komputer: hardware, software, brainware.\n"
             "- Urutan menyala: **power → firmware menguji perangkat → sistem operasi dimuat ke RAM → siap**.\n"
             "- Perangkat baru tidak dikenali? Pasang **driver**-nya."),
        ],
    },
}

# Ringkasan inti per subtopik, dipakai pada rekomendasi "latihan tambahan" (kemampuan sedang).
RINGKASAN_SUBTOPIK = {
    "Input dan output": [
        "Input memasukkan data (keyboard, scanner, webcam, mikrofon, pemindai barcode); output menampilkan hasil (monitor, printer, speaker, proyektor).",
        "Layar sentuh adalah contoh perangkat yang input sekaligus output.",
        "Untuk mengklasifikasikan perangkat, tanyakan: apakah ia memasukkan data atau mengeluarkan hasil?",
    ],
    "Penyimpanan": [
        "Penyimpanan menyimpan data dan program agar tetap ada walau komputer dimatikan.",
        "HDD memakai piringan magnetik berputar, kapasitas besar dan lebih murah per gigabyte; SSD memakai memori flash tanpa bagian bergerak, umumnya lebih cepat.",
        "Sistem operasi dan aplikasi dimuat dari penyimpanan, jadi penyimpanan lebih cepat mempercepat penyalaan dan pembukaan aplikasi.",
    ],
    "CPU": [
        "CPU memproses instruksi lewat siklus fetch, decode, execute.",
        "ALU melakukan operasi aritmetika dan logika; Control Unit mengoordinasikan jalannya instruksi.",
        "Kecepatan clock dinyatakan dalam GHz; jumlah inti yang banyak membantu pekerjaan berat.",
    ],
    "Memori": [
        "RAM adalah memori kerja yang volatile (hilang saat komputer mati); ROM menyimpan instruksi dasar secara tetap.",
        "Hierarki dari tercepat: register, cache, RAM, penyimpanan. Dekat CPU berarti cepat tetapi kapasitas kecil.",
        "File yang harus tetap ada disimpan di SSD atau hard disk, bukan di RAM.",
    ],
    "Unsur dan alur kerja sistem komputer": [
        "Unsur sistem komputer: hardware, software, dan brainware (pengguna).",
        "Alur kerja: input, proses, output, lalu data menjadi permanen setelah ditulis ke penyimpanan.",
        "Windows, Linux, dan Android adalah sistem operasi; Word dan peramban web adalah aplikasi.",
    ],
    "Sistem operasi dan proses booting": [
        "Sistem operasi menjadi perantara antara pengguna dan aplikasi dengan perangkat keras.",
        "Urutan menyala: tekan power, firmware menguji perangkat (POST), sistem operasi dimuat ke RAM, komputer siap.",
        "Driver membuat sistem operasi dapat mengenali dan mengendalikan perangkat seperti printer.",
    ],
}
