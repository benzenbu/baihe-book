(function () {
  "use strict";
  var P = window.Pustaka;
  var rak = window.RAK;
  if (!rak) return;

  P.isiPilih(P.$("#saring-halaman"), P.opsiHalaman());
  P.isiPilih(P.$("#saring-status"), P.opsiStatus());
  P.isiPilih(P.$("#saring-urut"), P.opsiUrut());

  P.ambilJson(rak.data).then(function (data) {
    var katalog = P.pasangKatalog({
      buku: data.buku || [],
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
      batas: 24
    });
    window.__katalog = katalog;
  }).catch(function (err) {
    P.$("#kisi").innerHTML = '<div class="pesan awas">Rak gagal dimuat. Muat ulang halaman.</div>';
    console.error(err);
  });
})();
