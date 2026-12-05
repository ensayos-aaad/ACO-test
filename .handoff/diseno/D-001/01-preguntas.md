Ronda D-001, paso 1
Claude · 2026-12-04 19:34 -0500 (del reloj)

# Ronda D-001 — preguntas de diseño

- **Fecha y hora:** 2026-12-04 19:34 -0500 (del reloj)
- **Quién pregunta:** Claude (orquestadora)
- **Qué se va a diseñar:** el artefacto 16, la demostración con el mundo en NetLogo y los agentes del gemelo en Python
  (`gemelo/netlogo/`; piloto del bloque G).

Una pregunta por fila. Cada una con sus opciones y una recomendación; el operador responde en la columna "Respuesta"
(una letra, "no lo entiendo" o una pregunta de vuelta: las tres valen). En el chat se van haciendo de a una.

**Respuestas:** las cinco, en el chat, entre las 19:38 y las 19:39 del 2026-12-04; Claude las copió aquí tal cual (la
letra elegida). En las cinco el operador eligió la opción recomendada.

| # | Pregunta | Opciones | Recomendación y por qué | Respuesta del operador |
|---|---|---|---|---|
| P1 | ¿Quién tiene las reglas del mundo (feromona, evaporación, obstáculos, choques)? (B-017) | a) **NetLogo**: las reglas se escriben en NetLogo y el mundo vive en sus *patches*; el `Mundo` de Python queda como referencia para comparar · b) **Python**: el `Mundo` del gemelo calcula todo y NetLogo solo lo dibuja · c) mixto: NetLogo guarda el estado y Python calcula las reglas | a). El criterio inicial del artefacto 16 dice "el mundo vive en los patches" (`ARTEFACTOS.md:58`) y el objetivo es probar el protocolo **fuera de la memoria** (B6 de `ESTADO-PREHARDWARE.md`). Con b) NetLogo sería un cuarto visor (ya hay Tk, en vivo y pygame). Costo de a): las reglas quedan escritas dos veces, y eso obliga a la prueba de P2 | **a)** (2026-12-04 19:38, en el chat) |
| P2 | ¿Qué quiere decir que NetLogo "da lo mismo" que el gemelo? | a) **idéntico tick a tick**: mismas posiciones y feromona con la misma semilla · b) **estadístico**: mismas distribuciones en 30 semillas, con tolerancias declaradas antes · c) los dos: idéntico en ensayos cortos y estadístico en los completos | a), si el mundo es determinista dadas las acciones: el azar está en los agentes (Python), las acciones se aplican en orden fijo por agente (`simulacion.py:185`) y la evaporación es `tau ← (1 − rho) · tau` (`mundo.py:188`). **Sin comprobar** que NetLogo dé los mismos números con decimales: se comprueba en la propuesta (D2). Si no se puede, c) | **a)** (2026-12-04 19:38, en el chat) |
| P3 | ¿Qué escenarios y modos se demuestran? | a) **mínimo**: solo el puente doble, sin madre · b) **los mismos que el gemelo**: las configuraciones YAML que ya existen (`default.yaml`, `aleatorio.yaml`, `puente_doble.yaml`), con los modos de la madre | b), si se elige a) en P1: la madre habla por el canal con los agentes, no con el mundo, así que no se reescribe (lo respondido antes de la ronda, abajo). Si el costo en D2 sale alto, se baja a a); la meta de diciembre pedía una demostración mínima (A2 b de `DECISIONES-PRUEBA.md`) | **b)** (2026-12-04 19:39, en el chat) |
| P4 | ¿Quién lleva el reloj? | a) **NetLogo**: el botón `go` avanza un tick, manda la percepción a Python y espera la acción (extensión `py`) · b) **Python**: maneja a NetLogo sin ventana (por ejemplo con `pynetlogo`) | a). Es el patrón de la referencia: NetLogo envía el percepto y espera la acción (ejemplos 3 a 6; `CONTEXT.md` §5). La extensión `py` ya viene con NetLogo 7.0.4 (`CHECKLIST-ENTORNO.md:49`); `pynetlogo` no está en `gemelo/environment.yml` y sería una dependencia nueva | **a)** (2026-12-04 19:39, en el chat) |
| P5 | ¿Cómo viajan los mensajes entre NetLogo y Python? | a) **objetos de Python** (diccionarios) que NetLogo lee con `py:runresult` · b) **los bytes del protocolo binario** que ya codifica el gemelo · c) JSON | b). Es lo que viajaría por el enlace serial más adelante (B-019) y prueba el protocolo fuera de la memoria (B6). El costo por tick de la extensión `py` no se ha medido (B-018): se mide en D2 o al empezar el código | **b)** (2026-12-04 19:39, en el chat) |

## Lo que ya está decidido y no se pregunta

- El artefacto 16 va en `gemelo/netlogo/` y tiene 3 criterios iniciales: el mundo vive en los patches; `py:setup` usa el
  Python del entorno; un agente Python se mueve según el protocolo (`ARTEFACTOS.md:27` y `:58`). Esta ronda puede
  ajustarlos; los definitivos se declaran antes del código (paso 8).
- Respondido en la conversación previa a la ronda (`CLAUDE.md`, "Para retomar", 2026-12-04), sin decisión formal; si
  quieres reabrir algo, dilo en esta ronda:
  - NetLogo se conecta con la extensión `py`.
  - NetLogo ocupa el lugar de `ActorMundo` y habla con mensajes `PERCEPCION` y `ACCION`.
  - `Agente` y `Madre` no se reescriben; los une un adaptador, `gemelo/netlogo/puente.py`.
  - Un solo proceso, determinista, sin hilos.
  - El enlace serial queda para después (B-019).
- El modelo Ants de Wilensky solo sirve de inspiración: su licencia CC BY-NC-SA no es compatible con GPL (R1 de
  `ESTADO-PREHARDWARE.md`).
- Solo se dibuja lo nuevo (L1 de `DECISIONES-PRUEBA.md`).
- Sin el paso 8 aprobado no hay código (`.handoff/diseno/README.md`).

## Afirmación → fuente

| Afirmación | Tipo (cifra / mecanismo / dato) | Fuente |
|---|---|---|
| El artefacto 16 tiene 3 criterios, 0 en PASA | dato | `ARTEFACTOS.md:27` y `:58` |
| El objetivo es probar el protocolo fuera de la memoria | dato | `ESTADO-PREHARDWARE.md`, B6 |
| Las acciones se aplican en orden fijo por agente | mecanismo | `gemelo/aco_gemelo/motor/simulacion.py:185` (`sorted(..., key=lambda m: m["src"])`) |
| La evaporación es `tau ← (1 − rho) · tau` en todas las celdas | mecanismo | `gemelo/aco_gemelo/mundo/mundo.py:187-193` |
| La madre habla por el canal, no con el mundo | mecanismo | `gemelo/aco_gemelo/madre/madre.py:3` ("No ve el mundo: solo sabe lo que los agentes le informan"); `ActorMundo` solo envía `PERCEPCION` y aplica `ACCION` (`simulacion.py:150-198`) |
| La extensión `py` viene con NetLogo 7.0.4 | dato | `CHECKLIST-ENTORNO.md:48-49` |
| La cadena `py:setup` → conda no se ha probado en esta máquina | dato | `CHECKLIST-ENTORNO.md:53`; `BAUL.md` B-018 |
| `pynetlogo` no está en el entorno | dato | `grep -i pynetlogo gemelo/environment.yml`: sin resultados (2026-12-04 19:34) |
| Patrón de la referencia: NetLogo envía el percepto y espera la acción | dato | `CONTEXT.md` §5 (ejemplos 3 a 6 de `referencia/simulaciones/`) |
