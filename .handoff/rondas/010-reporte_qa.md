Respuesta a S-010-QA
Parte: Gemini (QA) · 2026-12-05 10:31 -0500 (del reloj) · versión leída: `.handoff/rondas/010-para_qa.md` (commit `50f03b7`) · huella comprobada: `b4b836a7cb26719f5b493c4b762ae538a5aa5dccee17636a5df3e3c6e47147ac` (coincide)

# Ronda 010 — reporte de QA

<!-- Lo escribe solo QA (Gemini). Desarrollo no lo edita. -->

## Resumen (máximo 5 líneas)

- **Veredicto global:** **PASA** (con 4 hallazgos leves no bloqueantes para decisión del operador: H1–H4)
- **Conteo:** 11 PASA · 0 NO PASA · 0 NO PROBADO (criterios 16.1–16.9, correcciones de `revision_netlogo*.md` y contrato estático/R1; 16.8 y 16.4/16.6 llevan los matices H1–H4)
- **Bloqueantes:** ninguno. **No bloqueantes (decide el operador):** H1 (`comparar_paridad.py` con `--procesos 3` por defecto falló 6/70 al arrancar NetLogo; esos 6 con `procesos=1` dieron 6/6 idénticos y 0 reintentos), H2 (`correr_netlogo.py` CLI da `KeyError: 'min'` con `limite: 0`), H3 (`go` antes de `setup` en terminal/headless falla por `estado = 0`), H4 (`diferencia_de_reglas` rechaza en falso `tau_max = 10.0` por flotante exacto).
- **Clon limpio (`%TEMP%/aco-qa/ronda-010/clon-limpio/`, commit `50f03b7`):** §2.9 paso 1 (`294` ticks idénticos), paso 2 `--rapido` (`7/7`), paridad 70/70 exacta (64/70 + 6/6 con `procesos=1`), paso 3 `test_netlogo.py` (`20 passed`, 17 min 19 s), paso 4 ventana real (`925 × 720` en `1366 × 728`, `760` ticks), paso 5 `mutantes_paridad.py` (`5/5 DETECTADO`, RC 0).
- **No regresión (16.9):** gemelo `566 passed, 20 skipped` · oráculo `7 passed` · QA `191 passed` previas + `30 passed` nuevas (`test_qa_010_netlogo.py`) · `comparar.py --completo` PASA · `comparar_con_cc92c26.py` 84/84 PASA · `simulacion.py`/`environment.yml` sin cambios.

---

- **Fecha y hora:** 2026-12-05 10:31 -0500
- **Commit base revisado:** `50f03b7` (sobre `e91c77c`)
- **Entrega revisada:** `.handoff/rondas/010-para_qa.md` (huella comprobada antes de leer: `b4b836a7cb26719f5b493c4b762ae538a5aa5dccee17636a5df3e3c6e47147ac`)
- **Carpeta de trabajo:** `%TEMP%/aco-qa/ronda-010/clon-limpio/` (clon limpio de `d:\experimento\ACO-test` en `50f03b7`)

## `git status --short` antes de la ronda

```
 M .handoff/ESTADO.md
 M .handoff/rondas/010-para_qa.md
 M CLAUDE.md
```

(Coincide con la entrega: `.handoff/ESTADO.md` modificado por el operador al pasar a `TURNO: QA` / `RONDA: 010`, `.handoff/rondas/010-para_qa.md` con la cita del commit `50f03b7` y `CLAUDE.md` con el registro de cierre del commit.)

## Veredicto por punto

| # | Punto revisado | Estado | Evidencia (comando o archivo) |
|---|---|---|---|
| 1 | **16.1 El mundo vive en los patches** (reglas de Python prohibidas, esquina y saturación en NetLogo) | **PASA** | `puente.py:62,127-128` reemplaza `percibir`, `aplicar_accion`, `depositar` y `evaporar` por funciones que lanzan `RuntimeError` (incluso tras `cerrar()`, `test_qa_010_netlogo.py`). En el clon limpio: `test_netlogo.py` (`test_16_1_*` incluidos en `20 passed`), 70/70 ensayos completos terminan sin llamarlas, y `cortar_esquinas` es detectado por `autoprueba` y por la tabla de reglas. |
| 2 | **16.2 NetLogo arranca el Python del entorno** (`ACO_PYTHON`, sin `ACO_PYTHON` y campo `ruta-python` sin Python en el PATH) | **PASA** | En `test_netlogo.py` (`20 passed`): `test_16_2_usa_el_python_del_entorno` y `test_16_2_sin_aco_python_para_con_un_mensaje_claro`. Además, sonda independiente de QA (nota 1 de `07b`) con `PATH=C:\Windows\System32;C:\Windows`, sin `ACO_PYTHON` y `python=sys.executable` (equivalente a llenar `ruta-python`): `estado=terminado`, `motivo=verificada`, `ticks=294`, `python=C:\Users\Usuario\anaconda3\envs\aco-gemelo\python.exe`. |
| 3 | **16.3 Solo cruzan bytes del protocolo** (`PERCEPCION` 18 B / `ACCION` 9 B, viaje de cierre, tramas malas y metadatos declarados) | **PASA** | `puente.leer_trama` valida tipo, rango 0–255, largo exacto y vuelta `a_binario(de_binario(b)) == b`; `test_16_3_cruzan_tramas_percepcion_y_accion` en `20 passed` (`tramas={'PERCEPCION': 1761, 'ACCION': 1754}` = 1 754 + 7 del cierre). `test_qa_010_netlogo.py` amplió la validación negativa: rechaza `bool`, `NaN`/`Inf`, negativos, bits reservados alterados, `src != 254`, `dst` desordenados/duplicados y `tick` inválido también en `cerrar()`. Los textos (`REPRODUCIR.md:185-187`, `puente.py:13-15`, Info del modelo) declaran el escenario inicial y la fase por tick. |
| 4 | **16.4 Paridad idéntica tick a tick y 4+1 mutantes** (tabla de reglas y bytes `PERCEPCION`) | **PASA** (con H1 y H4) | En clon limpio: `comparar_paridad.py --rapido` **7 de 7 idénticos** (RC 0). Paridad completa (70 casos): **64 de 70 idénticos** en la primera corrida con `--procesos 3` (6 fallos de arranque `"Python is not responding"`, 0 diferencias de paridad; ver H1) y **6 de 6 idénticos** con `0` reintentos al re-ejecutar esos 6 casos con `procesos=1` → **70/70 idénticos sin tolerancia** (`==` en ticks, posiciones, `ok`, feromona sin redondear, bytes `PERCEPCION`, tabla de reglas y `Resultado`). `mutantes_paridad.py`: **5 de 5 DETECTADO** en 577 s (RC 0: `redondeo_normal` 7/7, `evaporar_antes` 6/7, `cortar_esquinas` 7/7, `otro_orden` 2/7, `vecina_sin_bits` 7/7). Ver H4 para `tau_max = 10.0`. |
| 5 | **16.5 Costo medido y publicado** (tope de aviso de 10 ms/tick que señala y no reprueba) | **PASA** | `evidencia_netlogo.md:37-55` y `medidas_netlogo/costo.json` cuadran (4 555 ticks, media 8,30 ms, mediana 7, p95 18, máx. 133, 1 810 sobre 10 ms) y declaran la diferencia con ventana (34–35 ms) y N3. Reproducido en §2.9 paso 1 (`default.yaml`, semilla 1): `min=5 mediana=9 p95=16 max=31 media=9.56; sobre el tope de 10 ms: 97 de 294`, RC 0 (no reprueba). |
| 6 | **16.6 Casos límite** (`limite` 0/1, `salida_cada` 0/1, 4 cierres, `bloqueadas`, `tick >= 65536`, doble `setup`, `go` tras cierre, semilla) | **PASA** (con H2 y H3) | `test_netlogo.py` (`20 passed`, incluye `limite` 0/1, `salida_cada` 0, `tick16`, doble `setup`, `go` tras cierre, semillas `2.7`, `-3` y `-1`) y `test_puente.py` (`30 passed`, incluye `abortado` y `bloqueadas` con NetLogo simulado). `test_qa_010_netlogo.py` verifica además `bloqueadas` e `historial` en el viaje de cierre (K1) y `salida_cada=0, limite=0`. Ver H2 (`correr_netlogo.py` CLI con `limite=0`) y H3 (`go` antes de `setup` en terminal/headless). |
| 7 | **16.7 La demostración se ve en pantalla real y cabe en 1366 × 768** | **PASA** | Ejecutado `capturar_netlogo.py --ticks 1000 --nombre qa` desde el clon limpio con `NetLogo.exe` real: `estado: "terminado"`, `ticks: 760`, `ms_ultimo_tick: 34.0`, `marco_visible: [221, 1, 1146, 721]` (**925 × 720**, `cabe_en_area_de_trabajo: true` en `1366 × 728`, `maximizada: false`). Inspeccionadas `netlogo_interfaz_qa.png` (generada en el clon limpio) y las capturas publicadas `netlogo_ventana.png` / `netlogo_ventana_final.png`: mundo L, nido rojo `I`, meta violeta `F`, feromona verde, verificadora amarilla `7` en la meta. |
| 8 | **16.8 Sección en `REPRODUCIR.md` (§2.9) seguida desde un clon limpio** | **PASA** (con H1) | En clon limpio de `50f03b7`: paso 1 (`correr_netlogo.py`, `294` ticks = `aco_gemelo run`), paso 2 `--rapido` (`7/7`), paso 3 (`test_netlogo.py`, `20 passed`), paso 4 (ventana real, `760` ticks, `925 × 720`) y paso 5 (`mutantes_paridad.py`, `5/5 DETECTADO`) pasaron al primer intento. En paso 2 sin `--rapido` (70 casos), el comando por defecto (`--procesos 3`) falló en 6/70 arranques (RC 1, H1); con `procesos=1` esos 6 pasaron 6/6 sin reintentos. |
| 9 | **16.9 Sin regresiones ni dependencias nuevas** (suites, comparadores, `environment.yml`, `simulacion.py`, R1) | **PASA** | En el clon limpio: gemelo **`566 passed, 20 skipped`** (847,39 s), oráculo **`7 passed`** (9,36 s), QA previa **`191 passed`** (184,74 s), `reproducir/comparar.py --completo` **PASA** (5/5), `comparar_con_cc92c26.py` **84/84 PASA** (`Distintos: ninguno`). `git diff e91c77c..50f03b7 -- gemelo/aco_gemelo gemelo/environment.yml gemelo/configs` vacío. R1: 0 apariciones de `diffuse|chemical|nest-scent|food|wilensky` en `aco_mundo.nlogox`. |
| 10 | **Correcciones de `revision_netlogo.md` (H1–H10) y `revision_netlogo2.md` (N1–N7)** | **PASA** | Verificadas en el código y textos de `50f03b7`: bytes `PERCEPCION` en registro/paridad (`vecina_sin_bits` 7/7), tabla de reglas completa con exigencia de 31 medios niveles de `q4` (N2), nota de `cierre_vecinas_cero` (N1), N3–N7, prueba de semilla `-1`, `ARTEFACTOS.md` y `ESTADO-PREHARDWARE.md` actualizados, diagramas `10/10 al día` (`diagramas/exportar.py --comprobar`, RC 0). |
| 11 | **Pruebas independientes de QA (`test_qa_010_netlogo.py`)** | **PASA** | **30 passed** en 4,64 s (RC 0) en el clon limpio (contrato XML/R1/mutantes, validación estricta en `paso()` y `cerrar()`, paridad simulada en 8 escenarios extra incluyendo `formato="json"` y `PERSONALIZADO`, `bloqueadas` en viaje de cierre, lectores y comparadores). |

## Hallazgos (del más grave al más leve)

### H1 — `comparar_paridad.py` sin `--rapido` falla en el clon limpio con el `--procesos 3` por defecto por `"Python is not responding"`

- **Gravedad:** no bloquea la paridad (los 70 casos son idénticos) / afecta la fiabilidad del comando completo de `REPRODUCIR.md` §2.9 paso 2
- **Dónde:** `gemelo/netlogo/comparar_paridad.py:176,186` (`procesos: int = 3` por defecto), `gemelo/netlogo/correr_netlogo.py:130` (tope de 2 reintentos inmediatos, sin pausa), `gemelo/REPRODUCIR.md:203,272` (no menciona `--procesos 1` o `2` como alternativa si persiste el error).
- **Escenario que lo demuestra:** al ejecutar en el clon limpio el comando exacto de `REPRODUCIR.md` §2.9 paso 2 y `010-para_qa.md:65` (`comparar_paridad.py` sin argumentos), 20 de los 64 casos que pasaron necesitaron 1 o 2 reintentos (26 reintentos en aprobados) y 6 casos (`aleatorio-4`, `puente_doble-4`, `puente_doble-6`, `rescate-5`, `difusion-1`, `difusion-2`) agotaron los 2 reintentos y fallaron en el arranque (`38` errores `"Python is not responding"` en total), devolviendo código `1` y `64 de 70 idénticos`. Al re-ejecutar exactamente esos 6 casos con `procesos=1`, los 6 pasaron con `0` reintentos y `0` diferencias.
- **Comando exacto:**
  ```powershell
  # desde %TEMP%\aco-qa\ronda-010\clon-limpio\gemelo
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -X utf8 netlogo/comparar_paridad.py --json "%TEMP%\aco-qa\ronda-010\probes\paridad_completa_qa.json"
  ```
- **Salida:**
  ```
  NO PASA  aleatorio-4            ticks=  394 verificada           NetLogo falló: No se pudo arrancar el Python del gemelo: Extension exception: Python is not responding. You can wait to see if it finishes what it's doing or restart it using py:setup
  NO PASA  puente_doble-4         ticks=  757 verificada           NetLogo falló: ...
  NO PASA  puente_doble-6         ticks=  627 verificada           NetLogo falló: ...
  NO PASA  rescate-5              ticks=  403 verificada           NetLogo falló: ...
  NO PASA  difusion-1             ticks=  414 verificada           NetLogo falló: ...
  NO PASA  difusion-2             ticks=  434 verificadora_fallo   NetLogo falló: ...
  64 de 70 idénticos
  RC_PARIDAD=1 DURACION_S=1335.4
  ```
  Re-ejecución de esos 6 casos con `procesos=1`:
  ```
  REINTENTO_1P PASA     aleatorio-4          ticks=394 reintentos=0 dif=None
  REINTENTO_1P PASA     puente_doble-4       ticks=757 reintentos=0 dif=None
  REINTENTO_1P PASA     puente_doble-6       ticks=627 reintentos=0 dif=None
  REINTENTO_1P PASA     rescate-5            ticks=403 reintentos=0 dif=None
  REINTENTO_1P PASA     difusion-1           ticks=414 reintentos=0 dif=None
  REINTENTO_1P PASA     difusion-2           ticks=434 reintentos=0 dif=None
  REINTENTO_1P: 6 de 6 idénticos
  ```
- **Qué debería dar:** `70 de 70 idénticos` con código `0` al ejecutar el comando documentado en §2.9 paso 2 (por ejemplo, bajando `--procesos` por defecto a `2` o `1`, añadiendo una breve pausa entre reintentos o más reintentos, y documentando `--procesos 1` en `REPRODUCIR.md` §2.9 y §5).

### H2 — `correr_netlogo.py` por línea de comandos lanza `KeyError: 'min'` cuando el YAML tiene `limite: 0`

- **Gravedad:** no bloquea
- **Dónde:** `gemelo/netlogo/correr_netlogo.py:197-199` (`main()`) y `:95-96` (`estadisticas([])`).
- **Escenario que lo demuestra:** `correr()` soporta `limite: 0` (0 ticks, caso límite de 16.6) y devuelve `r["tiempos"] = {"ticks": 0}`. Sin embargo, `main()` imprime incondicionalmente `t['min']`, `t['mediana']`, `t['p95']`, `t['max']`, `t['media']`, `t['tope_aviso_ms']` y `t['sobre_tope']`, lanzando una excepción no controlada y código de salida `1`.
- **Comando exacto:**
  ```powershell
  # limite0.yaml = configs/default.yaml con ensayo.limite = 0
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -X utf8 netlogo/correr_netlogo.py --config "%TEMP%\aco-qa\ronda-010\probes\limite0.yaml" --semilla 1
  ```
- **Salida:**
  ```
  motivo=limite ticks=0 verificada=False bloqueadas=0 python=C:\Users\Usuario\anaconda3\envs\aco-gemelo\python.exe
  Traceback (most recent call last):
    File "...\gemelo\netlogo\correr_netlogo.py", line 204, in <module>
      sys.exit(main())
               ^^^^^^
    File "...\gemelo\netlogo\correr_netlogo.py", line 197, in main
      print(f"ms por tick: min={t['min']:.0f} mediana={t['mediana']:.0f} p95={t['p95']:.0f} max={t['max']:.0f} "
                                ~^^^^^^^
  KeyError: 'min'
  RC_PROBE_A=1
  ```
- **Qué debería dar:** código de salida `0`, imprimiendo la línea de resultado y una línea clara para 0 ticks (p. ej., `ms por tick: sin ticks (0 ticks)`).

### H3 — Invocar `go` antes de `setup` en `aco_mundo.nlogox` falla con error de NetLogo en vez de mostrar el mensaje de estado

- **Gravedad:** no bloquea (en la ventana, el botón `go` tiene `disableUntilTicks="true"`, así que solo ocurre desde la Terminal de Instrucciones o sin ventana)
- **Dónde:** `gemelo/netlogo/aco_mundo.nlogox:44-48` (`to go`).
- **Escenario que lo demuestra:** al abrir el modelo sin haber corrido `setup`, las variables globales en NetLogo valen `0` (no `"sin configurar"`). La guarda `if estado = "sin configurar" or estado = "error"` no coincide con `0`, así que `go` continúa hacia `percepciones-activos` (donde `activos` es `0`) y falla con una excepción en tiempo de ejecución, en lugar de detenerse con `"Primero setup (y corregir el error, si lo hay)."` como indica el diagrama aprobado `D-001_estados_netlogo.png` (`go antes de setup: mensaje, no hace nada`).
- **Comando exacto:**
  ```powershell
  # desde %TEMP%\aco-qa\ronda-010\clon-limpio\gemelo, invocando BehaviorSpace con <setup>let err "sin_error" carefully [ go ] [ set err error-message ] ...</setup>
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -X utf8 "%TEMP%\aco-qa\ronda-010\probes\probe_b2.py" "%TEMP%\aco-qa\ronda-010\probes\go_sin_setup2"
  ```
- **Salida:**
  ```
  RC= 0
  estado=0
  mensaje=0
  err=MAP expected input to be a list but got the number 0 instead.
  ```
- **Qué debería dar:** `err=sin_error` y `mensaje=Primero setup (y corregir el error, si lo hay).` (p. ej., comprobando `if not is-string? estado or estado = "sin configurar" or estado = "error"`).

### H4 — `comparar_paridad.diferencia_de_reglas` rechaza en falso tablas válidas de `q4` cuando `tau_max` es `10.0` (u otros valores como `0.3` o `0.7`)

- **Gravedad:** no bloquea (en los 3 YAML del repositorio `tau_max` es `1.0` o `300.0`, donde no ocurre)
- **Dónde:** `gemelo/netlogo/comparar_paridad.py:117` (y el contador informativo `:164`).
- **Escenario que lo demuestra:** la comprobación de N2 exige igualdad exacta en coma flotante `{2 * 15 * tau / mundo.tau_max for tau, _ in reglas["q4"]} != set(range(31))`. Para `tau_max = 10.0`, el índice `i = 25` genera `tau = (25 / 2) * 10.0 / 15` y `2 * 15 * tau / 10.0 == 25.000000000000004 != 25`, por lo que `diferencia_de_reglas` falla con `"tabla de q4 incompleta"` pese a que NetLogo emitió los 31 medios niveles correctos (y `:164` cuenta `q4_en_medio_nivel = 14` en lugar de `15`).
- **Comando exacto:**
  ```powershell
  # desde %TEMP%\aco-qa\ronda-010\clon-limpio\gemelo
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -X utf8 -c "import sys, pathlib; sys.path.insert(0, 'netlogo'); import comparar_paridad as CP; print(CP.comparar_caso(('tau10-1', 'default.yaml', 1, {'mundo': {'tau_max': 10.0}, 'ensayo': {'limite': 5}}), pathlib.Path(r'%TEMP%\aco-qa\ronda-010\probes')))"
  ```
- **Salida:**
  ```
  {'caso': 'tau10-1', 'semilla': 1, 'ticks': 5, 'motivo': 'limite', 'percepciones': 15, ..., 'reglas': {'mover': 512, 'q4': 31, 'q4_en_medio_nivel': 14}, 'pasa': False, 'diferencia': 'tabla de q4 incompleta: 31 valores, no los 31 medios niveles de 0 a 15'}
  ```
- **Qué debería dar:** `pasa: True`, `diferencia: None` (comprobando cada `tau` con tolerancia relativa/absoluta pequeña como `math.isclose` respecto a `(i / 2) * mundo.tau_max / 15` para `i in range(31)`).

### Observaciones menores (sin hallazgo)

- En la ventana de NetLogo (`aco_mundo.nlogox:453`, ver `netlogo_ventana.png` y `netlogo_interfaz_qa.png`), la etiqueta del monitor `ticks sobre el tope (10 ms)` aparece recortada como `ticks sobre el tope (10 ...` por el ancho `150`.
- `gemelo/REPRODUCIR.md:68` (§2.3, fuera de §2.9) todavía indica `366 passed` en el gemelo (hoy son `566 passed, 20 skipped`).

## Pruebas nuevas en `pruebas_qa/`

| Archivo | Qué prueba | Resultado con el código actual |
|---|---|---|
| `test_qa_010_netlogo.py` | 30 pruebas rápidas sin NetLogo: contrato XML/R1/widgets/anclas de mutantes en `aco_mundo.nlogox`; validación estricta de `leer_trama`, `paso()` y `cerrar()` (`bool`, `NaN`/`Inf`, bits reservados, `src`, orden/duplicados, `tick`); paridad simulada en 8 escenarios fuera de `test_puente.CASOS` (`formato="json"`, `n_agentes=1`, `salida_cada=3`, `salida_cada=0, limite=0`, `radio=2`, `PERSONALIZADO` con `rescate` + pérdida/retardo); `bloqueadas` e `historial` en el viaje de cierre (K1); lectores/estadísticas de `correr_netlogo.py` y `comparar_paridad.py` | **PASA** (`30 passed` en 4,64 s) |

Comando ejecutado en el clon limpio (desde la raíz del clon):
- Solo nuevas: `<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_010_netlogo.py -v -p no:cacheprovider -W ignore` → **`30 passed in 4.64s`** (RC 0).
- Suite completa previa (191 pruebas): `<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore` → **`191 passed in 184.74s`** (RC 0).
- Suite completa con las nuevas (221 pruebas): `220 passed, 1 failed` en 176,52 s por la intermitencia ya conocida de la ronda 004 (`test_qa_004_teclado_y_espacio_tras_clic_en_botones_y_deslizador`, documentada en `CLAUDE.md:80,112` y `ARTEFACTOS.md:55`), que al re-ejecutarse dio **`1 passed in 3.75s`** (RC 0).

## Lo que no se pudo comprobar

- **Clic humano directo en la interfaz de `NetLogo.exe`** y captura de pantalla del escritorio vía `PIL.ImageGrab.grab` (durante `capturar_netlogo.py` en el clon limpio, `NetLogo.exe` abrió, corrió 760 ticks, exportó `netlogo_interfaz_qa.png` y entregó las medidas DWM/GetWindowRect `925 × 720`, pero `ImageGrab.grab` falló con `OSError: screen grab failed` por estado de pantalla/sesión de Windows; las dos capturas publicadas `netlogo_ventana.png` y `netlogo_ventana_final.png` sí se inspeccionaron directamente).
- **Cierre `abortado` y acción bloqueada (`bloqueadas > 0`) de punta a punta con NetLogo real:** siguen probados solo con NetLogo simulado en Python (`test_puente.py` y `test_qa_010_netlogo.py`), como ya declara `evidencia_netlogo.md:32`.
- **Reproducción en otra máquina, otro sistema operativo o con `conda env create` nuevo en esta ronda** (se verificó que `environment.yml` no cambió frente a `e91c77c` y se usó el entorno `aco-gemelo` ya validado en rondas 003 y 008).
- **Recálculo de los 12 ensayos de costo (`medir_netlogo.py`) tras las correcciones de H1 y tabla de reglas** (el costo medido en §2.9 paso 1 con `default.yaml`, semilla 1, dio media 9,56 ms, mediana 9 ms, p95 16 ms, máx. 31 ms, 97/294 sobre 10 ms).

## `git status --short` después de la ronda

```
 M .handoff/BITACORA-SESION.md
 M .handoff/ESTADO.md
 M .handoff/rondas/010-para_qa.md
 M CLAUDE.md
?? .handoff/pruebas_qa/test_qa_010_netlogo.py
?? .handoff/rondas/010-reporte_qa.md
```

(Solo se añadieron o modificaron archivos autorizados a QA en su turno: `.handoff/rondas/010-reporte_qa.md`, `.handoff/pruebas_qa/test_qa_010_netlogo.py` y una línea de `uso 27` en `.handoff/BITACORA-SESION.md`, además de los 3 archivos previos de la entrega.)

---

### Siguiente paso (para `ESTADO.md` cuando vuelva el turno)

- **Paso terminado:** Ronda 010 de QA — reporte `.handoff/rondas/010-reporte_qa.md` (**PASA**, con 4 hallazgos no bloqueantes H1–H4) y 30 pruebas nuevas en `.handoff/pruebas_qa/test_qa_010_netlogo.py`.
- **Qué le toca al operador:** pasar el turno a Desarrollo (`TURNO: DESARROLLO` en `.handoff/ESTADO.md`) y pegar a Claude el sobre de vuelta `S-010-QA-R` para que el revisor reproduzca H1–H4 y el operador decida si se corrigen (ronda 011) o se cierra el artefacto 16.
