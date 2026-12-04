# DECISIONES DE LA PRUEBA — gemelo de software (fase 1)

Registro ejecutivo. **No se borra ninguna opción**: la elegida se marca con ✅, las demás quedan
como ❌ descartadas y ⏳ significa pendiente. ⭐ = recomendación de Claude (no es una decisión).
Creado el 2026-11-16. El operador pidió responderlas por bloques, no de a una.
**Ronda 1 cerrada:** 2026-11-16 20:25 -0500. Todas las preguntas A–G están respondidas; quedan abiertas las consecuencias H1–H4 y los parámetros numéricos.

## A. Gobierno y alcance

| ID | Pregunta | Opciones | Estado |
|---|---|---|---|
| A1 | ¿Qué relación tiene el gemelo con PROMPT-ZERO? | ✅ ⭐ **a)** Lo extiende: se mantienen el método y los registros, y §3 (el artefacto) = gemelo<br>❌ **b)** Lo reemplaza<br>❌ **c)** Rama paralela | ✅ a |
| A2 | Meta de la prueba para diciembre de 2026 | ❌ ⭐ **a)** Fase 1 completa (Gantt 1–13 en versión gemelo)<br>✅ **b)** Fase 1 + demostración mínima con NetLogo<br>❌ **c)** Incluir hardware (ESP32/RPi) | ✅ b |
| A3 | Disponibilidad real | ❌ **a)** 1 sesión por semana<br>❌ **b)** 2 sesiones por semana<br>❌ **c)** 3 o más por semana<br>✅ **d)** Indefinida (respuesta del operador): se planifica por **prioridad de etapas**, no por fechas | ✅ d |
| A4 | Entorno de Python | ❌ **a)** `base` de Anaconda<br>✅ ⭐ **b)** Entorno conda propio con `environment.yml` (reproducible) | ✅ b |

## B. Arquitectura de ejecución

| ID | Pregunta | Opciones | Estado |
|---|---|---|---|
| B1 | Motor de ejecución | ❌ **a)** Actores con 2 motores (formulación original)<br>❌ **b)** Solo hilos reales (no se puede reproducir exactamente)<br>❌ **c)** Solo determinista por ticks<br>✅ **d)** El operador delegó la decisión con el criterio "lo más real al llevarlo a los micros". Claude eligió: **cada agente es un paso de ciclo no bloqueante** `paso(ahora)` (patrón `loop()`/`millis()` de la referencia, ejemplo 6; `asyncio` en MicroPython) que solo se comunica por su `Canal`, sin memoria compartida. **Demostración: un hilo por agente (= un micro)**. **Pruebas: el mismo `paso()` con un planificador determinista con semilla** que simula retardos y pérdidas | ✅ d |
| B2 | Formato de serialización inicial | ✅ ⭐ **a)** JSON (legible) y binario después<br>❌ **b)** Binario desde el principio<br>❌ **c)** Ambos desde el principio | ✅ a |

## C. Mundo

| ID | Pregunta | Opciones | Estado |
|---|---|---|---|
| C1 | Escenarios | ✅ ⭐ **a)** "L" del plano fija + aleatorio con semilla<br>❌ **b)** Solo la "L"<br>❌ **c)** Solo aleatorio | ✅ a |
| C2 | Vecindad | ❌ ⭐ **a)** 4 vecinos<br>✅ **b)** 8 vecinos (`mov` de 3 bits; `PERCEPCION` de 11 B; el BFS óptimo también usa 8-vecindad) | ✅ b |
| C2.1 | Con 8 vecinos, ¿se puede pasar en diagonal rozando la esquina de un obstáculo? | ✅ ⭐ **a)** No: la diagonal exige que las dos celdas ortogonales estén libres<br>❌ **b)** Sí: solo importa que la celda destino esté libre | ✅ a |
| C3 | Escenario "puente doble" para validar contra los notebooks | ✅ ⭐ **a)** Sí<br>❌ **b)** No | ✅ a |
| C4 | Número de agentes por defecto | ❌ **a)** 4<br>✅ ⭐ **b)** 6 (el máximo del PDF)<br>❌ **c)** Más de 6 | ✅ b |

## D. Agentes (hormiga / abeja)

| ID | Pregunta | Opciones | Estado |
|---|---|---|---|
| D1 | Regla de decisión | ✅ ⭐ **a)** Ant System τ^α · η^β<br>❌ **b)** Deneubourg (k + τ)^α<br>❌ **c)** Las dos, configurables | ✅ a |

> **Nota de coherencia D1 + C3:** con η = 1, feromona inicial τ₀ = k = 20, depósito de 1 por hormiga y ρ = 0, la regla de Ant System τ^α **es** la de Deneubourg (k + m)^α. El escenario de puente doble valida entonces la misma regla contra los notebooks, sin necesidad de implementar una segunda.
| D2 | Heurística η | ✅ ⭐ **a)** η = 1: el agente no conoce la meta<br>❌ **b)** Distancia Manhattan solo si percibe la meta<br>❌ **c)** Distancia Manhattan siempre | ✅ a |
| D3 | Qué hace al llegar a la meta | ❌ ⭐ **a)** Regresa al inicio reforzando la ruta<br>❌ **b)** Reaparece en el inicio<br>❌ **c)** Se queda en la meta (sin más)<br>✅ **d)** Propuesta del operador: **se queda en la meta y avisa a la madre** (`DANZA`). La madre actualiza a las demás (`RECLUTA`/`MAPA`); ellas tienen ya una noción del punto más feromonizado y van hacia la meta. **Cuando llega la última, se considera conocido el camino.** Luego se lanza **una agente verificadora** desde el origen, que debe llegar a la meta y confirmar que encuentra allí a las otras | ✅ d |
| D3.1 | ¿Cómo se mueve la verificadora? | ✅ ⭐ **a)** Solo explota: en cada paso va a la vecina con más feromona (sin azar)<br>❌ **b)** Con la misma regla probabilística que las demás<br>❌ **c)** Sigue la mejor ruta que tiene la madre (`RUTA`) | ✅ a |
| D4 | Roles | ✅ ⭐ **a)** Exploradora / explotadora, con cambio por umbral<br>❌ **b)** Un solo rol | ✅ a |

## E. Feromona y comunicación

| ID | Pregunta | Opciones | Estado |
|---|---|---|---|
| E1 | Dónde vive la feromona | ❌ ⭐ **a)** En el mundo (estigmergia pura)<br>❌ **b)** La emiten los agentes como balizas<br>✅ **c)** En el mundo + balizas en el modo "mensajes" | ✅ c |
| E2 | En celdas o en aristas | ✅ ⭐ **a)** Celdas<br>❌ **b)** Aristas | ✅ a |
| E3 | Resolución de la feromona | ✅ ⭐ **a)** q4 (16 niveles)<br>❌ **b)** q8 (256 niveles)<br>❌ **c)** Número decimal solo en la simulación | ✅ a |

## F. Madre

| ID | Pregunta | Opciones | Estado |
|---|---|---|---|
| F1 | Modos a implementar | ✅ ⭐ **a)** Los 4: ausente, pista de baile, rescate, difusión cada Δt<br>❌ **b)** Ausente + difusión cada Δt (prompt de Claude Design)<br>❌ **c)** Ausente + rescate (`resumen.pdf`) | ✅ a |
| F2 | Quién detecta al agente rezagado | ✅ ⭐ **a)** La madre (umbral sobre `experiencia` relativa)<br>❌ **b)** El agente (`PIDE_RESCATE`)<br>❌ **c)** Los dos, configurable | ✅ a |
| F3 | Memoria de la madre | ❌ **a)** Ilimitada<br>✅ ⭐ **b)** Presupuesto en bytes (valor por fijar; propuesta: 64 B)<br>❌ **c)** Solo las K mejores rutas | ✅ b |

## G. Métricas

| ID | Pregunta | Opciones | Estado |
|---|---|---|---|
| G1 | Criterio de convergencia | ❌ **a)** Quórum: X % de los agentes en la misma ruta durante W ticks<br>❌ **b)** La mejor ruta = la óptima del BFS<br>❌ **c)** Los dos<br>✅ **d)** Se deriva de D3: **todas las agentes en la meta + la verificadora confirma**. La calidad se mide aparte (largo de la ruta de la verificadora / largo del BFS)<br>❌ **e)** Exigir que la ruta sea la óptima<br>❌ **f)** Quórum de X % + verificadora | ✅ d |
| G2 | Número de semillas por condición | ❌ **a)** 10<br>✅ ⭐ **b)** 30<br>❌ **c)** 100 | ✅ b |

## H. Consecuencias que se deducen de lo elegido (para la siguiente ronda)

| ID | Consecuencia | Por qué |
|---|---|---|
| H1 | **Hace falta un límite de pasos por ensayo.** Si se acaba sin converger, se registra NO PASA | Con G1 = "todas", una sola rezagada bloquea el ensayo para siempre. Aquí encaja el **modo rescate** de la madre: es justo el remedio para la rezagada |
| H2 | **La verificadora necesita una regla para empates y detección de ciclos** | Con D3.1 = solo explotar y E3 = q4, varias vecinas pueden empatar (16 niveles) o puede haber máximos locales. Si cae en un ciclo, el rastro no basta: es NO PASA, y es un resultado informativo |
| H3 ❌ | (Reemplazado por I4) **El depósito se hace a la ida** | Con D3 = d, las agentes no regresan; el refuerzo lo dan la ida y la DANZA → RECLUTA de la madre |
| H5 | **¿Distancia mínima entre inicio y meta?** Hoy pueden salir casi pegados (con la semilla 2026 el óptimo es de 2 movimientos), y ese ensayo es trivial | Detectado al construir el artefacto 4. Opciones: sin mínimo · mínimo fijo (p. ej. óptimo ≥ 5) · mínimo relativo al tamaño del mundo. ⏳ |
| H4 ✅ | (Resuelto en PROTOCOLO v0.2) **Hay que agregar al protocolo** un tipo de agente "verificadora" en `INICIO` y la confirmación final | `DANZA` con una flag de verificación + `FIN` con el motivo "verificada" |

## I. Ronda 2 — parámetros delegados "según la literatura"

2026-11-16 21:03 -0500. El operador declaró que **"se echó la bendición"** y delegó: *"usa algo según la literatura"*.
Los eligió Claude (Fable 5.2). **Todos son valores por defecto configurables y quedan a revisión del operador.**
Respaldo: **L** = literatura · **L?** = literatura citada de memoria, sin verificar contra el texto · **S** = sin valor canónico: suposición de Claude.

| ID | Parámetro | Valor elegido | Respaldo | Fuente / alternativas descartadas |
|---|---|---|---|---|
| I1 | Exponente α | **2** | L | Deneubourg et al. (1990) y Dorigo & Stützle §1.1–1.2 (`referencia/ACO/`). Lo exige el puente doble. ❌ α = 1 (Ant System, 1996): queda como alternativa para comparar |
| I2 | Feromona inicial τ₀ | **20 en el puente doble** (= k de Deneubourg) · **1 en la cuadrícula** | L / L? | k ≈ 20: notebooks de la referencia. τ₀ pequeño y constante en S-ACO: de memoria |
| I3 | Evaporación ρ | **0 en el puente doble** · **0,01 en la cuadrícula** | L / L? | Sin evaporación en §1.1–1.2 (referencia). 0,01 es uno de los valores de los experimentos de S-ACO (§1.3.2), de memoria. ❌ 0,5 (Ant System): pensado para TSP por iteraciones, no por pasos |
| I4 | **Cuándo se deposita (reemplaza a H3)** | **A la vuelta, no a la ida**: la agente explora sin depositar, al llegar a la meta elimina los bucles de su ruta y la recorre de regreso depositando (S-ACO) | L | Dorigo & Stützle §1.3: depositar a la ida crea bucles que se refuerzan solos (`referencia/ACO/s-aco/README.md` §4.1–4.2). ❌ H3 (depósito a la ida) |
| I5 | Ajuste de D3 por I4 | La agente llega a la meta → `DANZA` → **regresa al nido depositando** → vuelve a la meta siguiendo el rastro y **ahí se queda**. Cuando todas se quedaron, sale la verificadora | S | Concilia la idea del operador (D3) con S-ACO. ❌ Quedarse en la meta en la primera llegada: no habría rastro que verificar |
| I6 | Cantidad depositada Δτ | **1 por celda en el puente doble** · **1/L en la cuadrícula** (L = largo de la ruta sin bucles) | L | Depósito constante: Deneubourg. Depósito según la calidad: variante de S-ACO (§1.3). ❌ Q/L con Q = 100 (Ant System) |
| I7 | Heurística β | **0** (η = 1, decisión D2) | L | S-ACO no usa heurística |
| I8 | Cambio de rol exploradora ↔ explotadora | Umbral de respuesta: P = s² / (s² + θ²), con s = feromona percibida (q4) y **θ = 8** (mitad de la escala) | L / S | La forma con n = 2 es de Bonabeau, Theraulaz & Deneubourg (1996). θ no tiene valor canónico |
| I9 | Memoria de la agente | Su ruta de ida, hasta **K = 64 movimientos**; si se llena, vuelve al nido y empieza de nuevo (queda rezagada: candidata a rescate) | S | S-ACO supone memoria de toda la ruta; el tope es la "memoria limitada" que pide el operador |
| I10 | Abandono de una ruta (madre) | Tras **12 intentos** sin mejorar | L | Parámetro *limit* = SN · D del algoritmo ABC (Karaboga, 2005): 6 agentes × 2 dimensiones |
| I11 | H1 · Límite de pasos | **2000 ticks**; si se acaba, el ensayo es NO PASA | S | Sin valor canónico. Se ajusta tras la primera calibración |
| I12 | H2 · Empates de la verificadora | Desempata **al azar** (con semilla). Si vuelve a una celda ya visitada: **NO PASA** | L / S | Desempate aleatorio: práctica estándar. La regla de ciclo es propia |
| I13 | H5 · Distancia mínima inicio–meta | Ruta óptima **≥ 4 movimientos** en 8 × 8 (la mitad del lado) | S | Sin valor canónico |
| I14 | Umbral de rescate | Experiencia **< 50 % del promedio** de la colonia | S | `resumen.pdf` dice "comparar con el promedio" sin dar valor. Es la variable que se barre en los experimentos |
| I15 | Δt de la madre · radio r · memoria de la madre | **10 ticks** · **1 celda** · **64 B** | S | r = 1: prompt de Claude Design. Lo demás, sin valor canónico |

> **Resuelto en el artefacto 6 (2026-11-16 21:10 -0500):** el mundo arranca con feromona 0 y el offset lo pone el agente: elige con peso (k + nivel)^α,
> con k = 20 en el puente doble y k = 1 en la cuadrícula (k hace el papel de τ₀ de I2). Escalas: puente doble `tau_max` = 15 y 1 unidad por
> depósito (los 16 niveles son exactos hasta 15 depósitos); cuadrícula `tau_max` = 1 y depósito de 255/L unidades de 1/255.
> Otro ajuste: tras volver al nido, la agente regresa a la meta **por su ruta memorizada**, no siguiendo el rastro (afina I5).
>
> **Pendiente técnico original:** la agente percibe la feromona en 16 niveles (E3). Con τ₀ = 1 todas las celdas
> se leen como nivel 0, así que la regla τ^α necesita un piso. Lo natural es el offset de Deneubourg, (k + nivel)^α. Se resuelve
> y se documenta al construir el agente.

## J. Ronda 3 — salidas escalonadas y viajes repetidos (opción c de F-014)

2026-11-17 03:21 -0500. El operador eligió la **opción c** (salidas escalonadas + viajes repetidos). Los valores los fijó Claude
(Opus 5.5) **antes de implementarla y de correr nada**, razonando desde el notebook y no ajustándolos a los
resultados de C2–C4. Las tolerancias de `oraculo/TOLERANCIAS.md` **no cambian**.

| ID | Decisión | Valor | Por qué |
|---|---|---|---|
| J1 | Salidas escalonadas | Las agentes salen del nido **de a una, cada `salida_cada` ticks** (nuevo parámetro de `ensayo`). Por defecto 0 = todas juntas, como hasta ahora; en el puente doble, **1** | En montecarlo_aco [4] llega una hormiga cada 2 s con un cruce de 20 s, unas 10 por tiempo de cruce. El cruce corto del gemelo dura 4 ticks; con 6 agentes, una por tick es lo más cercano posible |
| J2 | Viajes repetidos | Cada agente hace **`viajes` idas y vueltas** (nuevo parámetro de `agente`): al volver al nido depositando, si le faltan viajes, explora de nuevo; con el último, va a la meta y se asienta (D3/I5 se conservan al final). Por defecto 1 = como hasta ahora; en el puente doble, **50** | 6 × 50 = 300 decisiones por ensayo; el notebook mide 500 hormigas (de la 501 a la 1000). Es la mitad, pero del mismo orden |
| J3 | Escala de la feromona percibida | En el puente doble, **1 nivel = 20 depósitos**: `tau_max` = 300, `unidad_deposito` = 1, **`k` = 1** (k = 20 depósitos de Deneubourg = 1 nivel) | Con 16 niveles y k = 20 medido en niveles, p nunca pasa de 0,75 y C3 (x ≥ 0,8) sería inalcanzable. Con k en las mismas unidades que los niveles, la regla es (1 + m/20)², proporcional a (20 + m)² (Deneubourg), salvo el redondeo a niveles. 15 niveles = 300 depósitos = todas las decisiones de un ensayo |
| J4 | Límite de ticks del puente doble | **6000** | 50 viajes por la rama larga (r = 2) son unos 17 ticks cada uno: ~850 ticks por agente; 6000 deja margen |
| J5 | Mundo L y aleatorio | **Sin cambios por ahora** (`viajes` = 1, `salida_cada` = 0). Se mide aparte, como informativo, y se decide después | Activarlos cambia las líneas base F-010 y F-013 |
| J6 | Estadístico x | **El mismo de TOLERANCIAS.md** (fracción de agentes cuya ruta final pasa por la rama corta). Como informativo se reporta además el tráfico de la segunda mitad de los viajes, análogo a las hormigas 501–1000 del notebook | No mover el criterio después de ver los resultados |
| J7 | Opción c también en los mundos L y aleatorio (resuelve J5) | **Activadas** en `configs/default.yaml` y `configs/aleatorio.yaml`: `salida_cada: 1`, **`viajes: 10`** y `limite: 6000`. El valor por defecto del código no cambia (0 y 1) | Decisión del operador (2026-11-17 03:40 -0500; primero pidió solo las salidas y luego corrigió: salidas y viajes). `salida_cada` = 1 como en J1. **`viajes` = 10 es una suposición de Claude** (no hay valor canónico): 60 decisiones por ensayo, para que el rastro se refuerce varias veces sin alargar demasiado el ensayo. `limite` = 6000 como en J4, porque 10 viajes en la cuadrícula pueden pasar de 2000 ticks |
| J8 | Qué hacer con C3 tras la investigación (F-017) | ❌ a) 8 bits de percepción + 170 viajes (pasaría C3 con poco margen; cambia el protocolo: PERCEPCION de 18 a 23 B)<br>❌ b) 16 niveles logarítmicos + 170 viajes (no cambia el tamaño; C3 fuera por 0,02)<br>✅ ⭐ c) **No cambiar nada: C3 queda NO PASA, con la causa documentada** en `oraculo/INVESTIGACION-C3.md` | Decisión del operador (2026-11-17 04:44 -0500), siguiendo la recomendación de Claude: el gemelo ya reproduce la ruptura de simetría (C2) y los puntos fijos (C4); la causa de C3 está entendida (pocas decisiones y saturación de 16 niveles); adoptar a) o b) ahora sería ajustar el sistema después de ver los resultados. El cambio de percepción se reconsidera al llegar al hardware |

## K. Ronda 4 — interfaz gráfica para ver la colonia

2026-12-02 16:55 -0500. A pedido del operador, antes de NetLogo. Opciones comparadas en la conversación (con la consulta a Gemini sobre
bibliotecas, contrastada por Claude): matplotlib solo, Tkinter + matplotlib incrustado, Tkinter puro, pygame, PySide6/PyQt +
pyqtgraph, Panel/Bokeh, Streamlit, Dash, Mesa y Dear PyGui.

| ID | Decisión | Opciones | Por qué |
|---|---|---|---|
| K1 | Biblioteca de la primera interfaz | ✅ **Tkinter + matplotlib incrustado** (`FigureCanvasTkAgg`): sin dependencias nuevas (Tk 8.6 y TkAgg comprobados en `aco-gemelo`), reutiliza el dibujo de `visual/` y da controles nativos (`ttk`)<br>❌ widgets de matplotlib (controles toscos) · ❌ Streamlit, Dash, Panel/Bokeh (dependencias grandes, modelo web) · ❌ Mesa (habría que reescribir el gemelo) · ❌ Dear PyGui, Tkinter puro (no reutilizan el dibujo) | Menor costo y riesgo; misma estética que los PNG, el GIF y el notebook |
| K2 | Orden | ✅ **A → B → pygame → NetLogo** (elegido por el operador)<br>❌ A → B → NetLogo → pygame (protegía la meta de diciembre de ADR-003) | A: **visor de repetición** (corre un ensayo y lo reproduce). B: **visor en vivo** (avanza tick a tick mientras corre). pygame: dibujante nuevo sobre los mismos datos, con animación fluida. Cada paso se apoya en el anterior. **Consecuencia aceptada:** el artefacto 16 (NetLogo) se retrasa respecto a la meta de diciembre |
| K3 | Cambios en el gemelo | ✅ **A:** `visual/` deja de fijar el modo "Agg" para todo el proceso y dibuja con la API orientada a objetos; los datos por tick (`cuadros()`) pasan a un módulo sin dependencias gráficas. **B:** el motor expone "avanzar un tick". Ninguno cambia la lógica del gemelo | Red de seguridad: 350 pruebas, el comparador de la guía (PNG píxel a píxel) y los 18 CSV publicados idénticos |
| K4 | Verificación | ✅ Cada paso, una ronda de QA (A = 004, B = 005, pygame = 006), con revisión interna previa. **Actualización (2026-12-02 21:16):** la 004 dio NO PASA y la 005 la corrige; B pasa a la 006 y pygame a la 007 | ADR-004 |
| K5 | pygame | ✅ Antes de empezarlo, comprobar sin instalar nada que haya una versión para Python 3.12 en Windows compatible con el entorno fijado; si solo se consigue por pip y mueve versiones, se consulta al operador | Es la única dependencia nueva del plan |
| K6 | Cómo se agrega pygame (2026-12-03 15:30 -0500) | ✅ **pip, fijado** (`pip: [pygame==2.6.1]` en `gemelo/environment.yml`, con `pip=26.2.2`), elegido por el operador<br>❌ conda-forge: su simulación (`conda install --dry-run`) cambiaba openssl, libtiff y pillow, pasaba Python al canal conda-forge, quitaba jpeg y agregaba 38 paquetes · ❌ entorno aparte solo para pygame (duplica el entorno y la guía) · ❌ saltar pygame e ir a NetLogo | `defaults` no tiene pygame. La rueda de pip 2.6.1 cp312 win_amd64 trae sus DLL (SDL 2.28.4) y no declara dependencias. Instalado a las 15:37: `pip freeze` y `conda list --export`, antes y después, difieren solo en pygame |

No son artefactos nuevos de `ARTEFACTOS.md` (el avance sigue siendo 45/49): son un bloque aparte del plan.

## L. Ronda 5 — método de trabajo antes de NetLogo (bloque G de `PLAN-MEJORAS.md`)

2026-12-04. Ideas del operador en la conversación previa al plan de NetLogo (diagramas antes del código, Gemini en la
toma de decisiones, evitar el "teléfono roto", baúl de ideas, manual de consulta rápida, cortes de sesión, privacidad);
propuestas de Claude con las opciones que siguen. **Aprobadas por el operador** ("procede", 2026-12-04 14:47 -0500), que
aceptó las 4 recomendaciones de Claude.

| ID | Decisión | Opciones | Por qué |
|---|---|---|---|
| L1 | ¿Diagramas también del gemelo existente? | ✅ **Solo lo nuevo**; lo existente, al baúl<br>❌ Dibujar también lo existente ahora (deuda que se paga, pero retrasa NetLogo) | Lo nuevo es donde se evita deuda; lo existente ya tiene código, pruebas y el mapa técnico 08 |
| L2 | ¿Cómo se asegura que Gemini proponga a ciegas? | ✅ **Huella sha256** de la propuesta de Claude anotada en `ESTADO.md` antes del turno de Gemini, más la declaración de Gemini<br>❌ Solo la declaración de Gemini | La huella permite detectar, hasta el paso 6, si Claude retocó su propuesta tras leer la de Gemini (redacción corregida el 2026-12-04, P1 de `revision_bloque_G3.md`; decía "impide"); que Gemini no la lea sigue dependiendo de su declaración |
| L3 | ¿Dónde van los diagramas? | ✅ **`diagramas/` en la raíz**<br>❌ `gemelo/docs/diagramas/` | Cubren el método y el gemelo, no solo el gemelo |
| L4 | ¿Consultar si Claude Code puede leer el uso del plan (barra de estado o *hook*)? | ✅ **Sí, antes del piloto**<br>❌ No: queda solo la señal `uso N` del operador | Si se puede, la medición deja de depender del operador |
| L5 | Herramienta de diagramas | ✅ **draw.io** (fuente) + PNG; respaldo PlantUML y Mermaid en los clave (pedido del operador)<br>❌ Solo Mermaid (depende de que algo lo dibuje) · ❌ Mermaid a PNG con `mermaid-cli` (instalaría un Chromium) | draw.io 29.6.1 y el `plantuml.jar` de la extensión de VS Code exportan PNG sin instalar nada (comprobado 2026-12-04 14:37); `draw.io -e` da un PNG ilegible |
