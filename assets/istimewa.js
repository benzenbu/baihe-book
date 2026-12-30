(function () {
  "use strict";
  var P = window.Pustaka;
  var cfg = window.ISTIMEWA;
  if (!P || !cfg) return;

  var BATAS = 24;
  var rakCache = {};
  var detailCache = {};
  var detailJanji = {};
  var cariSemua = null;
  var cariJanji = null;
  var rakState = {};
  var hasilCari = [];
  var sudahCari = 0;
  var filterHalaman = "semua";
  var kueri = "";

  function akar() {
    return cfg.akar === ".." ? ".." : ".";
  }

  function jalur(p) {
    return akar() + "/" + p.replace(/^\.\//, "");
  }

  function opsiHalaman() {
    return [
      ["semua", "Semua ketebalan"],
      ["1-100", "1 - 100 halaman"],
      ["100-200", "100 - 200 halaman"],
      ["200-300", "200 - 300 halaman"],
      ["300", "300 - 500+ halaman"]
    ];
  }

  function cocokHalaman(p, filter) {
    p = Number(p) || 0;
    if (!filter || filter === "semua") return true;
    if (filter === "1-100") return p >= 1 && p <= 100;
    if (filter === "100-200") return p >= 101 && p <= 200;
    if (filter === "200-300") return p >= 201 && p <= 300;
    if (filter === "300") return p >= 301;
    return true;
  }

  function teksCari(b) {
    return [b.z, b.t, b.a, (b.g || []).join(" ")].join(" ").toLowerCase();
  }

  function cocok(b) {
    if (kueri && teksCari(b).indexOf(kueri) === -1) return false;
    if (!cocokHalaman(b.p, filterHalaman)) return false;
    return true;
  }

  function setBuka(bagian, buka) {
    bagian.classList.toggle("buka", buka);
    var tombol = bagian.querySelector(".bagian-kepala");
    if (tombol) tombol.setAttribute("aria-expanded", buka ? "true" : "false");
  }

  function muatRak(slug) {
    if (rakCache[slug]) return Promise.resolve(rakCache[slug]);
    var bagian = document.getElementById("rak-" + slug);
    var berkas = bagian && bagian.getAttribute("data-berkas");
    var url = berkas || (cfg.mode === "rak" && cfg.data ? cfg.data : jalur("data/istimewa/rak/" + slug + ".json"));
    return P.ambilJson(url).then(function (data) {
      rakCache[slug] = data.buku || [];
      return rakCache[slug];
    });
  }

  function muatCari() {
    if (cariSemua) return Promise.resolve(cariSemua);
    if (cariJanji) return cariJanji;
    if (cfg.musim && cfg.musim.length) {
      cariJanji = Promise.all(cfg.musim.map(function (item) {
        return P.ambilJson(item.data);
      })).then(function (potongan) {
        var buku = [];
        potongan.forEach(function (data) { buku = buku.concat(data.buku || []); });
        cariSemua = buku;
        return cariSemua;
      });
      return cariJanji;
    }
    if (cfg.cari) {
      cariJanji = P.ambilJson(cfg.cari).then(function (data) {
        cariSemua = data.buku || data || [];
        return cariSemua;
      });
      return cariJanji;
    }
    cariJanji = P.ambilJson(jalur("data/istimewa/cari-manifest.json")).then(function (manifest) {
      var tugas = [];
      for (var i = 0; i < manifest.ember; i++) {
        var nama = (i < 10 ? "0" : "") + i;
        tugas.push(P.ambilJson(jalur("data/istimewa/cari/" + nama + ".json")));
      }
      return Promise.all(tugas).then(function (potongan) {
        var buku = [];
        potongan.forEach(function (potong) { buku = buku.concat(potong); });
        cariSemua = buku;
        return cariSemua;
      });
    });
    return cariJanji;
  }

  function muatDetail(id, ember) {
    id = String(id);
    if (detailCache[id]) return Promise.resolve(detailCache[id]);
    var n = Number(ember) || 0;
    if (!detailJanji[n]) {
      var nama = (n < 10 ? "0" : "") + n;
      detailJanji[n] = P.ambilJson(jalur("data/istimewa/detail/" + nama + ".json")).then(function (data) {
        Object.keys(data).forEach(function (k) { detailCache[k] = data[k]; });
        return data;
      });
    }
    return detailJanji[n].then(function () {
      if (!detailCache[id]) throw new Error("Detail tidak ditemukan");
      return detailCache[id];
    });
  }

  function kartuTeks(b) {
    var isi = document.createElement("span");
    isi.className = "kartu-teks";
    var judul = document.createElement("span");
    judul.className = "kartu-judul";
    judul.textContent = b.t || b.z || "Tanpa judul";
    var zh = document.createElement("span");
    zh.className = "kartu-zh";
    zh.textContent = b.z || "";
    var penulis = document.createElement("span");
    penulis.className = "kartu-penulis";
    penulis.textContent = b.a || "Penulis tidak tercatat";
    var meta = document.createElement("span");
    meta.className = "kartu-meta";
    meta.textContent = P.angka(b.p) + " hal. · " + (b.s || "");
    isi.appendChild(judul);
    isi.appendChild(zh);
    isi.appendChild(penulis);
    isi.appendChild(meta);
    return isi;
  }

  function buatKartu(b) {
    var wrap = document.createElement("article");
    wrap.className = "buku";
    wrap.setAttribute("data-id", String(b.i));

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "sampul sampul-jj" + (b.cv ? " sampul-jj-foto" : " sampul-jj-teks");
    btn.setAttribute("aria-label", "Buka sinopsis " + (b.t || b.z));

    if (b.cv) {
      var img = document.createElement("img");
      img.src = b.cv;
      img.alt = "";
      img.loading = "lazy";
      img.referrerPolicy = "no-referrer";
      img.addEventListener("error", function () {
        img.remove();
        btn.classList.remove("sampul-jj-foto");
        btn.classList.add("sampul-jj-teks");
      });
      btn.appendChild(img);
    }
    btn.appendChild(kartuTeks(b));
    btn.addEventListener("click", function () { bukaModal(b); });
    wrap.appendChild(btn);
    return wrap;
  }

  function pastikanTirai() {
    var tirai = P.$("#tirai-istimewa");
    if (tirai) return tirai;
    tirai = document.createElement("div");
    tirai.id = "tirai-istimewa";
    tirai.className = "tirai";
    tirai.innerHTML = '<div class="lembar" role="dialog" aria-modal="true" aria-labelledby="jj-judul"><div class="lembar-atas"><div><h2 id="jj-judul"></h2><p class="zh" id="jj-zh"></p></div><button type="button" class="tutup" aria-label="Tutup">×</button></div><div class="meta-baris" id="jj-meta"></div><div class="chip-baris" id="jj-tag"></div><div class="tautan-baca" id="jj-baca"></div><div class="sinopsis" id="jj-sinopsis">Memuat sinopsis…</div><button type="button" class="tombol-garis" id="jj-toggle-zh" hidden>Tampilkan sinopsis asli</button><div class="sinopsis" id="jj-sinopsis-zh" hidden></div></div>';
    document.body.appendChild(tirai);
    tirai.addEventListener("click", function (ev) {
      if (ev.target === tirai) tutupModal();
    });
    tirai.querySelector(".tutup").addEventListener("click", tutupModal);
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape") tutupModal();
    });
    return tirai;
  }

  function tutupModal() {
    var tirai = P.$("#tirai-istimewa");
    if (tirai) tirai.classList.remove("tampil");
  }

  function salinTautan(url) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(url).then(function () {
        P.toast("Tautan disalin");
      }).catch(function () {
        P.toast("Tautan gagal disalin");
      });
      return;
    }
    var area = document.createElement("textarea");
    area.value = url;
    document.body.appendChild(area);
    area.select();
    try { document.execCommand("copy"); P.toast("Tautan disalin"); }
    catch (e) { P.toast("Tautan gagal disalin"); }
    area.remove();
  }

  function bukaModal(kartu) {
    var tirai = pastikanTirai();
    tirai.classList.add("tampil");
    P.$("#jj-sinopsis").textContent = "Memuat sinopsis…";
    P.$("#jj-sinopsis-zh").hidden = true;
    P.$("#jj-toggle-zh").hidden = true;
    muatDetail(kartu.i, kartu.d).then(function (b) {
      P.$("#jj-judul").textContent = b.t || "";
      P.$("#jj-zh").textContent = b.z || "";
      var meta = P.$("#jj-meta");
      meta.innerHTML = "";
      function tambah(teks, href) {
        var el = document.createElement(href ? "a" : "span");
        el.textContent = teks;
        if (href) {
          el.href = href;
          el.target = "_blank";
          el.rel = "noopener noreferrer";
        }
        meta.appendChild(el);
      }
      tambah(b.a || "Penulis tidak tercatat", b.au || "");
      tambah(P.angka(b.p) + " halaman");
      tambah(P.angka(b.w) + " kata");
      tambah(P.angka(b.c) + " bab");
      tambah(b.s || "Status tidak tercatat");
      tambah(b.e || "Era tidak tercatat");
      tambah(b.v || "Sudut pandang tidak tercatat");
      tambah(P.angka(b.f) + " favorit");

      var tagBox = P.$("#jj-tag");
      tagBox.innerHTML = "";
      (b.g || []).forEach(function (tag) {
        var chip = document.createElement("span");
        chip.className = "chip";
        chip.textContent = tag;
        tagBox.appendChild(chip);
      });

      var syn = b.sm ? "Penulis tidak mencantumkan sinopsis di JJWXC" : (b.si || "Sinopsis belum tersedia.");
      var synEl = P.$("#jj-sinopsis");
      synEl.textContent = syn;
      synEl.style.whiteSpace = "pre-line";

      var zhEl = P.$("#jj-sinopsis-zh");
      var toggle = P.$("#jj-toggle-zh");
      zhEl.textContent = b.sz || "";
      zhEl.hidden = true;
      if (b.sz) {
        toggle.hidden = false;
        toggle.textContent = "Tampilkan sinopsis asli";
        toggle.onclick = function () {
          var buka = zhEl.hidden;
          zhEl.hidden = !buka;
          toggle.textContent = buka ? "Sembunyikan sinopsis asli" : "Tampilkan sinopsis asli";
        };
      } else {
        toggle.hidden = true;
      }

      var baca = P.$("#jj-baca");
      baca.innerHTML = "";
      var a = document.createElement("a");
      a.href = b.u;
      a.target = "_blank";
      a.rel = "noopener noreferrer";
      a.textContent = "Baca di JJWXC";
      baca.appendChild(a);
      var salin = document.createElement("button");
      salin.type = "button";
      salin.className = "tombol-garis";
      salin.textContent = "Salin Tautan";
      salin.addEventListener("click", function () { salinTautan(b.u); });
      baca.appendChild(salin);
    }).catch(function (err) {
      P.$("#jj-sinopsis").textContent = "Sinopsis gagal dimuat. Coba lagi.";
      console.error(err);
    });
  }

  function gambarRak(slug) {
    var state = rakState[slug];
    if (!state) return;
    var kisi = P.$("#kisi-" + slug);
    var info = P.$("#info-" + slug);
    if (!kisi) return;
    var tampil = state.buku.filter(cocok);
    state.tampil = tampil;
    state.sudah = 0;
    kisi.innerHTML = "";
    if (info) info.textContent = P.angka(tampil.length) + " novel tampil";
    if (!tampil.length) {
      var kosong = document.createElement("div");
      kosong.className = "kosong";
      kosong.textContent = "Tidak ada novel yang cocok dengan saringan ini.";
      kisi.appendChild(kosong);
      return;
    }
    tambahRak(slug);
  }

  function tambahRak(slug) {
    var state = rakState[slug];
    var kisi = P.$("#kisi-" + slug);
    if (!state || !kisi) return;
    var potong = state.tampil.slice(state.sudah, state.sudah + BATAS);
    potong.forEach(function (b) { kisi.appendChild(buatKartu(b)); });
    state.sudah += potong.length;
  }

  function pasangRak(slug) {
    var bagian = P.$("#rak-" + slug);
    if (!bagian) return Promise.resolve();
    if (rakState[slug] && rakState[slug].siap) {
      gambarRak(slug);
      return Promise.resolve();
    }
    var kisi = P.$("#kisi-" + slug);
    if (kisi) kisi.innerHTML = '<div class="muat">Memuat rak…</div>';
    return muatRak(slug).then(function (buku) {
      rakState[slug] = { buku: buku, tampil: [], sudah: 0, siap: true };
      gambarRak(slug);
      var sentinel = P.$("#sentinel-" + slug);
      if (sentinel && "IntersectionObserver" in window) {
        var pengamat = new IntersectionObserver(function (entries) {
          var state = rakState[slug];
          if (entries[0].isIntersecting && state && state.sudah < state.tampil.length) tambahRak(slug);
        }, { rootMargin: "600px" });
        pengamat.observe(sentinel);
      }
    }).catch(function (err) {
      if (kisi) kisi.innerHTML = '<div class="pesan awas">Rak gagal dimuat. Muat ulang halaman.</div>';
      console.error(err);
    });
  }

  function gambarCari() {
    var box = P.$("#hasil-cari");
    var kisi = P.$("#kisi-cari");
    var info = P.$("#hasil-info");
    var daftarRak = P.$("#daftar-rak-jj");
    if (!box || !kisi) return;
    var aktif = Boolean(kueri) || filterHalaman !== "semua";
    box.hidden = !aktif;
    if (daftarRak) daftarRak.hidden = aktif;
    if (!aktif) {
      if (info) info.textContent = "";
      Object.keys(rakState).forEach(function (slug) {
        if (rakState[slug] && rakState[slug].siap) gambarRak(slug);
      });
      return;
    }
    hasilCari = (cariSemua || []).filter(cocok);
    sudahCari = 0;
    kisi.innerHTML = "";
    if (info) info.textContent = P.angka(hasilCari.length) + " novel tampil";
    if (!hasilCari.length) {
      var kosong = document.createElement("div");
      kosong.className = "kosong";
      kosong.textContent = "Tidak ada novel yang cocok dengan saringan ini.";
      kisi.appendChild(kosong);
      return;
    }
    tambahCari();
  }

  function tambahCari() {
    if (modeTag() && tagMenyaring()) return;
    var kisi = P.$("#kisi-cari");
    if (!kisi) return;
    var potong = hasilCari.slice(sudahCari, sudahCari + BATAS);
    potong.forEach(function (b) { kisi.appendChild(buatKartu(b)); });
    sudahCari += potong.length;
  }

  function terapkanSaring() {
    if (modeTag() && tagMenyaring()) { terapkanTag(); return; }
    var perluCari = (cfg.mode === "hub" || cfg.mode === "musim") && (kueri || filterHalaman !== "semua");
    if (perluCari) {
      muatCari().then(gambarCari).catch(function () {
        P.$("#hasil-info").textContent = "Pencarian gagal dimuat.";
      });
      return;
    }
    if (cfg.mode === "hub" || cfg.mode === "musim") gambarCari();
    Object.keys(rakState).forEach(function (slug) {
      if (rakState[slug] && rakState[slug].siap) gambarRak(slug);
    });
    if (cfg.mode === "rak") {
      var info = P.$("#hasil-info");
      var state = rakState[cfg.slug];
      if (info && state && state.siap) info.textContent = P.angka(state.tampil.length) + " novel tampil";
    }
  }

  P.isiPilih(P.$("#saring-halaman"), opsiHalaman());

  P.$all(".rak-jj .bagian-kepala").forEach(function (tombol) {
    tombol.addEventListener("click", function () {
      var bagian = tombol.closest(".bagian");
      var buka = !bagian.classList.contains("buka");
      setBuka(bagian, buka);
      if (buka && bagian.getAttribute("data-musim") !== "1") pasangRak(bagian.getAttribute("data-rak"));
    });
  });

  var bukaSemua = P.$("#buka-semua");
  var tutupSemua = P.$("#tutup-semua");
  if (bukaSemua) bukaSemua.addEventListener("click", function () {
    P.$all(".rak-jj").forEach(function (bagian) {
      setBuka(bagian, true);
      if (bagian.getAttribute("data-musim") !== "1") pasangRak(bagian.getAttribute("data-rak"));
    });
  });
  if (tutupSemua) tutupSemua.addEventListener("click", function () {
    P.$all(".rak-jj").forEach(function (bagian) { setBuka(bagian, false); });
  });

  var cari = P.$("#cari");
  if (cari) cari.addEventListener("input", function () {
    kueri = cari.value.trim().toLowerCase();
    terapkanSaring();
  });
  var halaman = P.$("#saring-halaman");
  if (halaman) halaman.addEventListener("change", function () {
    filterHalaman = halaman.value;
    terapkanSaring();
  });

  var sentinelCari = P.$("#sentinel-cari");
  if (sentinelCari && "IntersectionObserver" in window) {
    var pengamatCari = new IntersectionObserver(function (entries) {
      if (entries[0].isIntersecting && sudahCari < hasilCari.length) tambahCari();
    }, { rootMargin: "600px" });
    pengamatCari.observe(sentinelCari);
  }

  /* ---- Saringan tag dan urutan (hanya halaman utama Rak Istimewa) ---- */
  var HALAMAN_TAG = 50;
  var tagAktif = "";
  var urutan = "bawaan";
  var indeksTag = null;
  var indeksJanji = null;
  var hasilTag = [];
  var sudahTag = 0;
  var versiTag = 0;

  function modeTag() {
    return cfg.mode === "hub" && Boolean(P.$("#saring-tag"));
  }

  function tagMenyaring() {
    return Boolean(tagAktif) || urutan !== "bawaan";
  }

  function muatIndeksTag() {
    if (indeksTag) return Promise.resolve(indeksTag);
    if (indeksJanji) return indeksJanji;
    indeksJanji = P.ambilJson(jalur("data/istimewa/tag-indeks.json")).then(function (data) {
      var tag = data.tag || [];
      indeksTag = (data.buku || []).map(function (r, urut) {
        return {
          i: r[0], z: r[1], t: r[2], a: r[3],
          g: (r[4] || []).map(function (k) { return tag[k]; }),
          f: r[5] || 0, sc: r[6] || 0, p: r[7] || 0,
          r: (data.rak || [])[r[8]] || "",
          d: r[9] || 0, cv: r[10] || "", s: r[11] || "",
          urut: urut
        };
      });
      return indeksTag;
    }).catch(function (err) {
      indeksJanji = null;
      throw err;
    });
    return indeksJanji;
  }

  function urutkanTag(daftar) {
    var salin = daftar.slice();
    if (urutan === "favorit") {
      salin.sort(function (x, y) { return (y.f - x.f) || (y.sc - x.sc) || (x.urut - y.urut); });
    } else if (urutan === "skor") {
      salin.sort(function (x, y) { return (y.sc - x.sc) || (y.f - x.f) || (x.urut - y.urut); });
    }
    return salin;
  }

  function cocokTag(b) {
    if (tagAktif && (b.g || []).indexOf(tagAktif) === -1) return false;
    return cocok(b);
  }

  function tandaiKontrolTag() {
    P.$all("#tag-chip .tag-chip").forEach(function (chip) {
      chip.setAttribute("aria-pressed", chip.getAttribute("data-tag") === tagAktif ? "true" : "false");
    });
    var pilih = P.$("#saring-tag-pilih");
    if (pilih && pilih.value !== tagAktif) pilih.value = tagAktif;
    var urutEl = P.$("#saring-urut");
    if (urutEl && urutEl.value !== urutan) urutEl.value = urutan;
    var hapus = P.$("#hapus-saring");
    if (hapus) hapus.hidden = !(tagMenyaring() || kueri || filterHalaman !== "semua");
  }

  function sembunyikanRak(sembunyi) {
    var daftarRak = P.$("#daftar-rak-jj");
    var alat = document.querySelector(".bagian-alat");
    if (daftarRak) daftarRak.hidden = sembunyi;
    if (alat) alat.hidden = sembunyi;
  }

  function gambarTag() {
    var box = P.$("#hasil-cari");
    var kisi = P.$("#kisi-cari");
    var info = P.$("#hasil-info");
    var lagi = P.$("#muat-lagi-baris");
    if (!box || !kisi) return;
    box.hidden = false;
    sembunyikanRak(true);
    hasilTag = urutkanTag((indeksTag || []).filter(cocokTag));
    sudahTag = 0;
    kisi.innerHTML = "";
    if (!hasilTag.length) {
      var kosong = document.createElement("div");
      kosong.className = "kosong";
      kosong.textContent = "Tidak ada novel yang cocok dengan saringan ini.";
      kisi.appendChild(kosong);
    } else {
      tambahTag();
    }
    perbaruiInfoTag();
    if (lagi && !hasilTag.length) lagi.hidden = true;
  }

  function tambahTag() {
    var kisi = P.$("#kisi-cari");
    if (!kisi) return;
    var potong = hasilTag.slice(sudahTag, sudahTag + HALAMAN_TAG);
    potong.forEach(function (b) { kisi.appendChild(buatKartu(b)); });
    sudahTag += potong.length;
    perbaruiInfoTag();
  }

  function perbaruiInfoTag() {
    var info = P.$("#hasil-info");
    var lagi = P.$("#muat-lagi-baris");
    var bagian = [];
    if (tagAktif) bagian.push("tag \u201c" + tagAktif + "\u201d");
    if (urutan === "favorit") bagian.push("paling banyak disukai");
    if (urutan === "skor") bagian.push("skor tertinggi");
    if (info) {
      info.textContent = "Menampilkan " + P.angka(sudahTag) + " dari " + P.angka(hasilTag.length) + " novel" +
        (bagian.length ? " \u00b7 " + bagian.join(" \u00b7 ") : "");
    }
    if (lagi) lagi.hidden = sudahTag >= hasilTag.length;
  }

  function terapkanTag() {
    tandaiKontrolTag();
    var lagi = P.$("#muat-lagi-baris");
    if (!tagMenyaring()) {
      if (lagi) lagi.hidden = true;
      sembunyikanRak(false);
      versiTag++;
      terapkanSaring();
      return;
    }
    var versi = ++versiTag;
    var info = P.$("#hasil-info");
    if (!indeksTag && info) info.textContent = "Memuat daftar tag\u2026";
    muatIndeksTag().then(function () {
      if (versi !== versiTag) return;
      gambarTag();
    }).catch(function (err) {
      if (info) info.textContent = "Daftar tag gagal dimuat. Coba lagi.";
      console.error(err);
    });
  }

  function pilihTag(tag) {
    tagAktif = (tagAktif === tag) ? "" : (tag || "");
    terapkanTag();
  }

  if (modeTag()) {
    P.$all("#tag-chip .tag-chip").forEach(function (chip) {
      chip.addEventListener("click", function () { pilihTag(chip.getAttribute("data-tag")); });
    });
    var pilihTagEl = P.$("#saring-tag-pilih");
    if (pilihTagEl) pilihTagEl.addEventListener("change", function () {
      tagAktif = pilihTagEl.value || "";
      terapkanTag();
    });
    var urutEl = P.$("#saring-urut");
    if (urutEl) urutEl.addEventListener("change", function () {
      urutan = urutEl.value || "bawaan";
      terapkanTag();
    });
    var hapusEl = P.$("#hapus-saring");
    if (hapusEl) hapusEl.addEventListener("click", function () {
      tagAktif = "";
      urutan = "bawaan";
      kueri = "";
      filterHalaman = "semua";
      var cariEl = P.$("#cari");
      if (cariEl) cariEl.value = "";
      var halEl = P.$("#saring-halaman");
      if (halEl) halEl.value = "semua";
      terapkanTag();
    });
    var lagiEl = P.$("#muat-lagi");
    if (lagiEl) lagiEl.addEventListener("click", function () { tambahTag(); });

    // Saat tag atau urutan aktif, pencarian dan ketebalan ikut menyaring daftar yang sama.
    var cariTag = P.$("#cari");
    if (cariTag) cariTag.addEventListener("input", function () {
      if (tagMenyaring()) terapkanTag();
      else tandaiKontrolTag();
    });
    var halTag = P.$("#saring-halaman");
    if (halTag) halTag.addEventListener("change", function () {
      if (tagMenyaring()) terapkanTag();
      else tandaiKontrolTag();
    });
  }

})();
