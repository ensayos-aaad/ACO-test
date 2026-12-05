# Evidencia de la ronda 011: corrección de H1–H4 del reporte de QA 010 (criterios R11-1 a R11-6)

- **Origen:** reporte de QA `.handoff/rondas/010-reporte_qa.md` (PASA, con H1–H4 no bloqueantes), reproducido por el
  revisor en `revision_qa010.md`; registro `FAILURES.md` F-040.
- **Decisión del operador:** "abre ronda 11" (2026-12-05).
- **Criterios:** R11-1 a R11-6, declarados en `ARTEFACTOS.md` (artefacto 16) el 2026-12-05 a las 12:13 -0500, antes del código.
- **Código base:** commit `50f03b7`.
- **Datos:** `medidas_r011/`.

## Criterio por criterio

| Criterio | Estado | Evidencia |
|---|---|---|
| R11-1 (H1) | PASA | `correr_netlogo.correr` espera `PAUSA_DE_REINTENTO_S` × n (2 y 4 s) antes del reintento n y para en `REINTENTOS_DE_ARRANQUE` = 2. La línea final de `comparar_paridad.py` dice los reintentos y los casos que NetLogo no pudo correr, y sugiere `--procesos 1` si hubo alguno. `REPRODUCIR.md` §2.9, paso 2, da el resultado esperado de los 70 casos y la salida con `--procesos 1`; la fila de la tabla de problemas también. Pruebas: `test_r11_1_reintento_de_arranque_con_pausa_y_tope` , `test_r11_1_la_linea_final_cuenta_reintentos_y_fallos_de_arranque` y `test_r11_1_comparar_caso_cuenta_reintentos_de_un_arranque_fallido` (`tests/test_puente.py`). Corrida de los 70 casos con 3 procesos: `70 de 70 idénticos; reintentos de arranque: 8; casos que NetLogo no pudo correr: 0`, código 0 (`medidas_r011/paridad_completa.txt`). |
| R11-2 (H2) | PASA | `main()` de `correr_netlogo.py` con 0 ticks imprime `ms por tick: sin ticks (0 ticks)` y devuelve 0. Prueba: `test_r11_2_linea_de_comandos_con_cero_ticks`. |
| R11-3 (H3) | PASA | Guarda de `go` en `aco_mundo.nlogox`: `if not is-string? estado or …`. `correr_netlogo.go_sin_setup()` corre `go` con el modelo recién abierto y tras `clear-all`. Con el modelo nuevo: `err=sin_error`, mensaje "Primero setup…", `estado` sigue en 0. Con el modelo del commit `50f03b7`: `MAP expected input to be a list but got the number 0 instead.` en los dos casos (corrida del 2026-12-05, entre las 12:13 y las 12:17; la hora exacta no se tomó). Prueba con NetLogo real: `test_r11_3_go_antes_de_setup_da_el_mensaje_sin_error` (`tests/test_netlogo.py`). |
| R11-4 (H4) | PASA | `comparar_paridad.medio_nivel(tau, tau_max)` compara con `math.isclose(…, abs_tol=1e-9)`; la comprobación de la tabla completa y el contador de medios niveles la usan. Prueba: `test_r11_4_tabla_de_q4_con_otros_tau_max`, con `tau_max` 10, 20, 100, 0,3, 0,7, 1 y 300; con cada uno, la tabla correcta pasa y una incompleta, un valor a 1e-6 relativo de un medio nivel y un nivel equivocado se rechazan. El contador de `comparar_caso` se prueba con `C.correr` simulado y `tau_max` 10 (`test_r11_4_contador_de_medios_niveles_en_comparar_caso`: 15; el de `50f03b7` daba 14). En los 70 casos, el contador da 15 medios niveles impares en cada caso, igual que antes. Con tolerancia, el contador incluye medios niveles que en coma flotante no son empates exactos (con `tau_max` 10: 15 contados, 14 exactos); en esos puntos no se prueba el redondeo al par (H-A de `revision_r011.md`). |
| R11-5 (cosméticos) | PASA (los monitores, por eliminación: decisión del operador) | La etiqueta dice "ticks sobre 10 ms" (H-G de `revision_r011.md`: "ticks sobre el tope" ya no decía cuál es el tope) y se lee completa en `imagenes/netlogo/netlogo_ventana.png` y `netlogo_ventana_final.png`, regeneradas con el script corregido el 2026-12-05 entre las 16:00 y las 16:01, con la pantalla libre (150 ticks, "colonia", 33 ms el último tick; 760 ticks, "terminado", 35 ms) y miradas antes de guardarlas: solo se ve NetLogo. Un intento anterior (15:19–15:21) recogió otra ventana del escritorio en la de 150 ticks (F-041) y se restauró. `REPRODUCIR.md` §2.3 dice `578 passed, 21 skipped` (ver "Tras la revisión"). Monitores de `netlogo_interfaz*.png`: la causa no se midió (solo se probó esperar 1 s, sin registro) y el revisor lo marcó NO PASA (H-D). **El operador decidió quitar esas imágenes** (2026-12-05, "Quitar las exportadas"): ningún documento las usaba y la captura de la ventana muestra lo mismo con los valores reales. `capturar_netlogo.py` ya no usa `export-interface`; `netlogo_interfaz.png` y `netlogo_interfaz_final.png` se borraron del repositorio. |
| R11-6 | PASA | Ver "Suites". |

## Las pruebas nuevas fallan sin la corrección

- **Las 10 primeras nuevas de `tests/test_puente.py`:** con `correr_netlogo.py` y `comparar_paridad.py` del commit `50f03b7` puestos en su lugar, las 10 fallan (`10 failed`). Las de `tau_max` 1 y 300 y `test_r11_1_reintento…` fallan con el código de `50f03b7` porque faltan `medio_nivel` y `REINTENTOS_DE_ARRANQUE`; que la del reintento detecta que falta la pausa lo mostró el revisor con un mutante sin `time.sleep` (DETECTADO). Las de `tau_max` 1 y 300 son además el control de que la corrección no cambia los casos que ya pasaban.
- **Las 2 agregadas tras la revisión** (H-A y H-C): detectan los 4 mutantes del revisor que sobrevivían (m5 `abs_tol=0.02`, m6 contador de `50f03b7`, m7 "no pudo correr" cuenta toda diferencia, m8 sin `reintentos_de_arranque` en los fallos de arranque); comprobado aplicando cada uno a `comparar_paridad.py` y restaurándolo.
- **La de H3:** con el modelo del commit `50f03b7`, `go_sin_setup()` da el error de NetLogo en los dos casos.

## Suites (R11-6)

Corridas en serie el 2026-12-05, 12:20–15:00 (`medidas_r011/suites.txt`). El equipo se suspendió de 12:56 a 14:39 (registro de
Windows: Kernel-Power 42 a las 12:56:14 y Power-Troubleshooter 1 a las 14:39:28). Los mutantes estaban corriendo y se
cayeron por el tope de 30 min de `subprocess.run` (`TimeoutExpired`; `medidas_r011/mutantes_cortado_por_suspension.txt`),
por eso se repitieron después.

| Suite | Resultado |
|---|---|
| Gemelo | **576 passed, 21 skipped** (8 min 28 s): 566 + 10 nuevas; las 21 saltadas son las de `test_netlogo.py` |
| `test_netlogo.py` con `ACO_NETLOGO=1` | **21 passed** (11 min 17 s) |
| Paridad, 70 casos, 3 procesos | **70 de 70 idénticos**, código 0; 8 reintentos de arranque (1 en cada uno de 8 casos), 0 casos sin correr |
| Mutantes (repetidos 14:51–15:00) | **5 de 5 DETECTADO**, código 0 (`medidas_r011/mutantes.txt`) |
| `reproducir/comparar.py --completo` | PASA |
| `docs/informes/comparar_con_cc92c26.py` | PASA |
| QA (`.handoff/pruebas_qa`) | **221 passed** (191 + 30 de `test_qa_010_netlogo.py`) |
| Oráculo | 7 passed |

`motor/simulacion.py` y `environment.yml` no cambiaron.

## Tras la revisión (`revision_r011.md`)

Después de las correcciones del revisor (2 pruebas nuevas, etiqueta "ticks sobre 10 ms", textos), se repitieron las suites que
tocan lo que cambió, en serie el 2026-12-05, 15:23–15:48 (`medidas_r011/suites_tras_revision.txt`):

| Suite | Resultado |
|---|---|
| Gemelo | **578 passed, 21 skipped** (9 min 32 s): 576 + 2 |
| `test_netlogo.py` con `ACO_NETLOGO=1` | **21 passed** (12 min 29 s) |
| QA (`.handoff/pruebas_qa`) | **221 passed** |

La paridad de 70 casos y los mutantes de paridad no se repitieron: desde esa corrida, en `netlogo/` solo cambiaron el
docstring de `medio_nivel` y el texto de un monitor del modelo (`display`), que no entran en la paridad.

## Lo que no se cubre

- No se sabe si la pausa entre reintentos reduce el error "Python is not responding": su causa no se midió. En esta corrida
  hubo 8 reintentos, todos resueltos al primero; en la del revisor, sin pausa, 6.
- `tau_max` 0 (H-H, anterior a esta ronda): `crear_mundo` lo acepta; `medio_nivel` y el contador lanzan `ZeroDivisionError`, y `diferencia_de_reglas` se salta la comprobación de tabla completa. No afecta a los YAML del repositorio; declarado en `medio_nivel`.
- Las dos pruebas de QA que confirman el comportamiento viejo de H2 y H4 (`test_qa_010_netlogo.py`, líneas 326 y 381, según el revisor)
  siguen pasando: `estadisticas([])` no cambió, y la prueba de H4 solo usa los YAML del repositorio. Son de QA; Desarrollo no las toca.

## Afirmación → fuente

| Afirmación | Tipo | Fuente |
|---|---|---|
| Criterios declarados a las 12:13, antes del código | dato | `ARTEFACTOS.md` (artefacto 16); `date` al escribirlos |
| Las 10 pruebas de `test_puente.py` fallan con el código de `50f03b7` | cifra | corrida del 2026-12-05 con los archivos del commit puestos en su lugar (`10 failed, 30 deselected`) |
| `go` antes de `setup` da error con el modelo viejo y el mensaje con el nuevo | dato | `go_sin_setup()` sobre `git show 50f03b7:gemelo/netlogo/aco_mundo.nlogox` y `test_r11_3_…` |
| 70 de 70, 8 reintentos, 0 sin correr | cifra | `medidas_r011/paridad_completa.txt` y `.json` |
| 576 passed, 21 skipped; 21 passed; 221 passed; 7 passed | cifra | `medidas_r011/suite_gemelo.txt`, `test_netlogo.txt`, `qa.txt`, `oraculo.txt` |
| Suspensión de 12:56 a 14:39 | dato | registro del sistema de Windows (Kernel-Power 42, Power-Troubleshooter 1) |
| Esperar 1 s no arregla los monitores exportados | dato | captura de prueba del 2026-12-05 12:17–12:18 (`--nombre prueba`, borrada después), que se vio con los monitores en 0 y N/A |
| 33 y 35 ms el último tick con ventana (150 y 760 ticks) | cifra | `imagenes/netlogo/medidas_netlogo.json` y `medidas_netlogo_final.json` (16:00–16:01) |
| Mutantes 5 de 5 DETECTADO | cifra | `medidas_r011/mutantes.txt` y `.json` |
| 578 passed, 21 skipped; 21 passed; 221 passed (tras la revisión) | cifra | `medidas_r011/suites_tras_revision.txt` |
