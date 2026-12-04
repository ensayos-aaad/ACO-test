# Revisión del bloque G, paso 2 (estructura del método de diseño)

Revisor, 2026-12-04, de 14:55 a 15:02 -0500 (hora del reloj). Guardado por la orquestadora a las 15:04 -0500, tal como
llegó (resumido solo en el formato). El revisor no modificó nada; sus pruebas, en una carpeta temporal fuera del
repositorio.

**Aviso del revisor:** durante la revisión aparecieron `.handoff/ACUERDO.md` y `.handoff/acuerdo/FIRMAS.md` (14:57); no
los revisó.

## Veredicto por punto

| # | Punto | Veredicto |
|---|---|---|
| 1 | Coherencia entre documentos y con ADR-004 / `CLAUDE.md` | **NO PASA** (H1, H2, H6, H7, H8) |
| 2 | `MANUAL-OPERADOR.md` | Largo ≤ 3 líneas: **PASA** (22 respuestas, máximo 2 líneas). Veracidad: **NO PASA** (H4, H5, H8, H9) |
| 3 | `BAUL.md` | **NO PASA**, leve (H10). B-001 a B-005 y B-008: PASA. B-006, B-007, B-009, B-010, B-015 y B-021: con defectos |
| 4 | `diagramas/exportar.py` | **PASA** en las 5 comprobaciones pedidas (con `-X utf8`). Hallazgos aparte: H4, H12, H13 |
| 5 | `herramientas/revisar_privado.py` | `--todo`: 581 archivos y 0 hallazgos, **PASA**. Como red de seguridad: **NO PASA** (H3, H5) |
| 6 | `.gitignore` | **PASA** (H11, leve) |
| 7 | Privacidad de lo nuevo o modificado | **PASA** |
| 8 | Cifras de `CLAUDE.md` | 21 entradas, 581 archivos, 0 hallazgos: PASA · "6 de 6 casos de muestra": **NO PROBADO** (H14) |

**Global: NO PASA.** Pesan un hueco de lógica en la huella (H1), una contradicción con ADR-004 sobre quién escribe
fuera de su turno (H2) y los falsos negativos del escáner de privacidad (H3). El resto es leve.

## Hallazgos

**H1 (media, lógica). La huella no protege del caso para el que se creó.** `.handoff/diseno/README.md:56-57` dice que
la comprobación del paso 4 muestra un cambio en `02-*`; L2 promete que la huella impide que Claude retoque su propuesta
tras leer la de Gemini. Pero Claude lee `03-*` recién en el paso 5, Gemini comprobó la huella en el 4 y ni el 5, ni el
6, ni el 7 la vuelven a calcular; sin commit durante la ronda, git tampoco lo registra. La comprobación del paso 4 solo
cubre el tramo 3→4, en el que ADR-004 ya le prohíbe escribir a Claude. Del lado de Gemini, el sobre de ejemplo pide la
huella de `03` pero la tabla no dice dónde se anota. Redacción propuesta: la huella de `02-*` queda en `ESTADO.md` y en
el sobre; la comprueban Gemini en el paso 4 y el revisor en el paso 6 (primera línea de `06-revision_hechos.md`: sha256
de `02-*` y `03-*` y si coinciden con lo anotado); el paso 3 termina con la huella de `03-*` que el operador anota en
`ESTADO.md`; `diseno_acuerdo.md` con "Huellas de 02 y 03 comprobadas en el paso 6: sí / no".

**H2 (media, coherencia con ADR-004). Escritura fuera del archivo o del turno.** "PASO y TE TOCA HACER los escribe
quien termina su paso" (`diseno/README.md:64`, `ESTADO.md:8-9`) obliga a Gemini a escribir `ESTADO.md`, pero Gemini
"no escribe fuera de `diseno/D-NNN/`" (README:22, G2, `prompt_gemini_diseno.md:18-20`) y el prompt da la bitácora como
"única excepción". G11 y `BITACORA-SESION.md:5` piden que quien recibe `uso N` escriba sin importar el turno, contra
`.handoff/README.md:20-21` y `CLAUDE.md`. El comentario de `ESTADO.md` ("Solo el operador cambia este archivo") se
cambió sin ADR; G4 no dice quién escribe `PASO`. Redacción propuesta: `PASO` y `TE TOCA HACER` los escribe Claude en su
turno (Gemini lo dice en su archivo y al operador); `uso N` se anota si es el turno de quien lo recibe, y si no, lo
anota quien tenga el turno siguiente con la hora en que se recibió; la excepción a ADR-004 queda explícita en la ADR-005.

**H3 (media). `revisar_privado.py` deja pasar casos reales.** (Los ejemplos se citan sin su valor, para que el escáner
no los marque.) 29 muestras (19 positivas, 10 negativas). Falsos
negativos: `DB_PASSWORD="<valor>"`, `AWS_SECRET_ACCESS_KEY=…`, `export API_KEY=…`, `{"password": "…"}`,
`password: hunter2` (menos de 8), la cabecera de una llave PGP privada, `OPENAI_KEY = "sk-proj-…"`,
`Authorization: Bearer eyJ…`. Archivos que cuentan como revisados sin leerse: nombres con ñ o tilde (git los devuelve
entre comillas por `core.quotepath`; ya pasa con `bosquejo/Plano de ensayo · ACO en edge.png`), una carpeta como
argumento, UTF-16; `--todo` no ve los archivos sin versionar. Falsos positivos: `git@github.com:usuario/repo.git`,
`token = siguiente_token_de_la_lista`, `token_actual = self.siguiente`, `tokens_por_tick: 12345678`. Los 6 positivos y
los negativos pedidos se comportan bien. Redacción para el docstring: "No es exhaustivo: …".

**H4 (media). `exportar.py` falla sin `-X utf8`.** Con la salida redirigida a un archivo: `UnicodeEncodeError` al
escribir «→»; el PNG se regenera pero `huellas.json` no se escribe. Los comandos del manual, de `diagramas/README.md` y
de los docstrings usan `python` a secas (que aquí es `C:\Python311`) y sin `-X utf8`, contra F-002/F-005.

**H5 (media). El criterio de aprobación del commit da "0" sin revisar nada.** Sin archivos preparados:
`0 archivos revisados; 0 posibles datos privados.` (rc 0). Redacción: tras `git add <lista>`, el número de archivos
revisados tiene que ser igual al de la lista y los posibles datos privados, 0.

**H6 (leve).** G8 deja el commit para el final, pero `ESTADO.md` y `CLAUDE.md` piden el commit de la estructura antes
del piloto. Redacción: "(2b) commit de la estructura, con aprobación; … (6) commit del piloto y de la ADR-005".

**H7 (leve).** `ESTADO.md` no tiene campo para la huella; Gemini compara con el sobre, no con `ESTADO.md`; la tabla de
papeles del README omite que el operador escribe en `01-preguntas.md` y en la decisión de `07-acuerdo.md`. Redacción:
campo `HUELLA: D-NNN 02=<sha256> 03=<sha256>` (lo copia el operador) y tabla de papeles completa.

**H8 (leve).** El manual dice que decide el operador las correcciones de QA; `.handoff/README.md:11` dice que decide
Desarrollo. En la práctica decide el operador (F-039). Pendiente de fijar en la ADR-005.

**H9 (leve, F-028).** Manual: "Gemini no escribe nada" fuera de turno (salvo la bitácora); "los informes se guardan
apenas llegan (G10)" sin marcar *(piloto)*; "buscar la tabla afirmación → fuente al final del texto" (no todos la
tienen); "cada respuesta apunta al archivo" (6 no apuntan). `/usage`: NO PROBADO por el revisor.

**H10 (leve). `BAUL.md`.** B-006 y B-007: fecha 2026-11-20 (commit `633371c`), no 2026-11-25. B-009: la fuente es la
decisión E1 de `DECISIONES-PRUEBA.md` y `ESTADO-PREHARDWARE.md`, no E1 de `PLAN-MEJORAS.md`. B-010: "~100 semillas"
viene de F-019 y X1 de `ESTADO-PREHARDWARE.md`. B-015: 30 archivos fuera de `referencia/` (37 en total) contando
`C:/Users/` y `C:\Users\`. B-021: una prueba es la carrera con el temporizador real y la otra la intermitencia de foco.
B-016 a B-019: NO PROBADO (salen de la conversación o de documentación externa).

**H11 (leve). `.gitignore`.** `*secret*` y `*credential*`, con `core.ignorecase=true`, ignoran en silencio archivos con
"secreto" en el nombre (`git check-ignore -v diseno_secreto.md` → `.gitignore:15`). Propuesta: `client_secret*.json`,
`*secrets*.y*ml`, `credentials*.json`. El escáner marca `token.json`, `.keystore` y `.jks`, que `.gitignore` no ignora.
`git ls-files -ci --exclude-standard`: solo los 4 `.pyc` de `referencia/`, como antes.

**H12 (leve).** `diagramas/drawio/`, `png/` y `respaldo/` están vacías y git no las versiona.

**H13 (leve). `exportar.py`, casos límite.** PNG huérfano en `png/`: `--comprobar` da 0. `.puml` con
`@startuml otro_nombre`: falla sin motivo. Error de sintaxis de PlantUML: rc 1 y deja un PNG con el error (luego
`--comprobar` lo marca). Si falla a mitad, no se escriben las huellas de lo ya exportado. Confirmado: `-e` da un PNG
que Pillow no abre.

**H14 (leve). `CLAUDE.md` y `ESTADO.md`.** "6 de 6 casos de muestra" NO PROBADO (la muestra no está en el repositorio)
y dice de más frente a H3; "0 en los 581 archivos" no cubre los nuevos sin versionar (el revisor los revisó a mano: 0);
falta la tabla "afirmación → fuente"; `PASO` de `ESTADO.md` desactualizado.

## Evidencia principal

- `exportar.py` (copia temporal, `-I -X utf8`): `--comprobar` antes 1; exportar 0; `--comprobar` 0; cambiar el
  `.drawio` 1; volver a exportar 0; alterar el PNG de PlantUML 1; alterar el de draw.io 1; cambiar el `.puml` 1; borrar
  el PNG 1; PNG huérfano 0. PNG de draw.io legible (325 × 125).
- `revisar_privado.py --todo`: 581 archivos, 0 (rc 0; `git ls-files | wc -l` = 581). Los 17 nuevos o modificados, uno
  por uno: 0.
- Privacidad: en lo nuevo, sin correos (salvo `noreply@anthropic.com`), claves ni datos personales.
- `BAUL.md`: 21 filas. `draw.io.exe --version`: 29.6.1.

## Lo que el revisor no pudo comprobar

`/usage` y que el porcentaje del plan solo lo vea la línea de estado; las aprobaciones del operador; la muestra "6 de
6"; B-017 a B-019 (el serial de la referencia está en `referencia/simulaciones/ejemplo3-5`, no en
`simuladores/netlogo/aspiradora/`); PlantUML sin Graphviz; las pruebas del gemelo y del oráculo (sin cambios en
`gemelo/` ni `oraculo/`); `ACUERDO.md` y `FIRMAS.md`.

## Corrección (la orquestadora)

2026-12-04, de 15:55 a 16:04 -0500. Entre la revisión y la corrección se firmó `.handoff/ACUERDO.md` y se hizo la
brújula (`diagramas/BRUJULA.md`, revisada por Gemini); la corrección se alinea con los dos. Sin segunda pasada todavía.

| Hallazgo | Qué se hizo | Dónde |
|---|---|---|
| H1 | La huella de `03-*` cierra el paso 3 y el operador la anota antes de que Gemini abra `02-*`; el revisor recalcula `02` y `03` en el paso 6 (primera línea de `06-revision_hechos.md`); línea "Huellas de 02 y 03 comprobadas" en la plantilla del acuerdo | `.handoff/diseno/README.md` (pasos 2, 3, 6 y sección "Huellas"); `plantillas/diseno_acuerdo.md` |
| H2 | `PASO` y `TE TOCA HACER` los escribe Claude en su turno; Gemini escribe solo sus archivos y solo en su turno; `uso N` se anota si es el turno de quien lo recibe, si no, lo anota quien tenga el turno siguiente con la hora recibida. Queda para la ADR-005 que esto forma parte del método | `diseno/README.md`; comentario de `ESTADO.md`; `BITACORA-SESION.md`; `prompt_gemini_diseno.md`; G2, G4 y G11 de `PLAN-MEJORAS.md`. Mismo criterio que `ACUERDO.md` §3 y §5 |
| H3 | Escáner reescrito: nombres compuestos y JSON, PGP, `sk-proj-`, Bearer, JWT, sin comillas fuera del código, `core.quotepath=off` y `-z`, carpetas, UTF-16, `--todo` con los nuevos sin versionar, `git@` y `token = variable` ya no se marcan; docstring "No es exhaustivo" con lo que no ve. Muestras del revisor como pruebas | `herramientas/revisar_privado.py`; `herramientas/test_revisar_privado.py` (13 positivos, 10 negativos, UTF-16, `.env`, carpeta, sin archivos: 27 passed) |
| H4 | `sys.stdout.reconfigure(encoding="utf-8")`; comandos con `<python> -I -X utf8` | `diagramas/exportar.py`; `diagramas/README.md`; `MANUAL-OPERADOR.md` |
| H5 | Sin archivos: aviso y rc 1. Criterio: tras `git add <lista>`, revisados = tamaño de la lista y 0 hallazgos | `revisar_privado.py`; `MANUAL-OPERADOR.md` §4 |
| H6 | G8 con "(2b) commit de la estructura" y "(6) commit del piloto y de la ADR-005" | `PLAN-MEJORAS.md` G8 |
| H7 | Campo `HUELLA: D-NNN 02=<sha256> 03=<sha256>`, solo del operador; tabla de papeles con lo que escribe el operador (`01-preguntas.md`, "Decisión" de `07-acuerdo.md`) | `ESTADO.md`; `diseno/README.md` |
| H8 | Decide el operador, como dice el acuerdo firmado (§1) y el `.handoff/README.md` ajustado en el paso 0.6 (a) | `MANUAL-OPERADOR.md` §2 |
| H9 | Gemini fuera de turno solo habla en el chat; G10 marcado *(piloto)*; la tabla afirmación → fuente "en las entregas y textos de Claude con cifras o mecanismos"; "cuando hay detalle, apunta al archivo". `/usage` sigue NO PROBADO por el revisor | `MANUAL-OPERADOR.md` v2 |
| H10 | B-006 y B-007 con 2026-11-20; fuentes de B-009 y B-010 corregidas; B-015 medido de nuevo (30 versionados fuera de `referencia/`, 7 dentro); B-019 con el serial en `ejemplo3` a `ejemplo5`; B-021 con las dos causas | `BAUL.md` |
| H11 | `*secret*` y `*credential*` reemplazados por `credentials*.json`, `client_secret*.json`, `*secrets*.yml`, `*secrets*.yaml`; añadidos `token.json`, `*.keystore`, `*.jks`. `diseno_secreto.md` ya no se ignora; `git ls-files -ci --exclude-standard`: solo los 4 `.pyc` de `referencia/` | `.gitignore` |
| H12 | Las tres carpetas ya tienen archivos (la brújula) | `diagramas/drawio/`, `png/`, `respaldo/` |
| H13 | Huérfano en `png/` → HUÉRFANO y rc 1; pista si el `@startuml` lleva otro nombre; `huellas.json` se escribe tras cada exportación; un reintento de draw.io (B-022). Probado en una copia | `diagramas/exportar.py` |
| H14 | La frase "6 de 6" dice ahora que la muestra no se guardó y remite a H3; cifras nuevas medidas (`--todo`: 607 archivos, 0) | `CLAUDE.md`, "Para retomar" |

Comprobado a las 16:04: `pytest herramientas` 27 passed; `revisar_privado.py --todo` 607 archivos (131 binarios sin
leer), 0 posibles datos privados, rc 0; `exportar.py --comprobar` rc 0 (los dos diagramas al día).
