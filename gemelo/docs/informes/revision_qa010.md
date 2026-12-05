# Revisión del reporte de QA de la ronda 010 (H1–H4 y observaciones)

Informe del revisor, tal cual lo entregó (recibido el 2026-12-05 a las 10:58 -0500; mediciones del revisor de 10:39 a
10:57). Reporte revisado: `.handoff/rondas/010-reporte_qa.md` (huella `8ee28bfb…a5db9`, comprobada a las 10:38).
Los archivos de trabajo del revisor quedaron en la carpeta temporal de la sesión, fuera del repositorio.

---

Los hallazgos H2, H3 y H4 y las dos observaciones se reproducen tal como los describe QA. H1 se reproduce solo en parte: vi los reintentos de arranque, pero ningún caso falló. Ninguno de los cuatro cambia un resultado de paridad. El código revisado es el del commit `50f03b7` y medí del 2026-12-05 10:39 al 10:57 -0500, horas tomadas con `date`.

`git status --short` quedó igual antes y después: solo los 5 archivos modificados y los 2 nuevos de `.handoff/`. Ninguna copia `mutante_*` (no corrí los mutantes). `gemelo/netlogo/__pycache__/` ya estaba (fechado a las 02:28 de hoy) y git lo ignora.

| # | Veredicto | Gravedad que le doy | ¿Toca un criterio 16.x? |
|---|---|---|---|
| H1 | PARCIAL | Leve-media | 16.4 y 16.8: lo que falla es el comando, no la paridad |
| H2 | REPRODUCIDO | Leve | 16.6 de refilón |
| H3 | REPRODUCIDO | Leve | Ninguno a la letra; contradice el diagrama aprobado de D-001 |
| H4 | REPRODUCIDO | Leve, latente | Solo la herramienta de 16.4 |
| Observaciones | Confirmadas las dos | Cosméticas | No |
| `test_qa_010_netlogo.py` | PASA | — | — |

## H1. Paridad completa con 3 procesos: PARCIAL

- **Comando** (desde `gemelo/`, 10:39:47–10:53:55, 14 min 8 s):
  `python -X utf8 netlogo/comparar_paridad.py --json <scratch>/paridad_completa.json`
- **Salida:** `70 de 70 idénticos`, RC 0.
  - En el JSON hay 6 reintentos de arranque, uno en cada caso: `default-5`, `aleatorio-4`, `aleatorio-7`, `aleatorio-10`, `puente_doble-9` y `perdida_retardo-1`.
  - Ningún caso agotó los reintentos y no hubo ninguna diferencia de paridad.
- **Los 6 casos que fallaron a QA, con `comparar_paridad.comparar(lista, 1)`** (10:54–10:55, 97 s): `6 de 6 idénticos`, todos con `reintentos= 0`. Esto coincide con lo que dice QA.
- **Lectura:**
  - El error "Python is not responding" es real e intermitente: en mi corrida falló alrededor del 8 % de los arranques (6 de 76).
  - QA lo vio mucho más seguido y por eso se le acabaron los reintentos en 6 casos. Con 2 reintentos inmediatos y sin pausa (`correr_netlogo.py:130`), el comando documentado puede devolver RC 1 sin que haya ninguna diferencia de paridad.
  - La salida por pantalla no muestra los reintentos; solo quedan en el `--json`.
- **`REPRODUCIR.md`:**
  - §2.9, paso 2 (línea 203) solo dice "Sin `--rapido` corre los 70 casos". No da el resultado esperado ni menciona `--procesos`.
  - La fila de problemas (línea 272) dice que `comparar_paridad.py` usa 3 procesos, pero no ofrece `--procesos 1` como salida.
- **Cifras de QA que no cuadran:** "26 reintentos en aprobados" más 6 casos con 3 intentos fallidos cada uno dan 44 errores, no los "38 en total" que reporta. Puede que cuente de otra forma; no lo puedo comprobar porque su JSON no está en el repositorio.
- **Corrección mínima propuesta:**
  - documentar `--procesos 1` en §2.9 y en la fila de problemas;
  - o bajar el valor por defecto a 1 o 2;
  - o poner una pausa corta entre reintentos;
  - e imprimir el total de reintentos en la línea final.

## H2. `KeyError: 'min'` con `limite: 0`: REPRODUCIDO

- **Comando** (10:55:52), con `limite0.yaml` = `default.yaml` con `ensayo.limite: 0`, en mi carpeta temporal:
  `python -X utf8 netlogo/correr_netlogo.py --config <scratch>/limite0.yaml --semilla 1`
- **Salida:** imprime `motivo=limite ticks=0 verificada=False bloqueadas=0 python=...anaconda3\envs\aco-gemelo\python.exe` y después `KeyError: 'min'` en `correr_netlogo.py:197`, con RC 1.
- **Causa, leída en el código:** con 0 ticks, `estadisticas([])` devuelve `{"ticks": 0}` (líneas 95–96), pero `main()` (líneas 197–199) lee `min`, `mediana`, `p95`, `max`, `media`, `tope_aviso_ms` y `sobre_tope` sin comprobar que existan. `correr()` sí soporta 0 ticks (líneas 140–147).
- **Corrección mínima propuesta:** en `main()`, si `t["ticks"] == 0`, imprimir una línea "sin ticks" y devolver 0. Más una prueba de la línea de comandos con `limite: 0`.

## H3. `go` antes de `setup`: REPRODUCIDO

- **Comando** (10:56): `sondas.py h3`, con una copia del modelo en mi carpeta temporal y un experimento de BehaviorSpace armado con `correr_netlogo._correr_experimento`. Ejecuta `carefully [ go ] [ set err error-message ]` en dos situaciones: con el modelo recién abierto y después de un `clear-all`.
- **Salida, igual en las dos:** `estado=0`, `mensaje=0` y `err=MAP expected input to be a list but got the number 0 instead.`
- **Causa, leída en el código:**
  - Las variables globales valen 0 hasta que `setup-con` asigna `estado "sin configurar"` (línea 116).
  - La guarda de `go` (líneas 45–48) solo reconoce los textos `"sin configurar"` y `"error"`.
  - Por eso `go` sigue y falla en `percepciones-activos` (línea 326) al aplicar `map` sobre `activos = 0`.
- **Contraste con el diseño:** el diagrama aprobado `diagramas/png/D-001_estados_netlogo.png` dice en SIN CONFIGURAR: "(go antes de setup: mensaje, no hace nada)".
- **En la ventana no pasa:** los dos botones `go` tienen `disableUntilTicks="true"` (líneas 449–450). Solo ocurre desde la Terminal de Instrucciones o sin ventana.
- **Corrección mínima propuesta:** guarda `if not is-string? estado or estado = "sin configurar" or estado = "error" [...]`, más un caso en `autoprueba-ciclo` o en `test_netlogo.py`.

## H4. La tabla de `q4` se rechaza en falso con `tau_max = 10`: REPRODUCIDO

- **Sin NetLogo:** con τ = ((i/2)·tau_max)/15, que es el mismo orden de operaciones que `escribir-reglas` (línea 106), la comprobación `2·15·τ/tau_max == i` falla para:

  | `tau_max` | Valores de i que fallan |
  |---|---|
  | 10 | i = 25 (25.000000000000004) |
  | 20 | i = 25 |
  | 100 | i = 5, 10 y 20 |
  | 0,3 | 5 valores |
  | 0,7 | 7 valores |

  Con `tau_max` 1, 3, 7 y 300 no falla. Los YAML del repositorio usan 1 (por defecto) y 300, así que los 70 casos no lo tocan.
- **Con NetLogo** (`sondas.py h4`, 10:56–10:57):
  - Los τ que escribe NetLogo coinciden bit a bit con los calculados en Python (`True`). NetLogo escribe con `word` y Python los lee bien, así que la representación no es la causa. La línea de i = 25 es `q 8.333333333333334 13`.
  - `diferencia_de_reglas` devuelve `tabla de q4 incompleta...`.
  - `comparar_caso` da `pasa: False` y `q4_en_medio_nivel: 14`.
  - Con `tau_max = 1.0`: `pasa: True` y 15 en medio nivel.
  - Si se salta la comprobación de completitud, los 31 niveles de NetLogo son iguales a los de `Mundo.feromona_q4`. Es un falso positivo puro.
- **Matiz para la corrección:** con `tau_max = 10`, el punto i = 25 no cae exactamente en medio nivel (15·τ/10 = 12.500000000000002), así que ahí no se prueba el redondeo al par. Los otros 14 medios niveles sí lo prueban.
- **Corrección mínima propuesta:** comparar con `math.isclose(2*15*tau/tau_max, i, abs_tol=1e-9)` para cada i en orden, y lo mismo en el contador de la línea 164. Más una prueba con `tau_max = 10.0`.

## Observaciones menores: confirmadas las dos

- **Etiqueta recortada:** el monitor de `aco_mundo.nlogox:453` tiene `width="150"`. En `docs/divulgacion/imagenes/netlogo/netlogo_ventana_final.png` se ve "ticks sobre el tope (10 ...". Corrección: ensanchar el widget o acortar la etiqueta.
- **Cifra vieja:** `REPRODUCIR.md:68` dice "`366 passed` en el gemelo". Está desactualizado.
- **Una más, mía y leve:** en `netlogo_interfaz_final.png` (generada con `export-interface`), los monitores muestran `estado 0`, `N/A` y `mensaje 0` aunque el mundo está en el tick final. Ningún `.md` cita esa imagen; no investigué la causa.

## `test_qa_010_netlogo.py`: PASA

- **Comando** (desde la raíz, 10:41): `-B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_010_netlogo.py -q -p no:cacheprovider -W ignore` → `30 passed in 18.11s`. QA reportó 4,64 s en su clon; la diferencia es solo de tiempo.
- **Dos de sus pruebas confirman el comportamiento de H2 y H4 en lugar de detectarlo:**
  - la línea 326 afirma `estadisticas([]) == {"ticks": 0}`, que es justo lo que rompe `main()`;
  - la línea 381 solo prueba los 3 YAML del repositorio, donde H4 no ocurre.

  No pasan por casualidad, pero no cubren ninguno de los dos hallazgos.

## Afirmaciones de QA que no se sostienen o van de más

- "38 errores en total" no cuadra con sus propias cifras: daría 44.
- "16.8 PASA (con H1)": es defendible, porque §2.9 solo fija el resultado esperado para `--rapido`. Pero el comando de 70 casos que QA corrió dio RC 1. Los "70/70" combinan dos corridas distintas.
- Lo demás que comprobé es cierto: las líneas que cita, `disableUntilTicks` en los botones `go`, `tau_max` 1 y 300 en los YAML, y que el resultado de la paridad no cambia.

## Lo que no pude comprobar

- Las corridas de QA (38 errores, 26 reintentos, 1335 s): su JSON no está en el repositorio.
- La causa del "Python is not responding": no la medí. Que dependa de la carga de la máquina es una suposición.
- No corrí `mutantes_paridad.py`, `test_netlogo.py`, las suites completas ni la ventana real, porque no entraban en este encargo.
