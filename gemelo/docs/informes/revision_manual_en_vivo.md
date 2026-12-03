# Revisión de la sección 8 "Modo en vivo" del manual del visor

Informe del revisor (sesión 7, recibido el 2026-12-03 a las 15:20 -0500), guardado por la orquestadora. Lo revisado es
`gemelo/docs/divulgacion/07_manual_del_visor.md`, sin commit sobre `c22959a`, escrito por el divulgador. El revisor no
modificó nada del repositorio; sus scripts (`ejercicio8.py`, `ab_fin.py`) están en el scratchpad de la sesión. Los números de
línea son los del manual revisado.

## Veredicto por punto

| # | Punto | Veredicto |
|---|---|---|
| 1 | Seguir el manual paso a paso en la pantalla real | **PASA** |
| 2 | F-028 y la tabla de 8.6 | **NO PASA**: ninguna cifra está mal, pero hay frases de más (H1, H3–H9) |
| 3a | Fin hace lo mismo que ⏭, y → en el borde calcula un tick | **PASA** |
| 3b | Sin `--motor` se usa el determinista | **PASA** |
| 3c | La reproducción no se detiene en el borde | **PASA** |
| 3d | Cómo se describe `tau_max` | **PASA**, pero falta decir qué es (H5) |
| 3e | ⏭ con 6000 ticks: más lento que antes y sin explicación | **PASA** en las cifras; la frase debe cambiar por un dato nuevo (H4) |
| 4 | Frases viejas en el resto del manual | **NO PASA** (H2) |

## Evidencia de los puntos 1 y 3

- **La orden en la terminal.**
  - Con `--motor hilos` y con `--motor hilos_sincronos` escribe exactamente el error que cita el manual, la salida normal
    queda vacía y termina con `code=2`.
  - Sin `--motor`, la ventana se abre. `__main__.py` fija `default="determinista"` y ningún YAML tiene una clave `motor`
    (confirma 3b).
- **El ejercicio 8.5 con el temporizador real y teclas generadas** (`ejercicio8.py`):
  - Al abrir:
    - título `Gemelo ACO · default.yaml · semilla 2026 · madre: pista_de_baile · en vivo`;
    - `cuadro 0 de 0 calculados (en vivo) · en pausa · 8 cuadros/s`;
    - geometría `572x648+0+0`.
  - Espacio, 4 s reproduciendo y pausa: `31 de 31`.
  - Cinco ← dan `26 de 31` y `sim.tick` no cambia.
  - → recorre lo ya calculado. En el borde, una sola → pasa a `32 de 32` y `sim.tick` va de 32 a 33 (confirma 3a).
  - Retroceder 3 y reproducir: tras 1,5 s está en `41 de 41`, así que pasó por lo ya calculado y siguió calculando
    (confirma 3c).
  - `<End>` y el quinto botón llaman al mismo `Visor.fin`. Tras `<End>`:
    - `cuadro 760 de 760 · en pausa · 8 cuadros/s`;
    - el título conserva `· en vivo`;
    - el rótulo dice `tick 760 · camino verificado · ruta 20 / óptima 8`;
    - el resultado es igual al de `Simulacion.correr()` y la madre envió 73 `RECLUTA`.
- **Capturas.** Las cuatro (`en_vivo_*.png`) coinciden con `medidas_en_vivo.json` y con lo que dice el texto, incluido el
  deslizador en el extremo derecho cuando va de 0 a 0. `capturar_en_vivo.py` hace lo que se describe.
- **Pruebas.** `tests/test_en_vivo.py`: 79 passed. Incluye las que cita el manual:
  `test_cerrar_la_ventana_en_vivo_cancela_el_temporizador`, `test_h2_*` y
  `test_el_reproductor_en_vivo_no_se_detiene_en_el_ultimo_calculado`.
- **Apertura, medida de nuevo** (`docs/informes/medir_apertura.py --repeticiones 3`, 15:15 -0500, código actual):
  - en vivo: mensaje a 0,5 · 0,5 · 0,5 s y ventana a 2,9 · 2,9 · 3,1 s;
  - repetición A: ventana a 4,3 · 4,3 · 4,2 s.

  Coincide con lo que dice el manual (3,2–3,3 s y 4,6–5,1 s), aunque esas cifras del manual son de las 11:43, antes del cambio
  del tick por delante, y el manual no lo dice (ver H9).

## Hallazgos

### H1 (media, F-028): la sección dice que el cuadro visto siempre es el último calculado

**Dónde:** líneas 462–469 y la fila de 8.6 de la línea 611.

**Cita:** "es el último cuadro **calculado hasta ahora**" y "**Al reproducir, siempre estás en el borde.** Mientras
reproduce, el cuadro que ves es siempre el último calculado […] no hay nada más adelante que ver."

**Por qué falla:**
1. La fuente va un tick por delante (`fuentes.py`, docstring de `EnsayoEnVivo`), y el propio manual lo dice en la línea 550.
   Medido: con `26 de 31`, el armador tiene 33 cuadros y `sim.tick` vale 32, es decir, ya hay calculado uno más que *N*.
2. "Siempre" es falso al reproducir desde atrás. El mismo párrafo de la línea 476 lo contradice, y la corrida del revisor
   pasó por i < N reproduciendo.

**Redacción propuesta:**
> **La línea de estado cuenta lo calculado, no el total.** Dice `cuadro i de N calculados (en vivo)`. Aquí *N* no es el
> último cuadro del ensayo, como en la repetición: es el último que el visor puede mostrarte hasta ahora (por dentro, el
> gemelo ya tiene calculado uno más, que mostrará en el paso siguiente). El total no se conoce hasta que el ensayo termina.
> Por eso, recién abierta, la ventana dice `cuadro 0 de 0 calculados (en vivo)`, y el deslizador aparece en el extremo
> derecho: su recorrido va de 0 a 0.
>
> **Reproduciendo desde el borde, el cuadro que ves es el último disponible.** La línea dice, por ejemplo, `cuadro 389 de 389
> calculados`. Cada paso de la reproducción muestra el cuadro que el gemelo ya tenía listo y le pide el tick siguiente, como
> quien mira por el vidrio.

**Fila de 8.6 propuesta:** "Reproduciendo desde el borde, i = N; el gemelo va un tick por delante | `medidas_en_vivo.json`
(389 de 389); `fuentes.py`, docstring de `EnsayoEnVivo`".

### H2 (media, punto 4): frases de §4, §5 y §6 que no valen en vivo

1. **Líneas 154–155**, "Si reproduces estando en el último cuadro, empieza otra vez desde el 0." y "Al llegar al último
   cuadro, por cualquier camino, la reproducción se detiene." En vivo, antes del final, ninguna de las dos se cumple
   (`reproductor.py`, `alternar` e `ir_a` con `completo=False`).
   - Propuesta para la 154: "- Si reproduces estando en el último cuadro, empieza otra vez desde el 0 (en vivo, solo cuando
     el ensayo ya terminó; antes, sigue calculando: sección 8.2)."
   - Propuesta para la 155: "- Al llegar al último cuadro, por cualquier camino, la reproducción se detiene (en vivo, solo al
     último cuadro del ensayo, no al último calculado)."
2. **Línea 150.** Añadir al final: "En el modo en vivo, mientras el ensayo no termina, dice `cuadro i de N calculados (en
   vivo)` (sección 8.2)."
3. **Línea 183.** Propuesta: "- **La escala del verde es fija para todo el ensayo.** En la repetición, el verde más intenso
   corresponde a la feromona más alta que hubo en cualquier momento de ese ensayo (en vivo es otra, sección 8.2)." El resto de
   la frase queda igual.
4. **Línea 179.** Propuesta: "| Título de la ventana | El archivo de configuración, la semilla y el modo de la madre; en vivo,
   además, `· en vivo` |".
5. **Línea 199.** Añadir: "En el modo en vivo no aparece "Ensayo listo…" y la ventana tarda menos (sección 8.1)."
6. **Línea 211.** Añadir: "En el modo en vivo también aparece si se pide `--motor hilos` o `hilos_sincronos` (sección 8.1)."

### H3 (leve, F-028): la descripción de los 84 ensayos parece un diseño factorial que no es

**Dónde:** línea 492 y la fila de 8.6 de la línea 619.

**Cita:** "84 ensayos (tres configuraciones, semillas 0, 1, 2 y 7, los cuatro modos de la madre y tres maneras de terminar)".
Leído como producto, 3 × 4 × 4 × 3 da 144, no 84. Según `evidencia_en_vivo.md` (B-1), son 3 configuraciones × 4 semillas × 7
variantes.

Además, los 108 casos del revisor (`revision_B.md`) comparan solo el resultado, no los cuadros, y son anteriores al tick por
delante. "también iguales" sugiere más de lo que se comparó.

**Propuesta:**
> Un script del repositorio lo comprueba en 84 ensayos (tres configuraciones, semillas 0, 1, 2 y 7 y siete variantes; entre
> ellos salen los cuatro modos de la madre y tres maneras de terminar): el resultado calculado tick a tick fue igual, campo
> por campo, al del ensayo corrido entero, y los cuadros en vivo iguales a los de la repetición. QA lo repitió en la ronda 007
> (84 de 84). Antes del cambio del tick por delante, el revisor comparó por su cuenta el resultado (no los cuadros) en 108
> casos, también iguales.

### H4 (leve, punto 3e): "nadie lo midió" ya no vale

**Dónde:** líneas 551–552, y la línea 649 de "Lo que todavía no sabemos".

El revisor midió sin ventana `EnsayoEnVivo.hasta_el_final()` con la misma configuración que QA (semilla 0, 500 viajes,
límite 6000, modo `ausente`), alternando el código de `7ae56b1` (antes del cambio) y el actual (script `ab_fin.py`):

| Código | Corrida 1 | Corrida 2 |
|---|---|---|
| Antes (`7ae56b1`) | 10,346 s | 10,698 s |
| Actual | 11,014 s | 10,509 s |

Los 6000 ticks se cumplieron en todas. Con dos corridas por versión no se ve una diferencia sistemática.

**Propuesta para las líneas 551–552:**
> Las de la ronda 007 salieron más altas. Con una medición por modo y sin controlar el estado de la máquina, no se sabe si la
> diferencia es real: el revisor, alternando el código de antes y el de ahora sin ventana (modo `ausente`, dos corridas de
> cada uno), midió 10,3 y 10,7 s antes y 11,0 y 10,5 s ahora, sin una diferencia sistemática. Lo práctico: si el ensayo es
> largo y pulsas **Fin**, espera; la ventana no se colgó.

**Propuesta para la línea 649:** "Tampoco si el bloqueo del último botón con 6000 ticks cambió de verdad entre la ronda 006 y
la 007 (las cifras de QA subieron; una comparación corta del revisor sin ventana no mostró diferencia)."

### H5 (leve, punto 3d): no se dice qué es `tau_max`

**Dónde:** línea 487. "un valor del mundo llamado `tau_max`, que no cambia durante el ensayo" es cierto, pero no explica por
qué el verde sale más claro. Medido por el revisor:
- `mundo.tau_max` vale 1,0; es el tope de feromona por celda (`mundo.py:185`, comentario de `configs/default.yaml:17`).
- `feromona_maxima` del ensayo por defecto en repetición vale 0,6376.
- En el mapa del cuadro final, la media de (verde − rojo) es 12,3 en `default_final.png` y 9,0 en `en_vivo_c_final.png`.

**Propuesta:**
> En vivo ese máximo no se conoce hasta el final, así que la escala es fija: `tau_max`, el tope de feromona que puede tener
> una celda (1,0 en `configs/default.yaml`). En el ensayo por defecto la feromona más alta fue de unas 0,64 (medido por el
> revisor), así que en vivo ninguna celda llega al verde más intenso. Los datos de cada cuadro son los mismos que en la
> repetición, pero el mismo cuadro se ve con un verde más claro.

**Relacionado, línea 531:** "el fondo verde de esta se ve muy claro, por la escala fija". La captura del paso 5 en repetición
también es muy clara (§5, por la evaporación). Propuesta: "el fondo verde de esta se ve todavía más claro que en esa captura,
que ya era clara (sección 5), por la escala fija de la sección 8.2."

### H6 (leve, F-028): dos cifras de las capturas se explican de más

1. **Línea 516**, "traer la ventana al frente para fotografiarla tomó cerca de un segundo". Ese tiempo no se midió. `al_frente`
   en `capturar_en_vivo.py` duerme al menos 0,5 s y en ese lapso pasaron 9 cuadros. Propuesta: "La captura se pidió en el
   cuadro 380, pero mientras el script traía la ventana al frente para fotografiarla (espera al menos medio segundo) la
   reproducción siguió corriendo, y salió el 389."
2. **Líneas 532–533** (también la línea 587 y la fila de 8.6 de la línea 624), "calcular los 371 ticks que faltaban (del 389 al
   760) tomó 0,95 segundos".
   - `segundos_fin` mide `v.fin()` más `raiz.update()`, es decir, incluye el dibujo del final.
   - Con el tick por delante, el cuadro 390 ya estaba calculado: se calcularon 370 ticks más la llamada que cierra el ensayo.
   - Propuesta: "En esta corrida, pasar del cuadro 389 al 760 (371 cuadros nuevos) tomó 0,95 segundos contando el dibujo del
     final, con la ventana quieta mientras tanto; es una sola medición."

### H7 (leve): la velocidad a 8 cuadros/s se cita solo con las corridas más bajas

**Dónde:** líneas 557–560. El manual cita 4,79–7,74 y 7,06–7,64, de las corridas de Desarrollo. Omite que en las corridas 0 a
3 el bucle contó 42–52 cuadros (`evidencia_en_vivo.md`), y omite también la medición del revisor (7,70–7,73) y la de QA en la
ronda 006 (7,75 y 7,69).

**Propuesta, a continuación de "no se midió por qué":** "Mediciones posteriores dieron 7,70–7,73 (revisor) y 7,75 y 7,69 (QA,
ronda 006)." El resto queda igual.

### H8 (leve): "sin otros programas"

**Dónde:** líneas 540–541. QA escribió "sin otros procesos concurrentes", lo que no puede ser literal en Windows. Propuesta:
"y, según QA, sin otros procesos pesados corriendo a la vez".

### H9 (leve): detalles de redacción

1. **Línea 637**, "solo cambian la línea de estado, el título y quizá el tono del verde". También cambian el último botón
   (calcula y bloquea la ventana) y la reproducción en el borde. Propuesta: "llega al mismo final; cambian la línea de estado,
   el título, quizá el tono del verde y lo que hacen el último botón y la reproducción al llegar al borde."
2. **Línea 631, fila de 8.6** "Opción B cerrada con PASA de QA…". Esa afirmación no aparece en el texto de la sección 8: hay que
   quitarla o poner la frase en el texto.
3. **Líneas 231–232**, "está al final de la sección 8". Después del ejercicio viene la tabla 8.6. Propuesta: "está en la
   sección 8.5."
4. **Líneas 427–430 y 554** (sugerencia). La apertura de 3,2–3,3 s se midió a las 11:43, antes del cambio del tick por
   delante; la medición actual del revisor da 2,9–3,1 s. Podría añadirse "medido antes del cambio del tick por delante; el
   revisor midió de nuevo con el código actual 2,9 · 2,9 · 3,1 s".

## Lo que no pudo comprobar

- **Teclado real en manos de una persona.** Usó `event_generate` con `focus_force`. Sin forzar el foco, las teclas después
  del primer espacio se perdieron (la fragilidad ya conocida de las pruebas de QA de foco); no lo cuenta como defecto del
  producto.
- **El final por sí solo mientras se reproduce, en la pantalla.** Igual que el manual, solo llegó al final con Fin.
- **Un tick que falla a mitad del ensayo**, otra pantalla u otra escala.
- **⏭ con 6000 ticks con ventana.** La comparación de H4 fue sin ventana, con dos corridas por versión y solo en modo
  `ausente`.
- **La velocidad real a 8 cuadros/s después del cambio del tick por delante.** Su estimación de ≈ 7,6 cuadros/s sale de un
  script con esperas propias; no es una medición válida.
- **Lo que dice `revision_r007.md`, línea 99** ("con otros tres procesos, 23,6 s"). El manual no lo usa y no lo reprodujo.
