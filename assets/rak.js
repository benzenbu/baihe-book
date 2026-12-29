(function () {
  "use strict";
  var P = window.Pustaka;
  var rak = window.RAK;
  if (!rak) return;

  P.isiPilih(P.$("#saring-halaman"), P.opsiHalaman());
  P.isiPilih(P.$("#saring-status"), P.opsiStatus());
  P.isiPilih(P.$("#saring-urut"), P.opsiUrut());

  var bagian = P.$("#rak-lipat");
  var kepala = bagian ? bagian.querySelector(".bagian-kepala") : null;
  var sudahMuat = false;

  function setBuka(buka) {
    if (!bagian) return;
    bagian.classList.toggle("buka", buka);
    if (kepala) kepala.setAttribute("aria-expanded", buka ? "true" : "false");
  }

  function muatRak() {
    if (sudahMuat) return;
    sudahMuat = true;
    P.$("#kisi").innerHTML = '<div class="muat">Memuat rak…</div>';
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
      sudahMuat = false;
      P.$("#kisi").innerHTML = '<div class="pesan awas">Rak gagal dimuat. Muat ulang halaman.</div>';
      console.error(err);
    });
  }

  if (kepala) {
    kepala.addEventListener("click", function () {
      var buka = !bagian.classList.contains("buka");
      setBuka(buka);
      if (buka) muatRak();
    });
  } else {
    muatRak();
  }
})();
