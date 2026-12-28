(function () {
  "use strict";
  var P = window.Pustaka;
  var $ = P.$;
  var $all = P.$all;

  function setBuka(bagian, buka) {
    bagian.classList.toggle("buka", buka);
    var tombol = bagian.querySelector(".bagian-kepala");
    if (tombol) tombol.setAttribute("aria-expanded", buka ? "true" : "false");
  }

  $all(".bagian-kepala").forEach(function (tombol) {
    tombol.addEventListener("click", function () {
      var bagian = tombol.closest(".bagian");
      setBuka(bagian, !bagian.classList.contains("buka"));
    });
  });

  var bukaSemua = $("#buka-semua");
  var tutupSemua = $("#tutup-semua");
  if (bukaSemua) bukaSemua.addEventListener("click", function () {
    $all(".bagian").forEach(function (b) { setBuka(b, true); });
  });
  if (tutupSemua) tutupSemua.addEventListener("click", function () {
    $all(".bagian").forEach(function (b) { setBuka(b, false); });
  });

  $all(".pil[data-lompat]").forEach(function (pil) {
    pil.addEventListener("click", function () {
      var id = pil.getAttribute("data-lompat");
      var bagian = document.getElementById(id);
      if (!bagian) return;
      setBuka(bagian, true);
      bagian.scrollIntoView({ behavior: "smooth", block: "start" });
    });
  });

  var cari = $("#cari-rak");
  if (cari) {
    cari.addEventListener("input", function () {
      var q = cari.value.trim().toLowerCase();
      $all(".bagian").forEach(function (bagian) {
        var ada = false;
        $all(".rak-tautan", bagian).forEach(function (tautan) {
          var cocok = !q || tautan.textContent.toLowerCase().indexOf(q) !== -1;
          tautan.hidden = !cocok;
          if (cocok) ada = true;
        });
        bagian.hidden = !ada;
        if (q && ada) setBuka(bagian, true);
        if (!q) {
          bagian.hidden = false;
          $all(".rak-tautan", bagian).forEach(function (t) { t.hidden = false; });
          setBuka(bagian, bagian.id === "bagian-1");
        }
      });
    });
  }
})();
