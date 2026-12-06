# Cronograma del bloque H: ponerse al día con la deuda técnica

**Versión 0, aprobada por el operador (2026-12-05 21:31 -0500, "Si, quita festivos").** Escrita a las 21:24 y ajustada a los
festivos antes de aprobarla. Queda congelada como **línea base** en el commit que la incluya. Un cambio de plan no la sobrescribe: se agrega una versión nueva con su fecha
y su motivo (sección 6).

Origen: bloque H de `PLAN-MEJORAS.md` (H2: la estrategia es formalizar con estado del arte, vigilancia tecnológica y
reporte técnico; compuerta fijada por el operador el 2026-12-05). Ritmo declarado por el operador: **10 sesiones de 30
minutos por semana**.

## 1. Supuestos del cálculo (declarados, no medidos)

| # | Supuesto | De dónde sale |
|---|---|---|
| S1 | 10 sesiones por semana = 2 por día hábil, de lunes a viernes | Ritmo del operador; el reparto por días lo eligió Claude |
| S2 | 1 sesión por tema del mapa; las librerías, 3 por sesión | Suposición de Claude, a corregir con lo medido en el bloque 1 |
| S3 | Cada bloque suma 4 sesiones fijas: protocolo de búsqueda (1), síntesis (2) y quiz del bloque (1) | Suposición de Claude |
| S4 | Días sin sesiones: 8, 24, 25 y 31 de diciembre de 2026, 1 y 11 de enero de 2027 (festivos de Colombia más el 24 y el 31). Vacaciones no descontadas | El operador pidió quitar festivos; que sean los de Colombia es suposición de Claude (el proyecto usa la hora -0500) |
| S5 | Inicio el lunes 2026-12-07 | Primer día hábil después de esta versión |
| S6 | El mapa técnico es del commit `cc92c26` y no tiene NetLogo; el bloque 4 suma 8 temas nuevos (NL-1 a NL-8), que se agregan al mapa en la preparación | Artefacto 16 y ronda D-001 |

## 2. Reparto de los temas del mapa entre los bloques (propuesta de Claude)

| Bloque | Destraba | Temas del mapa | Temas | Sesiones |
|---|---|---|---|---|
| 1. Deneubourg y la feromona | B5 | Dom-1 a Dom-9, Dom-12, Dom-13, Dom-14, Dom-16, Ing-12, Est-9, Est-10, Deu-9 | 17 | 17 + 4 = 21 |
| 2. El protocolo | B1, B2 | Ing-6, Ing-7, Ing-8, Ing-9, Ing-23, Deu-5, Deu-6, Deu-7; librerías Lib-17, Lib-25 | 10 | 8 + 1 + 4 = 13 |
| 3. El agente y la madre | B3 | Dom-10, Dom-11, Dom-15, Dom-17 a Dom-22, Ing-4, Ing-5, Ing-13, Ing-22, Deu-8, Deu-12, Deu-13; librería Lib-18 | 17 | 16 + 1 + 4 = 21 |
| 4. D-001, NetLogo y la visualización | B-028 | Ing-14 a Ing-18, Ing-24; librerías Lib-4, Lib-10, Lib-15; temas nuevos NL-1 a NL-8 | 9 + 8 | 14 + 1 + 4 = 19 |
| 5. El método | Leer los informes sin fe | Ing-1, Ing-2, Ing-3, Ing-10, Ing-11, Ing-19, Ing-20, Ing-21, Est-1 a Est-8, Her-1 a Her-7, Deu-1 a Deu-4, Deu-10, Deu-11; librerías Lib-1 a Lib-3, Lib-5 a Lib-9, Lib-11 a Lib-14, Lib-16, Lib-19 a Lib-24, Lib-26 a Lib-31 | 54 | 29 + 9 + 4 = 42 |
| **Total** | | | **107 + 8** | **116** (+ 2 de preparación) |

Temas nuevos del bloque 4 (a agregar al mapa): NL-1 NetLogo como mundo del gemelo; NL-2 extensión `py`; NL-3
BehaviorSpace sin ventana; NL-4 adaptador `puente.py`; NL-5 paridad idéntica con el gemelo; NL-6 mutantes de paridad;
NL-7 tope de aviso de 10 ms por tick; NL-8 método de diseño D-001 (propuestas a ciegas y huellas sha256).

## 3. Diagrama de Gantt (plan, versión 0)

```mermaid
gantt
    title Bloque H: ponerse al día (plan v0, 10 sesiones por semana)
    dateFormat YYYY-MM-DD
    axisFormat %d %b
    excludes weekends, 2026-12-08, 2026-12-24, 2026-12-25, 2026-12-31, 2027-01-01, 2027-01-11
    section Preparación
    T0 ESTUDIO.md, cronograma y temas NL     :t0, 2026-12-07, 1d
    section Bloques
    B1 Deneubourg y la feromona (21 s)        :b1, 2026-12-09, 11d
    B2 El protocolo (13 s)                    :b2, 2026-12-28, 7d
    B3 El agente y la madre (21 s)            :b3, 2027-01-08, 11d
    B4 D-001, NetLogo y visualización (19 s)  :b4, 2027-01-26, 10d
    B5 El método (42 s)                       :b5, 2027-02-09, 21d
    section Hitos
    Compuerta cumplida: se abre el hardware   :milestone, m1, 2027-03-09, 0d
    section Vigilancia tecnológica
    Boletín 1                                 :milestone, v1, 2027-01-04, 0d
    Boletín 2                                 :milestone, v2, 2027-02-01, 0d
    Boletín 3                                 :milestone, v3, 2027-03-01, 0d
```

## 4. Plan contra real (se llena al cerrar cada tarea)

| Tarea | Inicio plan | Fin plan | Sesiones plan | Inicio real | Fin real | Sesiones reales | Evidencia | Estado |
|---|---|---|---|---|---|---|---|---|
| T0 Preparación | 2026-12-07 | 2026-12-07 | 2 | 2026-12-05 | 2026-12-05 | 0 del operador (la hizo Claude) | `ESTUDIO.md`; mapa técnico, sección 8.1 (NL-1 a NL-8) | PASA (hecha) |
| B1 Deneubourg y la feromona | 2026-12-09 | 2026-12-23 | 21 | | | | | NO PROBADO |
| B2 El protocolo | 2026-12-28 | 2027-01-07 | 13 | | | | | NO PROBADO |
| B3 El agente y la madre | 2027-01-08 | 2027-01-25 | 21 | | | | | NO PROBADO |
| B4 D-001, NetLogo y visualización | 2027-01-26 | 2027-02-08 | 19 | | | | | NO PROBADO |
| B5 El método | 2027-02-09 | 2027-03-09 | 42 | | | | | NO PROBADO |

Un bloque pasa a **PASA** solo si cumple la compuerta (H2): quiz de Gemini ≥ 80 %, sus temas del mapa en Sí o A medias
y su síntesis con referencias comprobadas por el revisor. La columna "Evidencia" enlaza el registro de `ESTUDIO.md`, el
quiz y el commit de la síntesis.

## 5. Indicadores (los únicos dos)

| Indicador | Línea base (2026-12-05) | Ahora |
|---|---|---|
| Bloques que cumplen la compuerta | 0 de 5 | 0 de 5 |
| Temas del mapa en Sí o A medias | 0 de 107 (más 8 temas NL sin marcar) | 0 de 107; los 8 temas NL, agregados en T0, sin marcar |

## 6. Versiones del plan

| Versión | Fecha | Qué cambió y por qué |
|---|---|---|
| 0 | 2026-12-05 21:24 -0500 | Primera versión, a partir del ritmo de 10 sesiones por semana; sin festivos (S4) a pedido del operador. Aprobada (2026-12-05 21:31 -0500). Compuerta prevista: 2027-03-09. |

Corte semanal (con el Kaizen): cada viernes se comparan plan y real; si el atraso supera una semana, se propone una
versión nueva con su motivo.
