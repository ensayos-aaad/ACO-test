# Revisión de P-7: el marcador de avance con 0 cuadros, en los visores Tk y pygame

Revisor (agente `revisor`), entregado el 2026-12-03 entre las 23:24 y las 23:34 -0500, sobre el código sin commit
encima de `30e92d2`. La orquestadora lo guarda tal cual; al final anota qué se corrigió.

No modificó el repositorio: `git status --short` y `git diff --stat` salieron iguales antes y después, y el `.pyc`
versionado conserva su md5 (`a2d309f8…`). Sus scripts (`p7_medir.py`, `p7_clic.py`, `p7_constr.py`, `p7_mutantes.py`)
y la copia del código viejo (`p7old/`) quedaron en la carpeta temporal de la sesión, fuera del repositorio.

**Veredicto:** el código **cumple P-7 en los dos visores**, medido en pantalla y no tomado de la regla de la prueba.
Las pruebas detectan los 3 mutantes declarados. Hay **2 hallazgos leves**, uno de cobertura de las pruebas y otro de
texto. Ninguno bloquea.

## 1. El código cumple P-7 en los dos visores: PASA

Medido con `p7_medir.py`, `default.yaml`, semilla 0:

- **Tk:** `coords()` del deslizador en una ventana invisible (`-alpha 0`, 700 px de ancho; izquierda = x 7,
  derecha = x 681).
- **pygame:** píxeles del color `C["borde"]` en la fila central de la barra (b.x = 22, b.right = 538). El −0,001 y el
  0,999 son el redondeo del centro del círculo.

| Caso | Acción | Índice / último / terminado | Tk `coords` | pygame (fracción) |
|---|---|---|---|---|
| En vivo, sin límite | abrir | 0 / 0 / no | (7, 13), izquierda | −0,001, izquierda |
| | ▶\| | 1 / 1 / no | (681, 13), derecha | 0,999 |
| | ◀ | 0 / 1 / no | (7, 13) | −0,001 |
| | ▶\| ▶\| | 2 / 2 / no | (681, 13) | 0,999 |
| | ⏮ | 0 / 2 / no | (7, 13) | −0,001 |
| En vivo, límite 0 | abrir | 0 / 0 / sí | (681, 13), derecha | 0,999 |
| | ▶, ▶\|, ⏭, ◀ | 0 / 0 / sí | (681, 13) | 0,999 |
| En vivo, límite 1 | abrir | 0 / 0 / no | (7, 13), izquierda | −0,001 |
| | ▶\| | 1 / 1 / sí | (681, 13) | 0,999 |
| Repetición | abrir | 0 / 336 / sí | (7, 13) | −0,001 |
| | ⏭ | 336 / 336 | (681, 13) | 0,999 |
| | ◀ | 335 / 336 | (678, 13), fracción 0,996 | 0,995 |

- En todos los estados la fracción real que sale de `coords()` coincide con `valor ÷ to`, que es lo que calcula
  `_posicion_tk`. La regla de la prueba se sostiene con la medición.
- En los estados con `ultimo ≥ 1` la posición sigue siendo índice ÷ último. Comparada con lo medido en
  `revision_qa008.md`, solo cambiaron los estados con `ultimo == 0`.

## 2. Efectos colaterales en Tk: PASA

Medido con `p7_clic.py` sobre el código nuevo y sobre una copia con el código viejo (`p7old/`). Con tope 1 y un solo
cuadro:

- **Clic y arrastre (incluido mientras ▶):** el clic en el canal (x = 600 y x = 60) y el arrastre de un extremo al
  otro llaman a `_deslizador_movido` con 1,0, 0,58 o 0,998. Eso pausa y llama a `ir_a(1 o 0)`, que recorta a 0.
  Después `mostrar` devuelve el deslizador a la posición de `fraccion`.
  - No calcula ticks: `n_calc` se queda en 1 y `terminado` no cambia.
  - Con el ensayo en ▶, el clic pausa y cancela el temporizador. Con el código viejo pasa exactamente lo mismo (el
    clic también llamaba al comando, con 0,0).
  - El único cambio visible: mientras se arrastra, el deslizador vuelve a su sitio en cada movimiento.
- **Límite 0:** igual, y el deslizador vuelve a la derecha. ▶ queda en pausa (regla de H1 de la ronda 006).
- **El `to=` inicial de `ventana.py:103` no importa** (medido con `p7_constr.py`):
  - En el primer `mostrar` el deslizador aún no está dispuesto (`coords = (1, 0)`), así que no hay destello previo.
    `update_idletasks` (línea 68) no dispara el comando.
  - El mutante r8 (`to=1` en la construcción) sobrevive a las 3 pruebas P-7 y es equivalente.
- **Al crecer de 1 a 2 cuadros, por ▶| o por el temporizador:** se pasa de `to=1, valor 0, izquierda` a
  `to=1, valor 1, derecha` y luego a `to=2, valor 2, derecha`. Es correcto.

## 3. Las pruebas detectan el defecto: PASA, con una laguna (H1)

```
python -B -X utf8 docs/informes/mutantes_pygame.py m12_pygame_marcador_a_la_derecha m13_tk_deslizador_a_la_derecha m14_fraccion_siempre_a_la_derecha
m12_pygame_marcador_a_la_derecha DETECTADO     1 failed, 2 passed, 88 deselected
m13_tk_deslizador_a_la_derecha DETECTADO     1 failed, 2 passed, 88 deselected
m14_fraccion_siempre_a_la_derecha DETECTADO     2 failed, 1 passed, 88 deselected
```

9 mutantes propios (`p7_mutantes.py`), cada uno en una copia temporal, contra `-k test_p7`:

| Mutante | Resultado |
|---|---|
| r1 Tk `set(i)` sin `fraccion` | DETECTADO |
| r2 Tk `set(fraccion)` siempre | DETECTADO |
| r3 Tk tope = último + 1 | DETECTADO |
| r4 `fraccion` siempre 0 con un cuadro | DETECTADO |
| r5 `fraccion` invertida | DETECTADO |
| r6 `return 1.0 if self.completo or self.reproduciendo else 0.0` | **NO DETECTADO** |
| r7 pygame a la izquierda con `ultimo == 0` | DETECTADO |
| r8 `to=1` en la construcción | NO DETECTADO (equivalente, sin efecto) |
| r9 `fraccion` 0 en vivo sin terminar | DETECTADO |

r6 tampoco lo detectan las tres pruebas completas: `-k test_` sobre `test_pygame.py`, `test_visor.py` y
`test_en_vivo.py` da `186 passed`, NO DETECTADO.

## 4. Pruebas: PASA

- Desde `gemelo/`: `pytest tests/test_pygame.py tests/test_visor.py tests/test_en_vivo.py -q -p no:cacheprovider -W
  ignore` da `186 passed in 276.55s`.
- Desde la raíz: `pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore` da `175 passed in 143.15s`. Corrió a la
  vez que otra corrida y no falló ninguna intermitente.
- No repitió la suite completa del gemelo, el oráculo ni los comparadores.

## 5. Docstrings y comentarios: PASA, con una observación (H2)

- **`reproductor.py`, `fraccion`:** todo se sostiene.
  - "a la derecha si ya no vendrán (en vivo con límite 0)": es el único caso encontrado. En repetición, límite 0 da
    error y límite 1 da último = 1.
  - "La usan los dos visores": cierto. Tk la usa solo con `ultimo == 0`; en los demás casos `set(i)` con `to = último`
    da lo mismo.
- **`ventana.py:152-154`:** "pondría el deslizador a la derecha aunque vengan más" está medido (código viejo:
  (681, 13)). "Moverlo sigue pasando por `ir_a`, que recorta" también está medido. No menciona que moverlo pausa, pero
  eso no cambió con esta corrección.
- **PLAN P-7:** la redacción coincide con lo implementado y con la prueba (estados abrir, ▶|, ◀, límite 0 al abrir y
  con ▶; un mutante por visor).

## Hallazgos

**H1 (leve, cobertura).** La prueba P-7 no cubre el estado en vivo con `ultimo == 0` y ▶ pulsado antes del primer tic.

- Archivos: `tests/test_pygame.py:547-571`. Las acciones de límite 30 no incluyen `alternar` con 0 cuadros, y se pausa
  tras cada acción.
- Escenario: el mutante r6 deja el marcador a la derecha mientras se reproduce sin terminar. Eso viola P-7 ("a la
  izquierda mientras el ensayo no ha terminado") y pasa las 186 pruebas.
- El código real está bien en ese estado: con Tk, tras ▶ sin tic, `coords = (7, 13)`.
- P-7 no lista ese estado entre los que hay que probar, así que no contradice el criterio. Es un hueco de cobertura.

**H2 (leve, texto y prueba).**

- **La lista `esperadas` del caso límite 30 (`test_pygame.py:548`) solo se usa en "abrir".** La línea 567 la reemplaza
  por `r.indice / r.ultimo` en cuanto `ultimo > 0`, y `r` es el reproductor del visor pygame. Los valores literales
  1, 0, 1, 1, 0 nunca se comprueban, y quien lea la prueba puede creer que sí.
- **Tk se mide con el modelo y pygame con píxeles.** El docstring de `_posicion_tk` (`:529-533`) dice "Fracción del
  deslizador del visor Tk", pero calcula `valor ÷ to` y no mide `coords()`, mientras que pygame sí se lee en píxeles.
  Hoy esa regla coincide con `coords()` en todos los estados medidos, así que no hay un error.

## Lo que no se comprobó

- La posición en una pantalla real visible: Tk se midió en una ventana invisible y pygame con el controlador "dummy".
- La suite completa del gemelo (536), el oráculo, `comparar.py --completo`, `comparar_con_cc92c26.py` y los mutantes
  m1–m11 y a–c. No se repitieron, según el encargo.
- Otras configuraciones y semillas además de `default.yaml` con semilla 0.

---

## Corrección de la orquestadora (2026-12-03 23:36 -0500), sin otra pasada del revisor

- **H1:** el caso de límite 30 incluye ahora ▶ con 0 cuadros antes del primer tic (y un segundo ▶ que pausa); ya no se
  pausa tras cada acción. El r6 del revisor entra como mutante `m15_fraccion_a_la_derecha_reproduciendo` en
  `mutantes_pygame.py`: **DETECTADO** (1 failed), junto con m12–m14 (corrida de 23:36–23:37 -0500).
- **H2:** cada paso declara qué se espera: `IZQUIERDA`, `DERECHA` o `PROPORCIONAL` (índice ÷ último), y la prueba
  comprueba que `ultimo` es 0 en los dos primeros y mayor que 0 en el tercero. `_posicion_tk` mide ahora con
  `coords()`: la x del deslizador entre sus extremos, tomados con el tope en 1. La ventana se hace invisible y se
  dispone una sola vez, en pausa, para que ningún temporizador de Tk avance entre pasos. Además, la prueba compara en
  cada paso el índice, el último y si reproduce entre los dos visores.
