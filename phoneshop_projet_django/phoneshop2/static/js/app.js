// Bandeau de consentement (Loi 2024/017) : le choix est mémorisé dans le navigateur
(function () {
  var bandeau = document.getElementById("bandeau-consentement");
  if (!bandeau) return;
  var choix = null;
  try { choix = localStorage.getItem("consentement"); } catch (e) {}
  if (!choix) bandeau.style.display = "flex";
  bandeau.querySelectorAll("button").forEach(function (b) {
    b.addEventListener("click", function () {
      try { localStorage.setItem("consentement", b.dataset.choix); } catch (e) {}
      bandeau.style.display = "none";
    });
  });
})();
