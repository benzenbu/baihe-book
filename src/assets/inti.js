(function (global) {
  "use strict";

  var ROOT = document.documentElement.getAttribute("data-root") || ".";
  var BANDING_KEY = "pustaka-banding-v1";
  var KOCOK_KEY = "pustaka-kocok-v1";
  var EMBER = 160;
  var POLA = ["folio", "pita", "orbit", "belah", "cap", "pita-bawah"];
  var PALET = [
    { bg: "#0d9488", ink: "#ffffff", aksen: "#fde8e6" },
    { bg: "#0f766e", ink: "#f0fdfa", aksen: "#f05a4f" },
    { bg: "#f05a4f", ink: "#ffffff", aksen: "#ccfbf1" },
    { bg: "#e85349", ink: "#fff7f6", aksen: "#99f6e4" },
    { bg: "#0e7490", ink: "#ffffff", aksen: "#fecaca" },
    { bg: "#155e75", ink: "#f0f9ff", aksen: "#5eead4" },
    { bg: "#b45309", ink: "#fffbeb", aksen: "#99f6e4" },
    { bg: "#9f1239", ink: "#fff1f2", aksen: "#5eead4" },
    { bg: "#1d4ed8", ink: "#eff6ff", aksen: "#fda4af" },
    { bg: "#0f766e", ink: "#ffffff", aksen: "#fdba74" },
    { bg: "#115e59", ink: "#ecfdf5", aksen: "#fb7185" },
    { bg: "#be123c", ink: "#ffffff", aksen: "#5eead4" }
  ];

  var bukuCache = {};
  var emberJanji = {};
  var synCache = {};
  var synJanji = {};
  var rakNama = null;
  var penulisAda = null;
  var kocokSeed = Number(localStorage.getItem(KOCOK_KEY) || "1") || 1;

  function $(sel, akar) { return (akar || document).querySelector(sel); }
  function $all(sel, akar) { return Array.prototype.slice.call((akar || document).querySelectorAll(sel)); }

  function jalur(p) { return ROOT.replace(/\/$/, "") + "/" + p.replace(/^\.\//, ""); }

  function angka(n) {
    return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ".");
  }

  function hash(str) {
    var h = 2166136261;
    var s = String(str);
    for (var i = 0; i < s.length; i++) {
      h ^= s.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function toast(pesan) {
    var el = $("#toast");
    if (!el) {
      el = document.createElement("div");
      el.id = "toast";
      el.className = "toast";
      document.body.appendChild(el);
    }
    el.textContent = pesan;
    el.classList.add("tampil");
    clearTimeout(toast._t);
    toast._t = setTimeout(function () { el.classList.remove("tampil"); }, 1800);
  }

  function ambilJson(url) {
    return fetch(url).then(function (res) {
      if (!res.ok) throw new Error("Gagal memuat " + url);
      return res.json();
    });
  }

  function emberDari(id) { return Math.floor(Number(id) / EMBER); }
  function namaEmber(n) { return (n < 10 ? "0" : "") + n; }

  function muatEmberBuku(n) {
    if (emberJanji[n]) return emberJanji[n];
    emberJanji[n] = ambilJson(jalur("data/buku/" + namaEmber(n) + ".json")).then(function (data) {
      Object.keys(data).forEach(function (id) { bukuCache[id] = data[id]; });
      return data;
    });
    return emberJanji[n];
  }

  function muatBuku(id) {
    id = String(id);
    if (bukuCache[id]) return Promise.resolve(bukuCache[id]);
    return muatEmberBuku(emberDari(id)).then(function () {
      if (!bukuCache[id]) throw new Error("Buku tidak ditemukan");
      return bukuCache[id];
    });
  }

  function muatBanyak(ids) {
    var perlu = {};
    ids.forEach(function (id) {
      if (!bukuCache[String(id)]) perlu[emberDari(id)] = true;
    });
    return Promise.all(Object.keys(perlu).map(function (n) { return muatEmberBuku(Number(n)); })).then(function () {
      return ids.map(function (id) { return bukuCache[String(id)]; }).filter(Boolean);
    });
  }

  function muatSinopsis(id) {
    id = String(id);
    if (synCache[id]) return Promise.resolve(synCache[id]);
    var n = emberDari(id);
    if (!synJanji[n]) {
      synJanji[n] = ambilJson(jalur("data/syn/" + namaEmber(n) + ".json")).then(function (data) {
        Object.keys(data).forEach(function (k) { synCache[k] = data[k]; });
        return data;
      });
    }
    return synJanji[n].then(function () {
      return synCache[id] || "";
    });
  }

  function muatRakNama() {
    if (rakNama) return Promise.resolve(rakNama);
    return ambilJson(jalur("data/rak-nama.json")).then(function (data) {
      rakNama = data;
      return data;
    });
  }

  function muatPenulisAda() {
    if (penulisAda) return Promise.resolve(penulisAda);
    return ambilJson(jalur("data/penulis-kunci.json")).then(function (data) {
      penulisAda = data;
      return data;
    });
  }

  function teksCari(b) {
    return [b.t, b.ta, b.z, b.a, b.ad, (b.g || []).join(" ")].join(" ").toLowerCase();
  }

  function cocokHalaman(p, filter) {
    p = Number(p) || 0;
    if (!filter || filter === "semua") return true;
    if (filter === "1-100") return p >= 1 && p <= 100;
    if (filter === "101-200") return p >= 101 && p <= 200;
    if (filter === "201-300") return p >= 201 && p <= 300;
    if (filter === "301") return p >= 301;
    return true;
  }

  function kataKecuali(teks) {
    return String(teks || "").split(",").map(function (x) { return x.trim().toLowerCase(); }).filter(Boolean);
  }

  function tersembunyi(b, kecualiTag, kecualiKata) {
    var tags = (b.g || []).map(function (t) { return String(t).toLowerCase(); });
    for (var i = 0; i < kecualiTag.length; i++) {
      if (tags.indexOf(kecualiTag[i].toLowerCase()) !== -1) return true;
    }
    if (!kecualiKata.length) return false;
    var hay = teksCari(b);
    for (var j = 0; j < kecualiKata.length; j++) {
      if (hay.indexOf(kecualiKata[j]) !== -1) return true;
    }
    return false;
  }

  function urutkan(daftar, mode) {
    var arr = daftar.slice();
    if (mode === "halaman-banyak") arr.sort(function (a, b) { return (b.p - a.p) || (b.l - a.l); });
    else if (mode === "halaman-sedikit") arr.sort(function (a, b) { return (a.p - b.p) || (b.l - a.l); });
    else if (mode === "judul") arr.sort(function (a, b) { return String(a.t).localeCompare(String(b.t), "id"); });
    else if (mode === "mirip") arr.sort(function (a, b) { return (b.skor || 0) - (a.skor || 0); });
    else arr.sort(function (a, b) { return (b.l - a.l) || String(a.t).localeCompare(String(b.t), "id"); });
    return arr;
  }

  function gayaSampul(b) {
    var h = hash(String(b.i) + ":" + kocokSeed);
    var pal = PALET[h % PALET.length];
    var pola = POLA[(h >>> 5) % POLA.length];
    return { pal: pal, pola: pola };
  }

  function kocokSampul() {
    kocokSeed = (kocokSeed + 17 + Math.floor(Math.random() * 40)) % 9973 || 1;
    localStorage.setItem(KOCOK_KEY, String(kocokSeed));
    $all(".sampul").forEach(function (el) {
      var id = el.getAttribute("data-id");
      var b = bukuCache[id];
      if (!b) return;
      terapkanSampul(el, b);
    });
    toast("Sampul dikocok");
  }

  function terapkanSampul(el, b) {
    var g = gayaSampul(b);
    el.setAttribute("data-pola", g.pola);
    el.style.setProperty("--sampul-bg", g.pal.bg);
    el.style.setProperty("--sampul-ink", g.pal.ink);
    el.style.setProperty("--sampul-aksen", g.pal.aksen);
    el.style.background = g.pal.bg;
    el.style.color = g.pal.ink;
  }

  function buatSampul(b, opsi) {
    opsi = opsi || {};
    var wrap = document.createElement("article");
    wrap.className = "buku";
    wrap.setAttribute("data-id", String(b.i));

    var btn = document.createElement("button");
    btn.type = "button";
    btn.className = "sampul";
    btn.setAttribute("data-id", String(b.i));
    btn.setAttribute("aria-label", "Buka sinopsis " + b.t);
    terapkanSampul(btn, b);

    var punggung = document.createElement("span");
    punggung.className = "sampul-punggung";
    var hias = document.createElement("span");
    hias.className = "sampul-hias";
    var isi = document.createElement("span");
    isi.className = "sampul-isi";

    var awal = document.createElement("span");
    awal.className = "sampul-awal";
    awal.textContent = (b.t || "?").trim().charAt(0).toUpperCase();

    var judul = document.createElement("span");
    judul.className = "sampul-judul";
    judul.textContent = b.t;

    var zh = document.createElement("span");
    zh.className = "sampul-zh";
    zh.textContent = b.z || "";

    var kaki = document.createElement("span");
    kaki.className = "sampul-kaki";
    var penulis = document.createElement("span");
    penulis.className = "sampul-penulis";
    penulis.textContent = b.ad || b.a || "Penulis tidak tercatat";
    var lencana = document.createElement("span");
    lencana.className = "lencana-baris";
    var hal = document.createElement("span");
    hal.className = "lencana";
    hal.textContent = angka(b.p) + " hal.";
    var st = document.createElement("span");
    st.className = "lencana";
    st.textContent = b.s || "";
    lencana.appendChild(hal);
    lencana.appendChild(st);
    kaki.appendChild(penulis);
    kaki.appendChild(lencana);

    isi.appendChild(awal);
    isi.appendChild(judul);
    isi.appendChild(zh);
    isi.appendChild(kaki);
    btn.appendChild(punggung);
    btn.appendChild(hias);
    btn.appendChild(isi);
    btn.addEventListener("click", function () { bukaModal(b.i); });

    var aksi = document.createElement("div");
    aksi.className = "buku-aksi";
    var banding = document.createElement("button");
    banding.type = "button";
    banding.className = "tombol-garis tombol-kecil";
    banding.textContent = "Bandingkan";
    banding.addEventListener("click", function (ev) {
      ev.stopPropagation();
      tambahBanding(b);
    });
    aksi.appendChild(banding);

    wrap.appendChild(btn);
    if (opsi.skor != null) {
      var skor = document.createElement("div");
      skor.className = "mirip-skor";
      skor.textContent = "Kemiripan " + opsi.skor + "%";
      wrap.appendChild(skor);
    }
    if (opsi.alasan) {
      var alasan = document.createElement("p");
      alasan.className = "alasan";
      alasan.textContent = opsi.alasan;
      wrap.appendChild(alasan);
    }
    wrap.appendChild(aksi);
    bukuCache[String(b.i)] = b;
    return wrap;
  }

  function pastikanTirai() {
    var tirai = $("#tirai-modal");
    if (tirai) return tirai;
    tirai = document.createElement("div");
    tirai.id = "tirai-modal";
    tirai.className = "tirai";
    tirai.innerHTML = '<div class="lembar" role="dialog" aria-modal="true" aria-labelledby="modal-judul"><div class="lembar-atas"><div><h2 id="modal-judul"></h2><p class="zh" id="modal-zh"></p></div><button type="button" class="tutup" aria-label="Tutup">×</button></div><div class="meta-baris" id="modal-meta"></div><div class="chip-baris" id="modal-tag"></div><div class="chip-baris" id="modal-rak"></div><div class="tautan-baca" id="modal-baca"></div><div class="sinopsis" id="modal-sinopsis">Memuat sinopsis…</div></div>';
    document.body.appendChild(tirai);
    tirai.addEventListener("click", function (ev) {
      if (ev.target === tirai) tutupModal();
    });
    $(".tutup", tirai).addEventListener("click", tutupModal);
    document.addEventListener("keydown", function (ev) {
      if (ev.key === "Escape") {
        tutupModal();
        tutupBanding();
      }
    });
    return tirai;
  }

  function tutupModal() {
    var tirai = $("#tirai-modal");
    if (tirai) tirai.classList.remove("tampil");
  }

  function bukaModal(id) {
    var tirai = pastikanTirai();
    tirai.classList.add("tampil");
    $("#modal-sinopsis").textContent = "Memuat sinopsis…";
    Promise.all([muatBuku(id), muatSinopsis(id), muatRakNama(), muatPenulisAda()]).then(function (hasil) {
      var b = hasil[0];
      var syn = hasil[1];
      var namaRak = hasil[2];
      var kunciPenulis = hasil[3];
      $("#modal-judul").textContent = b.t;
      $("#modal-zh").textContent = b.z || "";
      var meta = $("#modal-meta");
      meta.innerHTML = "";
      function tambahMeta(teks, href) {
        var el = document.createElement(href ? "a" : "span");
        el.textContent = teks;
        if (href) el.href = href;
        meta.appendChild(el);
      }
      if (b.a && kunciPenulis[b.a]) {
        var prefix = ROOT === ".." ? "../" : "./";
        tambahMeta(b.ad || b.a, prefix + "penulis.html#penulis=" + encodeURIComponent(b.a));
      } else {
        tambahMeta(b.ad || b.a || "Penulis tidak tercatat");
      }
      tambahMeta(angka(b.p) + " halaman");
      tambahMeta(b.s || "Status tidak tercatat");
      tambahMeta(angka(b.l) + " suka");

      var tagBox = $("#modal-tag");
      tagBox.innerHTML = "";
      (b.g || []).forEach(function (tag) {
        var chip = document.createElement("span");
        chip.className = "chip";
        chip.textContent = tag;
        tagBox.appendChild(chip);
      });

      var rakBox = $("#modal-rak");
      rakBox.innerHTML = "";
      (b.r || []).forEach(function (slug) {
        var a = document.createElement("a");
        a.className = "chip";
        var prefix = ROOT === ".." ? "" : "rak/";
        if (ROOT === "..") a.href = "./" + slug + ".html";
        else a.href = "./rak/" + slug + ".html";
        a.textContent = (namaRak[slug] && namaRak[slug].label) || slug;
        rakBox.appendChild(a);
      });

      var synEl = $("#modal-sinopsis");
      synEl.textContent = syn || "Sinopsis belum tersedia.";
      synEl.style.whiteSpace = "pre-line";

      var baca = $("#modal-baca");
      baca.innerHTML = "";
      function tautan(url, label) {
        var a = document.createElement("a");
        a.href = url;
        a.target = "_blank";
        a.rel = "noopener noreferrer";
        a.textContent = label;
        baca.appendChild(a);
      }
      tautan(b.u, "Baca di 52shuku.net");
      (b.x || []).forEach(function (url, idx) {
        tautan(url, "Tautan lain " + (idx + 1));
      });
      var salin = document.createElement("button");
      salin.type = "button";
      salin.className = "tombol-garis";
      salin.textContent = "Salin Tautan";
      salin.addEventListener("click", function () {
        var url = b.u || "";
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(url).then(function () { toast("Tautan disalin"); }).catch(function () { toast("Tautan gagal disalin"); });
        } else {
          toast(url);
        }
      });
      baca.appendChild(salin);
    }).catch(function (err) {
      $("#modal-sinopsis").textContent = "Sinopsis gagal dimuat. Coba lagi.";
      console.error(err);
    });
  }

  function bacaBanding() {
    try {
      var raw = JSON.parse(localStorage.getItem(BANDING_KEY) || "[]");
      return Array.isArray(raw) ? raw.slice(0, 2) : [];
    } catch (e) {
      return [];
    }
  }

  function simpanBanding(daftar) {
    localStorage.setItem(BANDING_KEY, JSON.stringify(daftar.slice(0, 2)));
    gambarBaki();
  }

  function tambahBanding(b) {
    var daftar = bacaBanding().filter(function (x) { return String(x.i) !== String(b.i); });
    daftar.push({ i: b.i, t: b.t });
    if (daftar.length > 2) daftar = daftar.slice(daftar.length - 2);
    simpanBanding(daftar);
    toast(daftar.length < 2 ? "Buku ditambahkan. Pilih satu lagi." : "Dua buku siap dibandingkan");
  }

  function pastikanBaki() {
    var baki = $("#baki-banding");
    if (baki) return baki;
    baki = document.createElement("div");
    baki.id = "baki-banding";
    baki.className = "baki";
    baki.innerHTML = '<b>Bandingkan</b><div class="slot" id="slot-1">Kosong</div><div class="slot" id="slot-2">Kosong</div><button type="button" class="tombol tombol-kecil" id="buka-banding">Lihat</button><button type="button" class="tombol-garis tombol-kecil" id="hapus-banding">Hapus</button>';
    document.body.appendChild(baki);
    $("#buka-banding").addEventListener("click", bukaBanding);
    $("#hapus-banding").addEventListener("click", function () {
      simpanBanding([]);
    });
    return baki;
  }

  function gambarBaki() {
    var baki = pastikanBaki();
    var daftar = bacaBanding();
    $("#slot-1").textContent = daftar[0] ? daftar[0].t : "Kosong";
    $("#slot-2").textContent = daftar[1] ? daftar[1].t : "Kosong";
    baki.classList.toggle("tampil", daftar.length > 0);
  }

  function tutupBanding() {
    var tirai = $("#tirai-banding");
    if (tirai) tirai.classList.remove("tampil");
  }

  function kartuBanding(b, syn, namaRak) {
    var kartu = document.createElement("article");
    kartu.className = "banding-kartu";
    var h = document.createElement("h3");
    h.textContent = b.t;
    var zh = document.createElement("p");
    zh.className = "zh";
    zh.textContent = b.z || "";
    var meta = document.createElement("p");
    meta.textContent = (b.ad || b.a) + " · " + angka(b.p) + " hal. · " + (b.s || "") + " · " + angka(b.l) + " suka";
    var tag = document.createElement("p");
    tag.textContent = "Tag: " + ((b.g || []).join(", ") || "—");
    var rak = document.createElement("p");
    rak.textContent = "Rak: " + ((b.r || []).map(function (slug) {
      return (namaRak[slug] && namaRak[slug].label) || slug;
    }).join(", ") || "Belum masuk rak tematik");
    var isi = document.createElement("div");
    isi.className = "sinopsis";
    isi.textContent = syn || "";
    kartu.appendChild(h);
    kartu.appendChild(zh);
    kartu.appendChild(meta);
    kartu.appendChild(tag);
    kartu.appendChild(rak);
    kartu.appendChild(isi);
    return kartu;
  }

  function bukaBanding() {
    var daftar = bacaBanding();
    if (daftar.length < 2) {
      toast("Pilih dua buku dulu");
      return;
    }
    var tirai = $("#tirai-banding");
    if (!tirai) {
      tirai = document.createElement("div");
      tirai.id = "tirai-banding";
      tirai.className = "tirai";
      tirai.innerHTML = '<div class="lembar" role="dialog" aria-modal="true"><div class="lembar-atas"><h2>Bandingkan 2 Buku</h2><button type="button" class="tutup" aria-label="Tutup">×</button></div><div class="banding-kisi" id="banding-isi"></div></div>';
      document.body.appendChild(tirai);
      tirai.addEventListener("click", function (ev) { if (ev.target === tirai) tutupBanding(); });
      $(".tutup", tirai).addEventListener("click", tutupBanding);
    }
    tirai.classList.add("tampil");
    var isi = $("#banding-isi");
    isi.textContent = "Memuat perbandingan…";
    Promise.all([
      muatBuku(daftar[0].i),
      muatBuku(daftar[1].i),
      muatSinopsis(daftar[0].i),
      muatSinopsis(daftar[1].i),
      muatRakNama()
    ]).then(function (hasil) {
      isi.innerHTML = "";
      isi.appendChild(kartuBanding(hasil[0], hasil[2], hasil[4]));
      isi.appendChild(kartuBanding(hasil[1], hasil[3], hasil[4]));
    }).catch(function () {
      isi.textContent = "Perbandingan gagal dimuat.";
    });
  }

  function isiPilih(select, opsi, nilai) {
    select.innerHTML = "";
    opsi.forEach(function (item) {
      var o = document.createElement("option");
      o.value = item[0];
      o.textContent = item[1];
      select.appendChild(o);
    });
    if (nilai) select.value = nilai;
  }

  function topTag(daftar, batas) {
    var hitung = {};
    daftar.forEach(function (b) {
      (b.g || []).forEach(function (tag) { hitung[tag] = (hitung[tag] || 0) + 1; });
    });
    return Object.keys(hitung).sort(function (a, b) { return hitung[b] - hitung[a]; }).slice(0, batas || 8);
  }

  function pasangKatalog(opsi) {
    var state = {
      semua: opsi.buku || [],
      tampil: [],
      batas: opsi.batas || 24,
      sudah: 0,
      q: "",
      halaman: "semua",
      status: "semua",
      urut: opsi.urutAwal || "populer",
      kecualiTag: [],
      kecualiKata: []
    };

    var kisi = $(opsi.kisi);
    var info = $(opsi.info);
    var sentinel = opsi.sentinel ? $(opsi.sentinel) : null;

    function saring() {
      var q = state.q.trim().toLowerCase();
      var hasil = state.semua.filter(function (b) {
        if (q && teksCari(b).indexOf(q) === -1) return false;
        if (!cocokHalaman(b.p, state.halaman)) return false;
        if (state.status !== "semua" && b.s !== state.status) return false;
        if (tersembunyi(b, state.kecualiTag, state.kecualiKata)) return false;
        return true;
      });
      var disembunyikan = state.semua.length - state.semua.filter(function (b) {
        return !tersembunyi(b, state.kecualiTag, state.kecualiKata);
      }).length;
      state.tampil = urutkan(hasil, state.urut);
      state.sudah = 0;
      kisi.innerHTML = "";
      if (info) {
        var pesan = angka(state.tampil.length) + " novel tampil";
        if (state.kecualiTag.length || state.kecualiKata.length) {
          pesan += " · " + angka(disembunyikan) + " disembunyikan";
        }
        info.textContent = pesan;
      }
      if (!state.tampil.length) {
        var kosong = document.createElement("div");
        kosong.className = "kosong";
        kosong.textContent = "Tidak ada novel yang cocok dengan saringan ini.";
        kisi.appendChild(kosong);
        return;
      }
      tambahPotongan();
    }

    function tambahPotongan() {
      var potong = state.tampil.slice(state.sudah, state.sudah + state.batas);
      potong.forEach(function (b) {
        kisi.appendChild(buatSampul(b, {
          skor: b.skorTampil,
          alasan: b.alasan
        }));
      });
      state.sudah += potong.length;
    }

    if (sentinel && "IntersectionObserver" in window) {
      var pengamat = new IntersectionObserver(function (entries) {
        if (entries[0].isIntersecting && state.sudah < state.tampil.length) tambahPotongan();
      }, { rootMargin: "600px" });
      pengamat.observe(sentinel);
    }

    var cari = opsi.cari ? $(opsi.cari) : null;
    if (cari) cari.addEventListener("input", function () { state.q = cari.value; saring(); });
    var halaman = opsi.halaman ? $(opsi.halaman) : null;
    if (halaman) halaman.addEventListener("change", function () { state.halaman = halaman.value; saring(); });
    var status = opsi.status ? $(opsi.status) : null;
    if (status) status.addEventListener("change", function () { state.status = status.value; saring(); });
    var urut = opsi.urut ? $(opsi.urut) : null;
    if (urut) urut.addEventListener("change", function () { state.urut = urut.value; saring(); });
    var kata = opsi.kata ? $(opsi.kata) : null;
    if (kata) kata.addEventListener("input", function () { state.kecualiKata = kataKecuali(kata.value); saring(); });

    var chipBox = opsi.chip ? $(opsi.chip) : null;
    function gambarChip() {
      if (!chipBox) return;
      chipBox.innerHTML = "";
      topTag(state.semua, 8).forEach(function (tag) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.className = "chip";
        btn.textContent = tag;
        btn.setAttribute("aria-pressed", state.kecualiTag.indexOf(tag) !== -1 ? "true" : "false");
        btn.addEventListener("click", function () {
          var i = state.kecualiTag.indexOf(tag);
          if (i === -1) state.kecualiTag.push(tag);
          else state.kecualiTag.splice(i, 1);
          gambarChip();
          saring();
        });
        chipBox.appendChild(btn);
      });
    }

    var reset = opsi.reset ? $(opsi.reset) : null;
    if (reset) reset.addEventListener("click", function () {
      state.kecualiTag = [];
      state.kecualiKata = [];
      if (kata) kata.value = "";
      gambarChip();
      saring();
    });

    var kocok = opsi.kocok ? $(opsi.kocok) : null;
    if (kocok) kocok.addEventListener("click", kocokSampul);

    gambarChip();
    gambarBaki();
    saring();

    return {
      gantiBuku: function (daftar) {
        state.semua = daftar || [];
        gambarChip();
        saring();
      },
      state: state
    };
  }

  function opsiStatus() {
    return [
      ["semua", "Semua status"],
      ["Tamat", "Tamat"],
      ["Tamat + cerita sampingan", "Tamat + cerita sampingan"],
      ["Cerita sampingan", "Cerita sampingan"]
    ];
  }
  function opsiHalaman() {
    return [
      ["semua", "Semua ketebalan"],
      ["1-100", "1–100 hal"],
      ["101-200", "101–200 hal"],
      ["201-300", "201–300 hal"],
      ["301", "301+ hal"]
    ];
  }
  function opsiUrut() {
    return [
      ["populer", "Paling populer"],
      ["halaman-banyak", "Halaman terbanyak"],
      ["halaman-sedikit", "Halaman tersedikit"],
      ["judul", "Judul A–Z"]
    ];
  }

  global.Pustaka = {
    ROOT: ROOT,
    jalur: jalur,
    angka: angka,
    ambilJson: ambilJson,
    muatBuku: muatBuku,
    muatBanyak: muatBanyak,
    muatSinopsis: muatSinopsis,
    muatEmberBuku: muatEmberBuku,
    buatSampul: buatSampul,
    bukaModal: bukaModal,
    pasangKatalog: pasangKatalog,
    kocokSampul: kocokSampul,
    gambarBaki: gambarBaki,
    isiPilih: isiPilih,
    opsiStatus: opsiStatus,
    opsiHalaman: opsiHalaman,
    opsiUrut: opsiUrut,
    teksCari: teksCari,
    toast: toast,
    $: $,
    $all: $all
  };

  document.addEventListener("DOMContentLoaded", function () {
    gambarBaki();
  });
})(window);
