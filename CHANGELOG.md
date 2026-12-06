# CHANGELOG

## [Sesión 8] — 2026-12-04 y 2026-12-05 (Claude Opus 5.5 con su equipo de agentes; Gemini como par de diseño y QA)
### Añadido
- **Artefacto 16: el mundo del gemelo en NetLogo** (diseño D-001, aprobado por el operador en D8): `gemelo/netlogo/`
  (`aco_mundo.nlogox`, `puente.py`, `correr_netlogo.py`, `comparar_paridad.py`, `mutantes_paridad.py`),
  `tests/test_puente.py` (30, en la suite normal) y `tests/test_netlogo.py` (20, con `ACO_NETLOGO=1`),
  `REPRODUCIR.md` §2.9, evidencia `gemelo/docs/informes/evidencia_netlogo.md` con `medidas_netlogo/`, capturas con ventana
  real en `docs/divulgacion/imagenes/netlogo/`. Paridad idéntica con el gemelo en 70 casos (posiciones, `ok`, feromona,
  bytes de cada `PERCEPCION`, tabla de reglas y `Resultado`); mutantes 5 de 5. `motor/simulacion.py` y `environment.yml`
  sin cambios.
- Baúl: B-028 (explicación del acuerdo D-001 pendiente), B-029 y B-030 (aporte de Gemini traído por el operador), con
  un mapa mental en `diagramas/`.
### Corregido
- Revisor, primera pasada (`revision_netlogo.md`): NO PASA por H1 (la paridad no veía los bits `ocupada` y `nido`) y
  H2–H10 leves; corregidos. El operador amplió cómo se mide 16.4 (opción A, 2026-12-05): tabla de reglas en la paridad.
  Segunda pasada (`revision_netlogo2.md`): PASA, con N1–N7 leves, corregidos sin otra pasada.
- Con `limite 0`, NetLogo no crea los archivos de tiempos y registro (abrir y cerrar sin escribir); el lector los toma
  como vacíos solo con 0 ticks.
- **Ronda 010 de QA: PASA** (11 PASA; H1–H4 no bloqueantes; 30 pruebas nuevas de QA, 221 en total). El revisor los
  reprodujo (`revision_qa010.md`); el operador abrió la **ronda 011** (F-040): pausa entre reintentos de arranque y
  línea final con reintentos (H1), `correr_netlogo.py` con 0 ticks (H2), `go` antes de `setup` (H3), tolerancia en la
  tabla de `q4` (H4), etiqueta "ticks sobre 10 ms", `REPRODUCIR.md` al día; 13 pruebas nuevas. Revisor
  (`revision_r011.md`): código PASA, 7 hallazgos leves corregidos; el operador decidió quitar las imágenes de
  `export-interface` (R11-5).
- **F-041:** una captura de pantalla recogió una ventana privada del operador; restaurada al instante, no entró en git.
  `capturar_netlogo.py` ya no captura si NetLogo no está delante.
- **Ronda 011 de QA: PASA** (0 hallazgos; 26 pruebas nuevas de QA, 247 en total; `.handoff/rondas/011-reporte_qa.md`).
  Artefacto 16 cerrado.
- Idea del operador (`IDEAS.md`, 2026-12-05): ponerse al día con la deuda técnica antes del hardware. Aprobada como
  **bloque H** de `PLAN-MEJORAS.md` (línea base con el mapa técnico, compuerta, 5 bloques, quizzes de Gemini).
- **Bloque H en marcha:** H1 hecho (107 de 107 temas del mapa en No, decisión del operador); H2 hecho: la estrategia es
  formalizar (estado del arte, vigilancia tecnológica y reporte técnico) dentro del H, con compuerta por bloque (quiz
  ≥ 80 %, temas en Sí o A medias, síntesis con referencias comprobadas).
- `CRONOGRAMA.md` v0, aprobado por el operador: Gantt en Mermaid, plan contra real, 10 sesiones por semana, sin festivos;
  118 sesiones, compuerta prevista el 2027-03-09.
- `.handoff/plantillas/prompt_gemini_estudio.md`: paso 0 para Antigravity (paquete de fuentes fuera del repositorio) y
  prompt para NotebookLM u otra herramienta de Gemini (quizzes, tarjetas, mapa mental, hoja de avance, vigilancia).
- En claude.ai (privados del operador): documento de estrategia, tablero de avance y pizarra.
- `GEMINI.md` apunta al bloque H.
### Pendiente
- T0 del cronograma (2026-12-07): `ESTUDIO.md` y los temas NL-1 a NL-8 en el mapa; luego el bloque 1.

## [Sesión 7] — 2026-12-03 (Claude Opus 5.5 con su equipo de agentes y Gemini como QA externo)
### Añadido
- **Mapa técnico** `gemelo/docs/divulgacion/08_mapa_tecnico.md` (divulgador; 107 filas con dónde está cada pieza, qué es, por qué está y una columna "¿Lo entiendo?" para el operador), a raíz de "Tengo mucha deuda técnica" (`ASSUMPTIONS.md`). Revisión: NO PASA, corregido con la redacción del revisor (`revision_mapa.md`); sin segunda pasada.
- **Opción B, visor en vivo:** `python -m aco_gemelo visor --config ... --en-vivo` (solo motor determinista). `Simulacion.avanzar()` (un tick; `correr` es su bucle), `ArmadorDeCuadros`, `visor/fuentes.py`, reproductor que crece. 68 pruebas nuevas (`tests/test_en_vivo.py`). Evidencia y mediciones en `gemelo/docs/informes/` (`evidencia_en_vivo.md`, `medir_en_vivo.py`, `medir_apertura.py`, `comparar_con_cc92c26.py`). Entrega a QA: `.handoff/rondas/006-para_qa.md`.
- **Opción B cerrada** tras las rondas 006 (PASA, con H1 y H2 leves) y 007 (PASA, 0 hallazgos nuevos) de QA. 22 + 10 pruebas nuevas de QA en `.handoff/pruebas_qa/` (157 en total), sin incorporar a `gemelo/tests/`.
- **Manual del modo en vivo**: sección nueva en `07_manual_del_visor.md` (divulgador), con 4 capturas reales (`imagenes/visor/en_vivo_*.png`, `capturar_en_vivo.py`) y su evidencia (`gemelo/docs/informes/evidencia_manual_en_vivo.md`, experimentador). El revisor lo siguió en la pantalla real: PASA en el recorrido, NO PASA por 9 hallazgos de texto, sin cifras equivocadas (`revision_manual_en_vivo.md`); corregido con su redacción.
- **Kaizen de la sesión 7** en `KAIZEN.md` (acción para la sesión 8: separar cifras de mecanismos en la tabla "afirmación → fuente").
- **Visor pygame (F3, ronda 008):** `python -m aco_gemelo visor --config ... [--en-vivo] --pygame`. pygame 2.6.1 por pip, fijado en `environment.yml` (K6). `visor/pygame_visor.py` con las mismas fuentes y el mismo `Reproductor` que el visor Tk; velocidades hasta 30 cuadros/s. 88 pruebas (`tests/test_pygame.py`), medición con ventana real (`medir_pygame.py`, `medidas_pygame/`), 14 mutantes (`mutantes_pygame.py`), evidencia y revisión en `gemelo/docs/informes/`. Entrega a QA: `.handoff/rondas/008-para_qa.md`.
- **Ronda 008 de QA: PASA** (12 PASA · 0 NO PASA · 0 NO PROBADO; 18 pruebas nuevas de QA, 175 en total; instalación desde cero con `conda env create` y teclado y ratón con mensajes Win32 en la ventana real). Un hallazgo cosmético, H1. El revisor lo reprodujo y midió que el visor Tk hacía lo mismo, al contrario de lo que decía el reporte (`revision_qa008.md`).
### Corregido
- H1 de QA 008, criterio P-7 (decisión del operador: en los dos visores). Con 0 de 0 cuadros en vivo, el marcador de avance abre a la izquierda mientras el ensayo no termina; con límite 0, a la derecha. Una sola regla, `Reproductor.fraccion`, que usan el visor Tk y el pygame. 3 pruebas (Tk medido con `coords()`, pygame con píxeles) y 4 mutantes (m12–m15). Revisor: código PASA; 2 hallazgos leves de la prueba, corregidos (`revision_p7.md`). Entrega a QA: `.handoff/rondas/009-para_qa.md`.
- **Ronda 009 de QA: PASA** (8 PASA, 0 hallazgos; ventanas visibles; 16 pruebas nuevas, 191 en total). QA reconoció que su dato de la 008 sobre Tk era falso. **F3 (visor pygame) cerrado.** El `.pyc` de `gemelo/tests` dejó de estar versionado (H7).
- **Manual del visor pygame:** sección 9 de `07_manual_del_visor.md` (divulgador) con 5 capturas reales y tiempos de apertura medidos (experimentador, `evidencia_manual_pygame.md`). Revisor: NO PASA solo por texto (`revision_manual_pygame.md`), corregido con su redacción. Las notas 8.2 y 8.3 del modo en vivo, que P-7 había dejado falsas, quedaron al día.
- F-037: el primer tick de un proceso cargaba statsmodels, pandas y scipy (≈ 4,3–4,7 s); ahora statsmodels se importa al calcular un intervalo. El arranque de la orden baja de ≈ 6,5 s a ≈ 0,6 s (revisor); tiempos de apertura del manual 07 medidos de nuevo. La evidencia de B afirmaba un mecanismo no medido ("congelaba la ventana"): corregida con la redacción del revisor (`revision_B.md`, H1–H7).
- Revisión del visor pygame (`revision_pygame.md`): la prueba de P-1 no veía lo que se pinta (H1; ahora espía el dibujo y detecta los 3 mutantes del revisor); mantener una tecla no la repetía (H4, `set_repeat`); diferencias con el visor Tk sin declarar y textos de más (H2, H3, H5–H8). Dos veces, una prueba sin tope en un bucle dejó colgada la corrida de mutantes (la segunda, en la propia corrección de H1).
- F-039 (QA, ronda 006): H1, ▶ con un solo cuadro quedaba "reproduciendo" un intervalo; H2, en vivo hacía falta un paso extra para cerrar el ensayo. Corregidos: la fuente en vivo calcula un tick por delante (sin tocar el motor) y `alternar` no reproduce con un solo cuadro. O1: mensaje de `cuadros()` con límite 0. 11 pruebas nuevas; la de H1 en la ventana se corrigió tras la revisión (`revision_r007.md`, H-A).
### Hallazgos sin corregir (decide el operador)
- F-038: I10 sin implementar; `oraculo/TOLERANCIAS.md` con k = 20 sin versión nueva tras J3 (C1 se mide con la escala vieja); dependencias del entorno sin uso (`networkx`).
### Resultados
- B-1 a B-5 PASA (revisor). Rondas 006 y 007 de QA: **PASA**. Al cierre: 445 pruebas del gemelo + 7 del oráculo + 157 de QA (una de QA de la ronda 004, `test_qa_004_reproduce_hasta_el_final…`, falla a veces por una carrera con el temporizador real dentro de la propia prueba; sola pasa 4/4), `comparar.py --completo` PASA y 84 ensayos iguales al motor de `cc92c26`.
- ⏭ en vivo con 6000 ticks bloquea la ventana 13,6–15,6 s (QA, después del tick por delante).

## [Sesión 6] — 2026-12-02 (Claude Opus 5.5 con su equipo de agentes y Gemini como QA externo)
### Añadido
- Decisión K (`DECISIONES-PRUEBA.md`) y bloque F del plan: interfaz gráfica para ver la colonia, en el orden A (repetición) → B (en vivo) → pygame → NetLogo.
- **Opción A, visor de repetición:** `python -m aco_gemelo visor --config ...` (Tkinter + matplotlib, sin dependencias nuevas; blitting); `aco_gemelo/cuadros.py` (datos por tick, sin dependencias gráficas); `visual/` sin el modo "Agg" global y con dibujo por partes. 16 pruebas en `tests/test_visor.py`; §2.7 de la guía.
- **Manual de usuario del visor** (`gemelo/docs/divulgacion/07_manual_del_visor.md`): cómo abrirlo, ejemplo guiado con capturas reales, controles, cómo leer el dibujo, problemas conocidos y una sesión de práctica con 7 ejercicios y sus respuestas medidas; y el texto `06_mirar_la_colonia.md` sobre la jornada (divulgador). Evidencia y 31 capturas del experimentador (`gemelo/docs/informes/evidencia_manual_visor.md`, `gemelo/docs/divulgacion/imagenes/visor/` con su script `capturar.py`); el revisor siguió el manual paso a paso (`gemelo/docs/informes/revision_div06.md`).
- Registros al día con la jornada: `USO-DEL-PROTOCOLO.md` (rondas 003–005 de QA, tokens de los agentes), `ESTADO-PREHARDWARE.md`, `CHECKLIST-ENTORNO.md` (Tk/TkAgg comprobados, pygame pendiente) y la plantilla de entrega a QA (sección de técnicas y librerías).
- `KAIZEN.md`: retrospectivas de sesión (las de 0 a 5 reconstruidas, la de 6 al cierre), recurrencia de fallas por tipo e indicadores (F-036). Historial de turnos de `.handoff/ESTADO.md` completado.
- Dos ideas del operador en `IDEAS.md`: un agente supervisor, y medir la deuda técnica y trazar lo que usa la IA (las entregas a QA ya traen una sección de técnicas y librerías usadas).
### Corregido
- F-033 (revisión interna): controles fuera de la pantalla en 1366 × 768 y velocidad real menor a la prometida.
- F-034 (QA, ronda 004): el repintado omitía la caja de la madre y la leyenda al achicar la ventana; saltar al final mientras reproduce; tamaño mínimo; foco del selector.
- F-035 (revisión de la divulgación 06 y del manual): un paso del recorrido guiado, el estadístico de C3, dos "no se ha medido" que sí estaban medidos y la explicación del *blitting*; la cifra "de ≈ 430 a ≈ 70–90 ms" de Claude no se reproduce (sin método escrito); docstring de `DibujoIncremental`.
### Resultados
- Rondas 004 (NO PASA) y 005 (**PASA**) de QA. 366 pruebas del gemelo + 7 del oráculo + 125 de QA en PASA; nada publicado cambió (comparador de la guía en PASA). Velocidad real del visor: 0,99/1,99/3,96/7,87 cuadros/s para 1/2/4/8 pedidos.

## [Sesión 5] — 2026-11-25 (Claude Opus 5.5 con su equipo de agentes y Gemini como QA externo)
### Añadido
- ADR-004: flujo de pares Desarrollo (Claude y sus agentes) + QA externo (Gemini en Antigravity) con relevo en `.handoff/` (reglamento, turno, plantillas, rondas, pruebas de QA).
- `gemelo/tests/test_reproducibilidad.py`: el mismo ensayo da la misma huella en procesos con PYTHONHASHSEED distinto.
- 87 pruebas de QA en `.handoff/pruebas_qa/` (rondas 000 a 002).
### Corregido
- Las semillas negativas o no enteras se rechazan (Python siembra con el valor absoluto: −3 repetía el mundo de la 3; las decisiones de las agentes no, porque cada una mezcla la semilla con su número).
- F-029: la ronda 001 introdujo una regresión (`run --semilla` y los planes validaban la semilla del archivo que ya no se usaba); la atrapó QA. Además, `semillas` de un plan y `batch --semillas` se validan antes de escribir nada, con error limpio.
- **Artefacto 17:** guía de reproducción `gemelo/REPRODUCIR.md`, comparador `gemelo/reproducir/comparar.py` con salida de referencia en `esperado/`, y `tests/test_reproducir.py`. F-031: el comparador estaba ciego al color (corregido antes de entregar).
- Divulgación 04 «El punto ciego»; F-030 (la semilla −3 repetía solo el mundo de la 3).
### Resultados
- Rondas 000 a 003 de QA cerradas (002 y 003 con PASA). **Artefacto 17 hecho: 45 de 49 criterios en PASA.** 350 pruebas del gemelo + 7 del oráculo + 98 de QA en PASA; los experimentos publicados no cambian.

## [Sesión 4] — 2026-11-19 (Claude Opus 5.5 con su equipo de agentes)
### Añadido
- Bloque B + C de `PLAN-MEJORAS.md` (implementado en la sesión 3, cerrado aquí): `INICIO`, cierre como abortado, memoria máxima de la madre, lectura final, orden canónico de acciones, motor `hilos_sincronos`, escenario personalizado, bytes totales, tamaños JSON frente a binario y mapa de la madre tick a tick.
- `USO-DEL-PROTOCOLO.md`: este proyecto como tercer uso del protocolo de trabajo con IA (con agentes y gasto de tokens).
- Informes del revisor con sus scripts y mutantes (`gemelo/docs/informes/revision_F023`, `_F024`, `_F025`) y línea base del experimentador (`gemelo/experimentos/linea_base_f023/`).
### Corregido
- F-023 (8 puntos), con las correcciones de F-024: el canal da a cada emisor su propio azar y entrega en orden fijo (el motor de hilos sincronizado ya es determinista con pérdidas y retardo), visualización de ensayos abortados, validación del escenario personalizado y de los campos de 8 bits de `INICIO`, pruebas que no detectaban su defecto, `conocimiento` alineado con el último cuadro.
- F-025: el azar del canal repetía el de las agentes (N1) y el de la madre, el del mundo (N2).
- Bloque D: el notebook explica cómo funciona un ensayo (corrida comentada, feromona con trazos, mapa de la madre en el tiempo, tamaño de mensajes frente a ESP-NOW, tráfico por familia), con "Qué mirar" bajo cada figura y glosario; 4 informes cortos por experimento en `gemelo/docs/informes/`.
- F-027: el comando para regenerar el notebook es `python -m nbconvert` (el de antes usaba el Python de Anaconda base). F-013 no se sostiene con la configuración actual.
- F-028: textos que afirmaban más de lo que el dato sostiene, corregidos en tres pasadas del revisor.
### Resultados
- **Bloque B + C: PASA del revisor** (F-026). **Bloque D cerrado** (F-028). 318 pruebas del gemelo y 7 del oráculo en PASA. Los experimentos publicados salen idénticos byte a byte: ninguna conclusión cambia.

## [Sesión 3] — 2026-11-18 (Claude Opus 5.5 con su equipo de agentes)
### Añadido
- `otras/`: trabajo de Gemini (en la nube) y su análisis; `PLAN-MEJORAS.md`.
- Equipo de agentes en `.claude/agents/`: revisor, experimentador y divulgador.
- Contadores de mecanismos (C4) en cada ensayo; informe `gemelo/docs/informes/rescate_tras_F020.md`; texto de divulgación `gemelo/docs/divulgacion/01_la_colonia_y_la_madre.md`.
### Corregido
- F-020: la madre rescataba a la verificadora (F-021: falla de método; F-022: corrección verificada). `PROTOCOLO.md` v0.3.

## [Sesión 2] — 2026-11-17 (Claude Fable 5.2 y, desde el artefacto 10, Claude Opus 5.5)
### Añadido
- `gemelo/`: madre (artefacto 7), motores determinista y de hilos (8), configuración YAML y línea de comandos (9), métricas (10), visualización PNG/GIF/MP4 (11), experimentos en lote (14).
- `oraculo/`: el oráculo ejecuta las celdas de los notebooks tal cual (12); tolerancias declaradas antes de correr; comparación C1–C5; investigación de C3.
- Opción c: salidas escalonadas y viajes repetidos (puente doble, mundo L y aleatorio); el agente recuerda las celdas pisadas en cada viaje.
### Resultados
- Criterios de PROMPT-ZERO: C1, C2, C4 y C5 PASA; C3 NO PASA (causa documentada, J8); C6 NO PROBADO.
- 258 pruebas del gemelo y 7 del oráculo en PASA. Hallazgos F-010 a F-018.

## [Sesión 1] — 2026-11-16 (Claude Fable 5.2)
### Añadido
- `gemelo/`: entorno conda `aco-gemelo` (artefacto 1), protocolo con codificadores JSON y binario (3), mundo con BFS y escenarios (4), canal en memoria (5) y agente con verificadora (6). 137 pruebas en PASA.
- `DECISIONES-PRUEBA.md`: ronda 2 (I1–I15), parámetros delegados según la literatura.
- `PROTOCOLO.md` v0.2.
### Hallazgos
- C1 en PASA a nivel del programa de agente. F-009: línea base sin madre (la verificadora llega en el 60–80 % de las semillas).

## [Sesión 0] — 2026-11-16
### Añadido
- `referencia/`: copia de solo lectura de `UdeA-IoT/ESP-ACO` @ `3c48648`, con `PROCEDENCIA.md`.
- `CONTEXT.md`: inventario de la referencia, parámetros del modelo con su celda de origen, partes que sirven como oráculo, y vacíos e inconsistencias.
- `DECISIONS.md` (ADR-001, ADR-002), `FAILURES.md`, `ASSUMPTIONS.md`, `CHANGELOG.md`.
- `oraculo/README.md`: carpeta reservada para el oráculo; todavía sin código.
- `CHECKLIST-ENTORNO.md`: software necesario (Anaconda, NetLogo, PlatformIO/ESP32, Wokwi, serial, git).
- `PROTOCOLO.md`: borrador v0.1 del protocolo de mensajes del gemelo.
- `DECISIONES-PRUEBA.md`: registro ejecutivo de las decisiones de diseño (ronda 1 completa); `DECISIONS.md` ADR-003 aprobada.
- `CONTEXT.md` §5 (hormigas y NetLogo: referencia y ejemplos de internet) y §6 (agentes según AIMA cap. 2 y su aplicación al puente doble).
- `PROMPT-ZERO.md`: método de trabajo.
- `bosquejo/`: plano de ensayo (a mano y en limpio).
- `ARTEFACTOS.md`: tabla de artefactos de software y requisitos de reproducción.
### Cambiado
- `CLAUDE.md`: incorpora las instrucciones permanentes (antes en `CLAUDE (2).md`, que se eliminó).

## 2026-11-16 — `8410704`
- `CLAUDE.md` inicial con el historial de cambios con marcas de tiempo.

## 2026-11-16 — `485a86a`
- Commit inicial: `README.md`, `LICENSE` (GPL v3).
