#!/usr/bin/env python3
"""Bangun Rak Istimewa JJWXC GL sebagai koleksi terpisah dari katalog 52shuku."""

from __future__ import annotations

import gzip
import html
import json
import shutil
from collections import defaultdict

from genre_istimewa import ANGGOTA, BAGIAN, RAK, pilih_rak
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source" / "jjwxc_gl_special_shelf.json.gz"
DETAIL_EMBER = 40
CARI_EMBER = 1200
MUSIM_BATAS = 1000

ERA_RAK = [
    ("modern", "Modern", "Rak Modern", "Novel GL JJWXC berlatar modern"),
    ("sejarah-fiktif", "Sejarah fiktif", "Rak Sejarah Fiktif", "Novel GL JJWXC berlatar sejarah fiktif"),
    ("fantasi-masa-depan", "Fantasi & masa depan", "Rak Fantasi & Masa Depan", "Novel GL JJWXC berlatar fantasi dan masa depan"),
    ("kuno", "Kuno", "Rak Kuno", "Novel GL JJWXC berlatar kuno"),
    ("lainnya", "Tidak ditentukan", "Rak Lainnya", "Novel GL JJWXC tanpa era"),
]

SUDUT = {
    "不明视角": "Sudut pandang tidak tercatat",
    "双视角视角": "Dua sudut pandang",
    "": "Sudut pandang tidak tercatat",
}

ERA_KE_SLUG = {
    "Modern": "modern",
    "Kuno": "kuno",
    "Sejarah fiktif": "sejarah-fiktif",
    "Fantasi & masa depan": "fantasi-masa-depan",
    "Tidak ditentukan": "lainnya",
    "": "lainnya",
}


def baca_json(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as fh:
        return json.load(fh)


def tulis_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))


def tulis_teks(path: Path, teks: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(teks, encoding="utf-8")


def angka(n: int) -> str:
    return f"{int(n):,}".replace(",", ".")


def sudut_tampil(nilai: str) -> str:
    teks = (nilai or "").strip()
    return SUDUT.get(teks, teks or "Sudut pandang tidak tercatat")


def kunci_ganda(novel: dict) -> tuple[str, str]:
    return ((novel.get("title_zh") or "").strip(), (novel.get("author") or "").strip())


def popularitas(novel: dict) -> tuple:
    return (-int(novel.get("score") or 0), -int(novel.get("favorites") or 0), str(novel.get("novel_id") or ""))


def slug_era(novel: dict) -> str:
    era_id = (novel.get("era_id") or "").strip()
    era = (novel.get("era") or "").strip()
    if not era or era_id in ("", "Tidak ditentukan", "?"):
        return "lainnya"
    return ERA_KE_SLUG.get(era_id, "lainnya")


def kartu(novel: dict, ember: int, rak: str) -> dict:
    return {
        "i": str(novel["novel_id"]),
        "z": (novel.get("title_zh") or "").strip(),
        "t": (novel.get("title_id") or "").strip(),
        "a": (novel.get("author") or "").strip(),
        "au": novel.get("author_url") or "",
        "u": novel.get("url") or "",
        "p": int(novel.get("page_estimate") or 0),
        "w": int(novel.get("word_count") or 0),
        "c": int(novel.get("chapter_count") or 0),
        "s": novel.get("status") or "",
        "e": novel.get("era_id") or "Tidak ditentukan",
        "v": sudut_tampil(novel.get("viewpoint_id") or ""),
        "g": novel.get("tags_id") or [],
        "f": int(novel.get("favorites") or 0),
        "sc": int(novel.get("score") or 0),
        "cv": novel.get("cover_url") or "",
        "r": rak,
        "d": ember,
        "fav": bool(novel.get("is_favorite_author")),
    }


def detail(novel: dict) -> dict:
    missing = bool(novel.get("synopsis_missing_on_source"))
    syn_id = (novel.get("synopsis_id") or "").strip()
    if missing or str(novel.get("novel_id")) == "3255375":
        syn_id = "Penulis tidak mencantumkan sinopsis di JJWXC"
        missing = True
    return {
        "i": str(novel["novel_id"]),
        "z": (novel.get("title_zh") or "").strip(),
        "t": (novel.get("title_id") or "").strip(),
        "a": (novel.get("author") or "").strip(),
        "au": novel.get("author_url") or "",
        "u": novel.get("url") or "",
        "p": int(novel.get("page_estimate") or 0),
        "w": int(novel.get("word_count") or 0),
        "c": int(novel.get("chapter_count") or 0),
        "s": novel.get("status") or "",
        "e": novel.get("era_id") or "Tidak ditentukan",
        "v": sudut_tampil(novel.get("viewpoint_id") or ""),
        "g": novel.get("tags_id") or [],
        "f": int(novel.get("favorites") or 0),
        "cv": novel.get("cover_url") or "",
        "si": syn_id,
        "sz": (novel.get("synopsis_zh") or "").strip(),
        "sm": missing,
    }


def nav(aktif: str, root: str) -> str:
    items = [
        ("index.html", "Beranda", "beranda"),
        ("istimewa.html", "Rak Istimewa", "istimewa"),
        ("galeri.html", "Galeri", "galeri"),
        ("penulis.html", "Penulis", "penulis"),
        ("mirip.html", "Cari Mirip", "mirip"),
    ]
    tautan = []
    for href, label, key in items:
        cur = ' aria-current="page"' if key == aktif else ""
        tautan.append(f'<a href="{root}/{href}"{cur}>{label}</a>')
    return "\n        ".join(tautan)


def kaki() -> str:
    return """<footer class="kaki">
    <div class="kaki-dalam">
      <div class="kaki-kisi">
        <section>
          <h2>Tentang Pustaka</h2>
          <p>Pustaka Baihe adalah katalog baca yang rapi untuk 10.205 novel GL dari 52shuku, dengan rak tematik dan sinopsis Indonesia yang panjang. Rak Istimewa JJWXC GL berdiri terpisah.</p>
          <span class="kaki-bahasa">🌐 Bahasa Indonesia</span>
        </section>
        <section>
          <h2>Situs Kita</h2>
          <ul>
            <li><a href="https://benzenbu.github.io/baihe-book/">Pustaka Baihe</a></li>
            <li><a href="https://benzenbu.github.io/baihe-arsip/">Arsip Baihe</a></li>
            <li><a href="https://benzenbu.github.io/baihe-bingo/">Baihe Bingo</a></li>
            <li><a href="https://www.52shuku.net/gl/">52shuku.net (GL)</a></li>
          </ul>
        </section>
      </div>
      <div class="kaki-bawah">
        <p>© 2026 Pustaka Baihe · Arsip Pribadi (noindex, nofollow)</p>
        <a href="#atas">Kembali ke Atas ↑</a>
      </div>
    </div>
  </footer>"""


def kerangka(*, title: str, aktif: str, root: str, body: str, extra_head: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="id" data-root="{root}">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex, nofollow">
  <title>{html.escape(title)}</title>
  <link rel="icon" href="{root}/assets/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{root}/assets/pustaka.css">
  {extra_head}
</head>
<body id="atas">
  <a class="lewati" href="#isi">Lewati ke isi</a>
  <header class="bilah">
    <a class="merek" href="{root}/index.html">
      <span class="merek-tanda">Bh</span>
      <span class="merek-teks"><b>Pustaka Baihe</b><span>Katalog novel GL</span></span>
    </a>
    <nav class="nav" aria-label="Navigasi utama">
        {nav(aktif, root)}
    </nav>
  </header>
  <main id="isi" class="bungkus">
    {body}
  </main>
  {kaki()}
  <script src="{root}/assets/inti.js"></script>
  <script src="{root}/assets/istimewa.js"></script>
</body>
</html>
"""


def saring_html(placeholder: str, tambahan: str = "") -> str:
    return f"""
    <section class="alat saring">
      <div class="saring-baris">
        <input class="tumbuh" id="cari" type="search" placeholder="{html.escape(placeholder)}" aria-label="Cari novel JJWXC">
      </div>
      <div class="saring-baris">
        <label for="saring-halaman">Ketebalan</label>
        <select id="saring-halaman"></select>
      </div>{(chr(10) + tambahan) if tambahan else ""}
      <p class="hasil-info" id="hasil-info"></p>
    </section>
"""


def rak_tertutup(slug: str, nama: str, jumlah: int, desk: str, extra: str = "", berkas: str = "") -> str:
    data_berkas = f' data-berkas="{html.escape(berkas)}"' if berkas else ""
    return f"""
      <section class="bagian rak-jj" id="rak-{html.escape(slug)}" data-rak="{html.escape(slug)}"{data_berkas}>
        <button type="button" class="bagian-kepala" aria-expanded="false">
          <span class="bagian-nomor">JJ</span>
          <span><h2>{html.escape(nama)}</h2><p>{html.escape(desk)} · {angka(jumlah)} novel</p></span>
          <span class="bagian-panah" aria-hidden="true">+</span>
        </button>
        <div class="bagian-isi">
          {extra}
          <p class="hasil-info rak-info" id="info-{html.escape(slug)}"></p>
          <div class="kisi-buku" id="kisi-{html.escape(slug)}"></div>
          <div class="sentinel" id="sentinel-{html.escape(slug)}" aria-hidden="true"></div>
        </div>
      </section>"""


def baris_musim(musim: list[dict], prefix: str) -> str:
    tautan = []
    for item in musim:
        tautan.append(
            '<a class="musim-baris" href="{href}" aria-label="{label}">'
            '<b>Musim {nomor}</b>'
            '<span class="musim-peringkat">Peringkat {awal}–{akhir}</span>'
            '<em>{count} novel</em></a>'.format(
                href=html.escape(f"{prefix}{item['slug']}.html"),
                label=html.escape(f"{item['nama']}, {angka(item['n'])} novel, peringkat {angka(item['awal'])}–{angka(item['akhir'])}"),
                nomor=item["nomor"],
                awal=angka(item["awal"]),
                akhir=angka(item["akhir"]),
                count=angka(item["n"]),
            )
        )
    return '<div class="musim-daftar">' + "".join(tautan) + "</div>"


def rak_musim_tautan(slug: str, nama: str, jumlah: int, desk: str, musim: list[dict], prefix: str) -> str:
    return f"""
      <section class="bagian rak-jj rak-musim-pintu" id="rak-{html.escape(slug)}" data-rak="{html.escape(slug)}" data-musim="1">
        <button type="button" class="bagian-kepala" aria-expanded="false">
          <span class="bagian-nomor">JJ</span>
          <span><h2>{html.escape(nama)}</h2><p>{html.escape(desk)}<span class="rak-jj-jumlah">{angka(jumlah)} novel · {len(musim)} musim</span></p></span>
          <span class="bagian-panah" aria-hidden="true">+</span>
        </button>
        <div class="bagian-isi">
          {baris_musim(musim, prefix)}
        </div>
      </section>"""


def pecah_musim(slug: str, nama: str, isi: list[dict]) -> list[dict]:
    """Bagi rata novel (sudah urut dari yang terpopuler) ke ceil(n/1000) musim."""
    n = len(isi)
    if not n:
        return []
    jumlah_musim = (n + MUSIM_BATAS - 1) // MUSIM_BATAS
    dasar, sisa = divmod(n, jumlah_musim)
    musim = []
    awal = 0
    for i in range(jumlah_musim):
        ukuran = dasar + (1 if i < sisa else 0)
        potong = isi[awal : awal + ukuran]
        nomor = i + 1
        musim.append({
            "slug": f"{slug}-musim-{nomor}",
            "nama": f"{nama} · Musim {nomor}",
            "n": len(potong),
            "buku": potong,
            "induk": slug,
            "nomor": nomor,
            "awal": awal + 1,
            "akhir": awal + ukuran,
        })
        awal += ukuran
    return musim


TAG_CHIP = 15


def tulis_indeks_tag(data_dir: Path) -> dict:
    """Indeks ringkas untuk saringan tag dan urutan di halaman utama Rak Istimewa.

    Baris buku: [id, judul_zh, judul_id, penulis, [indeks tag], favorit, skor,
    halaman, indeks rak/musim, ember detail, sampul, status].
    Urutan baris sama dengan urutan bawaan (skor, lalu favorit).
    """
    from collections import Counter

    buku = []
    rak_urut: list[str] = []
    for berkas in sorted((data_dir / "rak").glob("*.json")):
        with berkas.open("r", encoding="utf-8") as fh:
            isi = json.load(fh)
        for b in isi.get("buku") or []:
            buku.append(b)
            if b.get("r") and b["r"] not in rak_urut:
                rak_urut.append(b["r"])
    buku.sort(key=lambda b: (-int(b.get("sc") or 0), -int(b.get("f") or 0), str(b.get("i") or "")))

    hitung: Counter = Counter()
    for b in buku:
        for t in set(b.get("g") or []):
            if t:
                hitung[t] += 1
    tag_urut = sorted(hitung, key=lambda t: (-hitung[t], t))
    tag_idx = {t: i for i, t in enumerate(tag_urut)}
    rak_idx = {r: i for i, r in enumerate(rak_urut)}

    baris = []
    for b in buku:
        baris.append([
            str(b.get("i") or ""),
            b.get("z") or "",
            b.get("t") or "",
            b.get("a") or "",
            [tag_idx[t] for t in dict.fromkeys(b.get("g") or []) if t],
            int(b.get("f") or 0),
            int(b.get("sc") or 0),
            int(b.get("p") or 0),
            rak_idx.get(b.get("r") or "", -1),
            int(b.get("d") or 0),
            b.get("cv") or "",
            b.get("s") or "",
        ])
    indeks = {
        "n": len(baris),
        "tag": tag_urut,
        "jumlah": [hitung[t] for t in tag_urut],
        "rak": rak_urut,
        "buku": baris,
    }
    tulis_json(data_dir / "tag-indeks.json", indeks)
    return {"tag": tag_urut, "jumlah": [hitung[t] for t in tag_urut], "n": len(baris)}


def tag_html(info: dict) -> str:
    tag = info.get("tag") or []
    jumlah = info.get("jumlah") or []
    chip = []
    for t, n in list(zip(tag, jumlah))[:TAG_CHIP]:
        chip.append(
            f'<button type="button" class="chip tag-chip" data-tag="{html.escape(t)}" aria-pressed="false">'
            f'{html.escape(t)} <span class="tag-jumlah">{angka(n)}</span></button>'
        )
    opsi = ['<option value="">Semua tag</option>']
    for t, n in zip(tag, jumlah):
        opsi.append(f'<option value="{html.escape(t)}">{html.escape(t)} ({angka(n)})</option>')
    return f"""      <div class="saring-tag" id="saring-tag">
        <p class="saring-judul">Tag populer</p>
        <div class="chip-baris tag-chip-baris" id="tag-chip">{''.join(chip)}</div>
      </div>
      <div class="saring-baris">
        <label for="saring-tag-pilih">Semua tag</label>
        <select id="saring-tag-pilih">{''.join(opsi)}</select>
      </div>
      <div class="saring-baris">
        <label for="saring-urut">Urutkan</label>
        <select id="saring-urut">
          <option value="bawaan">Default</option>
          <option value="favorit">Paling banyak disukai</option>
          <option value="skor">Skor tertinggi</option>
        </select>
        <button type="button" class="tombol-garis tombol-kecil" id="hapus-saring" hidden>Hapus saringan</button>
      </div>"""


def bagian_genre(nomor: int, slug: str, nama: str, desk: str, jumlah: int, jumlah_rak: int, isi: str) -> str:
    return f"""
      <section class="bagian rak-jj bagian-genre" id="bagian-{html.escape(slug)}" data-rak="bagian-{html.escape(slug)}" data-musim="1">
        <button type="button" class="bagian-kepala" aria-expanded="false">
          <span class="bagian-nomor">{nomor}</span>
          <span><h2>Bagian {nomor} · {html.escape(nama)}</h2><p>{html.escape(desk)}<span class="rak-jj-jumlah">{jumlah_rak} rak · {angka(jumlah)} novel</span></p></span>
          <span class="bagian-panah" aria-hidden="true">+</span>
        </button>
        <div class="bagian-isi">
          {isi}
        </div>
      </section>"""


def baris_rak_genre(daftar: list[dict], prefix: str) -> str:
    baris = []
    for item in daftar:
        musim = f" · {len(item['musim'])} musim" if item["musim"] else ""
        baris.append(
            '<a class="rak-genre-baris" href="{href}">'
            '<span class="rak-genre-teks"><b>Rak {nomor} · {nama}</b><span class="rak-genre-desk">{desk}</span></span>'
            '<em>{count} novel{musim}</em></a>'.format(
                href=html.escape(f"{prefix}{item['slug']}.html"),
                nomor=item["nomor"],
                nama=html.escape(item["nama"]),
                desk=html.escape(item["desk"]),
                count=angka(item["n"]),
                musim=musim,
            )
        )
    return '<div class="rak-genre-daftar">' + "".join(baris) + "</div>"


def bangun_istimewa() -> dict:
    mentah = baca_json(SOURCE)
    novels = list(mentah.get("novels") or [])
    novels.sort(key=popularitas)

    unik = []
    terlihat = set()
    for novel in novels:
        kunci = kunci_ganda(novel)
        if not kunci[0] or kunci in terlihat:
            continue
        if slug_era(novel) == "lainnya":
            continue
        terlihat.add(kunci)
        unik.append(novel)

    for i, novel in enumerate(unik):
        novel["_ember"] = i // DETAIL_EMBER
        novel["_idx"] = i

    favorit = [n for n in unik if n.get("is_favorite_author")]
    favorit.sort(key=popularitas)
    lain = [n for n in unik if not n.get("is_favorite_author")]

    # Rak genre: setiap novel (selain karya penulis favorit) masuk tepat satu rak.
    rak_isi: dict[str, list[dict]] = {slug: [] for slug in RAK}
    for novel in lain:
        slug = pilih_rak(
            novel.get("tags_id") or [],
            (novel.get("category_id") or "").strip(),
            (novel.get("origin_id") or "").strip(),
            (novel.get("era_id") or "").strip(),
        )
        novel["_rak_genre"] = slug
        rak_isi[slug].append(novel)
    for slug in rak_isi:
        rak_isi[slug].sort(key=popularitas)

    data_dir = ROOT / "data" / "istimewa"
    if data_dir.exists():
        shutil.rmtree(data_dir)
    halaman_dir = ROOT / "istimewa"
    if halaman_dir.exists():
        shutil.rmtree(halaman_dir)
    halaman_dir.mkdir(parents=True, exist_ok=True)

    ember_detail: dict[int, dict] = defaultdict(dict)
    kartu_semua = []
    for novel in unik:
        rak = "penulis-favorit" if novel.get("is_favorite_author") else novel.get("_rak_genre", "")
        item = kartu(novel, novel["_ember"], rak)
        kartu_semua.append(item)
        ember_detail[novel["_ember"]][str(novel["novel_id"])] = detail(novel)

    cari_ember = (len(kartu_semua) + CARI_EMBER - 1) // CARI_EMBER
    for e in range(cari_ember):
        tulis_json(data_dir / "cari" / f"{e:02d}.json", kartu_semua[e * CARI_EMBER : (e + 1) * CARI_EMBER])
    tulis_json(data_dir / "cari-manifest.json", {"n": len(kartu_semua), "ember": cari_ember})

    for e, data in ember_detail.items():
        tulis_json(data_dir / "detail" / f"{e:02d}.json", data)

    penulis_url = "https://m.jjwxc.net/wapauthor/1272840"
    rak_meta = []
    musim_semua = []

    def simpan_rak(slug: str, nama: str, desk: str, isi: list[dict], **extra) -> dict:
        meta = {
            "slug": slug,
            "nama": nama,
            "desk": desk,
            "n": len(isi),
            "unggulan": False,
            "musim": [],
            **extra,
        }
        # Musim hanya untuk rak yang lebih dari 1.000 novel, dibagi rata.
        if slug != "penulis-favorit" and len(isi) > MUSIM_BATAS:
            for item in pecah_musim(slug, nama, isi):
                kartu_musim = [kartu(n, n["_ember"], item["slug"]) for n in item["buku"]]
                tulis_json(data_dir / "rak" / f"{item['slug']}.json", {
                    "slug": item["slug"],
                    "n": item["n"],
                    "buku": kartu_musim,
                })
                meta["musim"].append({
                    "slug": item["slug"],
                    "nama": item["nama"],
                    "n": item["n"],
                    "nomor": item["nomor"],
                    "awal": item["awal"],
                    "akhir": item["akhir"],
                    "berkas": f"data/istimewa/rak/{item['slug']}.json",
                })
                musim_semua.append(item)
        else:
            kartu_rak = [kartu(n, n["_ember"], slug) for n in isi]
            meta["berkas"] = f"data/istimewa/rak/{slug}.json"
            tulis_json(data_dir / "rak" / f"{slug}.json", {"slug": slug, "n": len(isi), "buku": kartu_rak})
        rak_meta.append(meta)
        return meta

    simpan_rak(
        "penulis-favorit",
        "Penulis Favorit: 洛小湃",
        "Karya penulis favorit di JJWXC",
        favorit,
        unggulan=True,
        penulis_url=penulis_url,
    )
    nomor = 0
    bagian_meta = []
    for bslug, bnama, bdesk in BAGIAN:
        rak_bagian = []
        for slug in ANGGOTA[bslug]:
            isi = rak_isi[slug]
            if not isi:
                continue
            nomor += 1
            nama, desk = RAK[slug][0], RAK[slug][1]
            meta = simpan_rak(slug, nama, desk, isi, nomor=nomor, bagian=bslug)
            rak_bagian.append(meta)
        bagian_meta.append({
            "slug": bslug,
            "nama": bnama,
            "desk": bdesk,
            "n": sum(m["n"] for m in rak_bagian),
            "rak": [m["slug"] for m in rak_bagian],
        })

    manifest = {
        "n": len(unik),
        "ember": (len(unik) + DETAIL_EMBER - 1) // DETAIL_EMBER,
        "cari_ember": cari_ember,
        "favorit": len(favorit),
        "penulis_url": penulis_url,
        "bagian": bagian_meta,
        "rak": rak_meta,
    }
    tulis_json(data_dir / "manifest.json", manifest)
    info_tag = tulis_indeks_tag(data_dir)

    meta_slug = {m["slug"]: m for m in rak_meta}
    extra_hub = '<script>window.ISTIMEWA={mode:"hub",akar:"."};</script>'
    extra_fav = (
        f'<p class="lead">Karya penulis favorit. '
        f'<a href="{html.escape(penulis_url)}" target="_blank" rel="noopener noreferrer">Buka halaman penulis di JJWXC</a>.</p>'
    )
    rak_html = [rak_tertutup(
        "penulis-favorit",
        "Penulis Favorit: 洛小湃",
        len(favorit),
        "Karya penulis favorit di JJWXC",
        extra_fav,
        "data/istimewa/rak/penulis-favorit.json",
    ).replace(
        f"Karya penulis favorit di JJWXC · {angka(len(favorit))} novel",
        f'Karya penulis favorit di JJWXC<span class="rak-jj-jumlah">{angka(len(favorit))} novel</span>',
    )]
    for i, bagian in enumerate(bagian_meta, start=1):
        daftar = [meta_slug[slug] for slug in bagian["rak"]]
        rak_html.append(bagian_genre(
            i, bagian["slug"], bagian["nama"], bagian["desk"], bagian["n"], len(daftar),
            baris_rak_genre(daftar, "istimewa/"),
        ))

    jumlah_rak = sum(len(b["rak"]) for b in bagian_meta)
    body_hub = f"""
    <div class="halaman-kepala">
      <p class="remah"><a href="./index.html">Beranda</a> · Rak Istimewa</p>
      <p class="kicker">Koleksi terpisah</p>
      <h1>Rak Istimewa: JJWXC GL</h1>
      <p class="lead">{angka(len(unik))} novel GL dari JJWXC yang tidak masuk katalog 52shuku, disusun dalam {len(bagian_meta)} bagian dan {jumlah_rak} rak genre. Ketuk bagian untuk melihat raknya. Setiap novel hanya ada di satu rak. Sinopsis dimuat saat buku dibuka.</p>
    </div>
    {saring_html("Cari judul Tionghoa, judul Indonesia, penulis, atau tag", tag_html(info_tag))}
    <div id="hasil-cari" hidden>
      <div class="kisi-buku" id="kisi-cari"></div>
      <div id="sentinel-cari" aria-hidden="true"></div>
      <div class="muat-lagi-baris" id="muat-lagi-baris" hidden>
        <button type="button" class="tombol-garis" id="muat-lagi">Muat lagi</button>
      </div>
    </div>
    <div class="bagian-alat">
      <button type="button" class="tombol-garis" id="buka-semua">Buka semua</button>
      <button type="button" class="tombol-garis" id="tutup-semua">Tutup semua</button>
    </div>
    <div id="daftar-rak-jj">
      {''.join(rak_html)}
    </div>
"""
    tulis_teks(
        ROOT / "istimewa.html",
        kerangka(
            title="Rak Istimewa: JJWXC GL · Pustaka Baihe",
            aktif="istimewa",
            root=".",
            body=body_hub,
            extra_head=extra_hub,
        ),
    )

    bagian_nama = {b["slug"]: (i, b["nama"]) for i, b in enumerate(bagian_meta, start=1)}
    for meta in rak_meta:
        slug = meta["slug"]
        extra_penulis = ""
        remah_bagian = ""
        if meta.get("bagian"):
            bi, bn = bagian_nama[meta["bagian"]]
            remah_bagian = f" · Bagian {bi} · {html.escape(bn)}"
        if meta.get("unggulan"):
            extra_penulis = (
                f'<p class="lead"><a href="{html.escape(penulis_url)}" target="_blank" rel="noopener noreferrer">'
                f"Halaman penulis 洛小湃 di JJWXC</a></p>"
            )
        judul_rak = f"Rak {meta['nomor']} · {meta['nama']}" if meta.get("nomor") else meta["nama"]
        if meta["musim"]:
            extra = (
                f'<script>window.ISTIMEWA={{mode:"musim",akar:"..",slug:{json.dumps(slug)},'
                f'musim:{json.dumps([{"slug": m["slug"], "data": "../data/istimewa/rak/" + m["slug"] + ".json"} for m in meta["musim"]], ensure_ascii=False)}}};</script>'
            )
            musim_html = rak_musim_tautan(slug, judul_rak, meta["n"], meta["desk"], meta["musim"], "./")
            body = f"""
    <div class="halaman-kepala">
      <p class="remah"><a href="../index.html">Beranda</a> · <a href="../istimewa.html">Rak Istimewa: JJWXC GL</a>{remah_bagian}</p>
      <p class="kicker">Rak Istimewa</p>
      <h1>{html.escape(judul_rak)}</h1>
      <p class="lead">{html.escape(meta["desk"])} Rak ini berisi {angka(meta["n"])} novel dan dibagi menjadi {len(meta["musim"])} musim, dimulai dari novel terpopuler.</p>
    </div>
    {saring_html("Cari judul, penulis, atau tag di rak ini")}
    <div id="hasil-cari" hidden>
      <div class="kisi-buku" id="kisi-cari"></div>
      <div id="sentinel-cari" aria-hidden="true"></div>
    </div>
    <div class="bagian-alat">
      <button type="button" class="tombol-garis" id="buka-semua">Buka semua</button>
      <button type="button" class="tombol-garis" id="tutup-semua">Tutup semua</button>
    </div>
    <div id="daftar-rak-jj">
      {musim_html}
    </div>
"""
            tulis_teks(
                halaman_dir / f"{slug}.html",
                kerangka(
                    title=f"{judul_rak} · Rak Istimewa · Pustaka Baihe",
                    aktif="istimewa",
                    root="..",
                    body=body,
                    extra_head=extra,
                ),
            )
        else:
            extra = (
                f'<script>window.ISTIMEWA={{mode:"rak",akar:"..",slug:{json.dumps(slug)},'
                f'data:"../data/istimewa/rak/{slug}.json"}};</script>'
            )
            body = f"""
    <div class="halaman-kepala">
      <p class="remah"><a href="../index.html">Beranda</a> · <a href="../istimewa.html">Rak Istimewa: JJWXC GL</a>{remah_bagian}</p>
      <p class="kicker">Rak Istimewa</p>
      <h1>{html.escape(judul_rak)}</h1>
      <p class="lead">{html.escape(meta["desk"])} {angka(meta["n"])} novel, diurutkan dari yang paling populer. Rak tertutup saat halaman dibuka.</p>
      {extra_penulis}
    </div>
    {saring_html("Cari judul, penulis, atau tag di rak ini")}
    {rak_tertutup(slug, judul_rak, meta["n"], meta["desk"], "", f"../data/istimewa/rak/{slug}.json")}
"""
            tulis_teks(
                halaman_dir / f"{slug}.html",
                kerangka(
                    title=f"{judul_rak} · Rak Istimewa · Pustaka Baihe",
                    aktif="istimewa",
                    root="..",
                    body=body,
                    extra_head=extra,
                ),
            )

    induk_meta = {m["slug"]: m for m in rak_meta}
    for item in musim_semua:
        induk = induk_meta[item["induk"]]
        nama_induk = f"Rak {induk['nomor']} · {induk['nama']}"
        extra = (
            f'<script>window.ISTIMEWA={{mode:"rak",akar:"..",slug:{json.dumps(item["slug"])},'
            f'data:"../data/istimewa/rak/{item["slug"]}.json"}};</script>'
        )
        body = f"""
    <div class="halaman-kepala">
      <p class="remah"><a href="../index.html">Beranda</a> · <a href="../istimewa.html">Rak Istimewa: JJWXC GL</a> · <a href="./{html.escape(item["induk"])}.html">{html.escape(nama_induk)}</a></p>
      <p class="kicker">Rak Istimewa</p>
      <h1>{html.escape(nama_induk)} · Musim {item["nomor"]}</h1>
      <p class="lead">{angka(item["n"])} novel, peringkat {angka(item["awal"])}–{angka(item["akhir"])} di rak ini. Diurutkan dari yang paling populer. Rak tertutup saat halaman dibuka.</p>
    </div>
    {saring_html("Cari judul, penulis, atau tag di musim ini")}
    {rak_tertutup(item["slug"], f"Musim {item['nomor']}", item["n"], html.escape(induk["nama"]), "", f"../data/istimewa/rak/{item['slug']}.json")}
"""
        tulis_teks(
            halaman_dir / f"{item['slug']}.html",
            kerangka(
                title=f"{nama_induk} · Musim {item['nomor']} · Rak Istimewa · Pustaka Baihe",
                aktif="istimewa",
                root="..",
                body=body,
                extra_head=extra,
            ),
        )

    return {
        "n": len(unik),
        "rak": {item["slug"]: item["n"] for item in rak_meta},
        "musim": {item["slug"]: item["n"] for item in musim_semua},
        "bagian": [
            {"slug": b["slug"], "nama": b["nama"], "desk": b["desk"], "n": b["n"], "rak": [
                {"slug": meta_slug[s]["slug"], "nomor": meta_slug[s]["nomor"], "nama": meta_slug[s]["nama"],
                 "desk": meta_slug[s]["desk"], "n": meta_slug[s]["n"]}
                for s in b["rak"]
            ]}
            for b in bagian_meta
        ],
        "covers": sum(1 for n in unik if n.get("cover_url")),
        "ember": manifest["ember"],
        "cari_ember": cari_ember,
    }


if __name__ == "__main__":
    hasil = bangun_istimewa()
    print(json.dumps(hasil, ensure_ascii=False, indent=2))
