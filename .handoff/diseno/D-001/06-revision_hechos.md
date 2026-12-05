Huellas: 02 coincide · 03 coincide · diagramas y sondeo listados en 02: 10 de 10 coinciden
Revisor · 2026-12-04 20:20 -0500 · solo lectura

# Ronda D-001 — revisión de hechos (paso 6)

Método: `sha256sum` (20:11); lectura del código del gemelo; sondeo de Claude reproducido en una copia (scratchpad, 20:14–20:15); sondeo de Gemini (`%TEMP%/aco-qa/D-001/`, que existe y se puede leer) corrido de nuevo 4 veces, en su orden y con el orden invertido, más una variante con calentamiento (20:15–20:16); sondeo del paso 5 reproducido; prueba de que un segundo `py:setup` cambia de intérprete (20:19). Todo con `PYTHONDONTWRITEBYTECODE=1`. Al terminar, `git status` sigue como al empezar y `resultado.json` conserva su huella `a6af28f9…`.

Huellas: 02 = `5464a432…6ad3e4` y 03 = `11a6c074…9a4df62`, iguales a `HUELLA` de `ESTADO.md`. Los 6 diagramas y los 4 archivos de `02-sondeo/` coinciden con las tablas de 02:11-26. 01 = `e6d2d1dd…` y 04 = `827e5645…` coinciden con lo que citan 02, 03 y 05.

| # | Documento:línea | Afirmación (resumida) | Veredicto | Evidencia |
|---|---|---|---|---|
| 1 | 01:27-28, 46 | El artefacto 16 tiene 3 criterios, 0 en PASA | CIERTA | `ARTEFACTOS.md:27` (0/3) y `:58` |
| 2 | 01:30-36 | Lo respondido antes de la ronda (`py`, NetLogo en lugar de `ActorMundo`, `puente.py`, un proceso sin hilos, el serial después) | CIERTA | `CLAUDE.md`, «Para retomar» |
| 3 | 01:37-38 | Ants de Wilensky es CC BY-NC-SA (R1) | CIERTA | `ESTADO-PREHARDWARE.md:94` |
| 4 | 01:39 | L1: solo se dibuja lo nuevo | CIERTA | `DECISIONES-PRUEBA.md:155` |
| 5 | 01:40 | Sin el paso 8 aprobado no hay código | CIERTA | `.handoff/diseno/README.md:41` |
| 6 | 01:47 | B6: probar el protocolo fuera de la memoria | CIERTA | `ESTADO-PREHARDWARE.md:112` |
| 7 | 01:48 | Las acciones se aplican en orden fijo por agente | CIERTA | `simulacion.py:185` |
| 8 | 01:49 | La evaporación es `tau ← (1−rho)·tau` en todas las celdas | CIERTA | `mundo.py:187-193`. Matiz: solo en las celdas libres; los obstáculos no tienen `tau` (`mundo.py:183-184`, `:192`) |
| 9 | 01:50 | La madre habla por el canal; `ActorMundo` solo envía `PERCEPCION` y aplica `ACCION` | CIERTA | `madre.py:3`; `simulacion.py:150-198` |
| 10 | 01:51 | La extensión `py` viene con NetLogo 7.0.4 | CIERTA | `CHECKLIST-ENTORNO.md:48-49`; `extensions/.bundled/py/py.jar` |
| 11 | 01:52 | La cadena `py:setup` → conda no estaba probada (19:34) | CIERTA | `CHECKLIST-ENTORNO.md:53-54`; `BAUL.md:44`. El sondeo de 02 la comprobó después |
| 12 | 01:53 | `pynetlogo` no está en el entorno | CIERTA | `grep -i pynetlogo gemelo/environment.yml` → rc 1 |
| 13 | 01:54 | Patrón de la referencia: NetLogo envía el percepto y espera la acción | CIERTA | `CONTEXT.md:160-163` (por serial con el ESP32) |
| 14 | 02:7-26 | sha256 de los diagramas y del sondeo | CIERTA | 10 de 10 iguales |
| 15 | 02:33, 130 | `PERCEPCION` ocupa 18 B y `ACCION` 9 B | CIERTA | `protocolo.tamanos.tamanos()` → 18 y 9 |
| 16 | 02:49-50, 54 | Sin ventana, con el Java de NetLogo y `py:setup` del entorno `aco-gemelo`; 33,0 s | CIERTA | `correr.py:38-46`; `resultado.json:2,109`. Reproducido: 32,0 s, mismo `python` |
| 17 | 02:55, 125 | 0 de 60 000 valores de feromona distintos | CIERTA | Reproducido: `tau_distintos` = 0 en los 3 casos |
| 18 | 02:56, 126-127 | 9 niveles q4 distintos en el puente doble, el primero en el paso 207; `round` de NetLogo sube los .5 | CIERTA | Reproducido igual (0,5→1/0; 2,5→3/2; 6,5→7/6) |
| 19 | 02:57-58, 128 | 300/300 `PERCEPCION` y 512/512 `ACCION` iguales | CIERTA | Reproducido: 0 distintos |
| 20 | 02:57, 117 | NetLogo no tiene operadores de bits | SIN COMPROBAR | El sondeo prueba que la aritmética alcanza, no que falten esos operadores |
| 21 | 02:59, 129 | Un viaje por agente 4,6–5,1 ms; un viaje por tick 1,5–1,8; llamada vacía 1,7–3,4 | CIERTA | `resultado.json` (4,609–5,066 / 1,533–1,765 / 1,669–3,39). Reproducido: 4,68–5,10 / 1,35–1,75 / 1,69–3,03 |
| 22 | 02:66 | Las reglas están en `mundo.py:117-236` | CIERTA | `mover` en :117 … `aplicar_accion` hasta :236 |
| 23 | 02:68, 134 | `y` hacia abajo, N = (0, −1) | CIERTA | `mundo.py:6`, `:22-31` |
| 24 | 02:69, 133 | El canal usa las posiciones del actor del mundo | CIERTA | `simulacion.py:208-209`. Hoy no tiene efecto: ver «Afirmaciones de más», punto 4 |
| 25 | 02:70 | `Simulacion` en :200; `avanzar` en :417-443 | CIERTA | `simulacion.py` |
| 26 | 02:72 | `config.crear_mundo` en `config.py:117` | CIERTA | `config.py:117` |
| 27 | 02:76, 131 | Orden del tick: canal → percepciones → agentes → acciones → madre → evaporar | CIERTA | `simulacion.py:430-436` |
| 28 | 02:84-85 | El artefacto 16 pasa de 3 a 7 criterios y el total de 49 a 53 | CIERTA | Suma de la tabla de `ARTEFACTOS.md`: 45/49 |
| 29 | 02:107 | Los mundos llegan hasta 16 × 16 | CIERTA | `mundo.py:67` |
| 30 | 02:114 | La extensión `py` usa un socket local con JSON por línea | CIERTA | `extensions/.bundled/py/pyext.py:4,7,30,38` |
| 31 | 02:102, 136 | ~24 s por ensayo (cuenta) | CIERTA | 6000 × 2 × 2 ms = 24 s; se declara no medida |
| 32 | 03:6 | Escrita a ciegas | SIN COMPROBAR | La huella no lo prueba (L2) |
| 33 | 03:12, 201 | Paridad IEEE-754 exacta tras 6000 ticks (`diff = 0`) | CIERTA | `out.csv`; reproducido 4 veces. Compara solo el valor final de una celda, no cada tick |
| 34 | 03:12, 172, 200 | `round` de NetLogo da [1 2 3 4]; `redondear-par` da [0 2 2 4], como Python | CIERTA | Reproducido 4 veces |
| 35 | 03:12, 173, 198 | `netlogo-headless.bat` falla (EXIT=1) porque `JAVA_HOME` apunta a Java 8 | CIERTA (causa incompleta) | Reproducido: EXIT=1, «El sistema no puede encontrar la ruta especificada». `JAVA_HOME` = `…\jdk-8.0.292.10-hotspot\jdk-8.0.292.10-hotspot`, carpeta que no existe. Con la ruta buena, Java 8 también falla: «Unrecognized option: --add-exports» |
| 36 | 03:12, 199 | `NetLogo_Console.exe --headless` corre; Python 3.12.7; doble `setup`; `resize-world` 10x6 | CIERTA | Reproducido con `sondeo2`: rc 0, «OK», «10x6» |
| 37 | 03:13, 203 | Cifras: hex 1,71; lista 5,99; 6 llamadas 10,19 ms/tick | CIERTA (cifras) | `out.csv:8`. En el mismo orden: 1,98–2,21 / 5,49–7,56 / 11,96–13,35 |
| 38 | 03:13, 137, 188 | `hex` es 3,5 veces más rápido que las listas | **FALSA** | Es efecto del orden y del calentamiento (100 ticks; la lista se mide primero). Con el orden invertido: hex 5,25–6,36 y lista 5,44–5,56. Con 500 vueltas de calentamiento y 1000 ticks: lista 1,23–1,28 y hex 1,41–1,69 |
| 39 | 03:202 | `py` convierte `bytes` en una lista de NetLogo | CIERTA | Reproducido: `OK:[0 254 1 0 0 1 0 17 128]` |
| 40 | 03:129, 144, 204 | Ningún campo cruza una frontera de byte; `celda_a_byte` = `(y<<4)\|x` | CIERTA | `codec.py:34-39`, `:160-170`, `:225`, `:400-405` |
| 41 | 03:147-154 | Disposición de los bytes de `PERCEPCION` y `ACCION` | CIERTA | `a_binario`: `[0,254,3,0,1,44,0,35,128,101…]` y `[2,3,254,7,1,44,0,168,200]` |
| 42 | 03:150; 04 C7 | `ocupada` cuenta también a las que esperan en el nido | CIERTA | `simulacion.py:167`, `:175`, `:220` |
| 43 | 03:176 | `conocimiento` solo usa `ancho`, `alto` y obstáculos | CIERTA | `metricas.py:35-41` |
| 44 | 03:177 | El `python` del PATH es 3.11 | CIERTA | `which python` → `/c/Python311/python`, 3.11.5 |
| 45 | 03:179, 205 | `_avanzar_fase` va antes de las percepciones; con `limite = 0` no hay `PERCEPCION`; las inactivas no la reciben | CIERTA | `simulacion.py:426-437`, `:174` |
| 46 | 03:206 | `ASENTADA` y `FALLIDA` siguen recibiendo `PERCEPCION` y responden quietas | CIERTA | `activos` solo crece (`simulacion.py:170`, `:257`); `:174`; `agente.py:176`, `:192`, `:218-219` |
| 47 | 03:207 | La madre no ve el mundo; vaciado B4 al cerrar | CIERTA | `madre.py:3-5`; `simulacion.py:336-344` |
| 48 | 03:126-131 | Rangos EXISTE (`agente.py:130-493`, `madre.py:70-258`, `canal.py:79-226`, `config.py:48-154`, `mundo.py:43-251`) | CIERTA | Leve: la clase `Agente` empieza en `agente.py:128` |
| 49 | 03:166 | 536 + 7 + 191 pruebas | SIN COMPROBAR | No corrí las suites; la cifra es la de `ARTEFACTOS.md:55` |
| 50 | 04:6 | La huella de 02 coincide | CIERTA | `sha256sum` |
| 51 | 04 C1.1 | El viaje 1 de 02 manda `pos` y `ok` fuera del protocolo y choca con 16.3 | CIERTA | 02:69 frente a 02:91; `codec.py:163` |
| 52 | 04 C1.2 | `madre.paso(t)` corre al final de t, con `canal.ahora == t` | CIERTA | `simulacion.py:430`, `:435` |
| 53 | 04 C1.3 | Dos viajes duplican la latencia | SIN COMPROBAR | Nadie midió dos viajes por tick |
| 54 | 04 C1.4 | El diagrama de secuencia de 02 no tiene la rama de cierre | CIERTA | Etiquetas del `.drawio`: no hay FIN, B4 ni resultado. El texto de 02:79-80 sí lo menciona |
| 55 | 04 C2 | `__init__` crea `ActorMundo` y enlaza `posicion` | CIERTA | `simulacion.py:203-237`, `:209` |
| 56 | 04 C3; 05:26 | Las 3 YAML solo usan `pista_de_baile` y `ausente` | CIERTA | `default.yaml:37`, `aleatorio.yaml:21`, `puente_doble.yaml:29`. Matiz: `MAPA` solo sale en el modo difusión (`madre.py:242`) |
| 57 | 04 C4 | Los 33 s son arranque de JVM y 30 arranques los multiplicarían | **FALSA** | Arranque medido: modelo vacío 2,4–2,6 s; con dos `py:setup`, 3,3 s. Los 33 s son casi todo el trabajo del sondeo (60 000 pasos, 3 × 13 000 llamadas). La cifra 33,0 (`resultado.json:109`) y `correr.py:38` son ciertas |
| 58 | 04 C5 | La plantilla pide tres diagramas | CIERTA | `.handoff/plantillas/diseno_propuesta.md:14` |
| 59 | 04 C6 | 1,53–1,77 ms medidos sin patches, sin agentes y sin madre | CIERTA | `sondeo.nlogox:94-107` |
| 60 | 04 C7 | El doble `setup` tras `clear-all` funciona | CIERTA | Reproducido (fila 36) |
| 61 | 05:2 | Las huellas de 03 y 04 coinciden | CIERTA | `sha256sum` |
| 62 | 05 K1 | El ensayo se cierra al empezar un tick; `bloqueadas` e `historial` se cuentan al aplicar | CIERTA | `simulacion.py:426-443`, `:186-191`. La consecuencia para 03 sale de su secuencia: el resumen se arma antes de aplicar (03:96-98) |
| 63 | 05 K2 | La tolerancia 1e-12 y `round(…, 6)` dejan pasar diferencias; los dos sondeos dieron igualdad exacta | CIERTA | 03:162; `resultado.json`; `out.csv` (ver «Afirmaciones de más», punto 1) |
| 64 | 05 K3 | Las listas en un viaje cuestan 1,5–1,8 ms, casi lo mismo que hex en 03 | CIERTA | Reproducido (fila 21); la causa de la diferencia está en la fila 38 |
| 65 | 05 K4; 05:52 | `py:python3` devuelve `python` y arranca `C:\Python311` 3.11.5 | CIERTA | Reproducido: `PY_PYTHON3=python`, `SYS_EXECUTABLE=C:\Python311\python.exe` |
| 66 | 05 K4 | Un segundo `py:setup` sirve para cambiar de Python | CIERTA | Medido por mí: PRIMERO=`C:\Python311\python.exe`, SEGUNDO=`…\envs\aco-gemelo\python.exe`. Lo que Gemini probó fue repetir el mismo Python (`sondeo2.nlogox:9`, `:12`) |
| 67 | 05 K4, 05:55 | NetLogo no tiene una primitiva para leer variables de entorno | SIN COMPROBAR | Declarado así en 05; no lo comprobé |
| 68 | 05 K5 | `N-4` fija la versión de parche | CIERTA | 03:163 |
| 69 | 05 K6, 05:53 | `JAVA_HOME` apunta a `AdoptOpenJDK\jdk-8.0.292.10-hotspot` | CIERTA (ruta inexacta) | Valor real: `…\jdk-8.0.292.10-hotspot\jdk-8.0.292.10-hotspot`, que no existe (fila 35) |
| 70 | 05 K6 | Las dos formas evitan `JAVA_HOME` | CIERTA | `runtime/bin/java.exe` y `NetLogo_Console.exe --headless`: rc 0 hoy |
| 71 | 05 K7 | La madre corre después de aplicar; la difusión por radio usa la posición del emisor | CIERTA (incompleta) | `simulacion.py:434-435`. Usa también la de los receptores (`canal.py:207-208`) y solo con cabecera corta. La madre usa cabecera larga (`canal.py:211-216`) |
| 72 | 05 K8 | El revisor no puede abrir lo que está en `%TEMP%` | **FALSA** | `%TEMP%/aco-qa/D-001/` existe (7 archivos); lo leí y lo reproduje. Sí es cierto que no está versionado ni cubierto por una huella |
| 73 | 05:29 | La cifra de 02 no incluye el trabajo de NetLogo ni el de los agentes | CIERTA | `sondeo_py.py:97-105`; `sondeo.nlogox:102-104` |

## Afirmaciones de más y contradicciones

1. **Costo de hex frente a listas (03 frente a 02/05): tienen razón 02 y 05.** La ventaja de 3,5 veces de 03:137 es un artefacto de medición: 100 ticks, una sola corrida y la lista medida primero (fila 38). Con calentamiento, la lista resulta un poco más rápida. Lo que recomienda D-1 queda sin base.
2. **Igualdad exacta de la feromona (K2): K2 tiene razón, pero falta algo en 02 y en 05.** `Simulacion._registrar_tick` guarda la feromona redondeada a 6 decimales (`simulacion.py:290-291`). Por eso 16.4 («igualdad exacta») no puede compararse contra `Resultado.feromona`: hay que leer `tau` sin redondear de `sim.mundo`. El «round(…, 6)» de 03 probablemente viene de esa línea.
3. **Error de lógica en la alternativa de 02:70** (el puente llama a los métodos privados). `_registrar_tick` lee `self.mundo.feromona`, es decir, el `Mundo` de Python, que con NetLogo no recibe depósitos. Escenario: `registrar: true` → `Resultado.feromona` y la serie salen con la feromona de Python, siempre en `tau0 = 0.0` (`config.py:131`). `_resultado` también lee `actor_mundo.bloqueadas` y `historial` (`simulacion.py:357`, `:362`). Afecta igual a la opción de partir `avanzar()` si los pasos reutilizan esos métodos sin cambiarlos.
4. **Posiciones en el canal (02:69 y 133, 04 C1, 05 K7).** La función `posicion` del canal solo se usa con mensajes de cabecera corta (`canal.py:199-210`). Hoy nadie los envía: las agentes mandan `ACCION`, `ESTADO`, `PIDE_RUTA`, `FRAGMENTO`, `DANZA` y `PIDE_RESCATE` con cabecera larga (`agente.py:192`, `:198`, `:358`, `:431`, `:445`, `:461`), y la madre también (`madre.py:256`). `BALIZA`, `ALERTA` y `SIGUEME` no están implementados. Mover la madre medio tick no puede cambiar a quién llegan sus mensajes. El espejo de posiciones del puente hoy no tiene efecto en el canal. Esto refuerza la conclusión de K7 («aceptable»), pero el mecanismo que cita K7 es incompleto.
5. **04 C4 (fila 57):** el arranque de NetLogo no domina; cuesta unos 2,4–3,3 s por proceso.
6. **04 C1.3 «duplican la latencia»:** nadie lo midió. 02 ya lo declaraba sin medir.
7. **03 y 05 sobre `JAVA_HOME`:** los dos dicen «apunta a Java 8». En realidad apunta a una carpeta que no existe. La conclusión práctica (usar el Java de NetLogo) se mantiene.
8. **«9 rondas de QA» (04 C2, 05:25):** impreciso. `simulacion.py` cambió por última vez en `7ae56b1` (ronda 006), así que la versión actual de `avanzar` pasó 4 rondas (006–009). 03:138 «cero riesgo de regresión» también dice de más: no tocar el motor baja el riesgo, no lo anula.
9. **K4 (05:14):** «Gemini comprobó que un segundo `py:setup` funciona» dice de más. Gemini repitió el mismo intérprete. El cambio de intérprete que propone K4 sí funciona, pero lo comprobé yo (fila 66), no Gemini.
10. **03:12, «paridad IEEE-754 exacta»:** se basa en el valor final de una celda. El sondeo de 02 compara cada paso (60 000 valores). Las dos cifras son ciertas; la de 02 es más fuerte.
11. **K8 (05):** falsa. El sondeo de Gemini se pudo abrir y reproducir. Lo válido es que está fuera del repositorio y sin huella; `%TEMP%` se puede borrar.

## Lo que no se pudo comprobar

- Que 03 se escribió a ciegas (L2).
- Si NetLogo tiene operadores de bits o una primitiva para variables de entorno (no revisé el diccionario de NetLogo).
- Las cifras 536 + 7 + 191 (no corrí las suites).
- El costo de dos viajes por tick y el de un ensayo real con NetLogo y los agentes (nadie lo midió).
- Con qué orden exacto ni con qué lanzador produjo 05-sondeo su `salida.txt`: no hay script junto a él. Lo reproduje con `org.nlogo.headless.Main` y salió lo mismo.
- 03:190: que los visores Tk y pygame dibujen el norte arriba (no lo revisé).

**Veredicto global (73 afirmaciones):** 65 CIERTA · 3 FALSA (filas 38, 57 y 72) · 5 SIN COMPROBAR (filas 20, 32, 49, 53 y 67). Las huellas de 02 y 03 coinciden con `HUELLA`, y los 10 archivos listados en 02, también.

Archivos de la reproducción (fuera del repositorio): `C:\Users\Usuario\AppData\Local\Temp\claude\0a24049e1eaba372\f4e2820d-2f01-4af5-91b0-7206e96b54d4\scratchpad\s02\`, `...\scratchpad\sg\` (`swap.nlogox`, `warm.nlogox`, `cambio.nlogox`, `vacio.nlogox` y sus tablas) y `...\scratchpad\s05\`.
