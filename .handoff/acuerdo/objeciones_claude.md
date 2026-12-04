Respuesta a S-ACUERDO-01
Parte: Claude (Claude Code, Opus 5.5) · 2026-12-04 15:21 -0500 (del reloj: `date`)
Versión leída: 0.1 · huella sha256 de `.handoff/ACUERDO.md`: `72c317abaeeaf8d2eecb52722f05e8489ae13685872b45722af32e6f5c2bae7d`

**Aviso de imparcialidad:** redacté la versión 0.1 y escribo estas objeciones **después** de leer las de Gemini
(`objeciones_gemini.md`, huella `8e703dac…752ca`, comprobada a las 15:20). Las que coinciden con las suyas no las
repito; las cuento como aceptadas en `cambios_v0.2.md`.

| # | Sección | Tipo | Qué dice hoy | Qué propongo | Por qué (evidencia) |
|---|---|---|---|---|---|
| C1 | 2.1 | falta algo | No pone límite de tamaño al acuerdo | El acuerdo no pasa de 20 000 bytes, para que quepa en el tope de 24 000 bytes de Antigravity si algún día se importa, y para no cargar de más el contexto de Claude, que lo importará en cada sesión | `C:\Users\Usuario\.gemini\antigravity\builtin\skills\agy-customizations\docs\rules.md` ("Per-File Limit (24 KB / 24,000 bytes)"), leído por Claude a las 15:20; `wc -c .handoff/ACUERDO.md` = 16 444 |
| C2 | 2.1 | objeción | `GEMINI.md` "importa" o enlaza el acuerdo; no lo decide | `GEMINI.md` **pide leer** el acuerdo al empezar, sin importarlo: con el tope por archivo, un acuerdo que crezca se truncaría por líneas sin aviso. `CLAUDE.md` sí lo importa (sin tope documentado para Claude) | Misma fuente que C1 ("truncated on line boundaries when over the cap") |
| C3 | 5 y 4.7 | objeción | `revisar_privado.py` aparece como el control de privacidad antes del commit | Decir que es **una red, no una garantía**: el revisor encontró falsos negativos (`DB_PASSWORD=`, JSON, PGP, `Bearer`, nombres con tilde, archivos sin versionar). Además del escáner, quien prepara el commit mira la lista de archivos | `gemelo/docs/informes/revision_bloque_G.md`, H3 |
| C4 | 4.10 y 3 | falta algo | La huella de una propuesta la comprueba solo quien la recibe | En las rondas de diseño, el revisor vuelve a comprobar las huellas de `02-*` y `03-*` en el paso 6 contra `HUELLA` de `ESTADO.md`: la comprobación de Gemini en el paso 4 es anterior a que Claude lea `03-*` | `revision_bloque_G.md`, H1 |
| C5 | 0 | falta algo | No dice cuándo se calcula la huella de un sobre | La huella se calcula **en el momento de escribir el sobre**, y quien la recibe la comprueba antes de leer. Si el archivo cambia antes de enviarse, se rehace el sobre | El 2026-12-04 Claude cambió `ACUERDO.md` dos veces después de dar un sobre (huellas `596e5b96…`, `b9f256c9…`, `72c317ab…`); el operador tuvo que esperar un sobre nuevo cada vez |
| C6 | 1 y 3 | objeción | No dice quién decide qué hacer con un hallazgo de QA | Decide **el operador**, con la propuesta de Claude (corregir o anotar). `.handoff/README.md` (paso 6) dice que decide Desarrollo; se ajusta tras las firmas | `revision_bloque_G.md`, H8; F-039 ("el operador decidió corregirlos") |
| C7 | 4 | falta algo | No dice qué pasa si una IA descubre que su archivo de reglas propio choca con el acuerdo | Se detiene, lo dice al operador con las dos citas y sigue el acuerdo solo si el operador lo confirma | Hoy `aco-test-qa.md` (regla 1) prohíbe actuar fuera de `TURNO: QA`, y Gemini actuó con la autorización del operador del sobre: funcionó porque Gemini avisó. Conviene que sea regla |

### Lo que me toca, dicho con mis palabras

1. Diseño e implemento solo en mi turno y con lo aprobado; llevo los registros y escribo entregas, sobres y versiones consolidadas.
2. Antes de entregar, el revisor verifica; lo que diga QA es dato que el revisor reproduce, no orden.
3. Escribo `PASO` y `TE TOCA HACER` en mi turno, y paso a `ESTADO.md` lo que Gemini diga en su archivo.
4. No decido por el operador, no hago commit ni instalo nada sin su aprobación, y no escribo los archivos de Gemini.
5. Respondo las frases de la sección 5 con mis comandos; si no puedo, lo digo y doy la alternativa.

### Frases de la sección 5 que no puedo cumplir y alternativa

- **"ver capacidad"**: no puedo medir el uso del plan. Alternativa: "mira `/usage` y escríbeme `uso N`"; para medirlo
  solo, B-016 de `BAUL.md` (cambia la configuración de Claude Code: decide el operador).

### Herramientas mías para el inventario

Las de la sección 7 v0.1 ya son las mías. Agrego la herramienta Bash de Claude Code (Git Bash, con `date` y
`sha256sum`) y la de PowerShell, ambas de Claude Code (sin versión propia; comprobadas por uso el 2026-12-04).

### Mis archivos de contexto

`CLAUDE.md` en la raíz (versionado), que importa `@PROMPT-ZERO.md` (línea 3); los roles de mis agentes en
`.claude/agents/*.md` (versionados); y mi memoria fuera del repositorio
(`C:\Users\Usuario\.claude\projects\d--experimento-ACO-test\memory\`, 3 notas: Python de Anaconda, respuestas
ejecutivas, asociación libre). **Esa memoria tiene el mismo problema que señalé para Gemini:** no está versionada. Su
contenido ya está en `CLAUDE.md` (reglas y "Lecciones vigentes"); propongo dejarlo dicho en 2.1.
