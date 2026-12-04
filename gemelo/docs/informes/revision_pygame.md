# Revisión del visor pygame (F3, criterios P-1 a P-6)

Revisor, 2026-12-03, entre las 18:45 y las 18:58 -0500 (horas de `date`). Base: `6ea8c5d`, cambios sin commit. No modifiqué nada del repositorio. Mis scripts, mutantes y capturas están en el scratchpad de la sesión (`rev/`), sobre una copia del código. `git status` quedó igual antes y después.

## Veredicto

| Punto | Veredicto |
|---|---|
| P-1 Mismos datos | **PASA en el código.** Las pruebas tienen un hueco grave (H1): no comprueban lo que se pinta |
| P-2 Mismo ensayo en vivo | **PASA** |
| P-3 Fluidez medida | **PASA** (lo reproduje) |
| P-4 Controles y pantalla | **PASA**, con dos diferencias frente al visor Tk sin declarar (H3, H4). Teclado y ratón físicos: NO PROBADO |
| P-5 Casos límite | **PASA** |
| P-6 Sin efectos | **PASA** en lo que corrí. Suite completa, `--completo` y pruebas de QA: no los corrí yo |
| Pruebas (`test_pygame.py`) | **NO PASA** por H1 |
| Evidencia (`evidencia_pygame.md`) | **NO PASA**, solo por textos (H2, H3, H5, H8). Todas las cifras coinciden con los JSON |
| Método | **PASA.** H6 y H7 son leves, de registros |

**Global: NO PASA.** El código cumple P-1 a P-6. Lo que falla es la prueba de P-1 (H1) y algunas frases de la evidencia.

## Evidencia reproducida

- Las 3 suites pedidas: **168 passed** en 244,6 s. Son 87 de pygame, 2 del entorno y 79 de en vivo.
- `pytest --collect-only`: la suite completa tiene **532** pruebas y `test_pygame.py` tiene 87. Coincide con "445 + 87". Conté 20 funciones a mano.
- `comparar_con_cc92c26.py`: 84 ensayos, "Distintos: ninguno", **PASA**.
- `reproducir/comparar.py`, sin `--completo`: las 3 comprobaciones en **PASA**.
- `medir_pygame.py --repeticiones 1 --cuadros 30 --segundos 6`, con ventana real y sin `--salida`:
  - repetición: 1,001 / 2,0 / 4,0 / 8,0 / 14,918 / 30,303 cuadros/s;
  - en vivo: 0,999 / 2,0 / 4,003 / 7,998 / 14,925 / 30,303 cuadros/s;
  - ventana en (395, 24, 971, 721): cabe.
- **En vivo, tarde en el ensayo:** del tick 600 al 700 de `default.yaml` (760 ticks en total), a 30 cuadros/s pedidos dio 30,303 (1,0101) en 100 cuadros. Lo medí con `rev/tarde.py`, que usa `medir_pygame._velocidad`. La evidencia publicada solo cubre los primeros 264 ticks; este dato la complementa.
- **Ventana real, mirada a ojo:** capturé la superficie de `VisorPygame` con `pygame.image.save` en los 3 configs, en el tick 40 y en el final, y en vivo en el tick 10. Los controles se ven y los textos con "·", "ó" y "á" salen bien. La ruta punteada, la madre y las pastillas en I y F siguen las reglas de `visual._dinamico`, con el eje y hacia abajo en los dos.
- **Límite 0 en repetición por la línea de comandos** (`visor --config lim0.yaml`, con y sin `--pygame`): en los dos sale el mismo "Error: No hay ticks registrados…" y código 2.
- **Mundos extremos**, con el controlador dummy, en pantallas de 800×600, 1366×768 y 1024×600: 16×16, 16×1, 1×16 y 2×2 caben siempre. El protocolo limita los mundos a 16×16, así que el tope de celda mínima (`CELDA_MINIMA`) nunca se alcanza.
- **Cifras de la evidencia contra `medidas_pygame/*.json`:** coinciden todas. Revisé la tabla de 6 filas por 2 modos, el mínimo 0,9945 y el 0,9948 de default, las ventanas (395,24)–(971,721) y (395,122)–(971,623), el área de trabajo 1366×728, las horas 18:19, 18:20 y 18:21, y "1 repetición, 30 cuadros, 6 s". También la cuenta de los intervalos: 1000/67 = 14,925 y 1000/33 = 30,303.

## Hallazgos

### H1 — Media. Las pruebas de P-1 no ven lo que se pinta
**Archivo:** `gemelo/tests/test_pygame.py:84-101` y `:122-149`.

Las dos pruebas de P-1 comparan `v.mostrado`, es decir el cuadro que el reproductor eligió. No comparan el cuadro que `dibujar()` usa para pintar. El criterio dice "la secuencia de cuadros que **muestra**".

Lo comprobé con tres mutantes sobre una copia. Contra cada uno corrí `pytest tests/test_pygame.py`, y los tres sobreviven:

| Mutante | Cambio en `pygame_visor.py` | Resultado |
|---|---|---|
| a | `:213`, `cuadro = self.cuadros[max(0, self.reproductor.indice - 1)]`: pinta el cuadro anterior | **87 passed** |
| b | `:262`, no pinta la verificadora | **87 passed** |
| c | `:227`, `texto_cuadro(..., cuadro, False)`: el rótulo nunca dice cómo terminó | **87 passed** |

`test_p4_el_dibujo_muestra_agentes_feromona_y_ruta` solo mira la feromona por encima de 0,3 y la ruta en el último cuadro. Por eso no detecta ninguno de los tres.

**Qué falta:** una prueba que, en cada índice de P-1, compare lo que se dibuja con `esperados[i]`. Por ejemplo:
- espiar el `cuadro` que recibe `_agentes` y el texto del rótulo, y compararlos con `esperados[i]` y con `texto_cuadro(...)`;
- buscar color de verificadora en la pantalla cuando `cuadro.verificadora` no es `None`.

La forma la decide la orquestadora. La prueba nueva debe fallar con los mutantes a, b y c.

### H2 — Leve, texto. "Con ⏭ en los 6 casos" no se probó
**Archivo:** `evidencia_pygame.md:24`.

La celda dice "`test_p2_*` en los 6 casos de cierre (…), con ▶\|, con ▶ y con ⏭". Pero ⏭ solo se prueba en `test_p2_fin_en_vivo_calcula_todo_el_ensayo` (aleatorio, semilla 2, `test_pygame.py:181-188`), más el límite 0 de P-5.

**Redacción propuesta:**
> `test_p2_*`: con ▶\| y con ▶ en los 6 casos de cierre (`CIERRES` de `test_en_vivo.py`); con ⏭ en un caso (aleatorio, semilla 2) y en el límite 0 (`test_p5_*`).

### H3 — Leve, texto. "Solo cambia el dibujo" afirma de más
**Archivo:** `evidencia_pygame.md:9-11`. Lo mismo, en menor grado, en el docstring de `pygame_visor.py:3-11`.

Frente al visor Tk también cambian estas cosas:
- **Sin leyenda.** En Tk la arma `visual._leyenda`, `visual.py:215-225`, a la que llama `preparar_figura` en `:240`.
- **Sin selector de velocidad con el ratón.** En Tk es el combobox de `ventana.py:97-102`; en pygame la velocidad solo cambia con + y −.
- **Esc cierra la ventana** (`pygame_visor.py:380`). En Tk no.
- **Mantener una tecla apretada no la repite** (ver H4).
- **Fondo blanco** en lugar de `#f7f8fa`, y la ventana **no cambia de tamaño**.

Esto le importa a QA y al manual.

**Redacción propuesta:**
> Usa las mismas fuentes de cuadros (`FuenteRepeticion`, `EnsayoEnVivo`) y el mismo `Reproductor` que el visor Tk. Cambian el dibujo (primitivas de pygame, mismos colores que `visual.COLORES`, sin leyenda y sin selector de velocidad: la velocidad se cambia con + y −) y el temporizador (horas absolutas). Además, Esc cierra la ventana, mantener una tecla apretada no la repite y la ventana tiene tamaño fijo.

### H4 — Leve, comportamiento. Mantener ← o → apretada no repite
**Archivo:** `pygame_visor.py:96-117`.

`pygame.key.set_repeat` no se llama en ninguna parte. `pygame.key.get_repeat()` tras iniciar la pantalla devuelve `(0, 0)`, comprobado con `python -c`. En pygame, mantener → apretada avanza un solo tick. En Tk, Windows repite la pulsación y el visor avanza mientras la tecla siga apretada.

Lo de Tk sale de cómo funciona Windows; no lo medí con un teclado físico. P-4 pide "las mismas teclas", y las teclas sí son las mismas: lo que cambia es la tecla mantenida. La orquestadora decide si se iguala o se declara (con H3).

### H5 — Leve, reproducibilidad. Los mutantes no se pueden repetir desde el repositorio
**Archivo:** `evidencia_pygame.md:70-86`.

La tabla m1–m10 sale de `scratchpad/mutantes_pg.py`, que está fuera del repositorio. Ese dato no se puede reproducir desde el repositorio. Ya pasó en `evidencia_en_vivo.md:12`.

**Redacción propuesta** (si no se versiona el script):
> Diez mutantes a mano (script en el scratchpad de la sesión, no versionado: este dato no se puede reproducir desde el repositorio)…

### H6 — Leve, registros. `CLAUDE.md` contradictorio y sin historial
**Archivo:** `CLAUDE.md`.

- La línea 99 dice "`medir_pygame.py` (…, sin correr todavía)", y la entrada "Hecho (18:40)", tres líneas más abajo, dice que P-3 y P-4 se midieron.
- El encabezado sigue siendo "Para retomar (estado al 2026-12-03 11:46 -0500)" (línea 59).
- "Para retomar" se actualizó después de las 15:38 sin entrada nueva en "Historial". La última entrada es la de las 15:38 (línea 213), y eso va contra la convención del propio archivo.

### H7 — Leve, git. Un `.pyc` versionado aparece modificado
`gemelo/tests/__pycache__/test_entorno.cpython-312-pytest-7.4.4.pyc` está versionado y aparece como modificado en `git status`, aunque `.gitignore` ya ignora `__pycache__/`. Hay que dejarlo fuera del commit. Sacarlo del índice queda a decisión del operador.

### H8 — Muy leve, citas. Dos citas de líneas inexactas
**Archivo:** `evidencia_pygame.md:101-102`.

- `visor/__init__.py:27-36`: la parte de pygame va de la línea 27 a la 38.
- "Mismos cuadros que el visor Tk → `pygame_visor.py:102`": la línea 102 solo crea el `Reproductor`. Lo que hace que se pinte el cuadro elegido es `:213` (`cuadro = self.mostrado`). Conviene citar también esa línea y, tras H1, la prueba nueva.

## Observaciones, sin severidad

- **`medir_pygame.py` mide lo que dice medir:** la cadencia de cambio de índice. Cada cambio llama a `dibujar()`, que termina en `display.flip()`, un paso síncrono. La hora se toma al volver de `una_vuelta()`, que incluye hasta 10 ms de espera. Ese retraso es casi constante y no sesga la cadencia.
- **Variables de entorno al importar:** `pygame_visor.py:20-21` fija `PYGAME_HIDE_SUPPORT_PROMPT` y `SDL_VIDEO_CENTERED` en el entorno del proceso. Es inofensivo, y P-6 garantiza que solo ocurre al abrir este visor.
- **La ventana cabe por poco:** queda 7 px por encima de la barra de tareas (721 frente a 728). Cabe, pero con una barra de tareas más alta no cabría. La medida se tomó en una sola pantalla, y la evidencia lo declara.

## Método

- **Criterios antes del código:** PASA. `PLAN-MEJORAS.md` se creó a las 15:40:35; `pygame_visor.py` a las 15:43:19 y `test_pygame.py` a las 15:44:48 (fechas de creación con `stat`).
- **Orden de las pruebas:** PASA. La última modificación del código fue a las 18:11:57. Después vinieron los mutantes (18:14), las medidas (18:19–18:21) y la suite (18:21–18:39).
- **Reglas:** PASA. `TURNO: DESARROLLO` en `.handoff/ESTADO.md`, sin commit y `referencia/` intacta.
- La tabla "afirmación → fuente" (Kaizen S7) está presente. F-035 se cumple: las cifras llevan su método, versión, tamaño y cantidad de cuadros.

## Lo que no pude comprobar

- La suite completa de 532 + 7: solo verifiqué el número de pruebas, no corrí la suite.
- `comparar.py --completo`: corrí la versión sin `--completo`.
- Las 157 pruebas de QA, incluida la intermitente de la ronda 004.
- `conda env create -f environment.yml` con la sección `pip`: no se puede sin crear un entorno.
- Teclado y ratón físicos en la ventana real, incluido el "+" de un teclado en español real.
- Otras pantallas, otras escalas de DPI y otras máquinas.
- Las cifras de los mutantes m1–m10: el script no está en el repositorio (H5).
