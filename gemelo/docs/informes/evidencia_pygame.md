# Evidencia del visor pygame (F3, criterios P-1 a P-6)

Escrita por Claude (Opus 5.5), 2026-12-03 18:40 -0500. Criterios aprobados por el operador el 2026-12-03 15:40 -0500
(`PLAN-MEJORAS.md`, F3). Entorno: `aco-gemelo`, Python 3.12.7, pygame 2.6.1 (SDL 2.28.4) instalado por pip (K6).
Máquina: Windows 10 Pro 10.0.18363, pantalla 1366 × 768, área de trabajo 1366 × 728.

## Qué se hizo

- `aco_gemelo/visor/pygame_visor.py` (nuevo): `VisorPygame`. Usa las mismas fuentes de cuadros (`FuenteRepeticion`,
  `EnsayoEnVivo`) y el mismo `Reproductor` que el visor Tk. Cambian el dibujo (primitivas de pygame, mismos colores
  que `visual.COLORES`, sin leyenda y sin selector de velocidad: la velocidad se cambia con + y −) y el temporizador
  (horas absolutas). Además, Esc cierra la ventana y la ventana tiene tamaño fijo (redacción del revisor, H3).
  Mantener una tecla apretada la repite (500 ms de espera, una repetición cada 33 ms; corrección de H4).
- `reproductor.py`: parámetro `velocidades` (por defecto, las del visor Tk: 1, 2, 4, 8). El visor pygame usa
  1, 2, 4, 8, 15 y 30.
- `visor/__init__.py`: `abrir_pygame` y `abrir_pygame_en_vivo`, que importan pygame solo al llamarlas.
- `__main__.py`: `python -m aco_gemelo visor --config ... [--en-vivo] --pygame`.
- `tests/test_pygame.py`: 88 pruebas (21 funciones), sin pantalla (`SDL_VIDEODRIVER=dummy`).
- `docs/informes/medir_pygame.py`: mide P-3 y P-4 con una ventana real; datos en `docs/informes/medidas_pygame/`.

## Resultado por criterio

| Criterio | Estado | Cómo se comprobó |
|---|---|---|
| P-1 mismos cuadros que el visor Tk | PASA | `test_p1_los_mismos_cuadros_en_repeticion_y_en_vivo` (27 casos de B-1, repetición y en vivo, contra `cuadros()`, que es lo que muestra el visor Tk según B-2; compara lo que se pinta: el cuadro que recibe el dibujo, el rótulo y si la verificadora aparece en pantalla, corrección de H1); `test_p1_igual_que_el_visor_tk_con_las_mismas_acciones` (misma secuencia de acciones en los dos visores) |
| P-2 en vivo = `correr()`, sin paso extra | PASA | `test_p2_*`: con ▶\| y con ▶ en los 6 casos de cierre (`CIERRES` de `test_en_vivo.py`); con ⏭ en un caso (aleatorio, semilla 2) y en el límite 0 (`test_p5_*`) |
| P-3 velocidad real ≥ 95 % hasta 30 cuadros/s | PASA | Ventana real, ver "Medidas"; mínimo 99,45 % (99,48 % en `default.yaml`) |
| P-4 mismas teclas, cerrar, cabe en la pantalla | PASA, con un límite | Teclas, ratón y cierre: `test_p4_*` con eventos simulados, sin pantalla. Cabe: ventana real en las 3 configuraciones y prueba sin pantalla con 4 tamaños de pantalla × 3 configuraciones. **No se probó a mano** (con teclado y ratón de una persona) en la ventana real |
| P-5 casos límite 0, 1 y último cuadro | PASA | `test_p5_*`: límite 1 en los dos modos; límite 0 en vivo abre cerrado y no reproduce; límite 0 en repetición da el mismo error que el visor Tk |
| P-6 pygame diferido; nada publicado cambia | PASA | `test_p6_importar_...` (subproceso: importar el gemelo y el visor Tk no carga pygame); suite completa, `comparar.py --completo` y `comparar_con_cc92c26.py` (ver "Suite") |

## Medidas (P-3 y P-4)

Método (`medir_pygame.py`): para cada velocidad pedida se reproduce con el mismo bucle de la ventana
(`VisorPygame.una_vuelta`) y se anota `time.perf_counter()` en cada cuadro nuevo; velocidad real =
(cuadros − 1) / (último − primero). 60 cuadros por velocidad, como mucho 12 s (a 1, 2 y 4 cuadros/s eso da 12, 24 y 48
cuadros). En vivo no se vuelve al inicio entre velocidades, para que cada cuadro se calcule al mostrarlo. P-4:
`GetWindowRect` (con borde y título) frente a `SPI_GETWORKAREA`.

`default.yaml`, 3 repeticiones por modo (`medidas_pygame/default.json`, 18:19 -0500), proporción real ÷ pedida:

| Pedida | Repetición (3) | En vivo (3) |
|---|---|---|
| 1 | 0,9996–1,0000 | 0,9999–1,0000 |
| 2 | 1,0000 | 1,0000–1,0001 |
| 4 | 0,9999–1,0000 | 0,9999–1,0000 |
| 8 | 0,9999–1,0000 | 0,9999–1,0000 |
| 15 | 0,9948–0,9950 | 0,9950–0,9953 |
| 30 | 1,0096–1,0101 | 1,0101 |

A 15 y 30 cuadros/s la diferencia viene del redondeo del intervalo a milisegundos enteros (`reproductor.py:46`,
`round(1000 / velocidad)`): 67 ms dan 14,925 cuadros/s y 33 ms dan 30,303.

Ventana: `default.yaml` y `aleatorio.yaml` ocupan (395, 24)–(971, 721); `puente_doble.yaml`, (395, 122)–(971, 623);
el área de trabajo es (0, 0)–(1366, 728): **cabe en las tres**. `aleatorio.yaml` y `puente_doble.yaml` se midieron con
1 repetición, 30 cuadros y 6 s por velocidad (`medidas_pygame/aleatorio.json`, `puente_doble.json`); proporción mínima
0,9945 en las dos (repetición, 15 cuadros/s; 18:20 y 18:21 -0500).

Limitación: una sola máquina y una sola pantalla (1366 × 768). Las demás pantallas solo se probaron sin pantalla real
(`test_p4_la_ventana_cabe_en_la_pantalla`).

## Suite (P-6)

Dos corridas completas: antes de la revisión (18:21–18:39 -0500) y después de las correcciones (19:18–19:35 -0500).

| Qué | 18:21–18:39 | 19:18–19:35 (vigente) |
|---|---|---|
| Gemelo (`pytest`, desde `gemelo/`) | 532 passed | **533 passed** (445 de antes + 88 de `test_pygame.py`) |
| Oráculo | 7 passed | 7 passed |
| Pruebas de QA (`.handoff/pruebas_qa/`) | 156 passed, 1 failed: `test_qa_004_teclado_y_espacio_tras_clic_en_botones_y_deslizador`, que sola pasó 4 de 4 (18:40); es la intermitencia de foco ya anotada por QA en `007-reporte_qa.md` | 157 passed |
| `reproducir/comparar.py --completo` | PASA (PNG píxel a píxel, 9/9 + 9/9 CSV) | PASA |
| `docs/informes/comparar_con_cc92c26.py` | PASA (distintos: ninguno) | PASA |

Las medidas de P-3 y P-4 (18:19–18:21) son del código **antes** de las correcciones de la revisión. Las correcciones
no tocan el temporizador ni la disposición (`set_repeat` y textos), pero no se volvió a medir con la ventana real.

## Mutantes (las pruebas detectan el defecto que dicen detectar)

Catorce mutantes a mano, cada uno contra el grupo de pruebas que debería detectarlo
(`docs/informes/mutantes_pygame.py`, versionado tras la revisión, H5; trabaja en una copia temporal). m1–m10 son los
de la primera versión; a, b y c, los del revisor (H1); m11, el de H4. Corrida de 19:11–19:18 -0500, con el código y las
pruebas corregidos (las 88 de `test_pygame.py` en PASA antes de mutar): **los 14 hacen fallar al menos una prueba**.

| Mutante | Fallan |
|---|---|
| m1 cadencia sin hora absoluta | 5 |
| m2 en vivo, el temporizador no calcula | 32 |
| m3 la ventana no se ajusta a la pantalla | 6 |
| m4 sin el "+" del teclado en español | 1 |
| m5 pygame se importa siempre | 1 |
| m6 ⏭ no calcula en vivo | 1 |
| m7 velocidades del visor Tk en vez de las propias | 2 |
| m8 ▶\| no calcula en vivo | 6 |
| m9 el ratón nunca suelta la barra | 1 |
| m10 color de feromona fijo | 1 |
| a pinta el cuadro anterior al elegido | 27 |
| b no pinta la verificadora | 27 |
| c el rótulo nunca dice cómo terminó | 27 |
| m11 sin repetición de teclas | 1 |

Hallazgo de proceso (dos veces en la misma jornada): en la primera corrida (15:49), m8 dejó **colgada** una prueba más
de 2 horas, porque tres bucles de `test_pygame.py` no tenían tope; se les puso tope (`test_pygame.py:132`, `:216`,
`:442`). Al corregir H1, el bucle nuevo de P-1 en vivo tenía tope de cuadros pero no de tics, y m2 lo volvió a colgar
(19:03–19:11); ahora tiene los dos (`test_pygame.py:148`). Con tope, un defecto así hace fallar la prueba en vez de
colgarla.

## Afirmación → fuente

| Afirmación | Tipo | Fuente |
|---|---|---|
| Mínimo 99,48 % de la velocidad pedida en `default.yaml`; 99,45 % en las otras dos | cifra | `medidas_pygame/*.json` |
| 30,3 cuadros/s a 30 pedidos por el redondeo a 33 ms | mecanismo | `reproductor.py:46` y la cuenta 1000/33 |
| La ventana cabe en 1366 × 728 | cifra | `medidas_pygame/*.json`, campos `ventana` y `area_de_trabajo` |
| El tamaño de celda se ajusta a la pantalla | mecanismo | `pygame_visor.py:134`; mutante m3 |
| La cadencia no acumula atrasos | mecanismo | `pygame_visor.py:429` (`_proximo += intervalo`); mutante m1; `test_p3_la_cadencia_no_acumula_atrasos` |
| Importar el gemelo no carga pygame | mecanismo | `visor/__init__.py:27-38`; `test_p6_importar_...`; mutante m5 |
| Mismos cuadros que el visor Tk | mecanismo | `pygame_visor.py:108` (mismo `Reproductor`) y `:219` (`cuadro = self.mostrado`, lo que se pinta); `test_p1_los_mismos_...` con el espía `_espiar`; mutantes a, b y c |
| 533 + 7 + 157 pruebas en PASA | cifra | salida de la corrida de 19:18–19:35 |
| Nada publicado cambió | cifra | `comparar.py --completo`, `comparar_con_cc92c26.py` |
