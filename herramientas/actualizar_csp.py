#!/usr/bin/env python3
"""Rellena la política de seguridad (CSP) de cada página con las huellas SHA-256 de su código.

Úsalo cada vez que cambies el código JavaScript de una página (el que va entre <script> y
</script>, o un onclick="..."). Si no, el navegador bloqueará el código cambiado y la página
dejará de funcionar. Desde la carpeta del repositorio:

    python3 herramientas/actualizar_csp.py            # actualiza todas las páginas
    python3 herramientas/actualizar_csp.py --comprobar  # solo avisa si alguna está desfasada

La prueba de seguridad (pruebas/seguridad.py) también falla si alguna huella no coincide.
"""
import base64, hashlib, re, sys
from html.parser import HTMLParser
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

# Solo lo propio: sin conexiones a ningún sitio, sin marcos, sin formularios que envíen datos.
PLANTILLA = ("default-src 'none'; script-src 'self' {scripts}; style-src 'self' 'unsafe-inline'; "
             "img-src 'self' data:; font-src 'self'; connect-src 'none'; media-src 'none'; "
             "object-src 'none'; frame-src 'none'; worker-src 'none'; manifest-src 'self'; "
             "base-uri 'none'; form-action 'none'")

META = re.compile(r'<meta http-equiv="Content-Security-Policy" content="[^"]*">')


def huella(texto):
    return "'sha256-" + base64.b64encode(hashlib.sha256(texto.encode('utf-8')).digest()).decode() + "'"


class Manejadores(HTMLParser):
    """Recoge los atributos on...="..." (onclick, onsubmit...) tal como los lee el navegador."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.valores = []

    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k.lower().startswith('on') and v is not None:
                self.valores.append(v)


def politica(fuente):
    scripts = [m.group(2) for m in re.finditer(r'<script(\s[^>]*)?>(.*?)</script>', fuente, re.S | re.I)
               if not re.search(r'\bsrc\s*=', m.group(1) or '', re.I)]
    p = Manejadores()
    p.feed(fuente)
    partes = sorted({huella(s) for s in scripts})
    if p.valores:
        partes += ["'unsafe-hashes'"] + sorted({huella(v) for v in p.valores})
    return PLANTILLA.format(scripts=' '.join(partes)).replace("'self' ;", "'self';")


def main():
    comprobar = '--comprobar' in sys.argv
    mal = []
    for f in sorted(RAIZ.glob('*.html')):
        with open(f, encoding='utf-8', newline='') as fh:  # respeta los saltos de línea del archivo
            s = fh.read()
        if not META.search(s):
            mal.append(f'{f.name}: no tiene política de seguridad')
            continue
        nueva = META.sub(lambda m: '<meta http-equiv="Content-Security-Policy" content="%s">'
                         % politica(s.replace('\r\n', '\n')).replace('&', '&amp;').replace('"', '&quot;'), s, count=1)
        if nueva != s:
            if comprobar:
                mal.append(f'{f.name}: huellas desfasadas')
            else:
                with open(f, 'w', encoding='utf-8', newline='') as fh:
                    fh.write(nueva)
                print('actualizada', f.name)
    for m in mal:
        print('MAL', m)
    return 1 if mal else 0


if __name__ == '__main__':
    sys.exit(main())
