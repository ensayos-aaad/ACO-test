# Ronda 006 — reporte de QA

<!-- Lo escribe solo QA (Gemini). Desarrollo no lo edita. -->

## Resumen (máximo 5 líneas)

- **Veredicto global:** **PASA**
- **Conteo:** 11 PASA · 0 NO PASA · 0 NO PROBADO
- **Bloqueantes:** ninguno (2 hallazgos leves no bloqueantes: H1 en `limite=0` tras cerrar y H2 desfase de 1 paso al cerrar por `▶|`/`_tic`)
- **Pruebas:** gemelo 434 passed · oráculo 7 passed · QA 147 passed (125 previas + 22 nuevas en `test_qa_006_visor_en_vivo.py`) · `comparar.py --completo` PASA · `comparar_con_cc92c26.py` 84/84 PASA.
- **Medición pedida (`⏭` con 6000 ticks):** bloquea la ventana entre 12,2 s y 13,2 s (3 modos de madre) y al terminar pausa y libera el temporizador limpiamente.

---

- **Fecha y hora:** 2026-12-03 12:32 -0500
- **Commit base revisado:** `7ae56b1` (sobre `cc92c26`; `HEAD` en `8ca2eb5`, que solo toca registros)
- **Entrega revisada:** `.handoff/rondas/006-para_qa.md`
- **Carpeta de trabajo:** `%TEMP%/aco-qa/ronda-006/` (clon local aislado de `d:\experimento\ACO-test`)

## `git status --short` antes de la ronda

```
 M .handoff/ESTADO.md
```

(Solo `.handoff/ESTADO.md` modificado por el operador al pasar el turno a QA.)

## Veredicto por punto

| # | Punto revisado | Estado | Evidencia (comando o archivo) |
|---|---|---|---|
| 1 | **B-1 Mismo ensayo** (`Simulacion.avanzar()` vs `correr("determinista")` y contra `cc92c26`) | **PASA** | `comparar_con_cc92c26.py`: 84 ensayos (3 configs × 4 semillas × 7 variantes, 4 modos, 3 motivos), `Distintos: ninguno`, `Resultado: PASA`; `test_en_vivo.py` (27 casos + límite + post-final); `test_qa_006_visor_en_vivo.py` (`personalizado`, `salida_cada`, `abortado`, `verificadora_fallo`, `rescate`, `difusion`). |
| 2 | **B-2 Mismos cuadros y equivalencia visual** (en vivo vs repetición y blitting píxel a píxel) | **PASA** | `test_en_vivo.py` (27 casos); `comparar_con_cc92c26.py` (84 ensayos); `test_qa_006_visor_en_vivo.py`: 0 px distintos contra `dibujar()` completo con el mismo objeto `mundo` compartido (como `abrir_en_vivo`) en cuadro 0, tick 15, retroceso a 0 (sin contaminar feromona) y final en `380x290`. |
| 3 | **B-3 Nada publicado cambió** (suites base y 18 CSV publicados) | **PASA** | En el clon: `oraculo` **7 passed** (9,27 s); `.handoff/pruebas_qa` **125 passed** (80,88 s) antes de agregar 006 y **147 passed** (107,49 s) después; `gemelo` **434 passed** (401,47 s, incluido `test_notebook.py`); `reproducir/comparar.py --completo`: **PASA** (texto, CSV, PNG píxel a píxel, `modos` 9/9 CSV, `rescate` 9/9 CSV). |
| 4 | **B-4 Ventana en vivo: primer cuadro, velocidad real, controles visibles y cierre** | **PASA** | `docs/informes/medir_en_vivo.py`: `default` 1.er cuadro **547,1 ms**, tick mediana **1,92 ms** (máx 5,97 ms), vel. real **1,00 / 1,99 / 3,94 / 7,75** (rep. a 8: 7,88); `aleatorio` 1.er cuadro **377,7 ms**, tick mediana **1,83 ms** (máx 4,03 ms), vel. real **0,99 / 1,98 / 3,93 / 7,69** (rep. a 8: 7,92); controles visibles en 1366 × 768 (ventana 572 × 648). `test_qa_006_cerrar_ventana_en_vivo_mientras_reproduce_sin_errores_tcl`: `stderr == ""` tras `destroy()` reproduciendo. |
| 5 | **B-5 Límites declarados** (solo motor determinista; escala `tau_max`) | **PASA** | CLI `--en-vivo --motor hilos` y `--motor hilos_sincronos`: salida código 2 y `Error: --en-vivo usa el motor determinista...`; `--semilla -1` y `--config` inexistente: código 2; `test_qa_006_escala_feromona_en_vivo_vs_repeticion`: `fero_max == mundo.tau_max` en vivo vs `feromona_maxima(resultado)` en repetición con cuadros idénticos. |
| 6 | **Controles en vivo en los bordes de lo calculado** (`▶\|`, `⏭` reproduciendo, `◀`/`⏮`, deslizador > calculado, teclado) | **PASA** | `test_qa_006_visor_en_vivo.py`: `◀`/`⏮` reproduciendo recorren lo ya calculado sin calcular ticks nuevos y retoman al cruzar el borde; `⏭` reproduciendo detiene, cancela `_temporizador` y dibuja ruta verificada (`◀` la quita); deslizador con 0 calculados o valor `500` recorta, pausa y no calcula; 9 atajos de teclado verificados. |
| 7 | **Final del ensayo en vivo y límites muy cortos** (`0`, `1`, `2`, `verificada`, `abortado`) | **PASA** | `test_qa_006_visor_en_vivo.py`: `limite=1` y `limite=2` verificados por `▶\|`, `⏭` y temporizador real `▶` (rótulo final `"se agotó el límite"`, sin `"en vivo"`, `▶` reinicia desde 0); `limite=0` y `abortado` sin excepciones. Con dos observaciones leves no bloqueantes (H1 y H2). |
| 8 | **Opción A (repetición, PASA ronda 005) sin regresiones** | **PASA** | 125/125 pruebas previas de QA (incluidas las 27 del visor de rondas 004 y 005) y 84/84 en `test_en_vivo.py` + `test_visor.py` en verde. |
| 9 | **Límite declarado de `⏭` medido con 6000 ticks** | **PASA** | Medido en `Visor` en vivo (`default.yaml`, `limite=6000`, `viajes=500`, `motivo='limite'`, 6001 cuadros): bloqueo de `v.fin()` de **12,218 s** (`ausente`), **13,160 s** (`pista_de_baile`) y **12,947 s** (`rescate`); tras terminar queda `reproduciendo=False`, `_temporizador=None` y la ventana responde. |
| 10 | **Correcciones de la revisión interna (`revision_B.md`, H1–H7)** | **PASA** | Verificados H1 (`metricas.py`, `evidencia_en_vivo.md`, `test_en_vivo.py` y `medir_apertura.py`: `default` 2,1/5,0 s, `en vivo` 0,5/3,3 s, sin `statsmodels`/`pandas`/`scipy`), H2, H3 (27 casos B-2 + `comparar_con_cc92c26.py`), H4, H5, H6 (`0` mensajes `invalid command name` corriendo `test_en_vivo.py` + `test_visor.py` juntos) y H7 (declarado en `evidencia_en_vivo.md`). |
| 11 | **Observación sobre las 3 pruebas de QA 004 y 005** | **PASA** (nota confirmada) | Aquí pasaron 4/4 veces sin interferencia (corrida completa 125/125 + 3 corridas dedicadas 3/3). Por inspección de código (`test_qa_004_visor_y_borde.py:205,275`, `test_qa_005_verificacion_r004.py:150`), las 3 dependen de `focus_force()` + `event_generate("<space>")`, que en Windows/Tk se descarta si otra app roba el foco del sistema. No es regresión de la ronda 006. |

## Hallazgos (del más grave al más leve)

### H1 — Con `limite = 0` ya terminado (`n_cuadros == 1`), pulsar `▶` deja el visor "reproduciendo" durante 1 intervalo

- **Gravedad:** no bloquea
- **Dónde:** `gemelo/aco_gemelo/visor/reproductor.py:75-82`
- **Escenario que lo demuestra:** Abrir el visor en vivo con `ensayo.limite = 0`, cerrar el ensayo con `▶|` o `⏭` (queda `terminado=True`, `n_cuadros=1`, `indice=0`), fijar velocidad 1 cuadro/s y pulsar `▶` (`alternar()`). Como `al_final` y `completo` son `True`, `alternar()` llama a `self.inicio()` y enseguida asigna `self.reproduciendo = True`, por lo que `Visor` muestra el botón `⏸`, el texto `"cuadro 0 de 0 · reproduciendo · 1 cuadros/s"` y arma un temporizador de 1 s aunque no exista otro cuadro (al vencer el intervalo, `_tic()` lo pausa sin error).
- **Comando exacto:** (desde `%TEMP%/aco-qa/ronda-006/gemelo/`)
  ```
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -c "import sys, tkinter as tk; sys.path.insert(0, '.'); from dataclasses import replace; from aco_gemelo.config import cargar, config_ensayo, crear_mundo; from aco_gemelo.visor.fuentes import EnsayoEnVivo; from aco_gemelo.visor.ventana import Visor; d = cargar('configs/default.yaml'); cfg = replace(config_ensayo(d, 0), limite=0, registrar=True); m = crear_mundo(d, 0); r = tk.Tk(); v = Visor(r, m, titulo='lim0', fuente=EnsayoEnVivo(m, cfg)); r.update(); v.siguiente(); v.reproductor.fijar_velocidad(1); v.alternar(); r.update(); print('repro=', v.reproductor.reproduciendo, 'boton=', v.boton_reproducir.cget('text'), 'temp=', v._temporizador is not None, 'estado=', v.estado.cget('text')); r.destroy()"
  ```
- **Salida:**
  ```
  lim0 tras siguiente: 1 terminado: True motivo: limite estado: cuadro 0 de 0 · en pausa · 8 cuadros/s
  lim0 tras alternar (terminado, n=1): reproduciendo= True boton= ⏸ temp= True estado= cuadro 0 de 0 · reproduciendo · 1 cuadros/s
  ```
- **Qué debería dar:** Si `self.completo` y `self.n_cuadros == 1` (`self.ultimo == 0`), `alternar()` no debería activar `reproduciendo = True` ni armar el temporizador: debería quedarse en pausa (`▶`, `_temporizador is None`).

### H2 — Desfase de 1 paso para mostrar el cierre al llegar al último tick real en vivo (`▶|` y `▶`)

- **Gravedad:** no bloquea
- **Dónde:** `gemelo/aco_gemelo/motor/simulacion.py:424-443` y `gemelo/aco_gemelo/visor/ventana.py:185-188,222-230`
- **Escenario que lo demuestra:** `Simulacion.avanzar()` comprueba `self.tick < self.config.limite` y `_avanzar_fase()` al inicio de la llamada siguiente. En un ensayo con `limite = 1` (o `limite = 2`), al pulsar `▶|` una vez desde el cuadro 0 se calcula el tick 0 y se muestra el cuadro 1, pero `terminado` sigue `False`: la barra dice `"cuadro 1 de 1 calculados (en vivo) · en pausa"` y falta el rótulo final `"se agotó el límite"`. Hace falta pulsar `▶|` una segunda vez sobre el mismo cuadro 1 (o esperar un intervalo completo extra en reproducción automática `_tic`, como ya señaló `revision_B.md` punto 3) para cerrar el ensayo y ver el rótulo final (o la ruta verificada en ensayos que verifican).
- **Comando exacto:** (desde `%TEMP%/aco-qa/ronda-006/gemelo/`)
  ```
  C:/Users/Usuario/anaconda3/envs/aco-qa/python.exe -B -I -X utf8 -c "import sys, tkinter as tk; sys.path.insert(0, '.'); from dataclasses import replace; from aco_gemelo.config import cargar, config_ensayo, crear_mundo; from aco_gemelo.visor.fuentes import EnsayoEnVivo; from aco_gemelo.visor.ventana import Visor; d = cargar('configs/default.yaml'); cfg = replace(config_ensayo(d, 0), limite=1, registrar=True); m = crear_mundo(d, 0); r = tk.Tk(); v = Visor(r, m, titulo='lim1', fuente=EnsayoEnVivo(m, cfg)); r.update(); v.siguiente(); r.update(); print('1er:', v.reproductor.indice, len(v.cuadros), v.fuente.terminado, v.estado.cget('text')); v.siguiente(); r.update(); print('2do:', v.reproductor.indice, len(v.cuadros), v.fuente.terminado, v.estado.cget('text')); r.destroy()"
  ```
  (Ejecutado con `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`.)
- **Salida:**
  ```
  lim1 tras 1er siguiente: 1 len: 2 terminado: False estado: cuadro 1 de 1 calculados (en vivo) · en pausa · 8 cuadros/s
  lim1 tras 2do siguiente: 1 len: 2 terminado: True estado: cuadro 1 de 1 · en pausa · 8 cuadros/s
  ```
  (Y con `limite = 2`: el 2.º `▶|` deja `idx=2 len=3 term=False` y recién el 3.º `▶|` cierra con `idx=2 len=3 term=True`.)
- **Qué debería dar:** Se documenta como observación de UX del diseño actual (que prioriza que `avanzar()` sea una transcripción directa del bucle `while` de `correr("determinista")`). Si en el futuro se quisiera eliminar el paso extra, `EnsayoEnVivo` o `Simulacion` tendrían que comprobar el cierre al final del tick sin alterar los campos de `Resultado` (en particular el instante de `B4` / `FIN`).

## Mediciones solicitadas (evidencia adicional)

### 1. Bloqueo de `⏭` (`fin()`) con un ensayo de 6000 ticks

Configuración: `configs/default.yaml`, semilla 0, `limite = 6000`, `agente.viajes = 500`, `registrar = True`, en ventana `Visor` en vivo reproduciendo al pulsar `v.fin()` (clon aislado):

| Modo de madre | Ticks | Motivo | Cuadros | Bloqueo `v.fin()` | Total con `update()` | Estado final |
|---|---:|---|---:|---:|---:|---|
| `ausente` | 6000 | `limite` | 6001 | 12,218 s | 12,223 s | `reproduciendo=False`, `_temporizador=None` |
| `pista_de_baile` | 6000 | `limite` | 6001 | 13,160 s | 13,166 s | `reproduciendo=False`, `_temporizador=None` |
| `rescate` | 6000 | `limite` | 6001 | 12,947 s | 12,952 s | `reproduciendo=False`, `_temporizador=None` |

### 2. Velocidad real y primer cuadro en vivo (`medir_en_vivo.py`) y apertura (`medir_apertura.py`)

- `medir_en_vivo.py` (Python 3.12.7, matplotlib 3.9.2, Tk 8.6, Windows 10, 1366 × 768, 2026-12-03 12:15 -0500):
  - `default` (semilla 0): 1.er cuadro **547,1 ms**; tick mediana **1,92 ms** (p95 2,76 ms, máx 5,97 ms); ventana **572 × 648**, `controles_visibles: true`; vel. real a 1 / 2 / 4 / 8: **1,00 / 1,99 / 3,94 / 7,75** cuadros/s (40/40 calculados en el momento); repetición a 8: **7,88** cuadros/s.
  - `aleatorio` (semilla 0): 1.er cuadro **377,7 ms**; tick mediana **1,83 ms** (p95 2,92 ms, máx 4,03 ms); ventana **572 × 648**, `controles_visibles: true`; vel. real a 1 / 2 / 4 / 8: **0,99 / 1,98 / 3,93 / 7,69** cuadros/s (40/40 calculados en el momento); repetición a 8: **7,92** cuadros/s.
- `medir_apertura.py --repeticiones 1` (12:22 -0500):
  - `A default (2026)`: mensaje 2,1 s · ventana 5,0 s.
  - `B semilla 7`: 1,3 s · 3,9 s.
  - `C aleatorio`: 1,0 s · 3,6 s.
  - `D puente doble`: 1,5 s · 4,1 s.
  - `E sin madre`: 1,7 s · 4,6 s.
  - `A en vivo`: mensaje 0,5 s · ventana 3,3 s.

## Pruebas nuevas en `pruebas_qa/`

| Archivo | Qué prueba | Resultado con el código actual |
|---|---|---|
| `test_qa_006_visor_en_vivo.py` | 22 pruebas: equivalencia B-1/B-2 en 6 escenarios extra (`personalizado`, `salida_cada`, `abortado`, `verificadora_fallo`, `rescate`, `difusion`); escala `tau_max` vs `feromona_maxima` (B-5); blitting exacto (0 px) con objeto `mundo` compartido y ventana `380x290`; `◀`/`⏮` reproduciendo sin calcular; deslizador con 0 calculados y más allá de lo calculado; 9 atajos de teclado sin dependencia del foco del SO; `⏭` reproduciendo con ruta verificada; cierre de ventana reproduciendo en subproceso con `stderr == ""`; límites `0`, `1` y `2` por `▶\|`, `⏭` y temporizador real `▶`; final `abortado`; CLI `--en-vivo` (errores con código 2, override `--semilla` y ausencia de `statsmodels`/`pandas`/`scipy`). | **PASA** (22 passed in 31,96 s; `invalid_command_name=0`; suite completa `.handoff/pruebas_qa`: **147 passed** in 107,49 s) |

Comando ejecutado en el clon (`%TEMP%/aco-qa/ronda-006/`):
`C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore`

## Lo que no se pudo comprobar

- Otras escalas DPI de pantalla, resoluciones distintas a 1366 × 768 u otros sistemas operativos (Linux/macOS).
- Inspección visual a ojo de un ensayo largo completo (se verificó equivalencia de píxeles cuadro a cuadro por comparación exacta de buffers RGBA en `test_qa_006_visor_en_vivo.py`).
- El manual de usuario del modo en vivo en `07_manual_del_visor.md` (declarado en la entrega como pendiente para después de este reporte).

## `git status --short` después de la ronda

```
 M .handoff/ESTADO.md
?? .handoff/pruebas_qa/test_qa_006_visor_en_vivo.py
?? .handoff/rondas/006-reporte_qa.md
```
