Ronda D-001, paso 7
# Ronda D-001 — acuerdo consolidado (artefacto 16: NetLogo)

- **Fecha y hora:** 2026-12-04 20:23 -0500 (del reloj)
- **Escrito por:** Claude (orquestadora), a partir de 01–06
- **Revisión de hechos:** `06-revision_hechos.md` (CIERTA / FALSA / SIN COMPROBAR por afirmación)
- **Huellas de 02 y 03 comprobadas en el paso 6 (primera línea de `06-revision_hechos.md`):** **sí** (02 coincide · 03 coincide · los 10 archivos listados en 02 coinciden)

## Resumen para el operador (máximo 5 líneas)

1. NetLogo tiene el mundo y el reloj; los agentes y la madre del gemelo corren en Python sin reescribirse (P1 a, P4 a).
2. **Un viaje a Python por tick** (Gemini), más **un viaje de cierre** al final del ensayo (Claude), y solo cruzan bytes del protocolo.
3. La prueba de paridad exige que el resultado sea **idéntico** al del gemelo tick a tick, en más casos que los 3 YAML, y debe fallar con 4 mutantes.
4. Hay **4 decisiones para el operador** (tabla "Desacuerdos"). El revisor (73 afirmaciones: 65 ciertas, 3 falsas,
   5 sin comprobar) mostró que la ventaja de `hex` era un efecto de la medición.
5. Si se aprueba, el artefacto 16 pasa de 3 criterios a 9 en `ARTEFACTOS.md` (el total, de 49 a 55); recién entonces empieza el código.

## Diagramas acordados

| Diagrama | PNG | ¿Lo entiendo? (lo llena el operador) |
|---|---|---|
| Componentes | `diagramas/png/D-001_componentes_netlogo.png` (de `02`; vale salvo la caja "Simulacion … POR DECIDIR", que depende de la decisión 1) | deuda técnica del operador acumulada |
| Secuencia | `diagramas/png/D-001_secuencia_acordada.png` (**nueva**: reemplaza a `D-001_secuencia_tick.png` de `02`, que tenía dos viajes) | deuda técnica del operador acumulada |
| Estados | `diagramas/png/D-001_estados_netlogo.png` (**nuevo**: del Diagrama 3 de `03`, más el viaje de cierre) | deuda técnica del operador acumulada |
| Paridad | `diagramas/png/D-001_flujo_paridad.png` (de `02`; los casos que cubre son los de 16.4, abajo) | deuda técnica del operador acumulada |

Huellas de los diagramas nuevos (sha256): `D-001_secuencia_acordada.drawio` `c271dc72…52677b`, `.png` `39dbd802…8df61`;
`D-001_estados_netlogo.drawio` `246adffa…6b1d28`, `.png` `394e13a8…6c6b8f`. Los de `02` no cambiaron (`06`, línea 1).
`06-revision_hechos.md`: `247ae8e577852177b1901f56e0abd2a5a9cd1803edcd2683541f92c9a67ade68`.

## Criterios acordados (declarados antes del código)

| Id | Criterio | Cómo se mide | Umbral | ¿Lo entiendo? |
|---|---|---|---|---|
| 16.1 | El mundo vive en los patches (P1 a) | Un ensayo completo con NetLogo sin ventana, con `percibir`, `aplicar_accion`, `depositar` y `evaporar` del `Mundo` de Python cambiados por funciones que fallan; más dos pruebas en NetLogo: choque en una esquina diagonal y saturación en `tau_max` | El ensayo termina sin error (0 llamadas a esas funciones); las dos pruebas PASA | deuda técnica del operador acumulada |
| 16.2 | NetLogo arranca el Python del entorno | El modelo arranca con `py:setup py:python3`, lee `ACO_PYTHON` y vuelve a hacer `py:setup` con esa ruta (K4); se informa `sys.executable`. Prueba aparte sin `ACO_PYTHON`. Campo opcional "ruta de Python" en la ventana (nota 1 de `07b`, aprobada en D8): si se llena, `py:setup` usa esa ruta directo y no hace falta un `python` en el PATH | `sys.executable` igual al `python.exe` de `aco-gemelo`; sin `ACO_PYTHON`, el modelo para con un mensaje claro y no sigue | deuda técnica del operador acumulada |
| 16.3 | Entre NetLogo y Python solo cruzan bytes del protocolo (P5 b), también en el viaje de cierre | Espía en el puente: largo exacto (18 B `PERCEPCION`, 9 B `ACCION`), `a_binario(de_binario(b)) == b` en cada trama; prueba negativa con una trama corta y otra alterada | 100 % de tramas válidas; 0 diccionarios en el cruce; las tramas malas dan un error explícito | deuda técnica del operador acumulada |
| 16.4 | Paridad **idéntica** tick a tick con el gemelo determinista (P2 a, K2) | `comparar_paridad.py`. Por tick: posición y `ok` de cada agente y de la verificadora, feromona de cada celda; al final, todos los campos del `Resultado`. Casos: los 3 YAML × 10 semillas; en `default`, los modos `rescate` y `difusion` × 3 semillas; `p_perdida = 0,2` con `retardo = [1, 3]` × 3 semillas; un escenario `personalizado` × 3 semillas | Igualdad exacta (`==`, sin tolerancia) en todos los casos, con `tau` **sin redondear**: del lado del gemelo se lee `sim.mundo`, no `Resultado.feromona`, que guarda 6 decimales (`simulacion.py:290-291`; `06`, punto 2); y la prueba **falla** con cada uno de 4 mutantes: redondeo normal, evaporar antes de depositar, cortar esquinas, aplicar las `ACCION` en otro orden | deuda técnica del operador acumulada |
| 16.5 | Costo medido y publicado (F-035) | ms de cada tick sin ventana con un ensayo real (`default.yaml`, 6 agentes, ≥ 200 ticks), con versión, tamaño, número de ticks y método declarados; se publican las estadísticas (mínimo, mediana, p95, máximo) | Medido y publicado con su método. **Tope de aviso: 10 ms/tick** (decisión 3, combinación de A y B pedida por el operador): los ticks que lo pasan se señalan (cuántos, cuáles y cuánto tardaron) para estadística y depuración; pasarlo **no** da NO PASA | deuda técnica del operador acumulada |
| 16.6 | Casos límite | Pruebas: `limite = 0` (cierra sin avanzar) y `limite = 1`; `salida_cada = 0` y `1`; cierre por `verificada`, `verificadora_fallo`, `abortado` y `limite`; acción bloqueada (`ok = 0` suma en `bloqueadas`); `tick ≥ 65536`; `go` después del cierre no hace nada; `setup` dos veces seguidas | Todas PASA | deuda técnica del operador acumulada |
| 16.7 | La demostración se ve | Abrir el modelo con `default.yaml` en la pantalla real: `setup` (las `n_agentes` en el nido desde el tick 0) y `go`; captura sin escritorio ni otras ventanas | Se ven el mundo, la feromona y los agentes moviéndose; la ventana cabe en 1366 × 768 (F-033) | deuda técnica del operador acumulada |
| 16.8 | Sección en la guía de reproducción | `gemelo/REPRODUCIR.md` con los pasos y las trampas de Windows (`JAVA_HOME`, Python del PATH); QA la sigue desde un clon limpio | QA llega al mismo resultado | deuda técnica del operador acumulada |
| 16.9 | Sin regresiones ni dependencias nuevas | Suite del gemelo (con pruebas rápidas del puente **sin** NetLogo, separadas de las de integración), oráculo, pruebas de QA, `reproducir/comparar.py --completo` y `comparar_con_cc92c26.py` | 100 % PASA; `environment.yml` sin cambios; nada copiado de Ants de Wilensky (R1) | deuda técnica del operador acumulada |

> **Nota del operador (2026-12-04 21:15, en el chat; la escribe Claude a su pedido):** la columna "¿Lo entiendo?" dice "deuda técnica del operador acumulada". Claude lo explicó en el chat, una parte a la vez (idea general, cada turno, comprobación, piezas y estados, criterios en 4 ideas), y el operador respondió "sí, sigue" a cada parte. **Retomar la explicación cuando termine por completo el artefacto 16.** Antes decía "no lo entiendo" (21:03).

Criterio fijo: **el código hace lo que dice el diagrama aprobado** (lo comprueban el revisor y QA).

Corredor sin ventana: uno solo, con el Java que trae NetLogo (`runtime/bin/java.exe` + `org.nlogo.headless.Main`; K6;
Gemini lo toma, `04:25`). `netlogo-headless.bat` falla porque `JAVA_HOME` apunta a una carpeta que no existe, y con la
ruta buena Java 8 tampoco acepta `--add-exports` (`06`, fila 35).

El puente arma su propio registro por tick y su `Resultado` con lo que manda NetLogo (posiciones, `ok`, `bloqueadas`,
`historial` y, si `registrar: true`, la feromona). Los métodos `_registrar_tick` y `_resultado` del gemelo leen el
`Mundo` de Python y el `ActorMundo`, que con NetLogo no reciben depósitos ni acciones (`simulacion.py:290-291`, `:357`,
`:362`; `06`, punto 3). Vale con cualquiera de las dos opciones de la decisión 1.

## De dónde salió cada parte

| Parte del acuerdo | Propuesta de Claude (`02`) | Propuesta de Gemini (`03`) | Crítica que la cambió |
|---|---|---|---|
| Un viaje por tick | Dos viajes por tick | Un viaje por tick | C1 (`04`): el viaje 1 de `02` mandaba `pos` y `ok` fuera del protocolo |
| Viaje de cierre | — | El resultado se armaba en el último viaje | K1 (`05`): sin él, las `ACCION` del último tick no entran en `bloqueadas` ni en `historial` |
| Igualdad exacta | `==` | `<= 1e-12` | K2 (`05`): P2 a dice idéntico; los dos sondeos dieron diferencia 0 |
| Casos de 16.4 | 3 YAML × 10 semillas | 4 modos, pérdida y retardo, `personalizado` | C3 (`04`): los 3 YAML solo usan `pista_de_baile` y `ausente` |
| 4 mutantes en 16.4 | Sí | — | Gemini lo toma (`04`, "Lo que tomaría", 1) |
| 16.1 con funciones que fallan | Sí | Inspección de código + pruebas de esquina y saturación | Gemini lo toma (`04`, 2); se suman sus dos pruebas |
| 16.2, arranque con `ACO_PYTHON` | `py:setup` con el `python.exe` del entorno | Leer `ACO_PYTHON` (D-4); `sys.version == 3.12.7` | K4 (`05`): `py:python3` arranca `C:\Python311\python.exe`; K5: `sys.executable`, no la versión. El cambio de intérprete con un segundo `py:setup` lo comprobó el revisor (`06`, fila 66) |
| 16.3 con prueba negativa | Contar tipos | Largo, ida y vuelta, trama corrupta (N-2) | — |
| 16.5 con un ensayo real | Costo del cruce solo | ≤ 10 ms/tick (N-6) | C6 (`04`): el sondeo de `02` no incluía NetLogo ni los agentes |
| 16.6 casos límite | — | N-5 | C7 (`04`): doble `setup`, tortugas en el nido |
| Diagrama de estados | — | Diagrama 3 | C5 (`04`) |
| Pruebas rápidas del puente | Todo lo de NetLogo como lento | — | C4 (`04`). Su razón (los 33 s son arranque de la JVM) es falsa: el arranque cuesta 2,4–3,3 s (`06`, fila 57); la separación se mantiene porque las pruebas sin NetLogo corren en la suite normal |
| 16.9 sin regresiones | — | N-7 | — |
| Un solo corredor | `java.exe` de NetLogo | `NetLogo_Console.exe --headless` | K6 (`05`); Gemini toma el de `02` (`04:25`) |
| Madre antes de aplicar las `ACCION` del tick | Madre en t + 1 | Madre en t, antes de aplicar | K7 (`05`): riesgo bajo; lo decide 16.4 |

## Desacuerdos (decide el operador)

| Desacuerdo | Opción A (quién) | Opción B (quién) | Recomendación y por qué |
|---|---|---|---|
| 1. ¿Se toca `motor/simulacion.py`? | Partir `Simulacion.avanzar()` en 3 pasos públicos que el puente llama (Claude en `02`) | No tocarlo: el puente crea `CanalMemoria`, `Agente` y `Madre` y lleva su propia copia de las fases y del cierre (Gemini, D-2; Claude lo acepta en `05`) | **B** (las dos partes). No cambia `simulacion.py`, cuya versión actual pasó 4 rondas de QA (006–009; `06`, punto 8); baja el riesgo de regresión, no lo anula. Costo: la lógica de fases, el `Resultado`, los mecanismos y B4 quedan escritos dos veces; la paridad (16.4) vigila que no se separen |
| 2. ¿Cómo cruzan los bytes por la extensión `py`? | Listas de enteros (Claude, K3: 1,5–1,8 ms/tick en un viaje por tick, `02-sondeo/resultado.json`) | Texto hexadecimal (Gemini, D-1: 1,71 frente a 5,99 ms/tick con listas) | **A** (Claude). El revisor reprodujo el sondeo de Gemini: la ventaja de 3,5 veces es efecto del orden y del calentamiento; con el orden invertido salen parejas, y con calentamiento las listas son algo más rápidas (lista 1,23–1,28, `hex` 1,41–1,69 ms/tick; `06`, fila 38). Se vuelve a medir con un ensayo real (16.5). Gemini responde en su visto |
| 3. Tope de 16.5 | Solo medir y publicar (Claude en `02`) | ≤ 10 ms/tick (Gemini, N-6) | **B** como tope, medido con el método de 16.5. Con 6000 ticks son ≤ 60 s por ensayo |
| 4. ¿Cómo se corre sin ventana? | Subcomando `python -m aco_gemelo netlogo` | Script aparte, `gemelo/netlogo/correr_netlogo.py` (Gemini, D-3) | **B** (las dos partes): no toca `__main__.py`; se puede conectar después |

## Correcciones a 02–05 tras la revisión (los archivos no se reescriben)

| Dónde | Lo que decía | Lo cierto (`06`) |
|---|---|---|
| `03:137`, D-1 | `hex` es 3,5 veces más rápido que las listas | **FALSA** (fila 38): efecto del orden y del calentamiento |
| `04`, C4 | Los 33 s del sondeo son arranque de la JVM | **FALSA** (fila 57): el arranque cuesta 2,4–3,3 s; los 33 s son el trabajo del sondeo |
| `05`, K8 (Claude) | El revisor no puede abrir lo que está en `%TEMP%` | **FALSA** (fila 72): lo abrió y lo reprodujo. Lo cierto: está fuera del repositorio y sin huella |
| `05`, K4 (Claude) | Gemini comprobó que un segundo `py:setup` cambia de Python | De más (punto 9): Gemini repitió el mismo intérprete; el cambio lo comprobó el revisor |
| `05`, K7 (Claude) | El canal difunde con la posición del emisor | Incompleta (fila 71, punto 4): también la de los receptores, solo con cabecera corta, que hoy nadie envía |
| `03`, `05` | `JAVA_HOME` apunta a Java 8 | Inexacta (filas 35 y 69): apunta a una carpeta que no existe |
| `04` C2, `05`:25 | `simulacion.py` pasó 9 rondas de QA | Imprecisa (punto 8): la versión actual pasó 4 (006–009) |
| `04`, C1.3 | Dos viajes duplican la latencia | SIN COMPROBAR (fila 53): nadie lo midió |

## Visto de Gemini

Gemini lo escribe en **su** archivo `07b-visto_gemini.md` (acuerdo, sección 3: Gemini solo escribe sus archivos), con
la primera línea "Respuesta a S-D001-07", la segunda con parte, hora, versión leída y huella de este archivo, y "de
acuerdo" o la lista de desacuerdos con su evidencia.

## Decisión del operador

- Fecha y hora: 2026-12-04 21:03 -0500
- Aprobado / cambios pedidos / no lo entiendo: no lo entiendo
- Notas: Deuda tecnica acumulada y me hecho la bendicion para que todo salga bien.

Después de la explicación en el chat (2026-12-04 21:18; lo escribe Claude a pedido del operador):

- Decisión 1: **B**, no tocar `motor/simulacion.py`.
- Decisión 2: **A**, listas de enteros.
- Decisión 3: **A + B** (pedido del operador): medir y publicar siempre, con un tope de aviso de 10 ms/tick que señala los ticks que lo pasan, para tener estadísticas y facilitar la depuración; no reprueba (16.5).
- Decisión 4: **B**, script aparte `gemelo/netlogo/correr_netlogo.py`.
- Aprobación final: **aprobado** (2026-12-04 21:19), **con la nota 1 de Gemini** (`07b`): campo opcional "ruta de Python" en la ventana de NetLogo (16.2).

## Afirmación → fuente

| Afirmación | Tipo (cifra / mecanismo / dato) | Fuente |
|---|---|---|
| El gemelo cierra el ensayo al empezar un tick | mecanismo | `gemelo/aco_gemelo/motor/simulacion.py:424-443` |
| `bloqueadas` e `historial` se cuentan al aplicar cada acción | mecanismo | `simulacion.py:185-191` |
| La revisión de fase solo depende del estado de los agentes y del tick | mecanismo | `simulacion.py:251-270` (`_soltar`, `_avanzar_fase`) |
| El `Resultado` usa `bloqueadas` del mundo | mecanismo | `simulacion.py:357` |
| La madre no ve el mundo | mecanismo | `madre/madre.py:3` |
| La posición en el canal solo se usa con cabecera corta, y hoy nadie la envía: mover la madre medio tick no cambia a quién le llegan sus mensajes | mecanismo | `canal/canal.py:199-210`; `agente.py:192`, `:198`, `:358`, `:431`, `:445`, `:461`; `madre.py:256` (`06`, punto 4) |
| `Resultado.feromona` guarda 6 decimales | mecanismo | `simulacion.py:290-291` (`06`, punto 2) |
| Arranque de NetLogo sin ventana: 2,4–3,3 s | cifra | `06`, fila 57 |
| Los 3 YAML solo usan `pista_de_baile` y `ausente` | dato | `default.yaml:37`, `aleatorio.yaml:21`, `puente_doble.yaml:29` |
| `py:python3` arranca `C:\Python311\python.exe` (3.11.5) | dato | `05-sondeo/salida.txt` |
| Listas en un viaje por tick: 1,5–1,8 ms/tick | cifra | `02-sondeo/resultado.json`, `costo` |
| Listas y `hex` cuestan casi lo mismo; con calentamiento, las listas algo menos | cifra | `06`, fila 38 (sondeo de Gemini reproducido por el revisor; fuera del repositorio, sin huella) |
| Los dos sondeos dieron diferencia 0 en la feromona | cifra | `02-sondeo/resultado.json` (cada paso, 60 000 valores); `03:201` (valor final de una celda); `06`, filas 17 y 33 |
| Hechos de 02–05 | dato | `06-revision_hechos.md` |
