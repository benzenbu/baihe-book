"""Aturan rak genre Rak Istimewa JJWXC.

Setiap rak: (slug, nama, deskripsi, tag, kategori, asal, era).
Urutan PRIORITAS menentukan rak mana yang dipilih lebih dulu bila sebuah novel
punya beberapa tag. Tag genre yang khas didahulukan; tag suasana umum
(Cinta yang setia, Drama serius, Ringan, Cerita manis, dll.) tidak dipakai
sebagai penentu rak.
"""

BAGIAN = [
    ("lintas-dunia-waktu", "Lintas Dunia, Waktu & Sistem",
     "Sistem, dunia tanpa batas, transmigrasi ke dalam novel, terlahir kembali, dan lintas waktu."),
    ("panggung-kampus-kota", "Panggung, Kampus & Kota",
     "Dunia hiburan, kehidupan sekolah, olahraga dan e-sport, serta dunia kerja."),
    ("istana-sejarah", "Istana, Bangsawan & Sejarah",
     "Istana dan kerajaan, keluarga bangsawan, era Republik, dan karya derivatif."),
    ("fantasi-masa-depan", "Fantasi, Kultivasi & Masa Depan",
     "Fiksi ilmiah, xianxia dan kultivasi, persilatan, dunia lain, dan fantasi Timur."),
    ("misteri-bencana", "Misteri, Horor & Kiamat",
     "Kiamat dan pascakehancuran, horor dan supranatural, serta misteri dan detektif."),
    ("kehidupan-hubungan", "Kehidupan Hangat & Hubungan",
     "ABO, bertani, kuliner, serta kisah hubungan seperti mantan kembali dan musuh jadi kekasih."),
    ("romansa", "Romansa Menurut Latar",
     "Novel yang hanya bertag suasana umum, dikelompokkan menurut latarnya."),
]

# slug, nama, deskripsi, tag, kategori, asal, era-cadangan
RAK = {
    "sistem": ("Sistem", "Tokoh yang terikat pada sistem dan menjalankan misi.", ["Sistem"], [], [], []),
    "dunia-tanpa-batas": ("Dunia Tanpa Batas & Gim", "Dunia tanpa batas, dunia gim, dan permainan maut.", ["Dunia tanpa batas", "Gim & gim daring", "Holografik", "NPC", "kartu", "Undian & gacha"], ["Gim"], [], []),
    "transmigrasi-novel": ("Transmigrasi ke dalam Novel", "Masuk ke dalam novel atau berpindah cepat antarcerita.", ["Transmigrasi ke dalam novel", "Transmigrasi cepat", "Transmigrasi ke dalam komik"], [], [], []),
    "terlahir-kembali": ("Terlahir Kembali", "Terlahir kembali dan kesempatan untuk menjalani hidup kedua.", ["Terlahir kembali", "Kehidupan lalu dan sekarang", "Reinkarnasi"], [], [], []),
    "melintasi-ruang-waktu": ("Melintasi Ruang & Waktu", "Melintasi ruang dan waktu menuju zaman lain.", ["Melintasi ruang dan waktu", "Dari zaman kuno ke masa kini", "Jodoh lintas zaman", "Transmigrasi bersama", "Lintas dimensi", "Masuk ke era Qing", "Tang Chuan", "Dinasti Han", "Memuat ulang waktu"], [], [], []),

    "dunia-hiburan": ("Dunia Hiburan", "Artis, selebritas, dan kehidupan di dunia hiburan.", ["Dunia hiburan", "Acara varietas", "Selebritas internet", "Siaran langsung", "Dunia hiburan Amerika", "Pengisi suara daring"], [], [], []),
    "kehidupan-sekolah": ("Kehidupan Sekolah & Kampus", "Kisah cinta di sekolah dan kampus.", ["Kehidupan sekolah", "Juara kelas", "Romansa berseragam", "Guru privat"], [], [], []),
    "olahraga-esport": ("Olahraga & E-sport", "Olahraga, kompetisi, dan e-sport.", ["Olahraga & kompetisi", "E-sports"], [], [], []),
    "dunia-kerja-bisnis": ("Dunia Kerja & Bisnis", "Dunia kerja, para profesional, dan persaingan bisnis.", ["Dunia kerja", "Profesional elite", "Persaingan bisnis", "CEO", "Dunia mode", "Merintis usaha", "Mengelola usaha"], [], [], []),

    "istana-kerajaan": ("Istana & Kerajaan", "Istana, bangsawan, dan perebutan kekuasaan.", ["Istana dan bangsawan", "Politik istana", "Intrik istana", "Intrik kekuasaan", "Dunia yang dipimpin perempuan"], [], [], []),
    "keluarga-bangsawan": ("Keluarga Bangsawan & Intrik Keluarga", "Keluarga besar, intrik keluarga, dan kehidupan rakyat biasa.", ["Intrik keluarga", "Putri asli dan putri palsu", "Kehidupan rakyat biasa", "Ujian kekaisaran"], [], [], []),
    "era-republik": ("Era Republik & Kisah Era Lampau", "Era Republik Tiongkok, kota lama, dan kisah era lampau.", ["Era Republik Tiongkok", "Kisah era lampau", "Nuansa Hong Kong", "Hong Kong & Taiwan", "Semangat zaman baru"], [], [], []),
    "derivatif": ("Karya Derivatif & Dunia Fandom", "Karya derivatif dari novel, anime, gim, dan fandom lain.", [], ["Derivatif timur", "Derivatif barat", "Derivatif klasik", "Derivatif lainnya"], ["Derivatif"], []),

    "fiksi-ilmiah-antariksa": ("Fiksi Ilmiah & Antariksa", "Fiksi ilmiah, perjalanan antariksa, meka, dan dunia masa depan.", ["Fiksi ilmiah", "antar bintang", "mekanisme", "Cyberpunk", "Masa depan fiktif", "Bangsa serangga"], ["Fiksi ilmiah"], [], []),
    "xianxia-kultivasi": ("Xianxia & Kultivasi", "Xianxia, kultivasi, sekte, dan dunia para dewa.", ["Xianxia & kultivasi", "Era purba mitologis", "pendewaan"], ["Xianxia"], [], []),
    "persilatan-jianghu": ("Persilatan & Jianghu", "Dunia persilatan, para pendekar, dan Jianghu.", ["Dunia persilatan (Jianghu)", "Silat"], ["Silat"], [], []),
    "dunia-lain-sihir": ("Dunia Lain, Sihir & Fantasi Barat", "Benua dunia lain, sihir, fantasi Barat, dan makhluk malam.", ["Benua dunia lain", "Fantasi Barat", "Fantasi sihir", "Fantasi epik", "Ksatria dan pedang", "Romansa Barat", "Abad Pertengahan", "steampunk", "Vampir", "Pahlawan super", "pengendalian binatang", "Pemanggilan", "Gadis penyihir", "Pahlawan Raja Iblis"], [], [], []),
    "fantasi-timur-legenda": ("Fantasi Timur & Legenda", "Fantasi Timur, mitos, legenda, dan ruang fantasi.", ["Fantasi timur", "Fantasi kuno", "Mitos & legenda", "Liaozhai", "Fantasi gaya nasional", "Ruang fantasi"], ["Legenda", "Fantasi", "Dongeng"], [], []),

    "kiamat-pascakehancuran": ("Kiamat & Pascakehancuran", "Kiamat, dunia pascakehancuran, dan perjuangan bertahan hidup.", ["Kiamat", "Dunia pascakehancuran", "alien mayat hidup", "Menimbun persediaan", "Bertahan hidup"], [], [], []),
    "horor-supranatural": ("Horor & Supranatural", "Horor, hantu, makhluk gaib, dan kejadian supranatural.", ["Horor", "Horor berbasis aturan", "Supranatural", "Metafisika", "Anekdot perkotaan", "Cthulhu", "Kisah & legenda aneh", "Kisah aneh", "Kembalinya energi spiritual"], ["Horor"], [], []),
    "misteri-detektif": ("Misteri & Detektif", "Misteri, kasus, dan penyelidikan detektif.", ["Misteri & detektif", "Detektif Conan", "Alur rumit"], ["Misteri"], [], []),

    "abo": ("ABO", "Dunia ABO dengan dinamika Alpha, Beta, dan Omega.", ["ABO", "Sentinel & Guide"], [], [], []),
    "bertani-membangun": ("Bertani & Membangun Hidup", "Bertani, membangun kehidupan, dan suasana desa.", ["Bertani & membangun hidup", "Kehidupan pedesaan", "Desa", "Membuka lahan baru", "Pembangunan infrastruktur", "Tangkap gunung dan laut", "Masyarakat primitif"], [], [], []),
    "kuliner": ("Kuliner & Memasak", "Kuliner, memasak, dan para pecinta makanan.", ["Kuliner", "Pecinta kuliner"], [], [], []),
    "mengasuh-anak-hewan": ("Mengasuh Anak & Hewan Peliharaan", "Mengasuh anak dan hewan peliharaan yang menggemaskan.", ["Memiliki anak", "Anak lucu", "Hewan peliharaan lucu"], [], [], []),
    "pernikahan-kontrak": ("Pernikahan Kontrak & Nikah Dulu", "Pernikahan kontrak dan kisah nikah dulu, cinta kemudian.", ["Kontrak cinta", "Nikah dulu, cinta kemudian", "Pernikahan & asmara"], [], [], []),
    "mantan-kembali": ("Mantan Kembali & Penyesalan", "Mantan yang kembali dan penyesalan yang mengejar cinta.", ["Balikan setelah putus", "Menyesal dan mengejar cinta kembali", "Krisis tujuh tahun"], [], [], []),
    "balas-dendam": ("Balas Dendam & Bangkit Kembali", "Balas dendam dan bangkit untuk membalik keadaan.", ["Balas dendam kepada penjahat", "Bangkit dan membalik keadaan"], [], [], []),
    "teman-masa-kecil": ("Teman Masa Kecil", "Sahabat sejak kecil yang tumbuh menjadi cinta.", ["Teman masa kecil"], [], [], []),
    "musuh-jadi-kekasih": ("Musuh yang Jadi Kekasih", "Musuh dan rival yang akhirnya saling jatuh cinta.", ["Musuh yang jadi kekasih", "Cinta dan benci"], [], [], []),
    "menyamarkan-identitas": ("Menyamar & Identitas Tersembunyi", "Menyamar, identitas tersembunyi, tukar jiwa, dan amnesia.", ["Menyamar jadi pria", "Menyamar", "Identitas rahasia", "Tukar jiwa", "Bertukar gender", "Bertukar kehidupan", "Amnesia", "Kepribadian ganda"], [], [], []),

    "romansa-modern": ("Romansa Modern Sehari-hari", "Romansa modern tanpa genre khusus, bertema suasana dan kehidupan sehari-hari.", [], [], [], ["Modern"]),
    "romansa-sejarah": ("Romansa Sejarah Fiktif", "Romansa berlatar sejarah fiktif tanpa genre khusus.", [], [], [], ["Sejarah fiktif"]),
    "romansa-kuno": ("Romansa Kuno", "Romansa berlatar kuno tanpa genre khusus.", [], [], [], ["Kuno"]),
    "fantasi-umum": ("Fantasi & Masa Depan Lainnya", "Kisah fantasi dan masa depan yang tidak masuk rak genre lain.", [], [], [], ["Fantasi & masa depan"]),
}

ANGGOTA = {
    "lintas-dunia-waktu": ["sistem", "dunia-tanpa-batas", "transmigrasi-novel", "terlahir-kembali", "melintasi-ruang-waktu"],
    "panggung-kampus-kota": ["dunia-hiburan", "kehidupan-sekolah", "olahraga-esport", "dunia-kerja-bisnis"],
    "istana-sejarah": ["istana-kerajaan", "keluarga-bangsawan", "era-republik", "derivatif"],
    "fantasi-masa-depan": ["fiksi-ilmiah-antariksa", "xianxia-kultivasi", "persilatan-jianghu", "dunia-lain-sihir", "fantasi-timur-legenda"],
    "misteri-bencana": ["kiamat-pascakehancuran", "horor-supranatural", "misteri-detektif"],
    "kehidupan-hubungan": ["abo", "bertani-membangun", "kuliner", "mengasuh-anak-hewan", "pernikahan-kontrak", "mantan-kembali", "balas-dendam", "teman-masa-kecil", "musuh-jadi-kekasih", "menyamarkan-identitas"],
    "romansa": ["romansa-modern", "romansa-sejarah", "romansa-kuno", "fantasi-umum"],
}

PRIORITAS = [
    "abo", "kiamat-pascakehancuran", "bertani-membangun", "kuliner",
    "xianxia-kultivasi", "persilatan-jianghu", "dunia-hiburan", "kehidupan-sekolah",
    "olahraga-esport", "istana-kerajaan", "horor-supranatural", "misteri-detektif",
    "fiksi-ilmiah-antariksa", "sistem", "dunia-tanpa-batas", "dunia-lain-sihir",
    "transmigrasi-novel", "terlahir-kembali", "melintasi-ruang-waktu",
    "dunia-kerja-bisnis", "keluarga-bangsawan", "era-republik", "mengasuh-anak-hewan",
    "pernikahan-kontrak", "mantan-kembali", "balas-dendam", "teman-masa-kecil",
    "musuh-jadi-kekasih", "menyamarkan-identitas", "fantasi-timur-legenda", "derivatif",
]

CADANGAN_ERA = {
    "Modern": "romansa-modern",
    "Sejarah fiktif": "romansa-sejarah",
    "Kuno": "romansa-kuno",
    "Fantasi & masa depan": "fantasi-umum",
}


def pilih_rak(tags, kategori: str, asal: str, era: str) -> str:
    tagset = set(tags or [])
    for slug in PRIORITAS:
        if tagset & set(RAK[slug][2]):
            return slug
    for slug in PRIORITAS:
        nama, desk, tags, cats, oris, eras = RAK[slug]
        if (kategori and kategori in cats) or (asal and asal in oris):
            return slug
    return CADANGAN_ERA.get(era, "romansa-modern")
