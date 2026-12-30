#!/usr/bin/env python3
"""Bangun situs katalog statis baihe-book dari data sumber."""

from __future__ import annotations

import gzip
import html
import json
import re
import shutil
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

from bangun_istimewa import bangun_istimewa

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "source"
ASSETS_SRC = ROOT / "src" / "assets"
EMBER = 160
GALERI_EMBER = 8
PENULIS_EMBER = 32
TETANGGA_EMBER = 512

FONT_NOTE = "font-family: -apple-system, BlinkMacSystemFont, \"Segoe UI\", Roboto, \"Noto Sans\", sans-serif"


def baca_json(path: Path):
    if path.suffix == ".gz":
        with gzip.open(path, "rt", encoding="utf-8") as fh:
            return json.load(fh)
    with path.open(encoding="utf-8") as fh:
        return json.load(fh)


def tulis_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))


def tulis_teks(path: Path, teks: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(teks, encoding="utf-8")


def slug_rak(href: str) -> str:
    return Path(href).stem


def judul_tampil(novel: dict) -> str:
    return (novel.get("title_ref") or novel.get("title_id") or novel.get("title_zh") or "Tanpa judul").strip()


def penulis_tampil(novel: dict) -> str:
    return (novel.get("author_ref") or novel.get("author_zh") or "Penulis tidak tercatat").strip()


def path_kode(url: str) -> str:
    teks = (url or "").strip()
    teks = re.sub(r"^https?://", "", teks, flags=re.I)
    teks = re.sub(r"^(www\.|m\.|mobile\.)", "", teks, flags=re.I)
    low = teks.lower()
    if "/gl/" in low:
        teks = teks[low.index("/gl/") + 4 :]
    elif low.startswith("gl/"):
        teks = teks[3:]
    teks = teks.split("?", 1)[0].split("#", 1)[0]
    teks = re.sub(r"_(\d+)\.html?$", ".html", teks, flags=re.I)
    teks = re.sub(r"\.html?$", "", teks, flags=re.I)
    return teks.strip("/")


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


def kaki(root: str) -> str:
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


def kerangka(*, title: str, aktif: str, root: str, body: str, scripts: list[str], extra_head: str = "") -> str:
    script_tags = "\n  ".join(f'<script src="{root}/assets/{name}"></script>' for name in scripts)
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
  {kaki(root)}
  {script_tags}
</body>
</html>
"""


def buku_ringkas(idx: int, novel: dict) -> dict:
    src = novel.get("src_index")
    return {
        "i": idx,
        "t": judul_tampil(novel),
        "ta": (novel.get("title_id") or "").strip(),
        "z": (novel.get("title_zh") or "").strip(),
        "a": (novel.get("author_zh") or "").strip(),
        "ad": penulis_tampil(novel),
        "p": int(novel.get("pages") or 0),
        "l": int(novel.get("likes") or 0),
        "s": novel.get("status") or "",
        "g": novel.get("tags_id") or novel.get("tags_ref") or [],
        "r": novel.get("shelves") or [],
        "u": novel.get("url") or "",
        "x": novel.get("alt_urls") or [],
        "n": -1 if src is None else int(src),
    }


def bersihkan_keluaran() -> None:
    for name in ("assets", "data", "rak"):
        path = ROOT / name
        if path.exists():
            shutil.rmtree(path)
    for name in ("index.html", "galeri.html", "penulis.html", "mirip.html", "istimewa.html", "robots.txt", ".nojekyll"):
        path = ROOT / name
        if path.exists():
            path.unlink()
    istimewa_dir = ROOT / "istimewa"
    if istimewa_dir.exists():
        shutil.rmtree(istimewa_dir)


def salin_aset() -> None:
    tujuan = ROOT / "assets"
    tujuan.mkdir(parents=True, exist_ok=True)
    for src in ASSETS_SRC.iterdir():
        if src.is_file():
            shutil.copy2(src, tujuan / src.name)


def bangun() -> None:
    novels = baca_json(SOURCE / "novels.json.gz")
    taxonomy = baca_json(SOURCE / "taxonomy.json")
    membership = baca_json(SOURCE / "shelf_membership.json")
    duplicates = baca_json(SOURCE / "duplicates.json")
    sim_index = baca_json(SOURCE / "similarity_index.json.gz")
    neighbors = np.load(SOURCE / "similarity_neighbors.npz")

    if len(novels) != 10205:
        raise SystemExit(f"Jumlah novel tidak sesuai: {len(novels)}")

    bersihkan_keluaran()
    salin_aset()

    buku = [buku_ringkas(i, n) for i, n in enumerate(novels)]
    by_url = {n["url"]: i for i, n in enumerate(novels)}

    # Ember buku + sinopsis
    ember_buku: dict[int, dict] = defaultdict(dict)
    ember_syn: dict[int, dict] = defaultdict(dict)
    for i, novel in enumerate(novels):
        e = i // EMBER
        ember_buku[e][str(i)] = buku[i]
        syn = novel.get("synopsis_id_long") or ""
        if len(syn) < 248:
            raise SystemExit(f"Sinopsis terlalu pendek pada id {i}")
        ember_syn[e][str(i)] = syn
    for e, data in ember_buku.items():
        tulis_json(ROOT / "data" / "buku" / f"{e:02d}.json", data)
    for e, data in ember_syn.items():
        tulis_json(ROOT / "data" / "syn" / f"{e:02d}.json", data)

    # Galeri berpecahan
    ukuran = (len(buku) + GALERI_EMBER - 1) // GALERI_EMBER
    for e in range(GALERI_EMBER):
        potong = buku[e * ukuran : (e + 1) * ukuran]
        tulis_json(ROOT / "data" / "galeri" / f"{e:02d}.json", potong)
    tulis_json(ROOT / "data" / "galeri-manifest.json", {"n": len(buku), "ember": GALERI_EMBER})

    # Rak
    rak_nama = {}
    rak_anggota: dict[str, list[int]] = defaultdict(list)
    for i, novel in enumerate(novels):
        for slug in novel.get("shelves") or membership.get(novel["url"]) or []:
            rak_anggota[slug].append(i)

    bagian_html = []
    pil_html = []
    rak_halaman = []
    nomor_bagian = 0
    for bagian in taxonomy:
        nomor_bagian += 1
        sid = f"bagian-{nomor_bagian}"
        pil_html.append(
            f'<button type="button" class="pil" data-lompat="{sid}">{html.escape(bagian["section"].split("·", 1)[-1].strip())}</button>'
        )
        rak_items = []
        for shelf in bagian["shelves"]:
            slug = slug_rak(shelf["href"])
            ids = rak_anggota.get(slug, [])
            label = shelf["label"]
            desc = shelf["desc"]
            rak_nama[slug] = {"label": label, "desc": desc, "count": len(ids)}
            rak_items.append(
                "<a class=\"rak-tautan\" href=\"./rak/{slug}.html\"><span class=\"rak-atas\"><b>{label}</b><em>{count} novel</em></span><span class=\"rak-desk\">{desc}</span></a>".format(
                    slug=html.escape(slug),
                    label=html.escape(label),
                    desc=html.escape(desc),
                    count=len(ids),
                )
            )
            rak_halaman.append((slug, label, desc, len(ids), ids, bagian["section"]))
        bagian_html.append(
            f"""<section class="bagian" id="{sid}">
        <button type="button" class="bagian-kepala" aria-expanded="false">
          <span class="bagian-nomor">{nomor_bagian}</span>
          <span><h2>{html.escape(bagian["section"])}</h2><p>{html.escape(bagian["desc"])}</p></span>
          <span class="bagian-panah" aria-hidden="true">+</span>
        </button>
        <div class="bagian-isi">
          {''.join(rak_items)}
        </div>
      </section>"""
        )

    tulis_json(ROOT / "data" / "rak-nama.json", rak_nama)

    for slug, label, desc, count, ids, section in rak_halaman:
        tulis_json(
            ROOT / "data" / "rak" / f"{slug}.json",
            {"slug": slug, "n": count, "buku": [buku[i] for i in ids]},
        )
        body = f"""
    <div class="halaman-kepala">
      <p class="remah"><a href="../index.html">Beranda</a> · {html.escape(section)}</p>
      <p class="kicker">Rak tematik</p>
      <h1>{html.escape(label)}</h1>
      <p class="lead">{html.escape(desc)} · {count} novel</p>
    </div>
    <section class="bagian" id="rak-lipat">
      <button type="button" class="bagian-kepala" aria-expanded="false">
        <span class="bagian-nomor">Rak</span>
        <span><h2>Buka rak ini</h2><p>Ketuk untuk menampilkan {count} novel di rak ini.</p></span>
        <span class="bagian-panah" aria-hidden="true">+</span>
      </button>
      <div class="bagian-isi">
        <section class="alat saring">
          <div class="saring-baris">
            <input class="tumbuh" id="cari" type="search" placeholder="Cari judul, penulis, atau tag di rak ini" aria-label="Cari di rak">
            <button type="button" class="tombol" id="kocok">Kocok Sampul</button>
          </div>
          <div class="saring-baris">
            <label for="saring-halaman">Ketebalan</label>
            <select id="saring-halaman"></select>
            <label for="saring-status">Status</label>
            <select id="saring-status"></select>
            <label for="saring-urut">Urutan</label>
            <select id="saring-urut"></select>
          </div>
          <div>
            <label>Tanpa Tag / Kata</label>
            <div class="chip-baris" id="kecuali-chip"></div>
            <div class="saring-baris">
              <input class="tumbuh" id="kecuali-kata" type="text" placeholder="Kecualikan tag atau kata, pisahkan dengan koma">
              <button type="button" class="tombol-garis" id="kecuali-reset">Reset</button>
            </div>
          </div>
          <p class="hasil-info" id="hasil-info"></p>
        </section>
        <div class="kisi-buku" id="kisi"></div>
        <div id="sentinel" aria-hidden="true"></div>
      </div>
    </section>
"""
        extra = f'<script>window.RAK={{slug:{json.dumps(slug)},name:{json.dumps(label, ensure_ascii=False)},data:"../data/rak/{slug}.json"}};</script>'
        tulis_teks(
            ROOT / "rak" / f"{slug}.html",
            kerangka(
                title=f"{label} · Pustaka Baihe",
                aktif="",
                root="..",
                body=body,
                scripts=["inti.js", "rak.js"],
                extra_head=extra,
            ),
        )

    # Penulis
    kelompok: dict[str, list[int]] = defaultdict(list)
    for i, item in enumerate(buku):
        if item["a"]:
            kelompok[item["a"]].append(i)
    penulis = []
    for kunci, ids in kelompok.items():
        if len(ids) < 3:
            continue
        karya = [buku[i] for i in ids]
        tags = Counter(t for b in karya for t in b["g"])
        penulis.append(
            {
                "k": kunci,
                "n": karya[0]["ad"] or kunci,
                "c": len(karya),
                "l": sum(b["l"] for b in karya),
                "pmin": min(b["p"] for b in karya),
                "pmax": max(b["p"] for b in karya),
                "top": tags.most_common(1)[0][0] if tags else "",
                "ts": " ".join(b["t"] + " " + b["ta"] + " " + b["z"] for b in karya),
                "gs": " ".join(sorted({t for b in karya for t in b["g"]})),
                "ids": ids,
            }
        )
    penulis.sort(key=lambda p: (-p["c"], -p["l"], p["n"]))
    ember_penulis: dict[int, dict] = defaultdict(dict)
    penulis_keluar = []
    for idx, item in enumerate(penulis):
        bk = idx % PENULIS_EMBER
        ember_penulis[bk][item["k"]] = [buku[i] for i in item["ids"]]
        penulis_keluar.append({k: item[k] for k in ("k", "n", "c", "l", "pmin", "pmax", "top", "ts", "gs")} | {"bk": bk})
    tulis_json(ROOT / "data" / "penulis.json", penulis_keluar)
    tulis_json(ROOT / "data" / "penulis-kunci.json", {p["k"]: 1 for p in penulis_keluar})
    for bk, data in ember_penulis.items():
        tulis_json(ROOT / "data" / "penulis" / f"{bk:02d}.json", data)

    # Kemiripan
    uu = json.loads(sim_index["UU"])
    src_ke_id: dict[int, int] = {}
    for i, novel in enumerate(novels):
        if novel.get("src_index") is not None:
            src_ke_id[int(novel["src_index"])] = i
    path_ke_id = {}
    kode_ke_id = {}
    for i, novel in enumerate(novels):
        for url in [novel["url"], *(novel.get("alt_urls") or [])]:
            path = path_kode(url)
            path_ke_id[path] = i
            kode_ke_id[path.split("/")[-1]] = i
    for src, path in enumerate(uu):
        if src in src_ke_id:
            continue
        # Salinan yang dibuang: petakan ke novel yang dipertahankan lewat URL duplikat.
        kandidat = path_ke_id.get(path) or path_ke_id.get(path_kode(path))
        if kandidat is None:
            # Cari di daftar duplikat.
            for grup in duplicates:
                dropped = {path_kode(x["url"]) for x in grup.get("dropped") or []}
                if path in dropped or path_kode(path) in dropped or path_kode(grup["kept"]) == path:
                    kandidat = by_url.get(grup["kept"])
                    break
        if kandidat is not None:
            src_ke_id[src] = kandidat

    nb = neighbors["NB"]
    raw = neighbors["RAW"]
    tetangga_ember: dict[int, dict] = defaultdict(dict)
    for src in range(nb.shape[0]):
        asal_id = src_ke_id.get(src)
        baris = []
        terlihat = set()
        if asal_id is not None:
            terlihat.add(asal_id)
        for j in range(nb.shape[1]):
            lain_src = int(nb[src, j])
            lain_id = src_ke_id.get(lain_src)
            if lain_id is None or lain_id in terlihat:
                continue
            terlihat.add(lain_id)
            skor = int(max(1, min(99, round(float(raw[src, j]) * 100))))
            baris.append([lain_id, skor])
            if len(baris) >= 40:
                break
        tetangga_ember[src // TETANGGA_EMBER][str(src)] = baris
    for e, data in tetangga_ember.items():
        tulis_json(ROOT / "data" / "mirip" / f"tetangga-{e:02d}.json", data)

    path_low = {}
    kode_low = {}
    for path, idx in path_ke_id.items():
        path_low.setdefault(path.lower(), idx)
        kode_low.setdefault(path.split("/")[-1].lower(), idx)
    tulis_json(
        ROOT / "data" / "mirip" / "peta.json",
        {"path": path_ke_id, "kode": kode_ke_id, "pathLow": path_low, "kodeLow": kode_low},
    )
    cari = [[item["i"], item["t"], item["z"], item["a"], item["ad"], item["ta"]] for item in buku]
    tulis_json(ROOT / "data" / "mirip" / "cari.json", cari)

    # Halaman utama
    n_penulis = len(penulis_keluar)
    istimewa = bangun_istimewa()
    n_jj = istimewa["n"]
    n_jj_teks = f"{n_jj:,}".replace(",", ".")
    rak_jj = istimewa["rak"]
    tautan_jj = [
        ("penulis-favorit", "Penulis Favorit: 洛小湃", "Karya penulis favorit di JJWXC"),
        ("modern", "Rak Modern", "Novel GL JJWXC berlatar modern"),
        ("sejarah-fiktif", "Rak Sejarah Fiktif", "Novel GL JJWXC berlatar sejarah fiktif"),
        ("fantasi-masa-depan", "Rak Fantasi & Masa Depan", "Novel GL JJWXC berlatar fantasi dan masa depan"),
        ("kuno", "Rak Kuno", "Novel GL JJWXC berlatar kuno"),
    ]
    tautan_jj = tautan_jj[:1] + sorted(tautan_jj[1:], key=lambda t: -rak_jj.get(t[0], 0))
    rak_jj_html = "".join(
        "<a class=\"rak-tautan\" href=\"./istimewa/{slug}.html\"><span class=\"rak-atas\"><b>{nama}</b><em>{count} novel</em></span><span class=\"rak-desk\">{desk}</span></a>".format(
            slug=html.escape(slug),
            nama=html.escape(nama),
            desk=html.escape(desk),
            count=f"{rak_jj.get(slug, 0):,}".replace(",", "."),
        )
        for slug, nama, desk in tautan_jj
    )
    body_index = f"""
    <section class="hero">
      <p class="kicker">Katalog novel GL</p>
      <h1 class="judul-besar">Pustaka Baihe</h1>
      <p class="lead">Cari rak tematik, lalu buka sinopsis lengkap tiap novel.</p>
      <div class="statistik">
        <span><b>10.205</b> novel 52shuku</span>
        <span><b>{n_jj_teks}</b> novel JJWXC</span>
        <span><b>140</b> rak</span>
        <span><b>28</b> kelompok</span>
      </div>
      <nav class="pintu" aria-label="Pintasan katalog">
        <a href="./istimewa.html"><span class="label">Istimewa</span><h2>Rak Istimewa</h2><p>Koleksi JJWXC GL yang terpisah.</p></a>
        <a href="./galeri.html"><span class="label">Galeri</span><h2>Galeri</h2><p>Semua 10.205 novel dalam satu rak.</p></a>
        <a href="./penulis.html"><span class="label">Penulis</span><h2>Penulis</h2><p>{n_penulis} penulis dengan tiga novel atau lebih.</p></a>
        <a href="./mirip.html"><span class="label">Mirip</span><h2>Cari Mirip</h2><p>Cari 40 novel terdekat dari tautan atau judul.</p></a>
      </nav>
      <a class="pintu-istimewa" href="./istimewa.html">
        <span class="kicker">Rak Istimewa</span>
        <h2>Rak Istimewa: JJWXC GL</h2>
        <p>{n_jj_teks} novel GL dari JJWXC, terpisah dari katalog 52shuku. Ketuk untuk membuka rak yang masih tertutup.</p>
      </a>
    </section>
    <section class="alat">
      <label for="cari-rak"><b>Cari rak</b></label>
      <input class="cari-rak" id="cari-rak" type="search" placeholder="Cari rak, misalnya istana, kiamat, atau kontrak">
      <div class="pil-baris"><button type="button" class="pil" data-lompat="bagian-istimewa">Rak Istimewa: JJWXC GL</button>{''.join(pil_html)}</div>
    </section>
    <div class="bagian-alat">
      <button type="button" class="tombol-garis" id="buka-semua">Buka semua</button>
      <button type="button" class="tombol-garis" id="tutup-semua">Tutup semua</button>
    </div>
    <div id="daftar-bagian">
      <section class="bagian" id="bagian-istimewa">
        <button type="button" class="bagian-kepala" aria-expanded="false">
          <span class="bagian-nomor">★</span>
          <span><h2>Rak Istimewa: JJWXC GL</h2><p>{n_jj_teks} novel JJWXC yang tidak masuk katalog 52shuku. Rak unggulan penulis favorit, lalu rak menurut era.</p></span>
          <span class="bagian-panah" aria-hidden="true">+</span>
        </button>
        <div class="bagian-isi">
          <a class="rak-tautan" href="./istimewa.html"><span class="rak-atas"><b>Buka Rak Istimewa: JJWXC GL</b><em>{n_jj_teks} novel</em></span><span class="rak-desk">Cari judul, saring ketebalan, dan buka sinopsis lengkap koleksi JJWXC.</span></a>
          {rak_jj_html}
        </div>
      </section>
      {''.join(bagian_html)}
    </div>
"""
    tulis_teks(
        ROOT / "index.html",
        kerangka(title="Pustaka Baihe · Katalog novel GL", aktif="beranda", root=".", body=body_index, scripts=["inti.js", "beranda.js"]),
    )

    saring_html = """
      <div class="saring-baris">
        <input class="tumbuh" id="cari" type="search" placeholder="Cari judul, penulis, atau tag" aria-label="Cari katalog">
        <button type="button" class="tombol" id="kocok">Kocok Sampul Global</button>
      </div>
      <div class="saring-baris">
        <label for="saring-halaman">Ketebalan</label>
        <select id="saring-halaman"></select>
        <label for="saring-status">Status</label>
        <select id="saring-status"></select>
        <label for="saring-urut">Urutan</label>
        <select id="saring-urut"></select>
      </div>
      <div>
        <label>Tanpa Tag / Kata</label>
        <div class="chip-baris" id="kecuali-chip"></div>
        <div class="saring-baris">
          <input class="tumbuh" id="kecuali-kata" type="text" placeholder="Kecualikan tag atau kata, pisahkan dengan koma">
          <button type="button" class="tombol-garis" id="kecuali-reset">Reset</button>
        </div>
      </div>
      <p class="hasil-info" id="hasil-info"></p>
"""

    body_galeri = f"""
    <div class="halaman-kepala">
      <p class="kicker">Galeri</p>
      <h1>Katalog tanpa sekat</h1>
      <p class="lead">Seluruh 10.205 novel unik dalam satu rak. Gulir untuk memuat lebih banyak sampul.</p>
    </div>
    <section class="alat saring">{saring_html}</section>
    <div class="kisi-buku" id="kisi"></div>
    <div id="sentinel" aria-hidden="true"></div>
"""
    tulis_teks(
        ROOT / "galeri.html",
        kerangka(title="Galeri · Pustaka Baihe", aktif="galeri", root=".", body=body_galeri, scripts=["inti.js", "galeri.js"]),
    )

    body_penulis = """
    <div class="halaman-kepala">
      <p class="kicker">Penulis</p>
      <h1>Etalase penulis</h1>
      <p class="lead">Penulis dengan tiga novel atau lebih. Ketuk nama untuk membuka rak mini dan sinopsis lengkap.</p>
    </div>
    <section class="alat saring">
      <div class="saring-baris">
        <input class="tumbuh" id="cari" type="search" placeholder="Cari penulis, judul, atau genre" aria-label="Cari penulis">
        <label for="saring-urut">Urutan</label>
        <select id="saring-urut"></select>
      </div>
      <p class="hasil-info" id="hasil-info"></p>
    </section>
    <div class="penulis-kisi" id="kisi-penulis"></div>
    <section class="mini-rak" id="mini-rak" hidden>
      <div class="halaman-kepala">
        <button type="button" class="tombol-garis" id="tutup-mini">Tutup rak mini</button>
        <h2 id="mini-nama"></h2>
        <p class="lead" id="mini-meta"></p>
      </div>
      <section class="alat saring">
        <div class="saring-baris">
          <input class="tumbuh" id="cari-buku" type="search" placeholder="Cari di rak penulis ini">
          <button type="button" class="tombol" id="kocok">Kocok Sampul</button>
        </div>
        <div class="saring-baris">
          <label for="saring-halaman">Ketebalan</label>
          <select id="saring-halaman"></select>
          <label for="saring-status">Status</label>
          <select id="saring-status"></select>
          <label for="saring-urut-buku">Urutan</label>
          <select id="saring-urut-buku"></select>
        </div>
        <div>
          <label>Tanpa Tag / Kata</label>
          <div class="chip-baris" id="kecuali-chip"></div>
          <div class="saring-baris">
            <input class="tumbuh" id="kecuali-kata" type="text" placeholder="Kecualikan tag atau kata, pisahkan dengan koma">
            <button type="button" class="tombol-garis" id="kecuali-reset">Reset</button>
          </div>
        </div>
        <p class="hasil-info" id="hasil-buku"></p>
      </section>
      <div class="kisi-buku" id="kisi"></div>
      <div id="sentinel" aria-hidden="true"></div>
    </section>
"""
    tulis_teks(
        ROOT / "penulis.html",
        kerangka(title="Etalase Penulis · Pustaka Baihe", aktif="penulis", root=".", body=body_penulis, scripts=["inti.js", "penulis.js"]),
    )

    body_mirip = """
    <div class="halaman-kepala">
      <p class="kicker">Kemiripan</p>
      <h1>Cari novel mirip</h1>
      <p class="lead">Tempel tautan 52shuku, kode buku, atau cari judul dan penulis. Hasil menampilkan hingga 40 novel terdekat.</p>
    </div>
    <section class="alat saring">
      <form id="form-url" class="saring-baris">
        <input class="tumbuh" id="url" type="text" placeholder="https://www.52shuku.net/gl/22_b/bkg5t.html atau bkg5t" aria-label="Tautan atau kode buku">
        <button type="submit" class="tombol">Cari dari tautan</button>
      </form>
      <form id="form-cari" class="saring-baris">
        <input class="tumbuh" id="cari-judul" type="search" placeholder="Cari judul atau penulis" aria-label="Cari judul atau penulis">
        <button type="submit" class="tombol-garis">Cari judul</button>
      </form>
      <div class="saran" id="saran"></div>
      <div class="pesan" id="pesan-mirip" hidden></div>
    </section>
    <section class="panel" id="hasil-asal" hidden>
      <p class="kicker">Novel asal</p>
      <h2 id="asal-judul"></h2>
      <p class="lead" id="asal-meta"></p>
    </section>
    <section class="alat saring">
      <div class="saring-baris">
        <button type="button" class="tombol" id="kocok">Kocok Sampul</button>
        <label for="saring-halaman">Ketebalan</label>
        <select id="saring-halaman"></select>
        <label for="saring-status">Status</label>
        <select id="saring-status"></select>
        <label for="saring-urut">Urutan</label>
        <select id="saring-urut"></select>
      </div>
      <div>
        <label>Tanpa Tag / Kata</label>
        <div class="chip-baris" id="kecuali-chip"></div>
        <div class="saring-baris">
          <input class="tumbuh" id="kecuali-kata" type="text" placeholder="Kecualikan tag atau kata, pisahkan dengan koma">
          <button type="button" class="tombol-garis" id="kecuali-reset">Reset</button>
        </div>
      </div>
      <p class="hasil-info" id="hasil-info"></p>
    </section>
    <div class="kisi-buku" id="kisi"></div>
    <div id="sentinel" aria-hidden="true"></div>
"""
    tulis_teks(
        ROOT / "mirip.html",
        kerangka(title="Cari Novel Mirip · Pustaka Baihe", aktif="mirip", root=".", body=body_mirip, scripts=["inti.js", "mirip.js"]),
    )

    tulis_teks(ROOT / "robots.txt", "User-agent: *\nDisallow: /\n")
    tulis_teks(ROOT / ".nojekyll", "")

    # Pemeriksaan ukuran
    besar = []
    for path in ROOT.rglob("*"):
        if path.is_file() and path.stat().st_size > 2_000_000 and "source" not in path.parts and ".git" not in path.parts:
            besar.append((path.relative_to(ROOT), path.stat().st_size))
    if besar:
        print("Berkas di atas 2 MB:")
        for rel, size in besar:
            print(f"  {rel} {size}")

    print(f"Selesai: {len(buku)} novel, {len(rak_halaman)} rak, {len(penulis_keluar)} penulis, {n_jj} novel JJWXC")


if __name__ == "__main__":
    bangun()
