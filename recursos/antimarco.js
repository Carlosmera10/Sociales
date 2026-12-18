// Protección contra marcos (clickjacking): si otra web abre esta página dentro de un
// <iframe> para engañar al usuario, la página se oculta. GitHub Pages no deja enviar la
// cabecera X-Frame-Options ni frame-ancestors, así que se hace con código.
(function () {
  if (window.top === window.self) return;
  var mismoSitio = false;
  try { mismoSitio = window.top.location.origin === window.location.origin; } catch (e) { /* otra web */ }
  if (!mismoSitio) document.documentElement.style.setProperty('display', 'none', 'important');
})();
