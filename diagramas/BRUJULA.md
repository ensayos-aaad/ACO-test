# Brújula: quién hace qué en cada paso

El mapa del proceso que firmamos en `.handoff/ACUERDO.md` (v0.2). Lo pidió el operador el 2026-12-04 para orientarse:
dice en qué paso vamos y a quién le toca. **Se pone al día cada vez que el proceso o el "ESTÁS AQUÍ" cambian.**

![Brújula](png/brujula_flujo_partes.png)

- Fuente: [`drawio/brujula_flujo_partes.drawio`](drawio/brujula_flujo_partes.drawio). Se abre con draw.io de escritorio o
  con la extensión de VS Code.
- Respaldo en PlantUML: [`respaldo/brujula_flujo_partes.puml`](respaldo/brujula_flujo_partes.puml), con su
  [PNG](respaldo/brujula_flujo_partes.png).
- Respaldo en Mermaid: abajo. GitHub lo dibuja solo.
- Versión 2 (15:42): con las 6 correcciones de Gemini (`S-BRUJULA-01-R`): la huella de 03 se anota antes de D4, los turnos
  y sobres de D7 y de la vuelta de QA, quién hace el commit, los cambios de RONDA, D5 y D6 separados y las frases de
  «para», «estado» y «retomemos».
- Versión 3 (16:15): visto de Gemini en `07b` (N2) y sha256 de los diagramas en `02` (N11), de
  `gemelo/docs/informes/revision_bloque_G2.md`. Gemini la dio conforme (`Respuesta a S-BRUJULA-03`, 2026-12-04 19:06,
  9/9 huellas), con 3 diferencias menores corregidas a las 19:30: el Mermaid de D2, la hora de esta lista y el sobre
  de `04-*` en `.handoff/diseno/README.md`.

## Estás aquí (2026-12-04 19:51 -0500; el recuadro rojo del diagrama lo resume)

1. ✅ El acuerdo 0.2 está firmado por las tres partes (`.handoff/acuerdo/FIRMAS.md`).
2. ✅ Pasos 0.6 del acuerdo: (a) `.handoff/README.md`, (b) `GEMINI.md` y `aco-test-qa.md`, (c) `CLAUDE.md` importa el
   acuerdo.
3. ✅ Estructura del bloque G: tres pasadas del revisor (la última, NO PASA leve) y sus correcciones (secciones
   "Corrección" de `gemelo/docs/informes/revision_bloque_G.md`, `revision_bloque_G2.md` y `revision_bloque_G3.md`).
4. ✅ Commit `f264cbd` y push (18:58). Gemini conforme con la brújula v3 (19:06; 3 diferencias menores corregidas).
5. ✅ Commit `4957753` y push (Gemini conforme con la v3; B-026 y B-027). `RONDA: D-001` puesta por el operador.
6. ✅ D-001, paso D1: 5 preguntas en `.handoff/diseno/D-001/01-preguntas.md`, respondidas (19:39).
7. ✅ D-001, paso D2 (19:51): `02-propuesta_claude.md`, 3 diagramas `D-001_*` y el sondeo con NetLogo real.
8. ✅ D-001, pasos D3 y D4 (Gemini, 20:05–20:07): `03-propuesta_gemini.md` y `04-critica_gemini.md`.
9. ✅ D-001, pasos D5, D6 y D7 (20:10–20:23): `05-critica_claude.md`, `06-revision_hechos.md` (revisor) y `07-acuerdo.md`.
10. ✅ D-001, visto de Gemini (20:33, `07b`: de acuerdo; retira `hex`). D8: «no lo entiendo» (21:03) → explicación en el
    chat, parte por parte → **aprobado** (2026-12-04 21:19; la comprensión queda como deuda técnica del operador, a retomar al terminar).
11. ⏳ **ESTÁS AQUÍ: D-001 aprobado.** Sigue: commit de la ronda (si el operador lo aprueba), criterios en
    `ARTEFACTOS.md` antes del código, código y pruebas.

## Respaldo en Mermaid

```mermaid
flowchart TD
  classDef op fill:#fff2cc,stroke:#d6b656
  classDef cl fill:#dae8fc,stroke:#6c8ebf
  classDef rv fill:#e1d5e7,stroke:#9673a6
  classDef ge fill:#d5e8d4,stroke:#82b366
  classDef de fill:#ffe6cc,stroke:#d79b00

  ini([Operador: «retomemos» a la IA de turno]):::op --> res[IA de turno: resumen de 5 líneas]:::cl
  res --> q0{Operador: ¿algo nuevo o<br/>cambio de arquitectura?}:::de
  q0 -- sí --> o0[Operador: RONDA D-NNN]:::op
  q0 -- no --> i1
  o0 --> d1[Claude: D1 preguntas de diseño]:::cl
  d1 --> o1[Operador: responde cada pregunta]:::op
  o1 --> d2[Claude: D2 propuesta + diagramas (02 lista sus sha256) + huella]:::cl
  d2 -. sobre .-> o2[Operador: anota HUELLA de 02 · TURNO: QA]:::op
  o2 -. sobre .-> d3[Gemini: D3 propuesta A CIEGAS · huella de 03]:::ge
  d3 -- huella de 03 --> o2b[Operador: anota HUELLA de 03<br/>antes de que Gemini abra 02]:::op
  o2b --> d4[Gemini: D4 comprueba huella de 02 · crítica]:::ge
  d4 -. sobre .-> o3[Operador: TURNO: DESARROLLO]:::op
  o3 -. sobre .-> d5[Claude: D5 crítica]:::cl
  d5 --> d6[revisor: D6 hechos y huellas de 02 y 03]:::rv
  d6 --> d7[Claude: D7 acuerdo consolidado]:::cl
  d7 -. sobre .-> o6[Operador: TURNO: QA]:::op
  o6 -. sobre .-> d7g[Gemini: visto en su archivo 07b]:::ge
  d7g -. sobre .-> q8{Operador: D8 ¿apruebas<br/>diagramas y criterios?}:::de
  q8 -- cambios o «no lo entiendo» · TURNO: DESARROLLO --> d7
  q8 -- sí · TURNO: DESARROLLO --> i1[Claude: criterios ANTES del código → código y pruebas]:::cl
  i1 --> qr{¿El revisor da PASA?}:::de
  qr -- no --> i1
  qr -- sí --> i2[Claude: entrega NNN-para_qa · sobre · lista + revisar_privado]:::cl
  i2 --> q9{Operador: ¿apruebas el commit?}:::de
  q9 -- no --> i1
  q9 -- sí --> cm[Claude: hace el commit aprobado]:::cl
  cm --> o4[Operador: RONDA NNN · TURNO: QA]:::op
  o4 -. sobre .-> qa[Gemini: ronda de QA en copia · sobre]:::ge
  qa -. sobre .-> o5[Operador: TURNO: DESARROLLO]:::op
  o5 -. sobre .-> rv[revisor reproduce · Claude propone corregir o anotar]:::rv
  rv --> q10{Operador: ¿se corrige algo?}:::de
  q10 -- sí: ronda nueva NNN+1 --> i1
  q10 -- no: PASA --> ci[Claude: cierre, registros, Kaizen]:::cl
  ci --> fin([Operador: aprueba el commit; Claude lo hace]):::op
```

## Cómo se actualiza

1. Se edita `drawio/brujula_flujo_partes.drawio` (el recuadro rojo "ESTÁS AQUÍ" y lo que cambie del proceso).
2. Se pone al día la lista "Estás aquí" de esta página y, si cambia el proceso, el PlantUML y el Mermaid.
3. Desde la raíz: `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -I -X utf8 diagramas/exportar.py`.
4. `--comprobar` debe dar 0 antes del commit.
