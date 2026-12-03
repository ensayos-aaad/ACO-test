# Revisión de `KAIZEN.md` y F-036

- **Fecha:** 2026-12-02 · **Revisor:** agente `revisor` (Claude Opus 5.5), sin conocer el razonamiento de quien escribió
  (la orquestadora).
- **Veredicto:** **NO PASA.** El hecho central de F-036 se sostiene (antes de hoy no había ninguna retrospectiva por
  sesión); lo que falla es lo que se construye encima.
- Informe guardado por la orquestadora tal como lo entregó el revisor (formato ajustado). Las correcciones se aplicaron
  con la redacción propuesta aquí.

| Punto | Veredicto |
|---|---|
| 1. F-036 es cierto | **PASA** en lo central; falla el número de sesiones (E6); matiz M5 |
| 2. Afirmaciones de las retrospectivas | **NO PASA** (E3, E4, E5, A4, A5, A6) |
| 3. Tabla de recurrencia | **NO PASA** (E2, E7) |
| 4. Lectura y F-036 | **NO PASA** (E1, A1, A2, A3) |
| 5. Regla F-028 | **NO PASA** (A1 a A8) |

**Cómo se comprobó:** búsqueda en `HEAD` (los `.md` sin `referencia/` ni `otras/`) de "retrospectiv", "kaizen", "mejora
continua", "qué funcionó", "qué cambiar" y "al cerrar la sesión": antes de hoy solo aparecen en `PROMPT-ZERO.md:47,72`.
`git diff FAILURES.md`: solo se agregaron F-035 y F-036. Sesiones asignadas con las fechas de `FAILURES.md`, los
encabezados de `CHANGELOG.md` y el historial de `CLAUDE.md`. Lo que "escapó a un commit", con `git log -S` y `git grep`.

## Errores (cifra, conteo o atribución)

| # | Frase literal | Fuente | Propuesta (aplicada) |
|---|---|---|---|
| E1 | «las fallas de entorno y de método omitido casi desaparecen tras la S0 (con una recaída cada una en la S4)» | La propia tabla: entorno en S1 (F-008) y S4 (F-027); método en S4 (F-026) y S6 (F-036); con E7, también S2 (F-019) y S4 (F-028 punto 6) | «Las fallas de entorno bajan tras la S0 (3 en la S0, 1 en la S1, 1 en la S4 y ninguna después); las de método omitido no desaparecen: reaparecen en la S2 (F-019), la S4 (F-026 y F-028 punto 6) y la S6 (F-036, el propio Kaizen).» |
| E2 | F-026 en la lista de excluidos y a la vez contado en método | — | Quitar F-026 de la exclusión |
| E3 | Sesión 2: «"el rescate no se dispara" se afirmó sin contarlo (F-010, F-013, F-018; …)» | F-010 es de 2026-11-16 21:27 (`FAILURES.md:14`), misma hora que F-011, que el archivo pone en la S1; `CLAUDE.md:325` «Se retoma tras el corte…» | S2: «se repitió sin contarlo (F-013, F-018; ya en F-010, en la S1; causa registrada después como F-021)». S1: «se afirmó que el rescate "no cambia nada" sin contar los envíos (F-010; causa en F-021, S3); la madre ya rescataba a la verificadora (F-020, detectado en la S3)» |
| E4 | «una hora estimada otra vez (anotado en F-026…)» y «Horas con `date` (S0): **No** una vez (F-026)» | Dos veces: F-026 (`FAILURES.md:85`) y F-028 punto 6, «los informes de D8 llevaban horas estimadas» (`FAILURES.md:87`) | «horas estimadas otra vez (F-026 y F-028 punto 6)»; «**No**, dos veces»; celda de método S4 = 2 |
| E5 | «Medir mecanismos (S3): **Sí** (contadores C4 en cada ensayo)» | F-028 punto 2: el notebook «afirmaba un mecanismo no medido ("el primer camino reforzado tiende a ganar")» | «**En parte.** En el código sí (contadores C4 en cada ensayo); en el texto no: el notebook explicó un resultado con un mecanismo no medido (F-028, punto 2).» |
| E6 | «Paso del método omitido en 7 sesiones (0 a 6)» (F-036), «no se había hecho en 7 sesiones» (`KAIZEN.md`), y `USO-DEL-PROTOCOLO.md` | `KAIZEN.md:4` dice sesiones 0 a 5; la 6 se hizo al cierre | F-036: «**Paso del método omitido al cierre de las sesiones 0 a 5 (seis sesiones);** la de la sesión 6 se hizo a raíz de la pregunta del operador.» `KAIZEN.md`: «El Kaizen no se había hecho en las 6 sesiones anteriores (F-036).» |
| E7 | La lista de exclusión esconde fallas | F-013 punto 4 (el `FIN` se contaba como tráfico, `FAILURES.md:66`), F-017 (la variante logarítmica convertía la percepción dos veces, `:36`), F-019 (afirmación de método corregida, `CLAUDE.md:268`), F-022 (contadores leídos con los hilos detenidos; rescates en camino sin clasificar, `:81`), F-026 observación 2 (`Random(-3)` = `Random(3)`, `:85`) | «No incluye los registros que son solo resultados de experimentos (F-009, F-010, F-012, F-014, F-015, F-018, F-024). F-013, F-017, F-019, F-022 y F-026 son resultados que además registran una falla; cuentan solo por esa falla.» Defectos: S2 = 3, S3 = 3, S4 = 1; método: S2 = 1, S4 = 2 |

Recuento de la tabla tal como la definió el autor: todas las celdas cuadran con las fechas de `FAILURES.md`, salvo E2 y
E4. No falta ningún F-001 a F-036.

## Afirmaciones de más (F-028)

| # | Frase literal | Fuente | Propuesta (aplicada) |
|---|---|---|---|
| A1 | «las afirmaciones de más no bajan (3, 3 en las dos últimas sesiones)» (y la última frase de F-036) | La tabla cuenta registros por fecha de detección, no afirmaciones por fecha de origen; F-021 se escribió en S1–S2; F-031 y F-032 reúnen unas 9 frases cada uno; los verificadores crecieron (revisor desde S3, QA desde S5) | «Los registros con afirmaciones de más no bajan (3 y 3 en las dos últimas sesiones). El conteo es por registro y por fecha de detección, y depende de cuántos verificadores hubo (revisor desde la S3, QA desde la S5): muestra que se siguen encontrando, no si Claude produce menos.» |
| A2 | «las **detecta** antes del commit en casi todos los casos» | De 8 registros, 3 llegaron a un commit: F-010 (`f42b040`), F-030 (`30328a3`, `001-para_qa.md:15-16` y CHANGELOG), F-035 (`77d0628`, `004-para_qa.md:41` y `CLAUDE.md:152`). Además F-034 dejó su cita equivocada en `004-para_qa.md:31` (`77d0628`) | «las **detecta** antes del commit en 5 de los 8 registros, pero no las **previene**.» |
| A3 | «desde la S3 casi todos los defectos los detecta alguien distinto … antes de cerrar el bloque» | Vale para el código: 6 de 7 (F-023, F-025, F-029, F-031, F-033, F-034); F-020 no (de la S1, apareció en la S3). No vale para las afirmaciones (F-021, F-030, F-035) | «desde la S3, 6 de los 7 defectos de código y regresiones los detectó alguien distinto de quien los hizo antes de cerrar el bloque; F-020 apareció dos sesiones después.» |
| A4 | «F-029 …: **Sí, sin recurrencia** de ese tipo» | Ningún registro de la S6 dice que se endureciera una validación; la lección no se puso a prueba | «**Sin dato.** No consta que en la S6 se endureciera una validación; el patrón más amplio, "una corrección introduce un defecto", se repitió (F-034).» |
| A5 | «**Sin recurrencia registrada** de F-004» | No hay registro de apertura en la S1, S2 ni S5; la primera anotada «con el resumen de 5 líneas» es la de la S3 (`CLAUDE.md:257`) | «**Sin dato:** no hay falla registrada, pero tampoco registro de la apertura en la S1; la primera apertura anotada con el resumen de 5 líneas es la de la S3 (`CLAUDE.md`, 2026-11-18 22:46).» |
| A6 | «La orquestadora vio en una captura un trozo del escritorio del operador y lo hizo recortar» | Ningún registro atribuye el hallazgo ni habla de un "trozo"; `evidencia_manual_visor.md:19-24` describe un borde de 1 px visto al regenerar; `CLAUDE.md:159`, «recortados para no mostrar el escritorio» | «Las 31 capturas se recortaron para no mostrar el escritorio y se comprobó por programa que no quedan píxeles ajenos (`gemelo/docs/informes/evidencia_manual_visor.md:16-24`).» |
| A7 | F-036: «La mejora continua sí ocurrió de hecho» | Lo que hay es que se escribieron lecciones; la de F-028 no se sostuvo | «Sí se escribieron lecciones y se convirtieron en reglas (`CLAUDE.md`, "Lecciones vigentes"; `USO-DEL-PROTOCOLO.md` §7); que mejoraran algo no se comprobaba, que es justo el paso que faltó.» |

## Clasificaciones discutibles

- **D1.** F-016 (S2): «Un primer arreglo … empeoró el resultado (1/30)» es una corrección que introduce un defecto; la
  lectura pasa a «en la S2 y en cada sesión desde la S4». (Aplicado.)
- **D2.** F-003 y F-005 son el mismo hecho; entorno en S0 sería 2. No cambia la lectura. (Anotado en la tabla.)
- **D3.** Declarar que la tabla usa la fecha de registro y no la de origen. (Aplicado.)

## Detalles menores

- **M1.** «Sin comprobar» (S3, exploratorio frente a confirmatorio): sí hay evidencia, `rescate_tras_F020.md:3` «Pruebas
  declaradas antes de correr (2026-11-18 22:59)» y F-022. Propuesta: «**Sí:** el experimentador declaró las pruebas antes
  de repetir los 480 ensayos (`rescate_tras_F020.md:3`; F-022).»
- **M2.** «3 de 4 pruebas no detectaban su defecto, F-024»: F-023 punto 5 nombra 3 pruebas y F-024 reforzó 4; la cifra
  viene de `USO-DEL-PROTOCOLO.md:43`. Propuesta: «(3 pruebas no detectaban su defecto y se reforzó una cuarta; F-023
  punto 5 y F-024)».
- **M3.** «hipótesis antes de correr (F-017)»: la fuente es `oraculo/INVESTIGACION-C3.md:8`.
- **M4.** Omisiones en "¿Se sostuvo?": S5, «Pruebas con mutante (S4): **No** una vez (F-031: el comparador se probó sin
  atacar el canal que no miraba).»; S6, «Revisión interna antes de entregar a QA (S5): **Sí** (F-033, `revision_r004.md`).»
- **M5.** `USO-DEL-PROTOCOLO.md` (desde `6f4319a`, S4) es una evaluación de conjunto que la búsqueda no encuentra.
  Propuesta para F-036: «La única evaluación de conjunto, `USO-DEL-PROTOCOLO.md` (desde la S4), no es por sesión ni
  comprueba si cada ajuste se sostuvo.»
- **M6.** La S1 aparece como «artefactos 1 y 3 a 6», pero F-011 (artefacto 7) también es de la S1 (`CLAUDE.md:328`);
  `CHANGELOG.md` pone el artefacto 7 en la S2. Declarar una vez el criterio de corte entre sesiones.
- **M7.** El cuarto punto agrega uno a los «3 puntos» de `PROMPT-ZERO.md` §4: es un cambio de método y su aprobación le
  corresponde al operador.

## Lo que no se pudo comprobar

- Qué se dijo en las conversaciones: si hubo apertura con resumen en las sesiones 1, 2 y 5 sin anotarla, y quién vio el
  problema del escritorio en las capturas.
- Un recuento exacto de frases por sesión (`FAILURES.md` agrupa por registro).
- No se corrieron pruebas (revisión de documentos); `gemelo/aco_gemelo/visual/visual.py` quedó fuera del encargo.

## Nota de la orquestadora

- Al aplicar E7 entraron F-022 y F-026 en la fila de defectos de código; por eso la frase de A3 quedó en «8 de los 9
  registros de defectos de código y regresiones» (los 6 del revisor más F-022 y F-026, cuyas observaciones detectó el
  revisor antes de cerrar su bloque).
- La primera versión de `KAIZEN.md` se cuenta como un registro más de afirmaciones de más en la S6 (dentro de F-036).
- Sobre A6 y "lo que no se pudo comprobar": la orquestadora sí vio en `default_mitad.png` un trozo de otra aplicación en el
  borde derecho y pidió el recorte (consta en la conversación, no en un registro); se dejó la redacción del revisor, que se
  apoya solo en lo registrado.
