Respuesta a S-011-QA
Parte: Gemini (QA) · 2026-12-05 17:03 -0500 (del reloj) · versión leída: `.handoff/rondas/011-para_qa.md` (commit `2285e82`) · huella comprobada: `96a317543da983d9b20d95cda5eb764b5ae76a343cffada4232dc2cdb9906093` (coincide)

# Ronda 011 — reporte de QA

<!-- Lo escribe solo QA (Gemini). Desarrollo no lo edita. -->

## Resumen (máximo 5 líneas)

- **Veredicto global:** **PASA** (**artefacto 16 cerrado**, 0 hallazgos nuevos)
- **Conteo:** 8 PASA · 0 NO PASA · 0 NO PROBADO (criterios R11-1 a R11-6, salvaguarda F-041 / capturas regeneradas y 26 pruebas nuevas de QA; los elementos sin comprobar quedan declarados en "Lo que no se pudo comprobar")
- **Bloqueantes:** ninguno (0 hallazgos nuevos; H1–H4 del reporte 010 y cosméticos quedan cerrados)
- **Clon limpio (`%TEMP%/aco-qa/ronda-011/clon-limpio/`, commit `2285e82`):** `comparar_paridad.py` **`70 de 70 idénticos; reintentos de arranque: 5; casos que NetLogo no pudo correr: 0`** (RC 0, 12 min 30 s) · `mutantes_paridad.py` **`5 de 5 DETECTADO`** (RC 0, 6 min 47 s) · `test_netlogo.py` **`21 passed`** (10 min 26 s) · sondas reales H2 (`limite: 0` RC 0 `"sin ticks"`), H3 (`go_sin_setup` + recuperación sin error) y H4 (`tau_max` 10 / 0,3 / 0,7 → `pasa=True`, `q4_medio=15`).
- **No regresión (R11-6) y F-041:** gemelo **`578 passed, 21 skipped`** (8 min 06 s) · oráculo **`7 passed`** · QA **`247 passed`** (221 previas + 26 nuevas en `test_qa_011_correcciones_netlogo.py`) · `comparar.py --completo` PASA · `comparar_con_cc92c26.py` 84/84 PASA · `aco_gemelo/`/`environment.yml`/`configs/` sin cambios · capturas `netlogo_ventana*.png` revisadas a la vista (solo NetLogo, etiqueta `ticks sobre 10 ms` completa).

---

- **Fecha y hora:** 2026-12-05 17:03 -0500
- **Commit base revisado:** `2285e82` (sobre `50f03b7`)
- **Entrega revisada:** `.handoff/rondas/011-para_qa.md` (huella comprobada antes de leer: `96a317543da983d9b20d95cda5eb764b5ae76a343cffada4232dc2cdb9906093`)
- **Carpeta de trabajo:** `%TEMP%/aco-qa/ronda-011/clon-limpio/` (clon limpio de `d:\experimento\ACO-test` en `2285e82`)

## `git status --short` antes de la ronda

```
 M .handoff/ESTADO.md
 M .handoff/rondas/011-para_qa.md
 M CLAUDE.md
```

(Coincide exactamente con la entrega: `.handoff/ESTADO.md` modificado por el operador al pasar a `TURNO: QA` / `RONDA: 011`, `.handoff/rondas/011-para_qa.md` con la cita del commit `2285e82` y `CLAUDE.md` con el registro de cierre.)

## Veredicto por punto

| # | Punto revisado | Estado | Evidencia (comando o archivo) |
|---|---|---|---|
| 1 | **R11-1 (H1): pausa creciente de reintento, línea final de `comparar_paridad.py` y documentación en `REPRODUCIR.md`** | **PASA** | En clon limpio: `comparar_paridad.py --rapido` → `7 de 7 idénticos; reintentos de arranque: 1; casos que NetLogo no pudo correr: 0` (RC 0); `comparar_paridad.py` (70 casos, `--procesos 3` por defecto) → **`70 de 70 idénticos; reintentos de arranque: 5; casos que NetLogo no pudo correr: 0`** (RC 0, 749,7 s). `test_puente.py -k r11` (12 passed) y `test_qa_011_correcciones_netlogo.py` prueban pausas `[2.0, 4.0]`, tope `2`, éxito en intento 2 y 3, no reintento ante errores distintos de arranque, `--json`, distinción entre fallo de arranque y diferencia de paridad, y aviso `--procesos 1`. `REPRODUCIR.md` §2.9 y §5 documentan `--procesos 1` y declaran que no está medido que la pausa evite el error. |
| 2 | **R11-2 (H2): `correr_netlogo.py` CLI con `limite: 0`** | **PASA** | Sonda real en clon limpio con `limite0.yaml` (`ensayo.limite: 0`, semilla 1): `motivo=limite ticks=0 verificada=False bloqueadas=0 python=C:\Users\Usuario\anaconda3\envs\aco-gemelo\python.exe` y `ms por tick: sin ticks (0 ticks)`, **`RC_H2=0`** (antes `KeyError: 'min'`, RC 1). Cubierto también por `test_r11_2_*` y `test_qa_011_r11_2_*`. |
| 3 | **R11-3 (H3): `go` antes de `setup` sin error (recién abierto y tras `clear-all`)** | **PASA** | `aco_mundo.nlogox:46` guarda `if not is-string? estado or estado = "sin configurar" or estado = "error"`. Sonda real `correr_netlogo.go_sin_setup()` en clon limpio: tanto `recien_abierto` como `tras_clear_all` devuelven `estado=0`, `mensaje=Primero setup (y corregir el error, si lo hay).`, `err=sin_error`. Sonda adicional de recuperación (`go` antes de `setup` → `setup-con` → `go`): `err=sin_error`, `estado2=colonia`, `ticks2=1` (`REC_RC=0`). `test_r11_3_go_antes_de_setup_da_el_mensaje_sin_error` incluido en `test_netlogo.py` (`21 passed`). |
| 4 | **R11-4 (H4): `medio_nivel`, `diferencia_de_reglas` y contador `q4_en_medio_nivel` con otros `tau_max`** | **PASA** | Sonda real con NetLogo (`comparar_caso`, `limite=5`) en clon limpio: **`tau_max=10.0`**, **`0.3`** y **`0.7`** dan los tres `pasa=True`, `q4_medio=15`, `dif=None` (antes `tau_max=10.0` fallaba con `tabla de q4 incompleta` y `q4_en_medio_nivel=14`). `test_qa_011_correcciones_netlogo.py` valida además 11 valores de `tau_max` (`0.3` a `1e6`), rechazo estricto de desvíos de `1e-8` medios niveles, duplicados, fuera de rango y `ZeroDivisionError` documentado para `tau_max=0` (H-H). |
| 5 | **R11-5 (cosméticos y decisión del operador sobre `export-interface`)** | **PASA** | Etiqueta del monitor en `aco_mundo.nlogox:454`: `"ticks sobre 10 ms"`; se lee completa en `netlogo_ventana.png` y `netlogo_ventana_final.png`. `netlogo_interfaz.png` y `netlogo_interfaz_final.png` eliminadas del repositorio y `export-interface` quitado de `capturar_netlogo.py` (decisión del operador tras H-D). `REPRODUCIR.md:68` actualizado a `578 passed, 21 skipped` con tiempos medidos (`8–14 min`). |
| 6 | **F-041: capturas regeneradas limpias y salvaguarda `capturar_netlogo.ventana_tapada`** | **PASA** | Inspeccionadas a la vista las dos capturas regeneradas del commit `2285e82` (`netlogo_ventana.png`: 150 ticks, `colonia`, 33 ms; `netlogo_ventana_final.png`: 760 ticks, `terminado`, 35 ms): solo muestran la ventana de NetLogo (`925 × 720`, `cabe_en_area_de_trabajo: true` en `medidas_netlogo*.json`), sin ninguna ventana privada del escritorio. `test_qa_011_f041_ventana_tapada_foco_y_cinco_puntos` verifica `ventana_tapada()` ante foco perdido y ante obstrucción en el centro y en cada una de las 4 esquinas. |
| 7 | **R11-6: no regresión completa (suites, mutantes, comparadores y áreas sin cambios)** | **PASA** | En clon limpio de `2285e82`: gemelo **`578 passed, 21 skipped`** (486,16 s), `test_netlogo.py` con `ACO_NETLOGO=1` **`21 passed`** (626,44 s), `mutantes_paridad.py` **`5 de 5 DETECTADO`** (407,3 s, RC 0), oráculo **`7 passed`** (9,18 s), QA completa **`247 passed`** (153,07 s, 221 previas + 26 nuevas), `reproducir/comparar.py --completo` **PASA** (5/5), `comparar_con_cc92c26.py` **84/84 PASA** (`Distintos: ninguno`). `git diff 50f03b7..2285e82 -- gemelo/aco_gemelo gemelo/environment.yml gemelo/configs` vacío. |
| 8 | **Pruebas nuevas independientes de QA (`test_qa_011_correcciones_netlogo.py`)** | **PASA** | **`26 passed in 2.70s`** (RC 0) en el clon limpio, cubriendo R11-1 a R11-5 y F-041. Las pruebas de `test_qa_010_netlogo.py` (30 passed) se mantienen intactas como registro histórico de la ronda 010 (`.handoff/README.md:43`). |

## Hallazgos (del más grave al más leve)

Ninguno (0 hallazgos nuevos).

### Observación menor (ya registrada en el proyecto, sin hallazgo)

- `diagramas/exportar.py --comprobar` da `10/10 al día` (RC 0) en el repositorio principal; en el clon limpio marca `respaldo/brujula_flujo_partes.puml` por conversión de fines de línea en Windows (`core.autocrlf`, ya anotado en `BAUL.md` como B-025; no toca el artefacto 16).

## Pruebas nuevas en `pruebas_qa/`

| Archivo | Qué prueba | Resultado con el código actual |
|---|---|---|
| `test_qa_011_correcciones_netlogo.py` | 26 pruebas rápidas sin NetLogo: R11-1 (éxito en intento 1/2/3 con pausas `[2.0, 4.0]`, no reintento en otros errores, `comparar_paridad.main` con `--json`, distinción entre fallo de arranque y diferencia de paridad y sugerencia `--procesos 1`); R11-2 (`correr_netlogo.main` con 0 ticks, ticks > 0 y error); R11-3 (guarda `not is-string? estado` en `aco_mundo.nlogox` y `go_sin_setup` ok/error); R11-4 (`medio_nivel` en 11 `tau_max`, desvío `1e-8` rechazado, `ZeroDivisionError` con `tau_max=0`, duplicados/fuera de rango en `diferencia_de_reglas` y contador `q4_en_medio_nivel=15` en `comparar_caso`); R11-5 y F-041 (etiqueta `"ticks sobre 10 ms"`, ausencia de `netlogo_interfaz*.png` y de `export-interface`, citas en `REPRODUCIR.md` y `ventana_tapada` en foco + 5 puntos) | **PASA** (`26 passed` en 2,70 s) |

Comandos ejecutados en el clon limpio (desde la raíz del clon):
- Solo nuevas: `<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_011_correcciones_netlogo.py -v -p no:cacheprovider -W ignore` → **`26 passed in 2.70s`** (RC 0).
- Suite QA completa (221 previas + 26 nuevas): `<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore` → **`247 passed in 153.07s (0:02:33)`** (RC 0).

## Lo que no se pudo comprobar

- **Ejecución interactiva de `capturar_netlogo.py` en esta ronda:** por F-041 (el sobre advierte no usar el equipo mientras captura la pantalla), no se lanzó `capturar_netlogo.py` durante la sesión interactiva del operador; las capturas regeneradas (`netlogo_ventana.png` y `netlogo_ventana_final.png`) se verificaron a la vista, sus `medidas_netlogo*.json` se revisaron y `ventana_tapada()` se probó con `user32` simulado en las 6 condiciones de bloqueo.
- **Invocación manual de `go` antes de `setup` en la Terminal de Instrucciones con la ventana abierta:** se verificó con NetLogo real sin ventana (`go_sin_setup()` en ambos estados y recuperación `go` → `setup-con` → `go`), ejecutando el mismo procedimiento `to go` del modelo.
- **Efecto causal de la pausa de 2 y 4 s sobre `"Python is not responding"`:** no es provocable a voluntad; en esta corrida de 70 casos hubo 5 reintentos y 0 casos fallidos (frente a 38 y 6 en la ronda 010), lo que es consistente pero no prueba causalidad (tal como declaran `evidencia_r011.md` y `REPRODUCIR.md`).

## `git status --short` después de la ronda

```
 M .handoff/BITACORA-SESION.md
 M .handoff/ESTADO.md
 M .handoff/rondas/011-para_qa.md
 M CLAUDE.md
?? .handoff/pruebas_qa/test_qa_011_correcciones_netlogo.py
?? .handoff/rondas/011-reporte_qa.md
```

(Solo se añadieron o modificaron archivos autorizados a QA en su turno: `.handoff/rondas/011-reporte_qa.md`, `.handoff/pruebas_qa/test_qa_011_correcciones_netlogo.py` y la línea de `uso 29` en `.handoff/BITACORA-SESION.md`, además de los 3 archivos previos de la entrega.)

---

### Siguiente paso (para `ESTADO.md` cuando vuelva el turno)

- **Paso terminado:** Ronda 011 de QA — reporte `.handoff/rondas/011-reporte_qa.md` (**PASA**, 0 hallazgos nuevos; R11-1 a R11-6 y F-041 verificados) y 26 pruebas nuevas en `.handoff/pruebas_qa/test_qa_011_correcciones_netlogo.py` (247 pruebas de QA en total). **Artefacto 16 cerrado.**
- **Qué le toca al operador:** cambiar `TURNO: DESARROLLO` en `.handoff/ESTADO.md` y pegar a Claude el sobre `S-011-QA-R` para el cierre de la ronda 011 y los registros finales (con commit aprobado por el operador).
