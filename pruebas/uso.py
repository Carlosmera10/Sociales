"""Prueba de uso normal: que todas las páginas siguen funcionando con la política de seguridad.

Uso (desde la carpeta del repositorio):
    pip install playwright && python -m playwright install chromium
    python3 pruebas/uso.py

Para cada página: la abre en un móvil simulado, pulsa todos sus botones y opciones, y comprueba
que no hay errores de JavaScript, que la política de seguridad no ha bloqueado nada propio y que
no se conecta a ningún otro sitio. Además hace una sesión completa en las apps que guardan el
progreso y comprueba que se guarda y se vuelve a mostrar.
Termina con código 0 si todo va bien y 1 si algo falla.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import paginas, url, preparar, abrir_navegador, VIGIA, PULSAR  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

MAL = []


def ok(nombre, cond, detalle=''):
    print(('  OK   ' if cond else '  MAL  ') + nombre + ('' if cond or not detalle else f'  ->  {detalle}'))
    if not cond:
        MAL.append(nombre)




def probar_pagina(nav, nombre):
    ctx = nav.new_context(viewport={'width': 390, 'height': 844})
    externos = []
    preparar(ctx, externos)
    ctx.add_init_script(VIGIA)
    pg = ctx.new_page()
    errores = []
    pg.on('pageerror', lambda e: errores.append(str(e)[:200]))
    pg.on('dialog', lambda d: d.dismiss())
    pg.goto(url(nombre), wait_until='load')
    pg.wait_for_timeout(200)
    visible = pg.evaluate("getComputedStyle(document.documentElement).display !== 'none' && document.body.innerText.trim().length > 20")
    fuentes_ok = pg.evaluate("document.fonts.status")
    pulsados = 0
    try:
        pulsados = pg.evaluate(PULSAR, 400)
    except Exception as e:  # la página navegó a otra (enlace con botón): no es un fallo
        if 'Execution context was destroyed' not in str(e):
            errores.append('pulsar: ' + str(e)[:150])
    pg.wait_for_timeout(300)
    try:
        csp = pg.evaluate('window.__csp')
    except Exception:
        csp = []
    ok(f'{nombre}: se ve, {pulsados} controles pulsados, sin errores', visible and not errores, '; '.join(errores))
    ok(f'{nombre}: la política no bloquea nada propio', not csp, '; '.join(csp[:3]))
    ok(f'{nombre}: no se conecta a otros sitios', not externos, ', '.join(externos[:3]))
    ctx.close()
    return fuentes_ok


def sesion_completa(nav, nombre, clave, jugar):
    """Juega una sesión, recarga y comprueba que el progreso se guarda y se ve."""
    ctx = nav.new_context(viewport={'width': 390, 'height': 844})
    externos = []
    preparar(ctx, externos)
    ctx.add_init_script(VIGIA)
    pg = ctx.new_page()
    errores = []
    pg.on('pageerror', lambda e: errores.append(str(e)[:200]))
    pg.on('dialog', lambda d: d.accept())
    pg.goto(url(nombre), wait_until='load')
    jugar(pg)
    guardado = pg.evaluate(f'localStorage.getItem({json.dumps(clave)})')
    pg.reload(wait_until='load')
    pg.wait_for_timeout(200)
    texto = pg.evaluate('document.body.innerText')
    datos = json.loads(guardado) if guardado else None
    ok(f'{nombre}: sesión completa guardada en «{clave}» y sin errores', bool(datos) and not errores and not pg.evaluate('window.__csp'),
       f'guardado={str(guardado)[:80]} errores={errores}')
    ctx.close()
    return datos, texto


def jugar_tarjetas_progreso(pg):
    """CronoVerbo, Viajapalabras y Verbs & Words: perfil, empezar y contestar hasta el final."""
    pg.click('#btn-go-config')
    pg.locator('[data-child="nino"]:visible').first.click()
    pg.click('#btn-start-game')
    for _ in range(300):
        if pg.locator('#screen-summary').is_visible():
            return
        if pg.locator('#btn-reveal:visible').count():
            pg.locator('#btn-reveal').click()
        if pg.locator('#btn-mark-correct:visible').count():
            try:
                pg.locator('#btn-mark-correct').click(timeout=1000)
            except Exception:
                pass
        pg.wait_for_timeout(40)


def main():
    with sync_playwright() as p:
        nav = abrir_navegador(p)
        print('1. Todas las páginas')
        for n in paginas():
            probar_pagina(nav, n)

        print('2. Apps que guardan el progreso')
        for pagina, clave in (
            ('lengua_app_conjugaciones.html', 'cronoverbo_progreso'),
            ('ingles_vocabulario_esencial.html', 'viajapalabras_progreso'),
            ('ingles_verbos_vocabulario_6.html', 'verbs_words_6_progreso'),
        ):
            datos, _ = sesion_completa(nav, pagina, clave, jugar_tarjetas_progreso)
            ses = (datos or {}).get('nino', {}).get('sesiones', [])
            ok(f'{pagina}: la sesión queda registrada con nota', len(ses) == 1 and isinstance(ses[0].get('score10'), (int, float)), str(ses)[:120])

        print('3. Progreso guardado con el formato antiguo (otros nombres de perfil)')
        for pagina, clave, tabla in (
            ('lengua_app_conjugaciones.html', 'cronoverbo_progreso', 'porTiempo'),
            ('ingles_vocabulario_esencial.html', 'viajapalabras_progreso', 'porBloque'),
            ('ingles_verbos_vocabulario_6.html', 'verbs_words_6_progreso', 'porBloque'),
        ):
            ses = lambda n: [{'fecha': '2026-11-0%dT10:00:00Z' % (i + 1), 'correct': 8, 'total': 10, 'score10': 8} for i in range(n)]
            antiguo = {'perfil_a': {tabla: {}, 'sesiones': ses(2)}, 'perfil_b': {tabla: {}, 'sesiones': ses(1)}}
            ctx = nav.new_context(viewport={'width': 390, 'height': 844})
            preparar(ctx, [])
            ctx.add_init_script('localStorage.setItem(%s, %s)' % (json.dumps(clave), json.dumps(json.dumps(antiguo))))
            pg = ctx.new_page()
            errores = []
            pg.on('pageerror', lambda e: errores.append(str(e)[:120]))
            pg.goto(url(pagina), wait_until='load')
            pg.wait_for_timeout(200)
            texto = pg.evaluate('document.body.innerText')
            pg.click('#btn-go-progress')
            cuenta = []
            for perfil in ('nino', 'nina'):
                pg.locator(f'#progress-child-row [data-child="{perfil}"]').click()
                pg.wait_for_timeout(100)
                cuenta.append(pg.locator('#progress-content .session-row').count())
            ok(f'{pagina}: conserva el progreso antiguo (Niño 2 sesiones, Niña 1) y muestra «Niño» y «Niña»',
               cuenta == [2, 1] and 'Niño' in texto and 'Niña' in texto and not errores, f'{cuenta} {errores}')
            ctx.close()

        def tarjetas(pg):
            pg.click('.session-size-btn[data-size="10"]')
            for _ in range(40):
                pg.wait_for_timeout(250)  # la tarjeta tiene animación
                if pg.locator('#flip-btn:visible').count():
                    pg.evaluate("document.getElementById('flip-btn').click()")
                elif pg.locator('#unknown-btn:visible').count():
                    pg.evaluate("document.getElementById('unknown-btn').click()")
                elif pg.locator('#session-view:visible').count():
                    break
        datos, texto = sesion_completa(nav, 'ingles_tarjetas_verbos.html', 'irregularVerbs_progress', tarjetas)
        ok('ingles_tarjetas_verbos.html: recuerda los verbos fallados al volver', bool(datos) and '(' in texto, str(datos)[:80])
        nav.close()

    print()
    if MAL:
        print(f'FALLAN {len(MAL)} comprobaciones')
        return 1
    print('Todo bien')
    return 0


if __name__ == '__main__':
    sys.exit(main())
