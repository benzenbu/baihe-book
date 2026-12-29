# Pustaka Baihe

Katalog statis novel GL 52shuku untuk GitHub Pages.

Situs terbit di [https://benzenbu.github.io/baihe-book/](https://benzenbu.github.io/baihe-book/).

## Isi

- Beranda dengan 28 kelompok dan 140 rak tematik
- Rak Istimewa: JJWXC GL, koleksi terpisah 23.181 novel
- Galeri seluruh 10.205 novel unik
- Etalase penulis
- Cari novel mirip
- Sinopsis Indonesia panjang, dimuat saat buku dibuka

## Bangun ulang

```bash
python3 scripts/build.py
```

Data sumber terkompresi ada di `source/`. Jangan unggah berkas mentah dari folder unggahan.

## Halaman

GitHub Pages menyajikan berkas di akar repositori. Workflow `.github/workflows/pages.yml` menerbitkan ulang setiap dorongan ke `main`.
