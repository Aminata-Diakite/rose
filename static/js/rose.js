/* Rose : sortie rapide, copier, coller. Aucun script externe. */
(function () {
  "use strict";
  var urlQuitter = document.body.getAttribute("data-quitter");

  function quitter() {
    try { sessionStorage.clear(); localStorage.clear(); } catch (e) {}
    // replace() : le bouton Retour ne ramène pas sur Rose.
    window.location.replace(urlQuitter);
  }

  document.querySelectorAll("[data-quitter-btn]").forEach(function (b) {
    b.addEventListener("click", function (ev) { ev.preventDefault(); quitter(); });
  });

  // Échap deux fois en moins d'une seconde = Quitter.
  var dernier = 0;
  document.addEventListener("keydown", function (ev) {
    if (ev.key === "Escape" || ev.key === "Esc") {
      var t = Date.now();
      if (t - dernier < 1000) { quitter(); }
      dernier = t;
    }
  });

  // Bouton « Copier » (fonction 8).
  document.querySelectorAll("[data-copier]").forEach(function (b) {
    b.addEventListener("click", function () {
      var zone = document.getElementById(b.getAttribute("data-copier"));
      var label = b.querySelector("span");
      function ok() {
        b.classList.add("ok"); if (label) { label.textContent = "Copié"; }
        setTimeout(function () { b.classList.remove("ok"); if (label) { label.textContent = "Copier"; } }, 2000);
      }
      if (navigator.clipboard && window.isSecureContext) {
        navigator.clipboard.writeText(zone.value).then(ok, function () { zone.select(); document.execCommand("copy"); ok(); });
      } else { zone.select(); document.execCommand("copy"); ok(); }
    });
  });

  // Bouton « Coller » (fonction 5).
  document.querySelectorAll("[data-coller]").forEach(function (b) {
    var champ = document.getElementById(b.getAttribute("data-coller"));
    if (!(navigator.clipboard && navigator.clipboard.readText)) { b.hidden = true; return; }
    b.addEventListener("click", function () {
      navigator.clipboard.readText().then(function (t) { champ.value = (t || "").trim(); champ.focus(); }, function () { champ.focus(); });
    });
  });

  // Bouton « Voir » du mot de passe.
  document.querySelectorAll("[data-voir]").forEach(function (b) {
    var champ = document.getElementById(b.getAttribute("data-voir"));
    b.addEventListener("click", function () {
      var cache = champ.type === "password";
      champ.type = cache ? "text" : "password";
      b.textContent = cache ? "Cacher" : "Voir";
    });
  });

  // Alerte (panneau qui monte) : toucher le fond sombre la referme, sans rien effacer.
  document.querySelectorAll("[data-fermer-alerte]").forEach(function (v) {
    v.addEventListener("click", function () {
      var f = document.querySelector(".v3-feuille");
      v.classList.add("ferme"); if (f) { f.classList.add("ferme"); }
    });
  });

  // Connexion : le navigateur ne pré-remplit pas le pseudo ni le mot de passe
  // (champ en lecture seule tant qu'on ne le touche pas).
  document.querySelectorAll("[data-sans-remplissage]").forEach(function (c) {
    function ouvrir() { c.removeAttribute("readonly"); }
    c.addEventListener("focus", ouvrir);
    c.addEventListener("pointerdown", ouvrir);
  });

  // « Préparer mon dossier » : enregistrer la page en PDF sur l'appareil (rien n'est envoyé).
  document.querySelectorAll("[data-imprimer]").forEach(function (b) {
    b.addEventListener("click", function () { window.print(); });
  });

  // Page réaffichée depuis le cache (bouton Retour) : on recharge.
  window.addEventListener("pageshow", function (ev) { if (ev.persisted) { window.location.reload(); } });
})();

/* Démo : appuyer 3 fois sur D ouvre les réponses simulées (seulement en mode DEBUG). */
(function () {
  "use strict";
  var url = document.body.getAttribute("data-demo");
  if (!url) { return; }
  var appuis = [];
  document.addEventListener("keydown", function (ev) {
    var cible = ev.target && ev.target.tagName;
    if (cible === "INPUT" || cible === "TEXTAREA") { return; }
    if (ev.key === "d" || ev.key === "D") {
      var t = Date.now();
      appuis = appuis.filter(function (x) { return t - x < 1200; });
      appuis.push(t);
      if (appuis.length >= 3) { window.location.href = url; }
    }
  });
})();
