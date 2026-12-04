# Tercera revisión del bloque G (estructura del método de diseño)

Revisor, 2026-12-04, de 18:46 a 18:51 -0500 (hora del reloj). Guardado por la orquestadora, tal como llegó (resumido
solo en el formato). No modificó nada: `git status --short` dio las mismas 23 entradas al empezar y al terminar; pruebas
fuera del repositorio. `sha256sum .handoff/ACUERDO.md` = `0b6de82085ec…16edd575b`, igual en las 3 filas de `FIRMAS.md`.
Revisiones anteriores: `revision_bloque_G.md` y `revision_bloque_G2.md`.

## Veredicto por punto

| # | Punto | Veredicto |
|---|---|---|
| 1 | N1–N12 y H14 | N2, N3, N5–N8, N11, N12: **PASA**. N1: **PASA** (la frase falsa ya no está), pero la de al lado afirma de más (P1). N4: **PASA** en las muestras pedidas, con falsos negativos nuevos sin declarar (P2). N9: **PASA** salvo la cifra (P8). N10: **PASA** salvo P4. H14: **PASA** (6 filas comprobadas), con una afirmación sin fuente (P9) |
| 2 | Coherencia entre documentos | **NO PASA**, leve (P1, P4–P7) |
| 3 | `revisar_privado.py` | 39 passed; `--todo` 608 (131 binarios), 0, rc 0; escenario N3 **PASA**; ñ y espacios, renombrados, carpeta, subcarpeta, borrado del disco tras `git add`: **PASA**. Como red de seguridad: **NO PASA** leve (P2, P3) |
| 4 | `exportar.py` | **PASA** (huérfano en `respaldo/` → rc 1; la brújula normal «al día»; real rc 0; stderr legible sin `-X utf8`) |
| 5 | `CLAUDE.md` | Cifras **PASA** (39, 608, 0, rc 0, «ESTÁS AQUÍ» 16:15, `8af460a` = HEAD). P9 leve; P10 observación |
| 6 | `BAUL.md` (N9) | B-019 y B-022 **PASA**; B-015: son 12, no «unos 11» (P8) |
| 7 | Privacidad (34 archivos) | **PASA** (solo `noreply@anthropic.com`, `git@github.com` y un `ghp_` sin valor en la prueba); 12 archivos nuevos con rutas `C:\Users\…` (B-015) |

**Global: NO PASA, leve.** Nada bloquea por código; sin regresiones en N3. Pesan P1 (otra afirmación de más sobre lo
que prueba una huella, como N1) y P2 (falsos negativos sin declarar). El resto es texto.

## Hallazgos

**P1 (media-leve, F-028).** `.handoff/diseno/README.md:47-49`: las huellas «muestran si `02-*` cambió después de que
Claude leyó `03-*` (pasos 5 a 7)», pero solo se recalculan en el paso 6; un cambio en el 7 no lo ve nadie. Parientes:
`MANUAL-OPERADOR.md:57` («así se ve si alguien retocó su propuesta», sin límite) y L2 en `DECISIONES-PRUEBA.md:156`
(«La huella impide…»: detecta, y solo hasta el paso 6). Redacción: README «Muestran si `02-*` cambió entre el paso 2 y
el 6 (incluido el 5, cuando Claude ya leyó `03-*`), o si `03-*` cambió después de anotarla. Lo que cambie después del
paso 6 no lo comprueba nadie.»; manual «…en el paso 6: así se ve si alguien retocó su propuesta antes de ese paso.»;
L2 «La huella permite detectar, hasta el paso 6, si Claude retocó su propuesta tras leer la de Gemini.»

**P2 (media-leve).** Falsos negativos no declarados (todos dan 0): a) valor sin comillas con comentario detrás
(`X=valor # nota`; el `\s*$` de la línea 65); b) valor que empieza con `$` (se toma por variable); c) dígitos seguidos
de hasta 4 letras (se toman por número con unidad); d) frase en minúscula con guiones bajos (declarada como exclusión,
no como punto ciego); e) comilla simple dentro del valor. Falsos positivos nuevos por los valores con espacios: prosa
entre comillas detrás de esas palabras (citadas aquí con comillas angulares para que el escáner no marque este
informe: `La contraseña: «no se guarda…»`, `token = «siguiente token…»`, `raise ValueError(«token: '…'»)`) y
`secret_sauce: receta`. Hoy: 0 en 608 archivos. Redacción para el docstring:
«Tampoco ve: valores sin comillas con un comentario detrás (`X=valor # nota`), valores que empiezan con `$` (se toman
por variables), dígitos seguidos de hasta 4 letras (se toman por número con unidad), frases en minúscula unidas por
guion bajo ni valores con una comilla dentro. Marca de más: prosa entre comillas detrás de esas palabras.» Más una
prueba positiva para a).

**P3 (leve).** `--diff-filter=ACMR` deja fuera los borrados: un commit de solo borrados da 0 revisados, aviso y rc 1;
con borrados y otros cambios, revisados < lista. Choca con `MANUAL-OPERADOR.md:73-74` y con `ACUERDO.md` 4.7 (aviso al
operador, 4.11). Redacción: «Los borrados no se cuentan: revisados = lista menos los borrados. Un commit de solo
borrados da el aviso y rc 1, y eso es lo esperable.»

**P4 (leve).** `plantillas/diseno_critica.md:1` pide «Respuesta a S-DNNN-04», pero no hay sobre del paso 3 al 4 (la
brújula dice «sigue»; S-D001-03 ya trae la huella para el paso 4). `diseno/README.md:73-74` dice que `01-*` empieza con
«Ronda D-NNN, paso N» y `plantillas/diseno_preguntas.md:1` no lo hace. Redacción: «`04-*` empieza con
`Respuesta a S-DNNN-03` (el sobre del paso 3 cubre el 3 y el 4)»; `diseno_preguntas.md:1` → «Ronda D-NNN, paso 1».

**P5 (leve).** `prompt_gemini_diseno.md:23-25` («solo» en `diseno/D-NNN/», «ni nada más del repositorio») contradice
las líneas 50-51 y `ACUERDO.md` §3 (bitácora en su turno). Redacción: «…ni nada más del repositorio, salvo una línea en
`.handoff/BITACORA-SESION.md` cuando recibas `uso N` en tu turno.»

**P6 (leve).** `diagramas/README.md:19-20` dice huérfanos solo «en `png/`». Redacción: «…o si en `png/` o `respaldo/`
hay un PNG **HUÉRFANO**, sin su `.drawio` o `.puml`.»

**P7 (leve).** `BRUJULA.md:13` sigue en «Versión 2 (15:42)» y `CLAUDE.md:179-180` dice que Gemini dio conforme la v2;
después cambió el flujo (N2: `07b`; N11: sha256 de los diagramas en D2). Redacción: «Versión 3 (16:15): visto de Gemini
en `07b` (N2) y sha256 de los diagramas en `02` (N11), de `revision_bloque_G2.md`. Gemini no la ha revisado.»

**P8 (leve).** B-015: son 12 archivos nuevos con `C:/Users/` o `C:\Users\` (`.handoff/ACUERDO.md`,
`.handoff/acuerdo/objeciones_claude.md`, `objeciones_gemini.md`, `BAUL.md`, `MANUAL-OPERADOR.md`, `diagramas/BRUJULA.md`,
`diagramas/README.md`, `diagramas/exportar.py`, `revision_bloque_G.md`, `revision_bloque_G2.md`,
`herramientas/revisar_privado.py`, `herramientas/test_revisar_privado.py`); los modificados ya las tenían en HEAD.
Redacción: «sumará 12 archivos nuevos (contados el 2026-12-04 18:49)».

**P9 (leve, F-028).** `CLAUDE.md:195` «El límite de uso (100 %) cortó la sesión» sin fuente (la bitácora está vacía; la
tabla no lo cubre). En el historial de las 18:45, «con el resumen de 5 líneas» queda NO PROBADO para el revisor.

**P10 (observación).** «Dónde quedamos» de `CLAUDE.md` mezcla lo nuevo con lo viejo: rondas «000–005», «366 del gemelo
+ 7», B «falta entregarlo como ronda 006».

## Evidencia principal

- `pytest herramientas`: 39 passed. `--todo`: 608 (581 versionados + 27 sin versionar), 0, rc 0.
- N3 en un repositorio temporal: `conf.yaml:1: asignación de secreto: api_key: …`, rc 1. Nombres con ñ, `git mv`,
  renombrado limpio (1 revisado, 0), borrado del disco tras `git add` (se lee del índice), solo un borrado (0, aviso,
  rc 1: P3).
- PNG de la brújula mirado: «ESTÁS AQUÍ (2026-12-04 16:15) … tercera pasada del revisor»; D2 «02 lista sus sha256»; D7
  «Visto en su archivo 07b»; Mermaid y PlantUML iguales.
- B-019: serial en `referencia/simulaciones/ejemplo3` a `ejemplo6`, no en `simuladores/netlogo/aspiradora/`.

## Lo que no se pudo comprobar

El reintento de draw.io; PlantUML sin Graphviz; el 100 % de uso, el corte de la sesión y el resumen de 5 líneas de las
18:44; las aprobaciones del operador; si Gemini acepta los cambios de la brújula después de su v2; las pruebas del
gemelo, del oráculo y de QA (sin cambios en `gemelo/` salvo informes ni en `oraculo/`); si los falsos negativos de P2
son regresión (`herramientas/` no está versionado).

## Corrección (la orquestadora)

2026-12-04, desde las 18:53 -0500, con la redacción del revisor. **Sin cuarta pasada** (todo leve; lo decide el
operador al aprobar o no el commit). `.handoff/ACUERDO.md` no se tocó.

| Hallazgo | Qué se hizo | Dónde |
|---|---|---|
| P1 | Las huellas detectan cambios en `02-*` entre los pasos 2 y 6, y en `03-*` tras anotarla; lo posterior al paso 6 no lo comprueba nadie. L2 dice "permite detectar, hasta el paso 6" (antes "impide"), con nota de la corrección | `.handoff/diseno/README.md`; `MANUAL-OPERADOR.md`; `DECISIONES-PRUEBA.md` L2 |
| P2 | a) corregido en el código (`(?:#.*)?` al final de la regla sin comillas) con 2 pruebas positivas; b)–e) y los falsos positivos de prosa, declarados en el docstring con la redacción propuesta | `herramientas/revisar_privado.py`; `test_revisar_privado.py` (41 passed) |
| P3 | Docstring y manual: los borrados no se cuentan; un commit de solo borrados da aviso y rc 1. El choque con `ACUERDO.md` 4.7 queda como aviso al operador | `revisar_privado.py`; `MANUAL-OPERADOR.md` §4 |
| P4 | `04-*` empieza con `Respuesta a S-DNNN-03`; `diseno_preguntas.md` empieza con "Ronda D-NNN, paso 1" | `plantillas/diseno_critica.md`, `diseno_preguntas.md` |
| P5 | "…salvo una línea en `.handoff/BITACORA-SESION.md` cuando recibas `uso N` en tu turno" | `plantillas/prompt_gemini_diseno.md` |
| P6 | Huérfanos en `png/` o `respaldo/` | `diagramas/README.md` |
| P7 | Versión 3 (16:15) anotada, con "Gemini no la ha revisado" | `diagramas/BRUJULA.md` |
| P8 | 12 archivos nuevos, con la fuente | `BAUL.md` B-015 |
| P9 | El corte cita el aviso del operador en el chat; la entrada de las 18:45 dice que el resumen se dio en el chat | `CLAUDE.md` |
| P10 | Rondas 000–009, pruebas 536 + 7 + 191 (reporte 009, línea 10), B y pygame cerrados, siguiente paso al día | `CLAUDE.md`, "Dónde quedamos" |

Comprobado a las 18:53: `pytest herramientas` 41 passed; `revisar_privado.py --todo` 609 archivos, 0, rc 0 del propio
escáner (las citas de prosa de este informe se pasaron a comillas angulares para que no lo marquen).
