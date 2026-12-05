# .handoff/diseno/ — rondas de diseño (borrador para el piloto D-001)

**Estado: BORRADOR.** Bloque G de `PLAN-MEJORAS.md` (G1–G5, decisión L de `DECISIONES-PRUEBA.md`), aprobado por el
operador el 2026-12-04 14:47 -0500 para **probarlo en un piloto**, la ronda D-001 (NetLogo, artefacto 16). Queda fijo
solo con la ADR-005, después de la retrospectiva del piloto. Rigen también `.handoff/ACUERDO.md` (firmado) y
`.handoff/README.md`. El mapa de los pasos, con quién hace cada uno, está en `diagramas/BRUJULA.md` (pasos D1–D8).

## Para qué

Antes de escribir código de algo nuevo, dos IA distintas (Claude y Gemini) proponen un diseño **cada una por su lado**,
se critican con evidencia y entregan al operador **un solo acuerdo** con diagramas que pueda entender. Así se evita
"una sola caverna": que todo el diseño salga de una misma IA sin contraste.

## Papeles

| Quién | Qué hace en una ronda de diseño | Dónde escribe |
|---|---|---|
| Operador | Pone `RONDA: D-NNN`, responde las preguntas, anota las huellas, pega los sobres sin editarlos, cambia el turno y decide | `ESTADO.md` (`TURNO`, `RONDA`, `HUELLA`); respuestas en `01-preguntas.md`; sección "Decisión" de `07-acuerdo.md` |
| Claude (orquestadora) | Escribe las preguntas, su propuesta, su crítica y el acuerdo consolidado; dibuja los diagramas; lleva `PASO` y `TE TOCA HACER` | `diseno/D-NNN/` (sus archivos), `diagramas/`, `ESTADO.md` (`PASO`, `TE TOCA HACER`) |
| revisor (agente) | Revisa los hechos de las dos propuestas y vuelve a comprobar las huellas de `02-*` y `03-*` | — (su informe lo guarda la orquestadora como `06-revision_hechos.md`) |
| Gemini (Antigravity) | Propone a ciegas, critica la propuesta de Claude, revisa el acuerdo | Solo sus archivos en `diseno/D-NNN/` (`03-*`, `04-*`, `07b-*`), y solo en su turno |

Gemini **no decide** y no hace commit. Nadie habla en nombre de otro: si Claude resume lo que dijo Gemini, cita su
archivo y línea.

## Los pasos de una ronda D-NNN

Antes del paso 1, el operador pone `RONDA: D-NNN` en `ESTADO.md`.

| Paso | Quién | Archivo | Termina cuando |
|---|---|---|---|
| 1 | Claude | `01-preguntas.md` (plantilla `plantillas/diseno_preguntas.md`) | El operador responde cada pregunta en el mismo archivo |
| 2 | Claude | `02-propuesta_claude.md` + diagramas en `diagramas/` (nombre `D-NNN_*`; su sha256 listado en `02-*`) | Claude da la huella sha256 de `02-*` en un sobre; el operador la anota en `HUELLA` de `ESTADO.md`, pone `TURNO: QA` y pega el sobre a Gemini |
| 3 | Gemini, **a ciegas** | `03-propuesta_gemini.md` | Gemini escribe su propuesta **sin abrir** `02-*` ni los diagramas de la ronda (`diagramas/*/D-NNN_*`), lo declara en la cabecera, y le da al operador la huella de `03-*`. El operador la anota en `HUELLA` **antes** de que Gemini abra `02-*` |
| 4 | Gemini | `04-critica_gemini.md` (plantilla `diseno_critica.md`) | Primero comprueba la huella de `02-*` contra la del sobre; luego critica y escribe su sobre. El operador pone `TURNO: DESARROLLO` y lo pega a Claude |
| 5 | Claude | `05-critica_claude.md` | Critica la propuesta de Gemini con la misma plantilla |
| 6 | revisor | `06-revision_hechos.md` | Primera línea: huellas de `02-*` y `03-*` (y de los diagramas listados en `02-*`) y si coinciden. Después, cada afirmación de hecho de 02–05: CIERTA / FALSA / SIN COMPROBAR |
| 7 | Claude, luego Gemini | `07-acuerdo.md` (Claude, plantilla `diseno_acuerdo.md`) y `07b-visto_gemini.md` (Gemini) | Claude escribe el acuerdo y da su sobre; el operador pone `TURNO: QA`; Gemini escribe en **su** archivo `07b-*` "de acuerdo" o sus desacuerdos, con evidencia, y da su sobre |
| 8 | Operador | `07-acuerdo.md`, sección "Decisión" | Aprueba, pide cambios o dice "no lo entiendo" (parada válida), y pone `TURNO: DESARROLLO`. Con cambios, se vuelve al paso 7 |

Sin el paso 8 aprobado **no hay código**. Si al implementar el diagrama tiene que cambiar, se consulta antes.

## Huellas: para qué sirve cada una

- **Huella de `02-*` en el sobre a Gemini:** Gemini la compara en el paso 4. Muestra si `02-*` cambió entre el paso 2 y
  el 4.
- **Huellas de `02-*` y `03-*` en `HUELLA` de `ESTADO.md`:** el revisor las vuelve a calcular en el paso 6. Muestran si
  `02-*` cambió entre el paso 2 y el 6 (incluido el 5, cuando Claude ya leyó `03-*`), o si `03-*` cambió después de
  anotarla. Lo que cambie después del paso 6 no lo comprueba nadie. La huella de
  `03-*` **no** prueba que Gemini escribió a ciegas: `02-*` ya está en disco desde el paso 2. Eso depende de su
  declaración ("Escrita a ciegas: sí / no"; decisión L2 de `DECISIONES-PRUEBA.md`).
- **Diagramas de Claude:** `02-*` lista el sha256 de cada diagrama suyo de la ronda; así la huella de `02-*` también los
  cubre y el revisor los recalcula en el paso 6.
- Formato del campo: `HUELLA: D-NNN 02=<sha256> 03=<sha256>`.
- Huella en Windows: `certutil -hashfile <archivo> SHA256`; en Git Bash: `sha256sum <archivo>`.

## Sobres cerrados (acuerdo 4.10)

Cada vez que una IA le pasa el trabajo a la otra, **quien envía** escribe un sobre: un texto plano y completo que el
operador copia y pega **sin editar**. El sobre no cuenta el contenido: apunta a archivos.

```
SOBRE S-D001-03 · de Claude para Gemini · 2026-12-04 HH:MM -0500 (del reloj)
Ronda D-001, paso 3 (propuesta a ciegas).
Lee: .handoff/diseno/D-001/01-preguntas.md (huella sha256 abcd1234…)
No abras: .handoff/diseno/D-001/02-propuesta_claude.md ni diagramas/*/D-001_* hasta que el operador anote tu huella.
Escribe: .handoff/diseno/D-001/03-propuesta_gemini.md.
Terminas cuando: el archivo tenga las secciones de la plantilla y le des al operador su huella sha256.
Huella de 02-propuesta_claude.md, para que la compruebes en el paso 4: <sha256 completo>
```

- El identificador es `S-<ronda sin guion>-<paso>`.
- Quien responde empieza su archivo con la línea `Respuesta a S-<id>` y, en la segunda, parte, hora del reloj, versión
  leída y huella comprobada. Los archivos que no responden a un sobre (`01-*`, `02-*`) empiezan con
  `Ronda D-NNN, paso N` en lugar de `Respuesta a S-<id>`. `04-*` empieza con `Respuesta a S-DNNN-03`: el sobre del
  paso 3 cubre los pasos 3 y 4 (como en `plantillas/diseno_critica.md`).
- La huella se calcula al escribir el sobre. Si el archivo cambia antes de enviarlo, se rehace el sobre.
- La verdad está en los archivos. Lo que se dice en el chat de una IA y no está en un archivo no cuenta.

## Turno

Se usa el mismo `ESTADO.md`:

- `RONDA: D-NNN`.
- `TURNO`: `DESARROLLO` (Claude o el revisor), `QA` (Gemini, que aquí es par de diseño) u `OPERADOR`.
- `TURNO`, `RONDA` y `HUELLA` los escribe solo el operador.
- `PASO` y `TE TOCA HACER` los escribe Claude en su turno. Cuando Gemini termina un paso, lo dice en su archivo y al
  operador, y Claude lo pasa a `ESTADO.md` al recibir el turno.

Una sola ronda abierta a la vez: mientras D-NNN esté abierta no hay ronda de QA (G5).

## Reglas de convivencia (G5)

- Se critica la propuesta, no al autor, y cada crítica trae su evidencia (archivo:línea, documentación, medición).
- La última palabra técnica la tienen los datos, medidos por el revisor; la última palabra del proyecto, el operador.
- Si las dos IA no se ponen de acuerdo, el acuerdo lo dice en una tabla "desacuerdo → opción A / opción B →
  recomendación", y decide el operador (puerta 4 de G4).
