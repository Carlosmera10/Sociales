# Sociales: apps de repaso

Apps y exámenes de repaso de Primaria (Sociales, Naturales, Matemáticas, Lengua e Inglés), publicados con GitHub Pages en https://carlosmera10.github.io/Sociales/. La página de inicio es `index.html` y cada app es un archivo `.html` independiente.

## Seguridad

Todas las apps de `carlosmera10.github.io` comparten el almacenamiento del navegador. Por eso un fallo en cualquiera de ellas podría leer los datos de las demás, como el token de Habitica de la app Hábitos. Estas páginas están preparadas para no ser ese punto débil.

**Qué se ha hecho (revisión de diciembre de 2026):**

- **Nada se carga de otras webs.** Tailwind, Font Awesome, las fuentes de Google y la textura de madera están copiados en `recursos/`, así que ninguna web ajena puede ejecutar código aquí.
- **Política de seguridad (CSP) en cada página.** Solo se ejecuta el código propio, identificado por su huella SHA-256. Además, no se permite ninguna conexión a otros sitios, ni marcos, ni formularios que envíen datos.
- **Protección contra marcos.** El archivo `recursos/antimarco.js` oculta la página si otra web la mete dentro de un marco.
- **Sin referrer.** Al seguir un enlace externo no se envía la dirección de la página.
- **El progreso guardado se limpia al cargarlo.** CronoVerbo, Viajapalabras, Verbs & Words 6º e Irregular Verbs solo aceptan números y valores conocidos, por si otra página del dominio hubiera escrito algo malicioso.
- **Cada app usa solo su propia clave del almacenamiento** (`cronoverbo_progreso`, `viajapalabras_progreso`, `verbs_words_6_progreso` e `irregularVerbs_progress`) y nunca lee las de otras apps.
- **No hay service worker, exportaciones a CSV/Excel ni secretos** en el código ni en el historial.

**Pruebas automáticas.** GitHub las ejecuta solas en cada cambio, desde la pestaña *Actions*, en «Prueba de seguridad». También pueden lanzarse a mano:

```
pip install playwright && python -m playwright install chromium
python3 pruebas/seguridad.py   # revisión del código y ataques en un Chrome sin ventana
python3 pruebas/uso.py         # que todo sigue funcionando
```

Para el ataque, la prueba deja en el navegador un token de Habitica falso y una contraseña de Vacaciones falsa, y comprueba que ninguna página los lee.

**Si cambias el código de una página**, ya sea lo que hay entre `<script>` y `</script>` o un `onclick="..."`, actualiza las huellas o el navegador bloqueará el código nuevo:

```
python3 herramientas/actualizar_csp.py
```

**Si añades clases de Tailwind** a `index.html`, `lengua_comprension_medusa.html`, `mates_multi_decimales.html` o `mates_multiplica_decimales.html`, por ejemplo con una tarjeta nueva en el inicio, regenera sus estilos. Hace falta Node.js:

```
python3 herramientas/tailwind.py
```

GitHub también lo comprueba en cada cambio.

**Si añades una página nueva**, copia en su `<head>`, justo después de `<meta charset="UTF-8">`, estas tres líneas de cualquier otra página y luego ejecuta `actualizar_csp.py`:

```html
<meta http-equiv="Content-Security-Policy" content="">
<meta name="referrer" content="no-referrer">
<script src="recursos/antimarco.js"></script>
```

Las fuentes se cargan con `<link rel="stylesheet" href="recursos/fuentes.css">`. No uses `cdn.tailwindcss.com`, Google Fonts ni ningún otro CDN: la prueba de seguridad fallará.

**Material de terceros** (todo en `recursos/`, sin código JavaScript):

| Qué | Versión | Licencia |
|---|---|---|
| Tailwind CSS, compilado por página en `recursos/tailwind/` | 3.4.17 | MIT |
| Font Awesome Free (CSS y fuentes) | 6.4.0 | Iconos CC BY 4.0, fuentes SIL OFL 1.1, código MIT (`recursos/fontawesome/LICENSE.txt`) |
| Fuentes de Fontsource (Nunito, Poppins, Fredoka, Inter y otras) | npm, diciembre de 2026 | SIL OFL 1.1 (`recursos/fuentes/licencias/`) |
