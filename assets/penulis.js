(function () {
  "use strict";
  var P = window.Pustaka;
  var daftar = [];
  var urut = "jumlah";
  var q = "";

  P.isiPilih(P.$("#saring-urut"), [
    ["jumlah", "Terbanyak karyanya"],
    ["suka", "Terbanyak disukai"]
  ]);

  function cocok(p) {
    if (!q) return true;
    var hay = [p.n, p.k, p.ts, p.gs].join(" ").toLowerCase();
    return hay.indexOf(q) !== -1;
  }

  function gambar() {
    var hasil = daftar.filter(cocok).slice();
    if (urut === "suka") hasil.sort(function (a, b) { return b.l - a.l || b.c - a.c; });
    else hasil.sort(function (a, b) { return b.c - a.c || b.l - a.l; });
    var kisi = P.$("#kisi-penulis");
    kisi.innerHTML = "";
    P.$("#hasil-info").textContent = P.angka(hasil.length) + " penulis tampil";
    hasil.forEach(function (p) {
      var btn = document.createElement("button");
      btn.type = "button";
      btn.className = "penulis-kartu";
      btn.innerHTML = "";
      var nama = document.createElement("b");
      nama.textContent = p.n;
      var meta = document.createElement("span");
      meta.textContent = P.angka(p.c) + " novel · " + P.angka(p.l) + " suka · " + p.pmin + "–" + p.pmax + " hal.";
      btn.appendChild(nama);
      btn.appendChild(meta);
      btn.addEventListener("click", function () { bukaPenulis(p.k); });
      kisi.appendChild(btn);
    });
    if (!hasil.length) {
      var kosong = document.createElement("div");
      kosong.className = "kosong";
      kosong.textContent = "Tidak ada penulis yang cocok.";
      kisi.appendChild(kosong);
    }
  }

  function bukaPenulis(kunci) {
    var penulis = daftar.filter(function (p) { return p.k === kunci; })[0];
    if (!penulis) return;
    location.hash = "penulis=" + encodeURIComponent(kunci);
    var panel = P.$("#mini-rak");
    panel.hidden = false;
    P.$("#mini-nama").textContent = penulis.n;
    P.$("#mini-meta").textContent = P.angka(penulis.c) + " novel di etalase";
    P.$("#kisi").innerHTML = '<div class="muat">Memuat rak penulis…</div>';
    var ember = (penulis.bk < 10 ? "0" : "") + penulis.bk;
    P.ambilJson(P.jalur("data/penulis/" + ember + ".json")).then(function (data) {
      var buku = data[kunci] || [];
      P.isiPilih(P.$("#saring-halaman"), P.opsiHalaman());
      P.isiPilih(P.$("#saring-status"), P.opsiStatus());
      P.isiPilih(P.$("#saring-urut-buku"), P.opsiUrut());
      if (window.__katalogMini && window.__katalogMini.gantiBuku) {
        window.__katalogMini.gantiBuku(buku);
      } else {
        window.__katalogMini = P.pasangKatalog({
          buku: buku,
          kisi: "#kisi",
          info: "#hasil-buku",
          sentinel: "#sentinel",
          cari: "#cari-buku",
          halaman: "#saring-halaman",
          status: "#saring-status",
          urut: "#saring-urut-buku",
          kata: "#kecuali-kata",
          chip: "#kecuali-chip",
          reset: "#kecuali-reset",
          kocok: "#kocok",
          batas: 24
        });
      }
      panel.scrollIntoView({ behavior: "smooth", block: "start" });
    }).catch(function () {
      P.$("#kisi").innerHTML = '<div class="pesan awas">Rak penulis gagal dimuat.</div>';
    });
  }

  P.$("#cari").addEventListener("input", function () {
    q = P.$("#cari").value.trim().toLowerCase();
    gambar();
  });
  P.$("#saring-urut").addEventListener("change", function () {
    urut = P.$("#saring-urut").value;
    gambar();
  });
  P.$("#tutup-mini").addEventListener("click", function () {
    P.$("#mini-rak").hidden = true;
    history.replaceState(null, "", "penulis.html");
  });

  P.ambilJson(P.jalur("data/penulis.json")).then(function (data) {
    daftar = data;
    gambar();
    var cocokHash = (location.hash || "").match(/^#penulis=(.+)$/);
    if (cocokHash) bukaPenulis(decodeURIComponent(cocokHash[1]));
  }).catch(function () {
    P.$("#kisi-penulis").innerHTML = '<div class="pesan awas">Daftar penulis gagal dimuat.</div>';
  });
})();
