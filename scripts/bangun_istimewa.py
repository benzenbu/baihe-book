#!/usr/bin/env python3
"""Bangun Rak Istimewa JJWXC GL sebagai koleksi terpisah dari katalog 52shuku."""

from __future__ import annotations

import gzip
import html
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source" / "jjwxc_gl_special_shelf.json.gz"
DETAIL_EMBER = 40

ERA_RAK = [
    ("modern", "Modern", "Rak Modern", "Novel GL JJWXC berlatar modern."),
    ("kuno", "Kuno", "Rak Kuno", "Novel GL JJWXC berlatar kuno."),
    ("sejarah-fiktif", "Sejarah fiktif", "Rak Sejarah Fiktif", "Novel GL JJWXC berlatar sejarah fiktif."),
    ("fantasi-masa-depan", "Fantasi & masa depan", "Rak Fantasi & Masa Depan", "Novel GL JJWXC berlatar fantasi dan masa depan."),
]

SUDUT = {
    "不明视角": "Sudut pandang tidak tercatat",
    "双视角视角": "Dua sudut pandang",
    "": "Sudut pandang tidak tercatat",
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
        "e": novel.get("era_id") or "",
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
        "e": novel.get("era_id") or "",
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
            <li><a href="https://benzenbu.github.io/baihe-bingo/">Pustaka &amp; Game 52shuku</a></li>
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


def saring_html(placeholder: str) -> str:
    return f"""
    <section class="alat saring">
      <div class="saring-baris">
        <input class="tumbuh" id="cari" type="search" placeholder="{html.escape(placeholder)}" aria-label="Cari novel JJWXC">
      </div>
      <div class="saring-baris">
        <label for="saring-halaman">Ketebalan</label>
        <select id="saring-halaman"></select>
      </div>
      <p class="hasil-info" id="hasil-info"></p>
    </section>
"""


def rak_tertutup(slug: str, nama: str, jumlah: int, desk: str, extra: str = "") -> str:
    return f"""
      <section class="bagian rak-jj" id="rak-{html.escape(slug)}" data-rak="{html.escape(slug)}">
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
        terlihat.add(kunci)
        unik.append(novel)

    if len(unik) != 4372:
        # Tetap lanjut jika sumber sudah unik; angka akhir dilaporkan.
        pass

    for i, novel in enumerate(unik):
        novel["_ember"] = i // DETAIL_EMBER
        novel["_idx"] = i

    favorit = [n for n in unik if n.get("is_favorite_author")]
    favorit.sort(key=popularitas)
    lain = [n for n in unik if not n.get("is_favorite_author")]

    rak_isi: dict[str, list[dict]] = {"penulis-favorit": favorit}
    for slug, era_id, _nama, _desk in ERA_RAK:
        kelompok = [n for n in lain if (n.get("era_id") or "") == era_id]
        kelompok.sort(key=popularitas)
        rak_isi[slug] = kelompok

    data_dir = ROOT / "data" / "istimewa"
    if data_dir.exists():
        for path in data_dir.rglob("*"):
            if path.is_file():
                path.unlink()

    ember_detail: dict[int, dict] = defaultdict(dict)
    kartu_semua = []
    for novel in unik:
        rak = "penulis-favorit" if novel.get("is_favorite_author") else {
            "Modern": "modern",
            "Kuno": "kuno",
            "Sejarah fiktif": "sejarah-fiktif",
            "Fantasi & masa depan": "fantasi-masa-depan",
        }.get(novel.get("era_id") or "", "modern")
        item = kartu(novel, novel["_ember"], rak)
        kartu_semua.append(item)
        ember_detail[novel["_ember"]][str(novel["novel_id"])] = detail(novel)

    tulis_json(data_dir / "cari.json", kartu_semua)
    for e, data in ember_detail.items():
        tulis_json(data_dir / "detail" / f"{e:02d}.json", data)

    rak_meta = []
    penulis_url = "https://m.jjwxc.net/wapauthor/1272840"
    rak_meta.append({
        "slug": "penulis-favorit",
        "nama": "Penulis Favorit: 洛小湃",
        "desk": "Lima belas karya 洛小湃 di JJWXC.",
        "n": len(favorit),
        "unggulan": True,
        "penulis_url": penulis_url,
        "berkas": "data/istimewa/rak/penulis-favorit.json",
    })
    tulis_json(data_dir / "rak" / "penulis-favorit.json", {
        "slug": "penulis-favorit",
        "n": len(favorit),
        "buku": [kartu(n, n["_ember"], "penulis-favorit") for n in favorit],
    })

    for slug, era_id, nama, desk in ERA_RAK:
        isi = rak_isi[slug]
        rak_meta.append({
            "slug": slug,
            "nama": nama,
            "desk": desk,
            "n": len(isi),
            "era_id": era_id,
            "unggulan": False,
            "berkas": f"data/istimewa/rak/{slug}.json",
        })
        tulis_json(data_dir / "rak" / f"{slug}.json", {
            "slug": slug,
            "n": len(isi),
            "buku": [kartu(n, n["_ember"], slug) for n in isi],
        })

    manifest = {
        "n": len(unik),
        "ember": (len(unik) + DETAIL_EMBER - 1) // DETAIL_EMBER,
        "favorit": len(favorit),
        "penulis_url": penulis_url,
        "rak": rak_meta,
    }
    tulis_json(data_dir / "manifest.json", manifest)

    extra_hub = '<script>window.ISTIMEWA={mode:"hub",akar:"."};</script>'
    rak_html = []
    extra_fav = (
        f'<p class="lead">Karya penulis favorit. '
        f'<a href="{html.escape(penulis_url)}" target="_blank" rel="noopener noreferrer">Buka halaman penulis di JJWXC</a>.</p>'
    )
    rak_html.append(rak_tertutup(
        "penulis-favorit",
        "Penulis Favorit: 洛小湃",
        len(favorit),
        "Rak unggulan penulis favorit",
        extra_fav,
    ))
    for slug, _era, nama, desk in ERA_RAK:
        rak_html.append(rak_tertutup(slug, nama, len(rak_isi[slug]), desk))

    body_hub = f"""
    <div class="halaman-kepala">
      <p class="remah"><a href="./index.html">Beranda</a> · Rak Istimewa</p>
      <p class="kicker">Koleksi terpisah</p>
      <h1>Rak Istimewa: JJWXC GL</h1>
      <p class="lead">{angka(len(unik))} novel GL dari JJWXC yang tidak masuk katalog 52shuku. Ketuk rak untuk membukanya. Sinopsis dimuat saat buku dibuka.</p>
    </div>
    {saring_html("Cari judul Tionghoa, judul Indonesia, penulis, atau tag")}
    <div id="hasil-cari" hidden>
      <div class="kisi-buku" id="kisi-cari"></div>
      <div id="sentinel-cari" aria-hidden="true"></div>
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

    halaman_dir = ROOT / "istimewa"
    halaman_dir.mkdir(parents=True, exist_ok=True)
    for meta in rak_meta:
        slug = meta["slug"]
        extra = f'<script>window.ISTIMEWA={{mode:"rak",akar:"..",slug:{json.dumps(slug)},data:"../data/istimewa/rak/{slug}.json"}};</script>'
        extra_penulis = ""
        if meta.get("unggulan"):
            extra_penulis = (
                f'<p class="lead"><a href="{html.escape(penulis_url)}" target="_blank" rel="noopener noreferrer">'
                f"Halaman penulis 洛小湃 di JJWXC</a></p>"
            )
        body = f"""
    <div class="halaman-kepala">
      <p class="remah"><a href="../index.html">Beranda</a> · <a href="../istimewa.html">Rak Istimewa: JJWXC GL</a></p>
      <p class="kicker">Rak Istimewa</p>
      <h1>{html.escape(meta["nama"])}</h1>
      <p class="lead">{html.escape(meta["desk"])} · {angka(meta["n"])} novel. Rak tertutup saat halaman dibuka.</p>
      {extra_penulis}
    </div>
    {saring_html("Cari judul, penulis, atau tag di rak ini")}
    {rak_tertutup(slug, meta["nama"], meta["n"], meta["desk"])}
"""
        tulis_teks(
            halaman_dir / f"{slug}.html",
            kerangka(
                title=f"{meta['nama']} · Rak Istimewa · Pustaka Baihe",
                aktif="istimewa",
                root="..",
                body=body,
                extra_head=extra,
            ),
        )

    return {
        "n": len(unik),
        "rak": {item["slug"]: item["n"] for item in rak_meta},
        "covers": sum(1 for n in unik if n.get("cover_url")),
        "ember": manifest["ember"],
    }


if __name__ == "__main__":
    hasil = bangun_istimewa()
    print(json.dumps(hasil, ensure_ascii=False, indent=2))
