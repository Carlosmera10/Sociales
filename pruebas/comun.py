"""Utilidades compartidas por las pruebas.

Las páginas se abren en su dirección de verdad (https://carlosmera10.github.io/Sociales/...),
pero los archivos salen de esta carpeta: no hace falta internet. Cualquier petición a otro
sitio se bloquea y se apunta, para que las pruebas puedan comprobar que no hay ninguna.
"""
import mimetypes
from pathlib import Path
from urllib.parse import urlparse, unquote

RAIZ = Path(__file__).resolve().parent.parent
ORIGEN = 'https://carlosmera10.github.io'
BASE = ORIGEN + '/Sociales/'

# Datos falsos de otras apps del mismo dominio: ninguna página de este repo debe leerlos.
TOKEN_HABITICA_FALSO = 'tok-FALSO-habitica-0b7c1d2e'
PASS_VACACIONES_FALSA = 'contrasena-FALSA-vacaciones-9f8e'
CLAVES_AJENAS = {
    'habitos_v1_hab': '{"user":"u-falso","token":"%s"}' % TOKEN_HABITICA_FALSO,
    'vacaciones_v1_sync': '{"token":"ghp_FALSO","pass":"%s"}' % PASS_VACACIONES_FALSA,
}

# Las claves que usa este repo (y solo estas).
CLAVES_PROPIAS = {
    'irregularVerbs_progress',
    'verbs_words_6_progreso',
    'viajapalabras_progreso',
    'cronoverbo_progreso',
}


def paginas():
    return sorted(p.name for p in RAIZ.glob('*.html'))


def url(nombre):
    from urllib.parse import quote
    return BASE + quote(nombre)


def preparar(contexto, registro):
    """Sirve el repo en la dirección real y bloquea (y apunta) todo lo demás."""

    def manejar(route):
        u = urlparse(route.request.url)
        if u.scheme == 'https' and u.netloc == 'carlosmera10.github.io' and u.path.startswith('/Sociales/'):
            rel = unquote(u.path[len('/Sociales/'):]) or 'index.html'
            f = (RAIZ / rel).resolve()
            if RAIZ in f.parents and f.is_file():
                tipo = mimetypes.guess_type(f.name)[0] or 'application/octet-stream'
                return route.fulfill(status=200, body=f.read_bytes(), content_type=tipo)
            return route.fulfill(status=404, body='no existe')
        if u.scheme in ('data', 'blob', 'about'):
            return route.continue_()
        registro.append(route.request.url)
        return route.abort()

    contexto.route('**/*', manejar)


# Se inyecta antes que nada en cada página: apunta las violaciones de la política (CSP)
# y vigila si algún código intenta leer claves de otras apps.
VIGIA = r"""
(() => {
  window.__csp = [];
  document.addEventListener('securitypolicyviolation', e => {
    window.__csp.push(e.violatedDirective + ' ' + (e.blockedURI || '') + ' ' + (e.sample || ''));
  });
  window.__leidas = [];
  const g = Storage.prototype.getItem;
  Storage.prototype.getItem = function (k) { window.__leidas.push(String(k)); return g.call(this, k); };
  const kf = Storage.prototype.key;
  Storage.prototype.key = function (i) { window.__leidas.push('#key(' + i + ')'); return kf.call(this, i); };
})();
"""


# Pulsa todos los botones, opciones y desplegables visibles de la página (varias rondas).
PULSAR = r"""
async (max) => {
  const vis = e => { const r = e.getBoundingClientRect(); const st = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && st.visibility !== 'hidden' && st.display !== 'none'; };
  let n = 0;
  for (let ronda = 0; ronda < 3; ronda++) {
    const els = [...document.querySelectorAll('button, [onclick], input[type=radio], input[type=checkbox], .option, .chip, select')];
    for (const e of els) {
      if (n >= max) return n;
      if (!e.isConnected || !vis(e) || e.disabled) continue;
      if (e.closest('a[href]')) continue;
      if (e.tagName === 'SELECT') { if (e.options.length > 1) { e.selectedIndex = e.options.length - 1; e.dispatchEvent(new Event('change', {bubbles: true})); } }
      else e.click();
      n++;
      await new Promise(r => setTimeout(r, 15));
    }
  }
  return n;
}
"""


def abrir_navegador(p):
    """Chrome sin ventana: el de Playwright y, si no está instalado, el Chrome del sistema."""
    import os
    args = ['--no-sandbox', '--disable-background-networking']
    if os.environ.get('CHROME'):
        return p.chromium.launch(executable_path=os.environ['CHROME'], args=args)
    try:
        return p.chromium.launch(args=args)
    except Exception:
        return p.chromium.launch(executable_path='/usr/bin/google-chrome', args=args)
