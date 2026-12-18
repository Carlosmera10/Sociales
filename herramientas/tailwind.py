#!/usr/bin/env python3
"""Vuelve a generar los estilos de Tailwind de las páginas que lo usan.

Antes Tailwind se cargaba desde cdn.tailwindcss.com, que ejecutaba código de otra web dentro de
la página. Ahora cada página tiene su hoja ya generada en recursos/tailwind/<página>.css.
Si añades a una de esas páginas una clase de Tailwind que no usaba (por ejemplo, una tarjeta
nueva en index.html), vuelve a generarlas. Necesita Node.js. Desde la carpeta del repositorio:

    python3 herramientas/tailwind.py              # regenera las hojas
    python3 herramientas/tailwind.py --comprobar  # solo avisa si alguna está desfasada
"""
import subprocess, sys, tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
VERSION = '3.4.17'


def generar(pagina, salida):
    with tempfile.TemporaryDirectory() as d:
        cfg = Path(d) / 'tailwind.config.cjs'
        cfg.write_text('module.exports={content:[%r],theme:{extend:{}},plugins:[]};\n' % str(pagina))
        entrada = Path(d) / 'entrada.css'
        entrada.write_text('@tailwind base;\n@tailwind components;\n@tailwind utilities;\n')
        subprocess.run(['npx', '--yes', f'tailwindcss@{VERSION}', '-c', str(cfg), '-i', str(entrada),
                        '-o', str(salida), '--minify'], check=True, capture_output=True, cwd=d)


def main():
    comprobar = '--comprobar' in sys.argv
    mal = 0
    for hoja in sorted((RAIZ / 'recursos' / 'tailwind').glob('*.css')):
        pagina = RAIZ / (hoja.stem + '.html')
        if not pagina.exists():
            print('MAL', hoja.name, 'no corresponde a ninguna página')
            mal += 1
            continue
        if comprobar:
            with tempfile.TemporaryDirectory() as d:
                nueva = Path(d) / 'n.css'
                generar(pagina, nueva)
                if nueva.read_text() != hoja.read_text():
                    print('MAL', hoja.name, 'desfasada: ejecuta python3 herramientas/tailwind.py')
                    mal += 1
                else:
                    print('OK ', hoja.name)
        else:
            generar(pagina, hoja)
            print('generada', hoja.name)
    return 1 if mal else 0


if __name__ == '__main__':
    sys.exit(main())
