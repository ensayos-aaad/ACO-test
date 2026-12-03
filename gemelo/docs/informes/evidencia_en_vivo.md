# Evidencia del visor en vivo (opción B de la decisión K, criterios B-1 a B-5)

Orquestadora, sesión 7, 2026-12-03. Criterios declarados antes del código en `PLAN-MEJORAS.md` (F2, 06:59 -0500).

## B-1: avanzar tick a tick da el mismo ensayo

- **Por construcción:** `correr("determinista")` es `Simulacion.avanzar()` en un bucle (`aco_gemelo/motor/simulacion.py`).
- **Contra el motor anterior a B (`cc92c26`), comprobación única:** 36 ensayos (default, aleatorio y puente_doble; semillas
  0, 1, 2 y 7; con la madre del archivo, sin madre y con pérdida 0,2 y retardo 1–3). El `Resultado` sale igual campo por campo
  (`__dict__`) en los 36. Modos cubiertos: ausente y pista de baile. Motivos: `verificada` y `verificadora_fallo`. Ticks
  entre 248 y 634. El motivo `limite` no salió en esa comprobación: lo cubre `test_b1_tambien_cuando_se_agota_el_limite`.
  Script en el scratchpad de la sesión, no en el repositorio.
- **En el repositorio (H3 de `revision_B.md`):** `docs/informes/comparar_con_cc92c26.py` repite la comparación con 84
  ensayos (3 configuraciones × semillas 0, 1, 2 y 7 × archivo, sin madre, pérdida y retardo, rescate, difusión, límite 1 y
  límite 60): el `Resultado` viejo es igual al de `correr` y al de `avanzar`, y los cuadros en vivo iguales a los de
  `cuadros()`, en los 84. Salen los 4 modos de la madre y los motivos `limite`, `verificada` y `verificadora_fallo`
  ("Resultado: PASA", sesión 7). El revisor comparó 108 casos por su cuenta, también iguales.
- **En la suite** (`tests/test_en_vivo.py`): 27 casos (3 configuraciones × 3 semillas × 3 variantes) que piden los ticks de a
  uno, leyendo el estado entre uno y otro, y comparan con `correr`; además el caso del límite y que `avanzar` después del
  final no cambia nada.

## B-2: los cuadros en vivo son los de la repetición

Desde H3, la prueba de B-2 corre en los mismos 27 casos que B-1 (3 configuraciones × 3 semillas × 3 variantes).

`cuadros()` (repetición) y `EnsayoEnVivo` arman los cuadros con el mismo `ArmadorDeCuadros` (`aco_gemelo/cuadros.py`). La
prueba compara cada cuadro en el momento en que aparece y la lista completa al final, en las 3 configuraciones.

## B-3: nada publicado cambió

Antes del cambio en `metricas.py`: 409 pruebas del gemelo, 7 del oráculo y 125 de QA en PASA, y
`reproducir/comparar.py --completo` en PASA (18/18 CSV). Después del cambio (orquestadora, salida de
consola): 410 pruebas del gemelo (con `test_notebook.py`), 7 del oráculo y `comparar.py --completo` en PASA; de QA, 123 en
PASA, 1 fallida y 1 omitida, con pruebas de foco intermitentes (ver "Pruebas de QA intermitentes"). Revisor, después del
cambio (`revision_B.md`): 409 del gemelo (sin `test_notebook.py`), 7 del oráculo, 125 de QA y `comparar.py --completo` en
PASA (modos 9/9 y rescate 9/9 CSV). Después de las correcciones de la revisión (H3, H6), la orquestadora a las 09:14 -0500: 434 pruebas del
gemelo (con `test_notebook.py`), 7 del oráculo, 125 de QA y `comparar.py --completo` en PASA.

## B-4: la ventana en la pantalla real

**Método:** `docs/informes/medir_en_vivo.py`, con el temporizador real de Tk. Python 3.12.7, matplotlib 3.9.2, Tk 8.6,
Windows 10 (10.0.18363), pantalla de 1366 × 768. Semilla 0. La velocidad se mide así: cuadros mostrados ÷ tiempo de pared,
reproduciendo desde el último cuadro calculado, de modo que **cada** cuadro se calcula en ese momento. Se piden 8, 12, 24
y 40 cuadros a 1, 2, 4 y 8 cuadros/s; a 8 cuadros/s se contaron 40–52 cuadros en vivo y 40–50 en la repetición
(`corrida_N.json`), porque el bucle solo mira el índice entre llamadas a `update()` (H4 de `revision_B.md`). El costo de un
tick ("tick mediana / máx") se mide **sin ventana** (`costo_tick`). Datos de cada corrida en
`docs/informes/medidas_en_vivo/corrida_N.json`. **Las corridas 0 a 3 las produjo una versión anterior del script**, sin la
medición de la repetición (`repeticion_a_8`), que se agregó a las 07:43; el script del repositorio es el de las corridas 4 a
6.

**Hallazgo y corrección.** En la primera medición (07:33, antes de la corrección; su archivo se sobrescribió, la cifra queda
de la salida de la consola), un tick de `default` tardó **4717 ms** (mediana 2,86 ms). Era el primer tick del primer
ensayo del proceso: `Simulacion._conocimiento` importa `metricas`, y `metricas` importaba `statsmodels`, que arrastra pandas y
scipy (cProfile: 6,4 s en frío, todo en importaciones). *Corregido según la revisión interna (H1,
`revision_B.md`):* Si el visor en vivo se abre en un proceso que todavía no cargó `metricas` (por ejemplo `medir_en_vivo.py`
o las pruebas), el primer ▶ esperaba esa carga (≈ 4,3–4,7 s en el primer tick, medido sin ventana). Con
`python -m aco_gemelo visor --en-vivo` la espera ocurría al arrancar, antes de abrir la ventana, porque `__main__.py` importa
`metricas`. Con la corrección, el arranque de la orden baja de ≈ 6,5 s a ≈ 0,6 s (medido importando `aco_gemelo.__main__`).
Corrección:
`statsmodels` se importa dentro de `_tasa`, la única función que lo usa (`aco_gemelo/metricas/metricas.py`). Prueba nueva:
`test_b4_el_primer_tick_no_carga_statsmodels` (en un proceso nuevo); falla sin la corrección y pasa con ella. Ningún
resultado cambia: la función calcula lo mismo.

**Después de la corrección** (7 corridas, de 07:38 a 07:45):

| Corrida | Hora | default: 1.er cuadro (ms) | tick mediana / máx (ms) | vel. real a 1 / 2 / 4 / 8 | repetición a 8 | aleatorio: 1.er cuadro (ms) | tick mediana / máx (ms) | vel. real a 1 / 2 / 4 / 8 | repetición a 8 |
|---|---|---|---|---|---|---|---|---|---|
| 0 | 07:38 | 1068 | 2,58 / 11,06 | 0,99 / 1,99 / 3,93 / 7,74 | — | 571 | 2,19 / 7,42 | 0,99 / 1,97 / 3,61 / 5,64 | — |
| 1 | 07:39 | 1286 | 3,76 / 13,54 | 0,96 / 2,02 / 3,93 / 6,65 | — | 933 | 2,42 / 10,27 | 1,00 / 1,98 / 3,94 / 6,91 | — |
| 2 | 07:40 | 709 | 2,53 / 7,74 | 0,98 / 1,95 / 3,95 / 4,79 | — | 636 | 2,70 / 8,20 | 0,99 / 1,90 / 3,71 / 6,99 | — |
| 3 | 07:41 | 824 | 2,71 / 10,79 | 0,98 / 1,98 / 3,90 / 6,25 | — | 793 | 3,53 / 52,10 | 0,99 / 1,94 / 3,96 / 7,16 | — |
| 4 | 07:43 | 838 | 2,91 / 8,49 | 0,99 / 1,97 / 3,86 / 7,23 | 7,58 | 570 | 2,12 / 9,10 | 0,98 / 1,96 / 3,90 / 7,21 | 7,58 |
| 5 | 07:44 | 941 | 1,84 / 7,75 | 0,98 / 1,97 / 3,88 / 7,37 | 7,44 | 602 | 2,44 / 7,53 | 0,99 / 1,97 / 3,86 / 7,06 | 7,47 |
| 6 | 07:45 | 822 | 2,33 / 6,95 | 0,99 / 1,97 / 3,87 / 7,64 | 7,77 | 646 | 2,66 / 7,39 | 0,98 / 1,98 / 3,91 / 7,49 | 7,82 |

Lectura, sin más de lo que dice la tabla:
- **Primer cuadro:** entre 570 y 1286 ms desde que se crea la ventana hasta que está en pantalla, sin calcular ningún tick
  (la repetición, en cambio, corre el ensayo entero antes de abrir).
- **Costo de un tick:** mediana entre 1,8 y 3,8 ms; el máximo, entre 6,95 y 52,1 ms.
- **A 1, 2 y 4 cuadros/s** la velocidad real fue de 0,96 a 1,00, de 1,90 a 2,02 y de 3,61 a 3,96, respectivamente (14
  mediciones cada una).
- **A 8 cuadros/s** (redacción del revisor, H5): Las 8 mediciones a 8 cuadros/s de las corridas 0 a 3 van de 4,79 a 7,74;
  las 6 de las corridas 4 a 6, de 7,06 a 7,64. En 5 de las 8 primeras el bucle contó entre 42 y 52 cuadros (en las corridas
  4 a 6, 40 o 41): la ventana no alcanzaba a dibujar a tiempo. No se midió por qué. En las corridas 4 a 6 la repetición, con
  el mismo método, dio de 7,44 a 7,82.
- **Medición del revisor** (08:49, `revision_B.md`): primer cuadro 498 y 417 ms; velocidad real 0,99–1,00 / 1,99 /
  3,89–3,94 / 7,70–7,73 cuadros/s; repetición a 8, 7,90–7,91. Con un perfil por cuadro: en vivo, `mostrar` tarda 72–73 ms de
  mediana, igual que en la repetición, y el tick suma unos 2–4 ms.
- **Controles:** caben en la pantalla de 1366 × 768 en las 14 mediciones (ventana de 572 × 648).

Lo demás de B-4 está en las pruebas: cerrar cancela el temporizador, volver atrás muestra lo ya calculado sin calcular más,
⏭ calcula hasta el final (`tests/test_en_vivo.py`).

**Después de la ronda 006 de QA (2026-12-03 13:11 -0500).** La fuente en vivo va un tick por delante de lo que se muestra (H2 de QA,
opción b de `revision_qa006.md`). Desde entonces, `EnsayoEnVivo.avanzar` muestra un cuadro y calcula el siguiente, y el
primer tick se calcula al crear la fuente. Por eso `costo_tick` ya no mide ese primer tick y, en su lugar, cuenta la
llamada que cierra el ensayo (≈ 1 ms, medido por el revisor en default y aleatorio, semilla 0; H-C de `revision_r007.md`).
Por lo mismo, `primer_cuadro_ms` incluye ahora el tick 0: crear la fuente tarda 7,6–9,4 ms la primera vez en un proceso y
1,9–2,7 ms la segunda (revisor, O-4); "sin calcular ningún tick" vale solo para la tabla de arriba. Las cifras
de la tabla de arriba son de antes de este cambio y no se volvieron a medir.

QA midió ⏭ con 6000 ticks (`default.yaml`, `viajes=500`): la ventana queda bloqueada de 12,2 a 13,2 s según el modo de la
madre. El revisor, en una corrida (`ausente`), midió 10,9 s.

**Límite conocido (H7 de `revision_B.md`):** ⏭ en vivo calcula todo lo que falta sin devolver el control a la ventana,
que queda bloqueada mientras tanto: el revisor midió 826–1405 ms para ensayos de 294–455 ticks. Con 6000 ticks: QA midió de
12,2 a 13,2 s y el revisor 10,9 s (párrafo anterior; mediciones anteriores a la fuente con un tick por delante, con el mismo
número de ticks).

## B-5

- `--en-vivo` con `--motor hilos` o `hilos_sincronos` da un error claro y código 2 (prueba parametrizada).
- La escala de color en vivo es `mundo.tau_max` (prueba); en la repetición es el máximo del ensayo, así que los datos de cada
  cuadro son los mismos pero los colores pueden no serlo (declarado en B-5 antes del código).

## Pruebas de que las pruebas detectan defectos (mutantes, a mano)

Sobre una copia en el scratchpad, con `sed`:

| Mutante | Qué rompe | Lo detecta |
|---|---|---|
| m1 | `fuentes.py` salta una entrada del historial | 3 pruebas de B-2 |
| m2 | `fuentes.py` toma las asentadas del tick anterior | 3 pruebas de B-2 |
| m3 | `reproductor.py` se detiene en el último calculado aunque el ensayo no haya terminado | `test_el_reproductor_en_vivo_no_se_detiene_en_el_ultimo_calculado` |
| m4 | `simulacion.py` no entrega el `FIN` al cerrar | no lo detecta B-1 (el `Resultado` se arma antes del `FIN`); lo detecta `test_motor.py::test_al_cerrar_todas_reciben_el_fin` |
| m5 | `__main__.py` acepta `--en-vivo` con cualquier motor | las 2 pruebas de B-5 de la línea de comandos |

## Afirmación → fuente

| Afirmación | Fuente |
|---|---|
| 36/36 ensayos iguales al motor de `cc92c26` | salida de la comprobación única (consola de la sesión 7, "distintos: []") |
| Un tick tardó 4717 ms antes de la corrección | salida de `medir_en_vivo.py` a las 07:33 (consola de la sesión 7) |
| La causa es la importación de `statsmodels` | cProfile del primer tick: 6,37 s, todo bajo `metricas/__init__.py` → importaciones |
| La prueba nueva falla sin la corrección | `git stash` de `metricas.py` y la prueba: "1 failed"; con la corrección: "1 passed" |
| Las cifras de la tabla de B-4 | `docs/informes/medidas_en_vivo/corrida_0.json` a `corrida_6.json` |
| 409 + 7 + 125 pruebas y 18/18 CSV antes del cambio en `metricas.py` | salida de la corrida completa (consola de la sesión 7) |
| Los mutantes y quién los detecta | salida de pytest sobre cada copia mutada (consola de la sesión 7) |
| ⏭ con 6000 ticks: 12,2–13,2 s (QA), 10,9 s (revisor) | `.handoff/rondas/006-reporte_qa.md` (medición 1); `revision_qa006.md` |
| `costo_tick` cuenta la llamada que cierra (≈ 1 ms) | `revision_r007.md`, H-C |
| Crear la fuente en vivo tarda 7,6–9,4 ms la primera vez | `revision_r007.md`, O-4 |
| 0 pasos extra al cerrar en todas las formas | `tests/test_en_vivo.py` (pruebas `test_h2_*`); `revision_r007.md`, punto 1 |
