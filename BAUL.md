# BAÚL — ideas en remojo y señales pendientes

Bloque G6 de `PLAN-MEJORAS.md` (decisión L). Aquí va lo que surge en el camino y **no se hace ahora**: una mejora que
se vio al pasar, una observación leve que nadie corrigió, una señal de un error que puede volver, una pregunta sin
respuesta. Es el "trabajo a futuro" del proyecto.

**En qué se distingue de los otros registros:**

| Archivo | Qué guarda | Quién escribe |
|---|---|---|
| `IDEAS.md` | Intuiciones del operador, tal cual, sin filtro | El operador (o Claude, copiando sus palabras) |
| `FAILURES.md` | Fallas y hallazgos ya ocurridos, con causa y acción | La orquestadora |
| `BAUL.md` | Lo pendiente que no se hace ahora: mejoras, observaciones, señales, preguntas | Cualquiera (Claude, agentes, Gemini en su entrega, el operador) |

**Reglas:**

1. Nada se borra. Una entrada cambia de **estado**: `EN REMOJO` → `PROMOVIDA` (pasó al plan, con el enlace) o
   `DESCARTADA` (con el motivo y quién lo decidió).
2. Cada entrada dice de dónde salió (archivo, hallazgo o conversación) y la fecha.
3. Se repasa en cada retrospectiva (`KAIZEN.md`) y cuando algo bloquea el avance: puede que la salida ya esté aquí.
4. Entrar al baúl no es aprobar nada. Promover una entrada al plan la decide el operador.

## Entradas

| Id | Fecha | Estado | Qué | De dónde | Nota |
|---|---|---|---|---|---|
| B-001 | 2026-12-04 | EN REMOJO | En el visor pygame la «i» se ve sin punto (letra `Font(None)`) | H6 de `gemelo/docs/informes/revision_manual_pygame.md` | Arreglarlo es código: cambiar la letra o su tamaño |
| B-002 | 2026-12-04 | EN REMOJO | Manual 07: "centrada a lo ancho" se queda corto; a la caja de la madre en pygame le falta el ícono de Tk | O1 y O3 de `revision_manual_pygame.md` | Opcionales, no aplicados |
| B-003 | 2026-12-03 | EN REMOJO | I10 sin implementar: la madre no abandona una ruta tras 12 intentos | F-038 (a) | Sin registro de que se aplazara |
| B-004 | 2026-12-03 | EN REMOJO | `oraculo/TOLERANCIAS.md` dice k = 20 sin versión nueva tras J3; `comparar.c1()` mide C1 con la escala vieja | F-038 (b) | C1 PASA con la escala vieja y C2–C4 con la vigente |
| B-005 | 2026-12-03 | EN REMOJO | `networkx` y otros paquetes declarados en el entorno sin uso | F-038 (c) | Solo los importa `test_entorno.py` |
| B-006 | 2026-11-20 | EN REMOJO | `test_notebook.py` regenera figuras versionadas en git | `CLAUDE.md`, "Abierto o pendiente" | |
| B-007 | 2026-11-20 | EN REMOJO | Las figuras f1–f4 del texto de divulgación llevan el título "Figura 4/5/6/9" | `CLAUDE.md`, "Abierto o pendiente" | |
| B-008 | 2026-11-25 | EN REMOJO | Construir `Agente` a mano no valida la semilla | `CLAUDE.md`, "Abierto o pendiente" | Pariente de F-029 |
| B-009 | 2026-11-18 | EN REMOJO | Sin implementar: `BALIZA`, `ALERTA`, `SIGUEME` (comunicación entre agentes) y `STOP` | Decisión E1 de `DECISIONES-PRUEBA.md`; `ESTADO-PREHARDWARE.md` | |
| B-010 | 2026-11-19 | EN REMOJO | Experimento confirmatorio de la madre con ~100 semillas | F-018, F-019, F-022; X1 de `ESTADO-PREHARDWARE.md` | Con 30 semillas nada es significativo tras corregir |
| B-011 | 2026-12-04 | EN REMOJO | `relevo.py`: un guion que diga de quién es el turno y qué sigue | G4 de `PLAN-MEJORAS.md` | Después del piloto D-001 |
| B-012 | 2026-12-04 | EN REMOJO | Diagramas del gemelo existente (componentes, secuencia de un tick, estados del agente) | Decisión L1 | Solo se dibuja lo nuevo por ahora |
| B-013 | 2026-12-02 | EN REMOJO | Agente supervisor o tablero único de tareas | `IDEAS.md` (2026-12-02) | El operador pidió retomarla al terminar A, B y pygame: ya se puede |
| B-014 | 2026-12-02 | EN REMOJO | Medir la deuda técnica y trazar lo que usa la IA | `IDEAS.md` (2026-12-02); línea base en `08_mapa_tecnico.md` | Igual que B-013 |
| B-015 | 2026-12-04 | EN REMOJO | Archivos que citan rutas con el usuario de Windows (`C:/Users/...` o `C:\Users\...`): 30 versionados fuera de `referencia/` y 7 dentro (medido el 2026-12-04, antes de las 16:04, con `git ls-files` y `grep`; el revisor contó lo mismo). El commit de la estructura del bloque G sumará 12 archivos nuevos con esas rutas (contados por el revisor el 2026-12-04 18:49, `revision_bloque_G3.md` P8) | Auditoría de privacidad (G12) | Riesgo bajo: revela el nombre de usuario de la máquina |
| B-016 | 2026-12-04 | EN REMOJO | Script de línea de estado que escriba `rate_limits.five_hour.used_percentage` en un archivo que Claude lea | L4; documentación de Claude Code (`statusline`) | Cambia la configuración de Claude Code: necesita aprobación; sin probar |
| B-017 | 2026-12-04 | EN REMOJO | NetLogo: ¿las reglas del mundo las tiene NetLogo (a) o NetLogo solo refleja al gemelo (b)? | Conversación previa al plan del artefacto 16 | Va a las preguntas de la ronda D-001 |
| B-018 | 2026-12-04 | EN REMOJO | NetLogo: costo por tick de la extensión `py` y la cadena `py:setup` → conda 3.12 sin comprobar | Conversación previa al plan del artefacto 16 | Medir en D-001 o al empezar el artefacto 16 |
| B-019 | 2026-12-04 | EN REMOJO | NetLogo: enlace serial (par COM1 ↔ COM2; el serial de la referencia está en `referencia/simulaciones/ejemplo3` a `ejemplo6`, no en `simuladores/netlogo/aspiradora/`) como transporte posterior | Conversación previa al plan del artefacto 16 | Para la fase 2 o 3, no para el artefacto 16 |
| B-020 | 2026-12-04 | EN REMOJO | Diagramas: PlantUML de componentes y estados sin Graphviz no se probó; mermaid-cli no está instalado | Comprobación de herramientas (decisión L5) | Si hace falta, se consulta antes de instalar |
| B-021 | 2026-12-03 | EN REMOJO | Dos pruebas de QA de la ronda 004 fallan a ratos, por causas distintas: una, la carrera con el temporizador real; la otra, la intermitencia del foco de la ventana | `009-para_qa.md`, `evidencia_pygame.md` | También con el código de `30e92d2` |
| B-022 | 2026-12-04 | EN REMOJO | draw.io se cayó una vez al exportar (error fatal de Electron, "DisallowJavascriptExecutionScope"); la segunda vez funcionó | Exportación de la brújula, entre las 15:33 y las 15:44 (hora exacta sin anotar) | `exportar.py` ya reintenta una vez (comprobado solo que no rompe nada: no se logró provocar otra caída); quedó un proceso `draw.io.exe` suelto |
| B-023 | 2026-12-04 | EN REMOJO | En el respaldo PlantUML de la brújula, las flechas de vuelta de los `repeat` cruzan el borde de tres cajas del carril central | Gemini, `S-BRUJULA-02-R` (cosmético, sin error de flujo) | El PNG principal (draw.io) no lo tiene |
| B-024 | 2026-12-04 | EN REMOJO | Lenguaje entre agentes para menos archivos `.md`: los sobres ya son un mensaje tipo FIPA-ACL (de, para, acto, id, en respuesta a, huella). Opciones: (1) encabezado estructurado en los sobres y un buzón único `.handoff/buzon.jsonl`; (2) un servidor MCP local "buzón" que usen Claude Code y Antigravity (Antigravity admite MCP: su `docs/mcp_servers.md` local); (3) A2A, protocolo abierto entre agentes (de memoria, sin comprobar que alguna de las dos herramientas lo exponga) | Idea del operador en `IDEAS.md` (2026-12-04) | (2) necesita configurar las dos herramientas: aprobación del operador. El operador seguiría siendo la puerta de aprobación |
| B-025 | 2026-12-04 | EN REMOJO | Con `core.autocrlf=true`, un clon nuevo en Windows escribe `ACUERDO.md` con CRLF y su sha256 ya no coincide con el de `FIRMAS.md` (el blob del commit `f264cbd` sí coincide: `0b6de82085ec…`, medido a las 18:58) | Commit del bloque G | Opciones: `.gitattributes` con `*.md text eol=lf` para `.handoff/`, o comprobar la huella con `git show HEAD:<ruta>`; decide el operador |
| B-026 | 2026-12-04 | EN REMOJO | ¿La "inyección dialéctica" tiene nombre en la literatura y el proceso (casos Irán, ACO-test, elección en Colombia) se generaliza como un método progresivo-regresivo à la Solow para producir un producto con IA? Parientes encontrados el 2026-12-04 (búsqueda web, sin leer las obras completas): indagación dialéctica y SAST (Mason 1969; Mason y Mitroff), pruebas y refutaciones (Lakatos), análisis y síntesis (Pappus, Pólya), conversación reflexiva con la situación (Schön), teoría de la conversación (Pask), funciones de forzamiento cognitivo (Buçinca et al. 2021), fricción productiva en IA generativa | Idea del operador en `IDEAS.md` (2026-12-04) | Candidato a la sección 7 de `USO-DEL-PROTOCOLO.md` o a un artículo; ningún nombre se comprobó como equivalente exacto |
| B-027 | 2026-12-04 | EN REMOJO | **Pila de interacción humano-IA** (nombre provisional): una base común (las columnas) más capas que se agregan según el problema. En este repositorio, según `CLAUDE.md` y los ADR: (0) operador + una IA con PROMPT-ZERO (criterios antes, PASA/NO PASA, fallas, supuestos, aprobación del commit); (1) la IA repartida en agentes (revisor, experimentador, divulgador); (2) una segunda IA como QA externo (ADR-004: turnos, rondas); (3) la segunda IA como par de diseño (bloque G: sobres, huellas, propuesta a ciegas); (4) gobierno común (`ACUERDO.md` firmado, brújula, escáner de privacidad); y aparte, la capa del dominio (aquí el oráculo del notebook). Parientes encontrados el 2026-12-04 (búsqueda web, sin leer las obras completas): ingeniería de métodos situacionales (Brinkkemper; Henderson-Sellers y Ralyté: base de métodos + fragmentos ensamblados por situación), lenguaje de patrones (Alexander, y su paso al software), tipos y niveles de automatización (Parasuraman, Sheridan y Wickens, 2000), *Human-AI Teaming* (Academias Nacionales de EE. UU., 2022), humano en / sobre / por encima del lazo | Idea del operador en `IDEAS.md` (2026-12-04), sigue a B-026 | Para comparar los tres casos habría que escribir cada capa como patrón (problema → solución → qué la disparó) y marcar cuáles usó cada repositorio; Claude no ha leído los repositorios de Irán ni de Colombia. Ampliación del estado del arte: B-029 |
| B-028 | 2026-12-04 | EN REMOJO | Retomar con el operador la explicación del acuerdo de D-001 (4 diagramas y 9 criterios): la columna "¿Lo entiendo?" dice "deuda técnica del operador acumulada" | Pedido del operador en D8 (21:15), `.handoff/diseno/D-001/07-acuerdo.md` | Cuando termine por completo el artefacto 16. La explicación en el chat fue por partes (idea general, cada turno, comprobación, piezas y estados, criterios en 4 ideas) |
| B-029 | 2026-12-04 | EN REMOJO | **Ampliación del estado del arte contemporáneo de B-027** (sin repetir los parientes clásicos ya anotados ni rehacer el diagrama si no hace falta). Columnas y gobierno humano-IA (alta automatización + alto control humano): Ben Shneiderman (UMD, Human-Centered AI, 2022), Eric Horvitz (Microsoft Research) y estudios de MIT sobre bucles gestionados y deuda cognitiva (conecta B-027 con B-014 y B-028). Pisos 1–3 (ingeniería de software/ciencia con agentes y roles separados): Virtual Lab de James Zou (Stanford: humano dirigiendo agentes con un agente crítico), ChatDev (Tsinghua), AutoCodeRover/USEagent de Abhik Roychoudhury (NUS), OpenHands de Graham Neubig (CMU), SWE-agent/SWE-bench de Karthik Narasimhan (Princeton) y flujos científicos reproducibles de Yolanda Gil (USC). Referentes en Latam (ingeniería de software empírica con LLMs/agentes): Gustavo Pinto (UFPA), Marco Tulio Valente (UFMG) e Igor Steinmacher (raíz USP / NAU) en Brasil; Mario Linares-Vásquez (Uniandes, The Software Design Lab) en Colombia; CENIA / PUC / U. de Chile en Chile. Piso del dominio (ACO / enjambres SIL→HIL): ULB-IRIDIA (Dorigo, Deneubourg), EPFL (Mondada), Bristol Robotics Lab (Melhuish, Hauert — Swarm Engineering), WPI (Pinciroli — ARGoS/Buzz), Princeton/Harvard (Nagpal — Kilobots); en Latam: UFMG (Chaimowicz, Pimenta), Uniandes (Quijano), UNAL (y David Garzón Ramos, egresado UNAL, hoy UCD / ex-IRIDIA y BRL), PUCV (Crawford) | Aporte propuesto por Gemini en el chat del 2026-12-04, traído por el operador, tras revisar `BAUL.md`, `IDEAS.md` y los PNG de B-026 y B-027 para evitar redundancia; todos los referentes vienen de búsqueda web del 2026-12-04, sin leer las obras completas | Nombres, afiliaciones y obras sin comprobar por Claude. Ampliación de B-027 |
| B-030 | 2026-12-04 | EN REMOJO | **Formalización académica como trabajo de maestría en Colombia** una vez reducida la deuda técnica/cognitiva (conecta B-014, B-026, B-027, B-028 y `ESTADO-PREHARDWARE.md`). Dos vías excluyentes según programa: Vía A (metodológica — Ing. de Software / IA, p. ej. Uniandes, UNAL, EAFIT, UdeA, Javeriana): protocolo reproducible multi-modelo con humano en el bucle, evaluando el registro empírico real del repo (defectos atrapados por revisor interno vs. QA de segundo proveedor en `FAILURES.md` y rondas, costo y deuda cognitiva). Vía B (sistemas ciberfísicos — Automatización / Electrónica): gemelo verificable SIL → HIL (NetLogo) → hardware (ESP32 + RPi) bajo restricciones reales de protocolo y red. Prerrequisitos para anteproyecto: pregunta de investigación medible, cerrar la deuda cognitiva (`ASSUMPTIONS.md`, B-028) para defensa autónoma ante jurado y declarar explícitamente el uso de IA según el reglamento del programa | Aporte propuesto por Gemini en el chat del 2026-12-04, traído por el operador, tras revisar `BAUL.md`, `IDEAS.md` y los PNG de B-026 y B-027 para evitar redundancia; todos los referentes vienen de búsqueda web del 2026-12-04, sin leer las obras completas | Entrada aparte de B-029: es otra idea (qué hacer con el trabajo), no estado del arte. Programas y reglamentos sin comprobar por Claude |

## Diagramas de las entradas

Una imagen por idea (pedido del operador, 2026-12-04). Fuente en `diagramas/drawio/`, PNG en `diagramas/png/`; se
exportan con `diagramas/exportar.py`. Son de Claude: interpretan la idea, no la corrigen (la idea, tal cual, en
`IDEAS.md`).

### B-026 · La inyección dialéctica: ida y vuelta para producir con IA

![B-026](diagramas/png/B-026_flujo_inyeccion_dialectica.png)

### B-027 · La pila de interacción humano-IA

![B-027](diagramas/png/B-027_capas_pila_humano_ia.png)

### B-029 y B-030 · Estado del arte contemporáneo y maestría (mapa mental)

![B-029 y B-030](diagramas/png/B-029_mapa_estado_del_arte_y_maestria.png)
