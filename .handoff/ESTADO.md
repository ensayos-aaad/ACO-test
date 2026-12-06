# Estado del relevo

TURNO: DESARROLLO
RONDA: 011
PASO: bloque H preparado (2026-12-05 21:38 -0500): compuerta fijada, CRONOGRAMA.md v0 aprobado, prompt de estudio para Gemini con paso 0; commit y push aprobados ("Procede")
TE TOCA HACER: darle a Antigravity el paso 0 de .handoff/plantillas/prompt_gemini_estudio.md con los valores del bloque 1.
HUELLA: D-001 02=5464a432703271bf9180c429f08691adad3f1f9dfc7ee1a0212db82ec16ad3e4 03=11a6c074556486e60e2e887fc2ac7298ae0813d1eb0f8054920cd72fa9a4df62

<!-- TURNO, RONDA y HUELLA: solo el operador (acuerdo, sección 3). Valores de TURNO: DESARROLLO | QA | OPERADOR.
     RONDA: NNN (QA) o D-NNN (diseño). HUELLA, en rondas de diseño: D-NNN 02=<sha256> 03=<sha256> (.handoff/diseno/README.md).
     PASO y TE TOCA HACER (bloque G4, en piloto): los escribe Claude en su turno; cuando Gemini termina un paso, lo dice
     en su archivo y al operador, y Claude lo pasa aquí al recibir el turno. TE TOCA HACER es una sola acción. -->

## Historial de turnos

Las filas desde el 2026-11-25 14:52 las reconstruyó Claude el 2026-12-02 a pedido del operador, que no había llenado el
historial al cambiar el turno. La hora es la de la entrega o del reporte de cada ronda (`rondas/`), no la hora exacta del
cambio de turno. `TURNO` y `RONDA` no se tocaron.
Las filas de las rondas 006 y 007 las reconstruyó Claude el 2026-12-03 (13:08 -0500 y después del reporte 007), a pedido del operador y con el mismo criterio. Las de la ronda 008, el 2026-12-03 a las 23:40 -0500, igual; las de la 009, el 2026-12-04 entre las 12:21 y las 13:35 -0500 (primero se anotó "12:25" sin consultar el reloj: recaída de F-006, corregida con `date`).

| Fecha y hora | Turno | Ronda | Nota |
|---|---|---|---|
| 2026-11-25 14:03 -0500 | OPERADOR | 000 | Se crea `.handoff/` (ADR-004). QA configura su entorno en Antigravity; aún no hay entregas. |
| 2026-11-25 14:52 -0500 | QA → DESARROLLO | 000 | Prueba en seco del relevo: reporte de QA **PASA** (`000-reporte_qa.md`). La orquestadora lo reproduce; commit `ffcf646`. |
| 2026-11-25 15:19 -0500 | QA | 001 | Entrega `001-para_qa.md`: semillas negativas o no enteras rechazadas; reproducibilidad entre procesos. |
| 2026-11-25 18:12 -0500 | DESARROLLO | 001 | Reporte de QA **NO PASA** (H1–H4): regresión de Claude que la revisión interna no vio (F-029). El revisor lo reproduce; se corrige. |
| 2026-11-25 20:18 -0500 | QA | 002 | Entrega `002-para_qa.md`: correcciones de la 001. |
| 2026-11-25 20:51 -0500 | DESARROLLO | 002 | Reporte de QA **PASA** (27 pruebas nuevas de QA). Commit `30328a3` de las rondas 001 y 002. |
| 2026-11-25 22:28 -0500 | QA | 003 | Entrega `003-para_qa.md`: guía de reproducción (artefacto 17). |
| 2026-11-25 23:06 -0500 | DESARROLLO | 003 | Reporte de QA **PASA** (clon limpio y entorno conda nuevo). Commit `660ee4c`. |
| 2026-12-02 17:54 -0500 | QA | 004 | Entrega `004-para_qa.md`: visor de repetición (opción A de la decisión K). |
| 2026-12-02 20:48 -0500 | DESARROLLO | 004 | Reporte de QA **NO PASA** (H1–H5, F-034). El revisor lo reproduce; se corrige. |
| 2026-12-02 21:16 -0500 | QA | 005 | Entrega `005-para_qa.md`: correcciones de la 004. |
| 2026-12-02 21:57 -0500 | DESARROLLO | 005 | Reporte de QA **PASA**; opción A cerrada. Commit `77d0628`. Desde entonces, Desarrollo trabaja sin entrega a QA: registros al día y manual del visor (F-035). La ronda 006 (visor en vivo) queda para la próxima sesión. |
| 2026-12-03 11:45 -0500 | QA | 006 | Entrega `006-para_qa.md`: visor en vivo (opción B de la decisión K). Commit `7ae56b1`, aprobado por el operador; `8ca2eb5` solo anota el commit en la entrega. En la sesión 7, antes de la entrega, Desarrollo hizo el mapa técnico (`08_mapa_tecnico.md`) sin pasar por QA. |
| 2026-12-03 12:32 -0500 | DESARROLLO | 006 | Reporte de QA **PASA** (11 PASA · 0 NO PASA · 0 NO PROBADO; 22 pruebas nuevas, 147 en total; H1 y H2 leves, no bloqueantes). El revisor los reprodujo (`revision_qa006.md`); el operador decidió corregirlos (F-039). |
| 2026-12-03 14:05 -0500 | QA | 007 | Entrega `007-para_qa.md`: corrección de H1, H2 y O1 (fuente en vivo un tick por delante). Commit `596ce0f`, aprobado por el operador; `c22959a` solo anota el commit en la entrega. Revisión interna previa: `revision_r007.md`. |
| 2026-12-03 15:02 -0500 | DESARROLLO | 007 | Reporte de QA **PASA** (9 PASA · 0 NO PASA · 0 NO PROBADO; 0 hallazgos nuevos; 10 pruebas nuevas, 157 en total). **Opción B cerrada.** |
| 2026-12-03 21:12 -0500 | QA | 008 | Entrega `008-para_qa.md`: visor pygame (F3 de la decisión K). Commit `30e92d2`, aprobado por el operador. Revisión interna previa: `revision_pygame.md`. |
| 2026-12-03 22:25 -0500 | DESARROLLO | 008 | Reporte de QA **PASA** (12 PASA · 0 NO PASA · 0 NO PROBADO; 18 pruebas nuevas, 175 en total; H1 cosmético: el marcador de avance con 0 cuadros). El revisor lo reprodujo y midió que el visor Tk hacía lo mismo (`revision_qa008.md`); el operador decidió corregirlo en los dos visores (P-7, ronda 009). |
| 2026-12-03 23:56 -0500 | QA | 009 | Entrega `009-para_qa.md`: corrección de H1 de la 008 en los dos visores (P-7). Commit `c238910`, aprobado por el operador (incluye quitar el `.pyc` versionado). Revisión interna previa: `revision_p7.md`. |
| 2026-12-04 08:54 -0500 | DESARROLLO | 009 | Reporte de QA **PASA** (8 PASA · 0 NO PASA · 0 NO PROBADO; 0 hallazgos; 16 pruebas nuevas, 191 en total; ventanas visibles). La orquestadora lo reprodujo (191 passed). **F3 cerrado.** |
| 2026-12-05 08:47 -0500 | QA | 010 | Entrega `010-para_qa.md`: artefacto 16 (NetLogo). Commit `50f03b7`, aprobado por el operador. Revisión interna previa: `revision_netlogo.md` (NO PASA) y `revision_netlogo2.md` (PASA). El operador cambió el turno entre las 08:47 y las 08:51 (hora exacta no anotada). |
| 2026-12-05 10:31 -0500 | DESARROLLO | 010 | Reporte de QA **PASA** (11 PASA · 0 NO PASA · 0 NO PROBADO; 30 pruebas nuevas, 221 en total; H1–H4 no bloqueantes). La hora es la del reporte; Claude comprobó las huellas del sobre `S-010-QA-R` a las 10:38. El revisor reproduce H1–H4. |
| 2026-12-05 16:10 -0500 | QA | 011 | Entrega `011-para_qa.md`: corrección de H1–H4 del reporte 010 (R11-1 a R11-6). Commit `2285e82`, aprobado por el operador. Revisión interna previa: `revision_r011.md` (código PASA). La hora es la de la señal de uso de Gemini al empezar (bitácora); el operador cambió el turno antes, hora exacta no anotada. |
| 2026-12-05 17:03 -0500 | DESARROLLO | 011 | Reporte de QA **PASA** (8 PASA · 0 NO PASA · 0 NO PROBADO; 0 hallazgos; 26 pruebas nuevas, 247 en total). Claude comprobó las huellas del sobre `S-011-QA-R` a las 17:15 y reprodujo las 247 pruebas de QA (17:18). **Artefacto 16 cerrado.** |
