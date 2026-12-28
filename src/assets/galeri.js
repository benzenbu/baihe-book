(function () {
  "use strict";
  var P = window.Pustaka;
  P.isiPilih(P.$("#saring-halaman"), P.opsiHalaman());
  P.isiPilih(P.$("#saring-status"), P.opsiStatus());
  P.isiPilih(P.$("#saring-urut"), P.opsiUrut());

  var info = P.$("#hasil-info");
  info.textContent = "Memuat katalog…";

  P.ambilJson(P.jalur("data/galeri-manifest.json")).then(function (manifest) {
    var tugas = [];
    for (var i = 0; i < manifest.ember; i++) {
      var nama = (i < 10 ? "0" : "") + i;
      tugas.push(P.ambilJson(P.jalur("data/galeri/" + nama + ".json")));
    }
    return Promise.all(tugas).then(function (potongan) {
      var buku = [];
      potongan.forEach(function (potong) { buku = buku.concat(potong); });
      info.textContent = "Memuat katalog… " + P.angka(buku.length) + " / " + P.angka(manifest.n);
      P.pasangKatalog({
        buku: buku,
        kisi: "#kisi",
        info: "#hasil-info",
        sentinel: "#sentinel",
        cari: "#cari",
        halaman: "#saring-halaman",
        status: "#saring-status",
        urut: "#saring-urut",
        kata: "#kecuali-kata",
        chip: "#kecuali-chip",
        reset: "#kecuali-reset",
        kocok: "#kocok",
        batas: 30
      });
      var params = new URLSearchParams(location.search);
      var q = params.get("q");
      var halaman = params.get("halaman");
      if (q && P.$("#cari")) {
        P.$("#cari").value = q;
        P.$("#cari").dispatchEvent(new Event("input"));
      }
      if (halaman && P.$("#saring-halaman")) {
        P.$("#saring-halaman").value = halaman;
        P.$("#saring-halaman").dispatchEvent(new Event("change"));
      }
    });
  }).catch(function (err) {
    P.$("#kisi").innerHTML = '<div class="pesan awas">Galeri gagal dimuat. Muat ulang halaman.</div>';
    console.error(err);
  });
})();
