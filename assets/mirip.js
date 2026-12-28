(function () {
  "use strict";
  var P = window.Pustaka;
  var peta = null;
  var katalogMini = null;
  var tetanggaCache = {};

  P.isiPilih(P.$("#saring-halaman"), P.opsiHalaman());
  P.isiPilih(P.$("#saring-status"), P.opsiStatus());
  P.isiPilih(P.$("#saring-urut"), [
    ["mirip", "Paling mirip"],
    ["populer", "Paling populer"],
    ["halaman-banyak", "Halaman terbanyak"],
    ["halaman-sedikit", "Halaman tersedikit"],
    ["judul", "Judul A–Z"]
  ], "mirip");

  function normalisasiUrl(teks) {
    var s = String(teks || "").trim();
    if (!s) return "";
    s = s.replace(/^https?:\/\//i, "");
    s = s.replace(/^(www\.|m\.|mobile\.)/i, "");
    s = s.replace(/^(52shuku\.net|52shuku\.com|52shuk\.net)\//i, "");
    var low = s.toLowerCase();
    var pos = low.indexOf("/gl/");
    if (pos !== -1) s = s.slice(pos + 4);
    else if (low.indexOf("gl/") === 0) s = s.slice(3);
    s = s.replace(/[?#].*$/, "");
    s = s.replace(/_(\d+)\.html?$/i, ".html");
    s = s.replace(/\.html?$/i, "");
    s = s.replace(/^\/+|\/+$/g, "");
    return s;
  }

  function kodeDari(path) {
    var bagian = String(path || "").split("/");
    return bagian[bagian.length - 1] || "";
  }

  function muatPeta() {
    if (peta) return Promise.resolve(peta);
    return P.ambilJson(P.jalur("data/mirip/peta.json")).then(function (data) {
      peta = data;
      return data;
    });
  }

  function cariId(teks) {
    var kunci = normalisasiUrl(teks);
    if (!kunci) return null;
    if (peta.path[kunci] != null) return peta.path[kunci];
    var kode = kodeDari(kunci);
    if (peta.kode[kode] != null) return peta.kode[kode];
    if (peta.kode[kunci] != null) return peta.kode[kunci];
    var kunciLow = kunci.toLowerCase();
    var kodeLow = kode.toLowerCase();
    if (peta.pathLow && peta.pathLow[kunciLow] != null) return peta.pathLow[kunciLow];
    if (peta.kodeLow && peta.kodeLow[kodeLow] != null) return peta.kodeLow[kodeLow];
    return null;
  }

  function muatTetangga(src) {
    var ember = Math.floor(src / 512);
    var nama = (ember < 10 ? "0" : "") + ember;
    if (!tetanggaCache[nama]) {
      tetanggaCache[nama] = P.ambilJson(P.jalur("data/mirip/tetangga-" + nama + ".json"));
    }
    return tetanggaCache[nama].then(function (data) {
      return data[String(src)] || [];
    });
  }

  function alasanTag(asal, lain) {
    var a = {};
    (asal.g || []).forEach(function (t) { a[t] = true; });
    var sama = (lain.g || []).filter(function (t) { return a[t]; });
    if (!sama.length) return "Kemiripan dihitung dari tag dan sinopsis.";
    return "Tag sama: " + sama.slice(0, 4).join(", ");
  }

  function tampilkanHasil(asal, daftar) {
    P.$("#hasil-asal").hidden = false;
    P.$("#asal-judul").textContent = asal.t;
    P.$("#asal-meta").textContent = (asal.ad || asal.a) + " · " + P.angka(asal.p) + " hal. · " + (asal.s || "");
    P.$("#pesan-mirip").hidden = true;
    if (!katalogMini) {
      katalogMini = P.pasangKatalog({
        buku: daftar,
        kisi: "#kisi",
        info: "#hasil-info",
        sentinel: "#sentinel",
        halaman: "#saring-halaman",
        status: "#saring-status",
        urut: "#saring-urut",
        kata: "#kecuali-kata",
        chip: "#kecuali-chip",
        reset: "#kecuali-reset",
        kocok: "#kocok",
        batas: 20,
        urutAwal: "mirip"
      });
    } else {
      katalogMini.gantiBuku(daftar);
    }
  }

  function saranCadangan(asal) {
    return P.ambilJson(P.jalur("data/galeri-manifest.json")).then(function (manifest) {
      var tugas = [];
      for (var i = 0; i < manifest.ember; i++) {
        var nama = (i < 10 ? "0" : "") + i;
        tugas.push(P.ambilJson(P.jalur("data/galeri/" + nama + ".json")));
      }
      return Promise.all(tugas);
    }).then(function (potong) {
      var semua = [];
      potong.forEach(function (arr) { semua = semua.concat(arr); });
      var tagAsal = {};
      (asal.g || []).forEach(function (t) { tagAsal[t] = true; });
      var judul = String(asal.t || "").toLowerCase();
      var nilai = semua.filter(function (b) { return b.i !== asal.i; }).map(function (b) {
        var skor = 0;
        (b.g || []).forEach(function (t) { if (tagAsal[t]) skor += 3; });
        if (b.a === asal.a) skor += 4;
        var jt = String(b.t || "").toLowerCase();
        if (judul && (jt.indexOf(judul.slice(0, 8)) !== -1 || judul.indexOf(jt.slice(0, 8)) !== -1)) skor += 2;
        skor += Math.min(2, (b.l || 0) / 5000);
        return { buku: b, skor: skor };
      }).filter(function (x) { return x.skor > 0; })
        .sort(function (a, b) { return b.skor - a.skor; })
        .slice(0, 40)
        .map(function (x) {
          var b = Object.assign({}, x.buku);
          b.skor = x.skor;
          b.skorTampil = Math.max(1, Math.min(99, Math.round(x.skor * 8)));
          b.alasan = alasanTag(asal, b);
          return b;
        });
      return nilai;
    });
  }

  function prosesId(id) {
    P.$("#pesan-mirip").hidden = false;
    P.$("#pesan-mirip").className = "pesan";
    P.$("#pesan-mirip").textContent = "Mencari novel yang mirip…";
    P.muatBuku(id).then(function (asal) {
      if (asal.n == null || asal.n < 0) {
        P.$("#pesan-mirip").className = "pesan awas";
        P.$("#pesan-mirip").textContent = "Novel ini baru ditambahkan dan belum punya indeks kemiripan. Berikut saran cadangan dari tag, penulis, dan judul.";
        return saranCadangan(asal).then(function (daftar) {
          tampilkanHasil(asal, daftar);
        });
      }
      return muatTetangga(asal.n).then(function (tetangga) {
        var ids = tetangga.map(function (row) { return row[0]; });
        return P.muatBanyak(ids).then(function (buku) {
          var byId = {};
          buku.forEach(function (b) { byId[b.i] = b; });
          var daftar = [];
          tetangga.forEach(function (row) {
            var b = byId[row[0]];
            if (!b || b.i === asal.i) return;
            var salin = Object.assign({}, b);
            salin.skor = row[1];
            salin.skorTampil = row[1];
            salin.alasan = alasanTag(asal, b);
            daftar.push(salin);
          });
          tampilkanHasil(asal, daftar);
        });
      });
    }).catch(function (err) {
      P.$("#pesan-mirip").className = "pesan awas";
      P.$("#pesan-mirip").textContent = "Pencarian kemiripan gagal. Coba lagi.";
      console.error(err);
    });
  }

  function cariTeks(q) {
    q = q.trim().toLowerCase();
    if (!q) return;
    P.ambilJson(P.jalur("data/mirip/cari.json")).then(function (daftar) {
      var hasil = daftar.filter(function (item) {
        var hay = [item[1], item[2], item[3], item[4], item[5]].join(" ").toLowerCase();
        return hay.indexOf(q) !== -1;
      }).slice(0, 8);
      var box = P.$("#saran");
      box.innerHTML = "";
      if (!hasil.length) {
        box.innerHTML = '<div class="kosong">Tidak ada judul atau penulis yang cocok.</div>';
        return;
      }
      hasil.forEach(function (item) {
        var btn = document.createElement("button");
        btn.type = "button";
        btn.textContent = item[1] + " · " + (item[4] || item[3]);
        btn.addEventListener("click", function () { prosesId(item[0]); });
        box.appendChild(btn);
      });
    });
  }

  P.$("#form-url").addEventListener("submit", function (ev) {
    ev.preventDefault();
    muatPeta().then(function () {
      var id = cariId(P.$("#url").value);
      if (id == null) {
        P.$("#pesan-mirip").hidden = false;
        P.$("#pesan-mirip").className = "pesan awas";
        P.$("#pesan-mirip").textContent = "Tautan atau kode buku tidak dikenali. Coba tempel URL 52shuku, atau cari lewat judul.";
        return;
      }
      prosesId(id);
    });
  });

  P.$("#form-cari").addEventListener("submit", function (ev) {
    ev.preventDefault();
    cariTeks(P.$("#cari-judul").value);
  });
  P.$("#cari-judul").addEventListener("input", function () {
    var q = P.$("#cari-judul").value.trim();
    if (q.length >= 2) cariTeks(q);
  });

  muatPeta().catch(function () {
    P.$("#pesan-mirip").hidden = false;
    P.$("#pesan-mirip").className = "pesan awas";
    P.$("#pesan-mirip").textContent = "Indeks kemiripan gagal dimuat.";
  });
})();
