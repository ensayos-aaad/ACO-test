**Veredicto global: PASA.** Todas las correcciones se sostienen. H1 a H10 quedan cerrados; H10 tiene un resto en un docstring (N6). Los criterios 16.1 a 16.7 y 16.9 pasan, y 16.8 queda en NO PROBADO porque lo cierra QA. Encontré 7 hallazgos nuevos, todos leves: dos de cobertura de la paridad (N1 y N2) y cinco de texto. Ninguno cambia un resultado publicado.

# Segunda revisión del artefacto 16 (mundo en NetLogo): revisor, 2026-12-05

No modifiqué nada del repositorio: las huellas sha256 de `netlogo/*` y de `tests/test_netlogo.py` y `tests/test_puente.py` son las mismas antes y después, y `git status` no cambió. Todo lo que corrí con NetLogo lo corrí sobre una copia de `gemelo/` en `C:\Users\Usuario\AppData\Local\Temp\claude\0a24049e1eaba372\f4e2820d-2f01-4af5-91b0-7206e96b54d4\scratchpad\r2\gemelo`. Mis scripts están en `...\scratchpad\scripts\`.

## Lo que reproduje

| Comando (en la copia) | Salida |
|---|---|
| `pytest tests/test_puente.py` | 29 passed (38 s) |
| `netlogo/comparar_paridad.py --rapido` | **7 de 7 idénticos** (81 s) |
| `ACO_NETLOGO=1 pytest tests/test_netlogo.py -k "semilla or 16_3"` | 3 passed (23 s) |
| `pytest --collect-only` | 584 (y 19 en `test_netlogo.py`) |
| `correr_netlogo.py --config configs/default.yaml` (sin semilla, o sea −1) | `motivo=verificada ticks=760 … python=…\envs\aco-gemelo\python.exe` |
| `C.correr(default, 2.7)` | `error`, con el mensaje «Semilla inválida: 2.7. Use un entero mayor o igual que 0, o -1 para la semilla del YAML.» |
| `C.correr(default, 1, registro=True)` | `tramas {'PERCEPCION': 1761, 'ACCION': 1754}`; 1 754 `PERCEPCION` en los ticks; 294 ticks; 7 tortugas en la última fila |
| `paridad_completa.json` (leído) | 70/70; 32 445 ticks; 194 240 `PERCEPCION`; `mover` 512 × 50 + 120 × 10 + 384 × 10 = 30 640; `q4` 31 por caso, 15 de ellos en medio nivel (1 050 en total); 57 `verificada` + 13 `verificadora_fallo`; 5 reintentos |
| `mutantes.txt` (leído) | 5 DETECTADO: 7, 6, 7, 2 y 7 casos de 7. Las primeras diferencias coinciden con la evidencia; la de `otro_orden` es exactamente 1 ulp (medido) |

## Estado de los hallazgos de la primera pasada

| Hallazgo | Estado | Evidencia |
|---|---|---|
| H1 (grave) | **Cerrado** | `go` guarda `ps-del-tick` (`aco_mundo.nlogox:53`) y `registrar-tick` lo escribe (`:375-376`). Es la misma lista que cruza a Python, así que se registra lo que de verdad se envió. Del lado del gemelo, el espía (`comparar_paridad.py:92-97`) codifica cada `PERCEPCION` del mundo con `a_binario`, lo mismo que hace `CanalMemoria.enviar`. `primera_diferencia` compara las 18 B de cada trama, en orden, **antes** que las posiciones. Se detectan `vecina_sin_bits` (7/7, leído) y otro mutante mío, `ocupada_solo_activas` (cuenta como ocupadas solo a las agentes activas): **DETECTADO 7/7**, en el tick 0, byte 9 (48 frente a 16). Queda un hueco menor: las `PERCEPCION` del viaje de cierre (N1) |
| H2 | **Cerrado** | Tabla de reglas implementada (ver la pregunta 2). `cortar_esquinas` se detecta 7/7 y `redondeo_normal` 7/7. La redacción sobre `otro_orden` está en `evidencia_netlogo.md:115-116`. Con una reserva sobre la tabla `q4` (N2) |
| H3 | **Cerrado** | `REPRODUCIR.md:28` y `:209-211`, y `evidencia_netlogo.md:28`, con la redacción propuesta |
| H4 | **Cerrado** | Textos corregidos en la Info del modelo (`:460`), en `puente.py:13-15`, en `REPRODUCIR.md:185-187` y en la evidencia (`:29`). La prueba ahora detecta defectos (ver la pregunta 4) |
| H5 | **Cerrado** | `aco_mundo.nlogox:129-133` valida antes de arrancar Python. La línea `:142` usa `semilla == -1`. Las pruebas pasan (2.7 y −3). El camino −1 sigue dando la semilla del YAML (760 ticks) |
| H6 | **Cerrado** | `REPRODUCIR.md:272`, `correr_netlogo.py:128-129` y la evidencia (`:30`): ya no se afirma la causa. Las cifras 11 y 5 cuadran con la primera revisión y con el JSON |
| H7 | **Cerrado** | `REPRODUCIR.md:220-223` y el docstring de `test_netlogo.py:80-83`, con la fuente. Las líneas `agente.py:266-274` (`movimientos_validos`) son correctas |
| H8 | **Cerrado** | `evidencia_netlogo.md:67` dice «21:58», y en `:53-54` se agregó la consecuencia del aviso con ventana |
| H9 | **Cerrado** | `evidencia_netlogo.md:136-137`. Con `grep -ci`, `diffuse`, `chemical`, `nest-scent`, `food` y `wilensky` dan 0 |
| H10 | **Cerrado en la guía** | `REPRODUCIR.md:270`. El docstring de `correr_netlogo.py:3-5` sigue presentándolo como general (N6) |

## Respuestas a lo pedido

**1. ¿Los bytes de la `PERCEPCION` se registran y comparan bien?** Sí. NetLogo registra en cada tick las mismas listas que manda a Python. El gemelo las captura en `canal.enviar`, antes de serializarlas, con el mismo `a_binario` que usa el canal. La comparación es con `==` sobre la lista completa del tick: orden de las agentes, las 18 B y la cantidad de tramas. Con las posiciones de todas las tortugas (también las que esperan en el nido), la feromona de todas las celdas (obstáculos incluidos) y el `Resultado` completo, **el estado por tick queda cubierto**. Lo que la paridad no ve:
- **Las `PERCEPCION` del viaje de cierre (N1).** No se registran de ningún lado. De esas tramas solo `pos` y `ok` llegan al `Resultado` (`bloqueadas`, `historial`). Lo medí con el mutante `cierre_vecinas_cero`, que pone en 0 las 9 vecinas del cierre y deja `pos` y `ok` intactos: **SOBREVIVE**, 0 casos de 7.
- **La saturación.** No es un campo, pero la comprobé: el mutante `sin_saturar` (el depósito sin el tope `min`) se detecta en 6 de 7 casos (tick 25, 0,99 frente a 1,384).

**2. La tabla de reglas.**
- **`mover`.** `escribir-reglas` llama al mismo reporter `mover` que usa `aplicar-accion`. `diferencia_de_reglas` exige el conjunto completo de (x, y, d) y compara con `Mundo.mover` en el mismo mundo (mismo YAML y semilla). **Compara de verdad la regla.**
- **`q4`.** La tabla llama al mismo `cuantizar` que usa `q4` en la `PERCEPCION`.
- **¿Es correcto escribir `mundo._tau`?** Sí. `feromona_q4` es `round(15 * feromona(c) / tau_max)` y `feromona` es `_tau.get(c)` (`mundo.py:175-197`). El `Mundo` es nuevo y solo se usa para esa pregunta, sin efectos sobre otra cosa. La única fragilidad es que depende de un atributo privado: si el `Mundo` cambiara de almacenamiento y `_tau` dejara de existir, fallaría de forma ruidosa.
- **¿Los valores en medio nivel caen en ,5?** Sí. NetLogo calcula `(i / 2) * tau-max / 15` y `15 * f / tau-max`, que son las mismas operaciones IEEE, en el mismo orden, que Python. Con los `tau_max` reales (1,0 en `default` y `aleatorio`, 300 en `puente_doble`), los 15 medios niveles dan **exactamente** x,5 en los tres. En 8 de esos 15, redondear hacia arriba y redondear al par dan distinto, así que la tabla discrimina el mutante. Lo mismo dice el JSON: `q4_en_medio_nivel` = 15 en los 70 casos. Lo que falta es que esa cobertura se exija (N2).

**3. H5.** Cerrado (tabla de arriba). Si se quitara la validación, 2.7 correría como la semilla 2 (lo medí en la primera pasada) y la prueba fallaría porque esperaría `error`.

**4. H4: ¿la prueba de 16.3 detectaría un defecto?** Sí, lo medí con dos mutantes del puente en la copia:
- `p1`, que no cuenta las `PERCEPCION` del cierre, da `{'PERCEPCION': 1754, 'ACCION': 1754}` y la aserción **FALLA**;
- `p2`, que cuenta una `ACCION` por tick, da `{'PERCEPCION': 1761, 'ACCION': 294}` y la aserción **FALLA**.

La igualdad «diferencia = agentes en la última fila» vale porque al cerrar todas están activas; el comentario de la prueba lo dice así. Que solo crucen tramas válidas lo sigue probando `leer_trama`, como declara el docstring.

**5. Mutantes.** Los 5 de `MUTANTES` hacen lo que dice el docstring:
- `round` en lugar de `redondear-par` en `cuantizar`;
- `evaporar` antes de `aplicar-acciones`;
- sin la línea de esquinas en `mover`;
- `reverse acciones`;
- `* 32` y `* 16` cambiados por `* 0`.

Los 4 primeros son los del acuerdo (`07-acuerdo.md:38`). Cada texto a cambiar aparece una sola vez en el modelo (lo comprobé), y `probar` no cuenta un fallo de NetLogo como detección.

**6. Textos.** Las cifras de la evidencia y de §2.9 cuadran con `paridad_completa.json`, `mutantes.txt`, `cierres.json`, `suites.txt` y `test_netlogo.txt`, y con mis corridas: 1 754 + 7, 584 pruebas, 760 y 294 ticks. Desde `suites.txt` solo cambiaron `netlogo/`, `tests/test_netlogo.py` y textos (`find -newer`). Excepciones: N3 a N7.

## Criterios

| Criterio | Veredicto | Evidencia |
|---|---|---|
| 16.1 El mundo vive en los patches | **PASA** | Hice 7 ensayos completos con las reglas de Python prohibidas (paridad rápida). La autoprueba la leí en `test_netlogo.txt` (19 passed); no la volví a correr |
| 16.2 Python del entorno | **PASA** | El `python=` del entorno sale con el campo vacío y `--python` por defecto (corrida sin semilla). El resto, como en la primera pasada |
| 16.3 Solo cruzan bytes del protocolo | **PASA** | 3 passed; 1 761 = 1 754 + 7; los mutantes `p1` y `p2` hacen fallar la aserción |
| 16.4 Paridad idéntica y mutantes | **PASA** | 70/70 (leído), 7/7 (reproducido), 5/5 (leído). Mis mutantes extra: `ocupada_solo_activas` DETECTADO y `sin_saturar` DETECTADO; `cierre_vecinas_cero` sobrevive (N1, fuera de lo que mide 16.4) |
| 16.5 Costo | **PASA**, con N3 | No volví a medir los 12 ensayos. Hice una sola corrida, la semilla −1 (760 ticks): media 6,02 ms, p95 11, máximo 21, 64 de 760 sobre el tope. No es comparable con `costo.json`, que mide otros ensayos |
| 16.6 Casos límite | **PASA**, con reserva | H5 cerrado. `abortado` y la acción bloqueada siguen probados solo con el NetLogo simulado, y la evidencia lo declara (`:32`) |
| 16.7 La demostración se ve | **PASA** | Sin cambios en la interfaz. No la revisé de nuevo |
| 16.8 Sección en `REPRODUCIR.md` | **NO PROBADO** | La cierra QA. Antes conviene corregir N4 |
| 16.9 Sin regresiones | **PASA** (leído, y comprobado en parte) | `suites.txt`. Después solo cambiaron `netlogo/`, `test_netlogo.py` y textos. Corrí `test_puente` (29 passed) y conté 584 pruebas recolectadas. No volví a correr las suites completas |

## Hallazgos nuevos

**N1 (leve, cobertura): la paridad no compara las `PERCEPCION` del viaje de cierre.**
- **Dónde:** `aco_mundo.nlogox:231-233` (`cerrar` no registra sus `ps`) y `comparar_paridad.py:98-104` (el registro solo guarda ticks).
- **Escenario:** mutante `cierre_vecinas_cero`, con las vecinas del cierre en 0 (son bytes válidos) → **SOBREVIVE**, 0 de 7.
- **Por qué es leve:** el puente lee esas tramas sin ponerlas en el canal y solo usa `pos` y `ok`, que sí llegan al `Resultado`. Además, el gemelo no tiene viaje de cierre con el que compararlas.
- **Redacción propuesta para la evidencia (16.4, tras «los bytes de las 194 240 `PERCEPCION`»):** «Las `PERCEPCION` del viaje de cierre no se comparan byte a byte, porque el gemelo no tiene viaje de cierre. De ellas solo cuentan `pos` y `ok`, que entran en `bloqueadas` e `historial` del `Resultado`, que sí se compara. Un error en las vecinas de esas tramas no lo vería la paridad (mutante `cierre_vecinas_cero` del revisor: 0 de 7).»

**N2 (leve, prueba): la parte `q4` de la tabla pasa si viene vacía o sin medios niveles.**
- **Dónde:** `comparar_paridad.py:117-121`. A `mover` se le exige estar completa (`:111-113`); a `q4`, no. `q4_en_medio_nivel` se cuenta (`:161-162`), pero no se exige.
- **Escenario** (llamando a la función, sin NetLogo):
  - `diferencia_de_reglas(default, 1, {mover correcto, q4: []})` → `None`;
  - con `q4` solo en niveles enteros → `None`;
  - con `(0.5/15, 1)` → detecta.

  Si `escribir-reglas` dejara de escribir los medios niveles, `redondeo_normal` volvería a depender de los ensayos (antes lo veía 1 caso de 7).
- **Lo que hoy está bien:** en los 70 casos publicados hubo 31 valores, 15 de ellos en medio nivel.
- **Sugerencia, si la orquestadora la pide:** exigir que `{2 * 15 * tau / mundo.tau_max for tau, _ in reglas["q4"]} == set(range(31))`. Si no se cumple, devolver «tabla de q4 incompleta».

**N3 (leve, texto): el costo «solo» cambia por `ps-del-tick`.**
- **Dónde:** `evidencia_netlogo.md:54-55`.
- **Escenario:** comparé el modelo con mi copia de la primera pasada (`scratchpad\g\netlogo\aco_mundo.nlogox`). Dentro de la ventana medida (de `t0` a `ms-ultimo`) cambiaron dos cosas: `set ps-del-tick ps` y que `q4` ahora llama a un reporter aparte, `cuantizar` (9 llamadas más por `PERCEPCION`).
- **Redacción propuesta:** «El costo se midió antes de las correcciones de la revisión. Dos tocan el camino medido: guardar en una variable la lista de `PERCEPCION` del tick (H1) y que `q4` llame a `cuantizar` (tabla de reglas). No se volvió a medir.»

**N4 (leve, texto): la guía todavía dice que NetLogo no tiene nada que reproducir.**
- **Dónde:** `REPRODUCIR.md:5-6` («Las fases 2 y 3 (NetLogo, ESP32, Raspberry Pi) todavía no tienen nada que reproducir») y `:285-286` («…la demostración con NetLogo (artefacto 16, pendiente, que tendrá su sección aquí)»). Las dos frases contradicen §2.9.
- **Redacción propuesta para `:5-6`:** «**Qué se reproduce:** la fase 1 (el gemelo en Python) y, de forma opcional, el mundo en NetLogo (sección 2.9). El hardware (ESP32, Raspberry Pi) todavía no tiene nada que reproducir; sus prerrequisitos van aparte, al final de la sección 1.»
- **Redacción propuesta para `:285-286`:** «**Qué no cubre esta guía:** el hardware (ESP32, Raspberry Pi) y otras plataformas, que no se han probado.»

**N5 (muy leve, texto): una cifra ambigua.**
- **Dónde:** `evidencia_netlogo.md:30`. «30 640 entradas de `mover` y 31 valores de `q4` por caso» se lee como si las 30 640 fueran por caso.
- **Redacción propuesta:** «30 640 entradas de `mover` en total (512, 120 o 384 por caso, según el mundo) y 31 valores de `q4` por caso, 15 de ellos justo en medio nivel (1 050 en total)».

**N6 (muy leve, texto): resto de H10.**
- **Dónde:** `correr_netlogo.py:3-5`.
- **Redacción propuesta:** «…``org.nlogo.headless.Main``): en la máquina de desarrollo, ``JAVA_HOME`` apunta a una carpeta que no existe y, con la ruta buena, Java 8 no acepta ``--add-exports`` (…)».

**N7 (muy leve, método): cifras de 16.3 sin fuente en la tabla.**
- **Dónde:** `evidencia_netlogo.md:29` (1 754 `ACCION` = 1 754 `PERCEPCION` + 7 del cierre), sin fila en «Afirmación → fuente» (`:139-153`). La prueba no imprime esas cifras. Las reproduje: `tramas={'PERCEPCION': 1761, 'ACCION': 1754}`.
- **Fila propuesta:** «1 754 `ACCION` y 1 754 + 7 `PERCEPCION` con `default.yaml`, semilla 1 | cifra | línea `tramas=` de `estado.txt`, en `correr_netlogo.correr("configs/default.yaml", 1, registro=True)`; `percepciones` de `default-1` en `paridad_completa.json`».

## Observaciones sin gravedad

- **La semilla −1 no la prueba ninguna prueba con NetLogo real desde el cambio de H5.** Todas usan semillas ≥ 0 o inválidas. La corrí a mano: 760 ticks, `verificada`.
- **Registros pendientes:**
  - `ARTEFACTOS.md:27` y `:85` siguen en «Por hacer», «0 de 9»;
  - `ESTADO-PREHARDWARE.md:44` sigue en «Por hacer»;
  - el criterio 16.4 ya registra la decisión del operador (`:71-75`).

## Lo que no pude comprobar

- **Paridad completa y mutantes oficiales.** No volví a correr la paridad completa (70 casos) ni `mutantes_paridad.py`: las cifras 70/70 y 5/5 las leí en los JSON y los TXT. Mis 3 mutantes extra usan la misma maquinaria (`M.probar`) sobre los 7 casos rápidos.
- **Suites.** No volví a correr las suites completas (gemelo, oráculo, QA) ni los comparadores; leí `suites.txt`, que es anterior a las correcciones.
- **Pruebas con NetLogo real.** De las 19, corrí 3; las otras 16 las leí en `test_netlogo.txt`.
- **Costo.** No volví a medir el costo de los 12 ensayos (ver N3).
- **Ventana.** No abrí NetLogo con ventana.
- **16.8.** Lo cierra QA desde un clon limpio.
