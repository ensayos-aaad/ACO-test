# Ronda 007 — reporte de QA

<!-- Lo escribe solo QA (Gemini). Desarrollo no lo edita. -->

## Resumen (máximo 5 líneas)

- **Veredicto global:** **PASA**
- **Conteo:** 9 PASA · 0 NO PASA · 0 NO PROBADO
- **Bloqueantes:** ninguno (0 hallazgos nuevos en el producto; H1, H2, O1 y H-A..H-F de `revision_r007.md` verificados y cerrados)
- **Pruebas (en clon `%TEMP%/aco-qa/ronda-007/`):** gemelo 445 passed · oráculo 7 passed · QA 157 passed (147 previas + 10 nuevas en `test_qa_007_correcciones_r006.py`) · `comparar.py --completo` PASA · `comparar_con_cc92c26.py` 84/84 PASA.
- **Medición pedida (`⏭` con 6000 ticks, post-`596ce0f`):** bloqueo de 13,600 s (`ausente`), 14,757 s (`pista_de_baile`) y 15,635 s (`rescate`), con cierre limpio (`reproduciendo=False`, `_temporizador=None`).

---

- **Fecha y hora:** 2026-12-03 15:02 -0500
- **Commit base revisado:** `596ce0f` (sobre `8ca2eb5`; `HEAD` en `c22959a`, que solo toca registros)
- **Entrega revisada:** `.handoff/rondas/007-para_qa.md`
- **Carpeta de trabajo:** `%TEMP%/aco-qa/ronda-007/` (clon local aislado de `d:\experimento\ACO-test`)

## `git status --short` antes de la ronda

```
 M .handoff/ESTADO.md
```

(Solo `.handoff/ESTADO.md` modificado por el operador al pasar el turno a QA.)

## Veredicto por punto

| # | Punto revisado | Estado | Evidencia (comando o archivo) |
|---|---|---|---|
| 1 | **H1 cerrado (`reproductor.py:75-85`)** — `limite=0` abre cerrado y `▶` queda en pausa sin temporizador | **PASA** | Comando exacto de la ronda 006 (adaptado a mirar antes y después de `update()`): `H1 inicial: 1 term= True motivo= limite estado= cuadro 0 de 0 · en pausa · 8 cuadros/s`; tras `fijar_velocidad(1)` y `alternar()` (antes de `update()`): `repro= False boton= ▶ temp= False estado= cuadro 0 de 0 · en pausa · 1 cuadros/s`. Cubierto también en `test_qa_007_h1_limite_0_abre_cerrado_y_alternar_no_reproduce` (incluyendo `<space>`). |
| 2 | **H2 cerrado (`visor/fuentes.py`, lookahead 1 tick, motor sin cambios)** — 0 pasos extra en `▶\|` y `▶` | **PASA** | Comandos exactos de la ronda 006: `lim1` cierra en el 1.er `siguiente()` (`1 2 True cuadro 1 de 1 · en pausa · 8 cuadros/s \| titulo= tick 1 · se agotó el límite · óptima 5`); `lim2` sigue en vivo en el 1.er `siguiente()` y cierra en el 2.º (`2 3 True`). `test_qa_007_correcciones_r006.py` verifica conteo exacto `ticks_total` (0 pasos extra) en `limite=1`, `limite=2` (también con temporizador real de Tk), `verificada` (`▶\|` y `_tic`), `verificadora_fallo` y `abortado`. |
| 3 | **O1 cerrado (`cuadros.py:57-59`)** — mensaje claro en repetición con `limite=0` | **PASA** | CLI `python -m aco_gemelo visor --config <lim0.yaml>` (repetición): `EXIT:2`, `Error: No hay ticks registrados que dibujar: el ensayo no se corrió con 'registrar' o su límite es 0`. Verificado también por API para `limite=0` y `registrar=False` en `test_qa_007_o1_mensaje_repeticion_limite_0_y_sin_registrar`. |
| 4 | **Equivalencia de cuadros y visual a 0 px con el tick por delante** | **PASA** | `docs/informes/comparar_con_cc92c26.py`: **84/84 PASA** (`Distintos: ninguno`, 4 modos, 3 motivos). `test_qa_007_blitting_0px_con_lookahead_y_mundo_compartido`: con el mismo objeto `mundo` compartido (como `abrir_en_vivo`) y `sim.tick == 1` ya ejecutado al abrir, 0 píxeles distintos contra `dibujar()` completo en cuadro 0 (`max(feromona) == 0.0`), `ticks_total - 1`, retroceso a 0 y cuadro final con ruta verificada. |
| 5 | **Retroceso y vuelta adelante (`◀`, `⏮`, deslizador)** — ni de más ni de menos | **PASA** | `test_qa_007_retroceso_y_deslizador_no_calculan_de_mas_ni_de_menos` (`limite=5`): tras avanzar 2 (`len=3, sim.tick=3`), `◀`, `⏮`, deslizador a `1.0`, `500` y `0.0` y vuelta con 2 `▶\|` dejan `len=3, sim.tick=3`; luego exactamente 3 `▶\|` más cierran en `indice=5, len=6, sim.tick=5, terminado=True`. |
| 6 | **Repetición (opción A) y datos publicados intactos** | **PASA** | En el clon: `oraculo` **7 passed** (10,50 s); `.handoff/pruebas_qa` **147 passed** (132,36 s) antes de agregar 007 y **157 passed** (158,18 s) después; `gemelo` **445 passed** (402,32 s, con `test_notebook.py`); `reproducir/comparar.py --completo`: **PASA** (texto, CSV, PNG píxel a píxel, `modos` 9/9 CSV, `rescate` 9/9 CSV). |
| 7 | **Medición limpia de `⏭` con 6000 ticks (post-`596ce0f`)** | **PASA** | Medido sin otros procesos concurrentes (`default.yaml`, `limite=6000`, `viajes=500`, 6001 cuadros): bloqueo de `v.fin()` de **13,600 s** (`ausente`), **14,757 s** (`pista_de_baile`) y **15,635 s** (`rescate`); en los tres casos cierra con `reproduciendo=False` y `_temporizador=None`. |
| 8 | **Correcciones de `revision_r007.md` (H-A a H-F)** | **PASA** | **H-A:** verificado aplicando el mutante `m4` (quitar las 2 líneas de H1 en `reproductor.py`) sobre una copia efímera en `%TEMP%/aco-qa/ronda-007-m4/`: **2 failed** (`test_h1_un_solo_cuadro_terminado_no_reproduce` y `test_h1_en_la_ventana_con_limite_0`). **H-B:** `evidencia_en_vivo.md:105-108,139-142`. **H-C:** `medir_en_vivo.py:55` y `evidencia_en_vivo.md:96-97`. **H-D:** `ventana.py:225`. **H-E:** `reproductor.py:76-77`. **H-F:** `FAILURES.md` F-039. Todos coinciden con la redacción acordada. |
| 9 | **Efectos laterales declarados y matiz de `revision_qa006.md`** | **PASA** | Efectos laterales 1–4 de `007-para_qa.md` verificados y coherentes. `test_qa_006_visor_en_vivo.py` no se modifica (regla de inmutabilidad de rondas pasadas). `test_qa_007_teclado_numerico_kp_add_y_kp_subtract` dispara explícitamente `<KP_Subtract>` y `<KP_Add>`. |

## Hallazgos (del más grave al más leve)

Ninguno en el código entregado ni en la documentación de la ronda 007.

### Nota sobre pruebas previas de QA (no es defecto del producto)

Durante la primera corrida de `.handoff/pruebas_qa` ya con `test_qa_007` agregada (157 pruebas), `test_qa_004_reproduce_hasta_el_final_con_temporizador_real_y_reinicia` (`test_qa_004_visor_y_borde.py:278`) falló una vez con `assert (3 == 0)` en:
```python
raiz.focus_force()
raiz.event_generate("<space>")
raiz.update()
assert visor.reproductor.indice == 0 and visor.reproductor.reproduciendo
```
En ese caso `<space>` **sí** reinició el visor a 0 (a 8 cuadros/s = 125 ms), pero `raiz.update()` procesó 3 tics antes de devolver el control (`indice == 3`), lo que muestra que esa prueba de la ronda 004 es sensible tanto al foco del SO como a pausas > 125 ms durante `raiz.update()`. En la corrida inicial de las 147 pruebas (147/147) y en la corrida final de las 157 pruebas (157/157) pasó sin fallos.

## Medición solicitada: `⏭` con 6000 ticks después de `596ce0f`

Configuración idéntica a la ronda 006 (`configs/default.yaml`, semilla 0, `limite = 6000`, `agente.viajes = 500`, `registrar = True`, en `Visor` en vivo reproduciendo al llamar `v.fin()`, sin otros procesos concurrentes):

| Modo de madre | Ticks | Motivo | Cuadros | Bloqueo `v.fin()` (ronda 007) | Con `update()` | Referencia ronda 006 | Estado final |
|---|---:|---|---:|---:|---:|---:|---|
| `ausente` | 6000 | `limite` | 6001 | 13,600 s | 13,604 s | 12,218 s | `reproduciendo=False`, `_temporizador=None` |
| `pista_de_baile` | 6000 | `limite` | 6001 | 14,757 s | 14,772 s | 13,160 s | `reproduciendo=False`, `_temporizador=None` |
| `rescate` | 6000 | `limite` | 6001 | 15,635 s | 15,641 s | 12,947 s | `reproduciendo=False`, `_temporizador=None` |

## Pruebas nuevas en `pruebas_qa/`

| Archivo | Qué prueba | Resultado con el código actual |
|---|---|---|
| `test_qa_007_correcciones_r006.py` | 10 pruebas: H1 en ventana con `limite=0` (abre cerrado; `▶` y `<space>` a 1 cuadro/s dejan pausa y `_temporizador is None` antes y después de `update()`); H2 con conteo exacto de pulsaciones `▶\|` y temporizador real / `_tic` (0 pasos extra en `limite=1`, `limite=2`, `verificada`, `verificadora_fallo` y `abortado`); retroceso y deslizador (`◀`, `⏮`, `500`, `0.0` y vuelta adelante) sin calcular de más ni de menos (`len(cuadros)` y `sim.tick` verificados); blitting a 0 px con lookahead y objeto `mundo` compartido; O1 en API (`limite=0` y `registrar=False`) y CLI (código 2); disparo efectivo de `<KP_Subtract>` y `<KP_Add>`. | **PASA** (10 passed in 38,64 s; `invalid_command_name=0`; suite completa `.handoff/pruebas_qa`: **157 passed** in 158,18 s) |

Comando ejecutado en el clon (`%TEMP%/aco-qa/ronda-007/`):
`C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore`

## Lo que no se pudo comprobar

- Comportamiento si un tick lanza una excepción inesperada a mitad de un ensayo en vivo (declarado también como no probado por Desarrollo).
- Otras resoluciones, escalas DPI u otros sistemas operativos.
- El manual de usuario del modo en vivo en `07_manual_del_visor.md` (pendiente para después de este reporte).

## `git status --short` después de la ronda

```
 M .handoff/ESTADO.md
?? .handoff/pruebas_qa/test_qa_007_correcciones_r006.py
?? .handoff/rondas/007-reporte_qa.md
```
