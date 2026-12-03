# Estado del relevo

TURNO: DESARROLLO
RONDA: 005

<!-- Solo el operador cambia este archivo. Valores de TURNO: DESARROLLO | QA | OPERADOR. -->

## Historial de turnos

Las filas desde el 2026-11-25 14:52 las reconstruyó Claude el 2026-12-02 a pedido del operador, que no había llenado el
historial al cambiar el turno. La hora es la de la entrega o del reporte de cada ronda (`rondas/`), no la hora exacta del
cambio de turno. `TURNO` y `RONDA` no se tocaron.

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
