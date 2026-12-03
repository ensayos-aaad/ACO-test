# Revisión de `gemelo/docs/divulgacion/08_mapa_tecnico.md` (revisor, sesión 7, 2026-12-03)

Informe del revisor, guardado tal cual por la orquestadora. Revisó contra `cc92c26`.

**Veredicto: NO PASA.** Todas las cifras son correctas. Lo que falla son cinco frases que dicen algo falso (E1–E5), nueve que dicen más de lo que sostiene su fuente (regla F-028) y cuatro faltantes importantes.

## Veredicto por punto

| Punto | Veredicto |
|---|---|
| 1. Filas: "Dónde", "Qué es", "Por qué", versiones, "Para saber más" | **NO PASA** (E1, E2, E4, E5; resto bien) |
| 2. Completitud | **NO PASA** (4 faltantes importantes) |
| 3. Las tres observaciones | (a) confirmada · (b) el hecho se confirma, pero no es deuda y la frase "no hay registro" es falsa (E3) · (c) confirmada, y hay algo más |
| 4. "Si solo lees diez" | **NO PASA leve** (una pieza repetida y una que falta) |
| 5. Tabla "Afirmación → fuente" y cifras | Cifras **PASA**; 4 filas dicen de más |
| 6. Regla F-028 | **NO PASA** (A1–A9) |

**Lo que comprobé y está bien:**
- **Cuentas:** 101 filas y 19 afirmaciones.
- **Versiones:** las 14 coinciden con `gemelo/environment.yml`.
- **Fuentes:** no hay URLs y ninguna fuente es inventada.
- **Rutas:** existen todas las de `referencia/` (s-aco/README §4, `modelo_estocastico_a_discreto.md`, `chapter02.pdf`, `aima/search.py` l. 238).
- **Líneas citadas:** revisé todas las de dominio, técnicas, estadística, deuda y las librerías con número de línea, contra `git show cc92c26`. Todas son correctas. Algunas apuntan a la línea relevante y no al `def` (Dom-6 l. 336, Dom-18 l. 445, Ing-1 l. 194, Ing-3 l. 97 y 128): está bien.
- **Pruebas:** 366, 7 y 125 (`pytest --collect-only`: "366 tests collected", "7 …", "125 …").
- **C2:** 34/75, p = 0,489 (`oraculo/RESULTADOS.md` l. 11).
- **C3:** 0,48 frente a 0,75, diferencia 0,27 (l. 12).
- **"3 a 12 de 30":** el 12 sale de `gemelo/docs/informes/experimento_modos.md` l. 27 (rango 5–12); el 3 sale del notebook, celda 29 (rescate 0,95 y 1,0 en el mundo aleatorio: 27/30).
- **250 B:** `protocolo/tamanos.py` l. 12 y `PROTOCOLO.md` l. 26.
- **Azar global:** nadie lo usa. La búsqueda de `random.random(`, `choice(`, `seed(`, `np.random` en `aco_gemelo/` no da resultados.

## Errores (lo que dice la fila es falso)

| # | Frase literal | Qué dice la fuente | Redacción que propongo |
|---|---|---|---|
| E1 | Lib-8 y Deu-1: "**Ningún archivo del gemelo, del oráculo ni del notebook lo importa**"; Lib-13 y Lib-14: "Ningún archivo lo importa"; fila de la tabla: "`networkx` no lo importa nadie" | `gemelo/tests/test_entorno.py` l. 20–25 importa con `importlib.import_module` cada paquete de `environment.yml` para comprobar su versión, y eso incluye networkx, ipykernel y jupyterlab. El inventario crudo no lo vio porque el import es dinámico. | Lib-8 y Deu-1: "Ningún módulo del gemelo, del oráculo ni del notebook lo usa; solo `tests/test_entorno.py` (l. 20–25) lo importa, para comprobar su versión, como hace con todo lo que lista `environment.yml`." · Lib-13: "Solo `tests/test_entorno.py` lo importa (comprueba la versión); `tests/test_notebook.py` pide el núcleo `python3` (l. 34), que es lo que instala ipykernel." · Lib-14: "Solo `tests/test_entorno.py` lo importa, para comprobar su versión; ningún código lo usa." · Fila de la tabla: "`networkx` solo lo importa `tests/test_entorno.py`, para comprobar su versión → inventario de la sesión 7; búsqueda de "networkx"; `tests/test_entorno.py` l. 20–25" |
| E2 | Deu-1: "aparece solo en notebooks de TSP de `referencia/` que el oráculo no ejecuta" | `grep -rl networkx referencia` da además `simuladores/netlogo/aspiradora/aima/logic.py`, `aima/notebook.py` y tres `.md` de prompts en `ACO/metaheuristic-ACO/`. | "en `referencia/` aparece en notebooks y textos de TSP (`ACO/metaheuristic-ACO/`) y en el código de AIMA (`simuladores/netlogo/aspiradora/aima/`), que el oráculo no ejecuta" |
| E3 | Observación (b): "No hay registro de si eso importa en el oráculo." | `oraculo/TOLERANCIAS.md` l. 16 (A2): "Ejecutar la celda completa (con matplotlib sin ventana)". La celda deneubourg [7] termina en `plt.show()` (lo comprobé leyendo el .ipynb). | "`oraculo/oraculo.py` (l. 27) fija `matplotlib.use("Agg")` para su proceso, a propósito: la celda deneubourg [7] termina en `plt.show()` y A2 de `oraculo/TOLERANCIAS.md` pide ejecutarla «con matplotlib sin ventana». Solo lo importan `oraculo/comparar.py` y `oraculo/test_oraculo.py`; ningún archivo de `gemelo/` lo importa." (Y sacarla de la lista de deuda sin registro.) |
| E4 | Her-5, "Por qué": "Bloque A (2026-11-18); F-028" | Los agentes se crearon el 2026-11-18 a las 23:25 (historial de `CLAUDE.md`). F-028 es del 2026-11-20, posterior, así que no puede ser el motivo. | "Por qué": "Bloque A (`CLAUDE.md`, 2026-11-18 23:25)". F-028 pasa a "Para saber más". |
| E5 | Est-3: "¿La agente elige la rama corta con la probabilidad que da `p1` del oráculo?" (calla la escala) | `oraculo/comparar.py` l. 74 (`tau_max=15.0, unidad_deposito=1.0`) y l. 80 (`k=20, theta=0`): C1 se mide con la escala anterior a J3. El puente doble vigente usa k = 1 y `tau_max` = 300 (`configs/puente_doble.yaml`). | "¿La agente elige la rama corta con la probabilidad que da `p1` del oráculo? Se mide con k = 20 y 1 nivel = 1 depósito (`comparar.py`, l. 74 y 80), no con la escala vigente del puente doble (k = 1, 1 nivel = 20 depósitos, J3)." |

## Afirmaciones de más (regla F-028)

| # | Frase literal | Qué dice la fuente | Redacción que propongo |
|---|---|---|---|
| A1 | l. 3–4: "Este mapa las enumera todas, cada una con su dirección en el código y el registro que la justifica." | Faltan piezas (ver la sección de faltantes) y varias filas dicen "sin registro". | "Este mapa enumera las que salieron del inventario de imports y de la lectura del código, cada una con su dirección en el código y, cuando existe, el registro que la justifica." |
| A2 | "Buena parte de la ingeniería existe para una sola promesa: … (Ing-1 a Ing-6); el motor de hilos libre no la cumple con madre (Deu-8)." | Ing-4 responde a B1 ("lo más real al llevarlo a los micros"), no a la reproducibilidad. El docstring de `simulacion.py` (l. 25–27) dice que el motor de hilos "no da esa garantía", no que la incumpla. | "Varias piezas de ingeniería sirven a una misma promesa: la misma semilla da el mismo resultado en el motor determinista y en el de hilos síncronos, en cualquier proceso (Ing-1 a Ing-3 y el orden de entrega del canal, Ing-6); el motor de hilos libre no la garantiza con madre (Deu-8)." |
| A3 | "La estadística del notebook es exploratoria: nada de lo que se ve con la madre es significativo tras corregir." | El notebook (celdas 28–29) solo compara el rescate con la colonia sin madre. Los otros modos se prueban en `experimento_modos.md` (l. 19, 37). | "Las pruebas estadísticas publicadas (notebook, sección 6, y `gemelo/docs/informes/experimento_modos.md`) son exploratorias: ninguna diferencia con la madre es significativa tras corregir por Bonferroni." |
| A4 | Dom-2: "con η = 1 y τ₀ = k es la fórmula de Deneubourg"; fila de la tabla: "Con η = 1 y τ₀ = k, Ant System es la regla de Deneubourg" | La nota de `DECISIONES-PRUEBA.md` l. 40 exige además "depósito de 1 por hormiga y ρ = 0". J3 (l. 122) añade "salvo el redondeo a niveles". | Dom-2, "Por qué": "D1 eligió Ant System τ^α; con η = 1, τ₀ = k, depósito de 1 por hormiga y ρ = 0 (las condiciones del puente doble) es la fórmula de Deneubourg, salvo el redondeo a 16 niveles (nota D1 + C3; nota tras I15; J3)". Fila de la tabla: "Con η = 1, τ₀ = k, depósito de 1 y ρ = 0, Ant System es la regla de Deneubourg (salvo el redondeo a niveles)". |
| A5 | Fila de la tabla: "Sin recordar las celdas pisadas, agentes quedaban atrapadas en callejones" | F-016: "en el mundo aleatorio solo 10/30 colonias se asentaban"; el diagnóstico es de una agente con la semilla 1. | "Sin recordar las celdas pisadas, en el mundo aleatorio solo 10 de 30 colonias se asentaban (con la semilla 1, una agente quedaba atrapada en un callejón)" |
| A6 | Fila de la tabla: "Un generador compartido hacía que el orden de los hilos decidiera el resultado" | F-023 (1): ocurría en `hilos_sincronos` y "con pérdidas o retardo". | "Con pérdidas o retardo, un generador compartido hacía que el orden de los hilos decidiera el resultado del motor de hilos síncronos" |
| A7 | Deu-9: "los ensayos en que ≥ 80 % de las agentes acaban por la rama corta son 0,48 en el gemelo y 0,75 en el oráculo" | `TOLERANCIAS.md` l. 25–27: en el oráculo, x es la fracción de las hormigas 501–1000 que eligen la corta, no de "agentes que acaban". | "Con r = 2, la fracción de ensayos con x ≥ 0,8 es 0,48 en el gemelo y 0,75 en el oráculo (tolerancia 0,15); x es, en el gemelo, la fracción de agentes cuya ruta final pasa por la rama corta y, en el oráculo, la de las hormigas 501–1000 que la eligen" |
| A8 | Ing-19: "Se inyecta un defecto a propósito y se comprueba que la prueba lo detecta" (con "Dónde" en `tests/`) | Los mutantes están en `gemelo/docs/informes/revision_F023/mut_b3/b4/b5/b7.py` y en `revision_F025/mut_hash.py` y `mut_n1.py`. La suite no los corre: `test_reproducibilidad.py` l. 47–51 explica cómo correrlos a mano. | "Qué es": "El revisor inyecta un defecto a propósito (un «mutante») y comprueba que la prueba falla; la suite no corre los mutantes: se corren a mano." "Dónde": "`gemelo/docs/informes/revision_F023/mut_b*.py`, `revision_F025/mut_hash.py` y `mut_n1.py`; pruebas que los vigilan: `tests/test_reproducibilidad.py` (`mut_hash`), `tests/test_motor.py` (l. 294, `mut_b7`)". |
| A9 | Dom-5: "las agentes no se hablan entre sí, leen la feromona que dejaron otras" | Con madre, las agentes reciben `RECLUTA`, `RUTA`, `MAPA` y `FIN` (`agente.py` l. 174–187): la estigmergia es la única vía solo en el modo ausente. | "Qué es": "Comunicación indirecta: las agentes no se envían mensajes entre sí (la familia 1 no está implementada, Deu-5); leen la feromona que dejaron otras. Con madre, además reciben de ella rutas y mapa." "Dónde": "del mundo solo reciben `PERCEPCION` (`simulacion.py`, l. 172); de la madre, `RECLUTA`, `RUTA`, `MAPA` y `FIN` (`agente.py`, `paso()`, l. 174–187)". |

## Faltantes de verdad

1. **El Montecarlo del oráculo y el estadístico x.** Es `montecarlo_aco [4]`: N = 1000, semilla numpy 2026, bins 0–20 … 80–100 (`oraculo/oraculo.py` l. 95–111; `TOLERANCIAS.md` A3 y parte B). Sin esto no se entienden C2, C3 ni Deu-9. Es la pieza que más falta. Sumaría la dinámica con retardo, deneubourg [7] (A2).
2. **La máquina de estados de la agente.** Son `Estado` IDA, VOLVIENDO, SIGUIENDO, ASENTADA, RETROCESO, ESPERANDO y FALLIDA (`agente.py` l. 66–82), con el flujo de reclutamiento `RECLUTA` → `PIDE_RUTA` → `RUTA` (`agente.py` l. 380–404; `madre.py` l. 199–214). Hoy está repartida en Dom-6, Dom-9 y Dom-16 sin nombrarla.
3. **Cómo se cierra un ensayo.** El límite de ticks (I11; 6000 por J4 y J7) y los motivos `verificada`, `verificadora_fallo`, `limite` y `abortado` (`simulacion.py` l. 111 y 318–329; B2 de `PLAN-MEJORAS.md`). Es la columna `motivo` de todos los CSV.
4. **Familias y banderas del protocolo.** Las familias 0 a 3 (`canal.py`, `resumen()`, l. 182). `FLAG_ACK`: entrega garantizada (`canal.py` l. 15–16). `FLAG_RESCATE`. `FLAG_VERIFICACION`: es la corrección de F-020 (`agente.py` l. 196–199; `madre.py` l. 170–173).
5. Menor: `aco_gemelo/visor/reproductor.py`, el estado del visor separado de Tk.

## "Si solo lees diez"

- El punto 5 ("La evaporación en cada tick, Dom-4") repite Dom-4, que ya está en el punto 1.
- Falta Dom-16 (salidas escalonadas y viajes repetidos). Sin ellos el gemelo era una binomial pura, sin retroalimentación, y C2 y C4 daban NO PASA (F-014); con ellos pasan (F-015).
- Propuesta: punto 1 = "El mundo: cuadrícula, 8 vecinos, feromona por celda y su evaporación (Dom-4, Dom-13)." y punto 5 = "Salidas escalonadas y viajes repetidos: sin ellos no hay retroalimentación en el tiempo y el puente doble no rompe la simetría (Dom-16; F-014, F-015)."
- El resto se sostiene.

## Las tres observaciones

- **(a) I10: confirmada.**
  - La búsqueda de `abandon`, `intento`, `I10`, `Karaboga` y `ABC` en `aco_gemelo/` solo encuentra `_MAX_INTENTOS`, que es para generar mundos (`config.py` l. 31; `escenarios.py` l. 20) y no tiene que ver.
  - `ConfigMadre` (`madre.py` l. 50–67) no tiene ese parámetro, y su docstring cita solo I14 e I15.
  - La madre olvida rutas solo por presupuesto de memoria (`_ajustar_memoria`, l. 120–126).
  - En los `.md` (fuera de `referencia/` y `otras/`), "abandon" y "12 intentos" solo aparecen en `DECISIONES-PRUEBA.md` l. 96. No hay registro de que se aplazara.
- **(b) Agg en el oráculo: el hecho se confirma; deuda real, ninguna.**
  - Medido: antes de importar el oráculo el backend es `tkagg`; tras `import oraculo` es `Agg`.
  - Solo lo importan `oraculo/comparar.py` y `oraculo/test_oraculo.py`; nada en `gemelo/` lo importa.
  - El gemelo no depende del backend global: `visual.py` usa su propio `FigureCanvasAgg` (l. 25) y el visor, `FigureCanvasTkAgg` (`ventana.py` l. 18).
  - Es intencional y tiene registro (E3).
- **(c) TOLERANCIAS parte B con k = 20: confirmada, y hay algo más.**
  - `TOLERANCIAS.md` l. 22–23 dice "k = 20". `puente_doble.yaml` tiene `k: 1.0` y `tau_max: 300`, y `RESULTADOS.md` l. 4 informa "k = 1.0, tau_max = 300".
  - J (`DECISIONES-PRUEBA.md` l. 116) solo dice que las tolerancias "no cambian". `TOLERANCIAS.md` l. 5–6 pide declarar una versión nueva si algo queda mal planteado, y no se declaró.
  - Lo que suma: `comparar.c1()` todavía mide con k = 20 y `tau_max` = 15 (l. 74, 80). Entonces **C1 PASA con la escala anterior a J3, y C2 a C4 con la vigente**. Los umbrales no cambiaron.

## Detalles menores

- **Dom-7:** "En la cuadrícula, cada celda de la vuelta recibe round(255/L) unidades de 1/255 (≈ 1/L; L = movimientos de la ruta); en el puente doble, 1 depósito constante (I6)" (`agente.py` l. 469; `puente_doble.yaml`).
- **Dom-9:** "pasa de K = 64" → "llega a K = 64 movimientos (ruta sin bucles)" (`agente.py` l. 230 usa `>=`).
- **Dom-10:** agregar "(θ = 0 en el puente doble: siempre explota)".
- **Ing-14:** las posiciones se guardan en `ActorMundo.aplicar_acciones` (l. 190–191), no en `_registrar_tick`.
- **Ing-9, "Por qué":** citar `PROTOCOLO.md` l. 26 ("Todo cabe en un paquete ESP-NOW (≤ 250 bytes)"), que es anterior a `tamanos.py`.
- **Ing-20:** "Corre la guía" → "Corre las órdenes de referencia de la guía (`run` y `batch`; con `--completo`, los dos planes)".
- **Deu-3:** las nueve figuras tienen nombre y número distintos (f5 → Figura 1, …, f9 → Figura 8). Donde el lector lo nota es en `01_la_colonia_y_la_madre.md` l. 118–139.
- **Deu-10:** `TOLERANCIAS.md` "l. 4" → "l. 4–5".
- **Lib-26:** `argparse` también está en `reproducir/comparar.py`.
- **Lib-30:** omite `re` e `importlib` (`test_entorno.py`). `nbformat` (`test_notebook.py`) no es de la biblioteca estándar y no tiene fila.
- **Dom-5, "Para saber más":** se puede sumar `referencia/papers/1/stigmergy.pdf` (`CONTEXT.md` l. 44).
- **Dom-2 y la fila "k = 1 nivel equivale a 20 depósitos":** "1 nivel = 20 depósitos, y k = 1 nivel (los 20 depósitos de Deneubourg)" (J3).
- **"Sin registro" de más:** `CHECKLIST-ENTORNO.md` §1 da el porqué de scipy (l. 19), statsmodels (l. 23, "intervalos de confianza para proporciones") y nbconvert (l. 25). Para ipykernel, la necesidad se ve en `test_notebook.py` l. 34. Sigue sin registro por qué Wilson.
- **Deu-13 y el árbol de trabajo:** es cierta en `cc92c26`. Durante esta revisión el árbol de trabajo cambió, y no por mí: `simulacion.py` ganó `avanzar()` y se modificó `PLAN-MEJORAS.md`, sin commit. Cuando eso se confirme, Deu-13 quedará vieja, y las líneas de `simulacion.py` desde la 228 ya no coinciden con el árbol de trabajo (sí con `cc92c26`, que es lo que cita el mapa).

## Lo que no pude comprobar

- **No corrí las suites, solo las recolecté.** `tests/test_notebook.py` borra y regenera figuras versionadas (Deu-2), y eso choca con la regla de no modificar archivos. "En PASA" queda como lo dice `CLAUDE.md`.
- **Fuentes externas:** el libro de Dorigo y Stützle no está en el repositorio. Bonabeau 1996, Karaboga 2005 y Holland & Melhuish 1999 solo pude comprobar que los citan los registros.
- **De la biblioteca estándar** revisé las filas con número de línea (Lib-17 a Lib-29), no cada uso en "Otros" (Lib-30).
- **Efecto de (b) en un solo proceso:** no ejecuté `pytest` sobre `oraculo/` y `gemelo/tests` juntos (no es el comando documentado). Por lo leído no cambiaría nada, pero no está medido.
- Mis comandos fueron de solo lectura (`--collect-only` con `-B` y sin caché, y `python -c` con imports).
