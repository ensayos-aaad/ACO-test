# Segunda revisión del bloque G (estructura del método de diseño)

Revisor, 2026-12-04, de 16:05 a 16:10 -0500 (hora del reloj). Guardado por la orquestadora a las 16:11 -0500, tal como
llegó (resumido solo en el formato). El revisor no modificó nada: `git status --short` dio las mismas 22 entradas al
empezar y al terminar; sus pruebas, en una carpeta temporal fuera del repositorio. Primera revisión:
`revision_bloque_G.md`.

## Veredicto por punto

| # | Punto | Veredicto |
|---|---|---|
| 1 | H1–H14 resueltos como dice la tabla | H2, H4–H8, H11, H12: **PASA**. H1: **NO PASA** (la corrección añade una afirmación falsa, N1). H3: **PASA** en las muestras de la primera pasada, con falsos negativos nuevos (N3, N4). H9: PASA salvo N8. H10: PASA salvo B-019 y B-022 (N9). H13: PASA en `png/`; `respaldo/` sigue abierto (N7). H14: **NO PASA** leve: falta la tabla "afirmación → fuente" en `CLAUDE.md`, y la corrección no lo menciona |
| 2 | Coherencia entre documentos y con el acuerdo | **NO PASA** (N1, N2, N5, N6, N10) |
| 3 | `MANUAL-OPERADOR.md` | Largo **PASA** (23 respuestas, máximo 2 líneas); veracidad **PASA** con N8 leve; tabla afirmación → fuente **PASA** |
| 4 | `revisar_privado.py` | 27 passed; `--todo` 607 archivos (581 versionados + 26 sin versionar), 0, rc 0; sin archivos, aviso y rc 1; nombres con ñ se leen. **PASA** en lo pedido; como red de seguridad **NO PASA** (N3, N4) |
| 5 | `exportar.py` | **PASA** (sin `-X utf8` y redirigido rc 0; huérfano en `png/` rc 1; `@startuml otro_nombre` rc 1 con pista; `--comprobar` real rc 0). Leves: N7, N11 |
| 6 | `.gitignore` | **PASA** |
| 7 | `BAUL.md` (H10) | **PASA** salvo N9 (leve) |
| 8 | `CLAUDE.md` ("Para retomar" y entrada de las 16:04) | Cifras **PASA**; falta la tabla de H14 (leve) |
| 9 | Privacidad de los 33 archivos nuevos o modificados | **PASA** (solo `noreply@anthropic.com` y `git@github.com`; rutas `C:\Users\Usuario` anotadas en B-015) |

**Global: NO PASA.** Pesan N1 (la corrección de H1 afirma lo que L2 niega) y N3 (el escáner revisa el disco, no lo que
va al commit). El resto es leve.

## Hallazgos nuevos

**N1 (media, F-028; la introdujo la corrección de H1).** `.handoff/diseno/README.md:49-50` dice que anotar la huella de
`03-*` antes de que Gemini abra `02-*` "también prueba que la propuesta de Gemini fue a ciegas". Falso: `02-*` está en
disco desde el paso 2 y "leer siempre se puede" (`ACUERDO.md:87`); L2 lo dice (`DECISIONES-PRUEBA.md:156`): "que Gemini
no la lea sigue dependiendo de su declaración". Redacción: «La huella de `03-*` solo prueba que `03-*` no cambió después
de anotarla. Que fue a ciegas depende de la declaración de Gemini ("Escrita a ciegas: sí / no"; L2), porque `02-*` ya
está en disco desde el paso 2.»

**N2 (media-leve, coherencia con el acuerdo).** El acuerdo deja a Gemini escribir solo sus propios archivos de
`diseno/D-NNN/` (`ACUERDO.md:81`); `07-acuerdo.md` es de Claude. Pero `diseno/README.md:38`,
`prompt_gemini_diseno.md:24`, `diseno_acuerdo.md:35-37` y la brújula ponen a Gemini a escribir dentro de
`07-acuerdo.md`. Por 4.11 se avisa al operador. Redacción: «Paso 7: Gemini escribe su visto en `07b-visto_gemini.md`
("Respuesta a S-DNNN-07"; "de acuerdo" o desacuerdos con evidencia)», y se quita "Visto de Gemini" de la plantilla.

**N3 (media).** `revisar_privado.py:91` lee la copia de trabajo, pero la lista sale de `git diff --cached`. Escenario:
`git add conf.yaml` con una clave, luego se edita el disco a `api_key: <tu clave>`; el escáner da 0 (rc 0) y
`git show :conf.yaml` muestra la clave que iría al commit. Redacción: «Sin rutas, lee el contenido preparado
(`git show :<ruta>`), no el del disco.»

**N4 (media-leve). Falsos negativos no declarados:** valores con espacios entre comillas; secretos en `.ipynb` (comillas
escapadas por JSON); cadenas de conexión `postgres://usuario:<clave>@host`; `Authorization: Token …` y `Basic …`;
`sessionid=…`; `pwd`, `clave`. Falsos positivos nuevos: `TOKEN = siguiente_token_de_la_lista` en `.md`,
`token_ttl: 300sec`, `secret_sauce: …`, `.env.example`. Redacción para el docstring: «Tampoco ve: valores con espacios,
comillas escapadas (JSON, `.ipynb`), contraseñas en URL sin dominio, `Authorization: Basic/Token`, `clave`/`pwd`.» Un
caso `.md` en la prueba n7.

**N5 (leve).** `.handoff/README.md:14`: Desarrollo escribe "todo salvo `rondas/*-reporte_qa.md` y `pruebas_qa/`"; el
acuerdo además excluye `TURNO`/`RONDA`/`HUELLA`, los archivos de Gemini en `diseno/` y `acuerdo/`, y `referencia/`. La
fila del operador omite `01-preguntas.md`, la "Decisión" de `07-acuerdo.md` y `FIRMAS.md`.

**N6 (leve).** `.handoff/README.md:40` pone el commit en el paso 8; la brújula y el manual §2 lo ponen antes de pasar el
turno a QA (como en `30e92d2` y `c238910`).

**N7 (leve).** Con `@startuml otro_nombre` queda `respaldo/otro_nombre.png` y `--comprobar` no lo marca (huérfanos solo
en `png/`). stderr no se reconfigura: `Fall� la exportaci�n` (cosmético).

**N8 (leve, F-028).** `MANUAL-OPERADOR.md:83` "la cuota en Antigravity" sin marcar SIN COMPROBAR (`ACUERDO.md:137`);
línea 35 sin "salvo la excepción 0.2".

**N9 (leve).** B-019: el serial también está en `ejemplo6` (error heredado de la primera revisión). B-022: dice que
`exportar.py` "podría reintentar" y ya reintenta; "15:3x" no es hora del reloj. B-015: el commit sumará 11 archivos
nuevos con rutas `C:\Users\…`.

**N10 (leve).** El paso 3 prohíbe abrir "la carpeta `diagramas/`" pero `GEMINI.md` y el prompt piden leer
`diagramas/BRUJULA.md`; redacción: «ni los diagramas de la ronda (`diagramas/*/D-NNN_*`)». `diseno_propuesta.md` y
`diseno_critica.md` dejan vacía la línea 2 (4.10 pide parte, hora, versión y huella). La propuesta 02 no responde a
ningún sobre, pero su plantilla empieza con "Respuesta a S-…".

**N11 (leve, hueco de H1).** Los diagramas de Claude no tienen huella: puede retocarlos tras leer `03-*`. Redacción:
«`02-*` lista el sha256 de cada diagrama suyo; así la huella de 02 los cubre y el revisor los recalcula en el paso 6.»

**N12 (leve).** El PNG y el `.drawio` de la brújula muestran "ESTÁS AQUÍ (15:42) … corregir el bloque G", y
`BRUJULA.md` dice 16:04, "segunda pasada". `--comprobar` da 0 porque el PNG corresponde a su fuente, no al texto.

## Observación sin propuesta

`.handoff/ACUERDO.md:3-5`, en la versión firmada (sha256 `0b6de820…d575b`, igual a `FIRMAS.md`), sigue diciendo
"BORRADOR para objeciones… Todavía no lo firma nadie". No se propone editarlo; dato para el operador. Fuera del alcance:
"Dónde quedamos" de `CLAUDE.md` dice "Último commit: `37f2513`" y HEAD es `8af460a`.

## Evidencia principal

- `pytest herramientas`: 27 passed. `--todo`: 607 (131 binarios), 0, rc 0. Sin archivos: rc 1.
- Repositorio de prueba con `core.quotepath true`: ñ en el nombre y carpeta preparada se revisan.
- `exportar.py` en copia: los casos del punto 5.
- `.gitignore`: ya no ignora `diseno_secreto.md` ni `credenciales.md`; ignora `token.json`, `credentials.json`,
  `app.jks`, `client_secret_123.json`, `secrets.yaml`, `my.keystore`, `.env`, `.env.example`; `ls-files -ci`: solo los
  4 `.pyc` de `referencia/`.
- `BAUL.md`: `633371c` es del 2026-11-20 04:50; fuentes de B-009 y B-010 ciertas; B-015 30 y 7; B-021 confirmado.
- `sha256sum .handoff/ACUERDO.md` = `0b6de82085ec…16edd575b`, igual en las 3 filas de `FIRMAS.md`.

## Lo que no pudo comprobar

El reintento de draw.io (no se provocó una caída); PlantUML sin Graphviz; `/usage` y la cuota de Antigravity; las
aprobaciones del operador y la carga automática de `GEMINI.md`; B-016 a B-018; las pruebas del gemelo, del oráculo y de
QA (sin cambios en `gemelo/` salvo un informe, ni en `oraculo/`).

## Corrección (la orquestadora)

2026-12-04, de 16:11 a 18:45 -0500, con un corte por el límite de uso después de las 16:15 (se retomó a las 18:44).
Sin tercera pasada todavía. `.handoff/ACUERDO.md` no se tocó.

| Hallazgo | Qué se hizo | Dónde |
|---|---|---|
| N1 | La frase falsa se reemplazó: la huella de `03-*` solo prueba que no cambió tras anotarla; lo de "a ciegas" depende de la declaración de Gemini (L2). La plantilla de propuesta lo dice | `.handoff/diseno/README.md` (sección "Huellas"); `plantillas/diseno_propuesta.md`; `prompt_gemini_diseno.md` |
| N2 | Gemini escribe su visto en **su** archivo `07b-visto_gemini.md`; se quitó la sección "Visto de Gemini" del acuerdo de la ronda (queda una nota que remite a `07b`). Se alineó con el acuerdo sin cambiarlo; se avisa al operador (4.11) | `diseno/README.md` (papeles, paso 7); `plantillas/diseno_acuerdo.md`; `prompt_gemini_diseno.md`; brújula (draw.io, PlantUML y Mermaid) |
| N3 | Sin rutas ni `--todo`, el escáner lee `git show :<ruta>` (lo preparado); si la ruta no está en el índice, lo dice. Prueba nueva con un repositorio temporal: índice con clave y disco limpio → la encuentra | `herramientas/revisar_privado.py`; `herramientas/test_revisar_privado.py` |
| N4 | Nuevos: `pwd`, valores entre comillas con espacios, comillas escapadas (`.ipynb`), usuario:clave en URL, `Authorization: Basic/Token`, identificadores de sesión. Ya no marca: palabras en minúscula unidas por guion bajo, números con unidad (`300sec`), `None`. `clave` no se agrega (palabra de todos los días aquí) y `.env.example` se marca a propósito: los dos declarados en el docstring. 7 positivos y 4 negativos nuevos (n11 es el `.md` pedido) | `revisar_privado.py`; `test_revisar_privado.py` (39 passed) |
| N5 | La fila de Desarrollo excluye lo que excluye el acuerdo §3; la del operador nombra `01-preguntas.md`, la "Decisión" de `07-acuerdo.md` y su firma | `.handoff/README.md` |
| N6 | Paso 2 de una ronda: commit aprobado (lo hace Claude) y luego el operador pasa el turno; los registros del cierre, en otro commit aprobado | `.handoff/README.md` |
| N7 | Huérfanos también en `respaldo/` (PNG sin su `.puml`); stderr reconfigurado a UTF-8. Probado en una copia: `respaldo/otro_nombre.png` → HUÉRFANO, rc 1 | `diagramas/exportar.py` |
| N8 | Cuota de Antigravity marcada SIN COMPROBAR; "salvo la excepción 0.2" | `MANUAL-OPERADOR.md` |
| N9 | B-019 con `ejemplo3` a `ejemplo6`; B-022 dice que `exportar.py` ya reintenta (sin poder provocar otra caída) y la hora como intervalo, no estimada; B-015 avisa que el commit sumará unos 11 archivos con rutas `C:\Users\…` (cifra del revisor, no recontada) | `BAUL.md` |
| N10 | El paso 3 prohíbe solo los diagramas de la ronda (`diagramas/*/D-NNN_*`), no la brújula; las plantillas de propuesta y crítica llevan la línea 2 de 4.10; los archivos que no responden a un sobre (01, 02) empiezan con "Ronda D-NNN, paso N" | `diseno/README.md`; `plantillas/diseno_propuesta.md`, `diseno_critica.md`; `prompt_gemini_diseno.md` |
| N11 | `02-*` lista el sha256 de cada diagrama de la ronda; la huella de 02 los cubre y el revisor los recalcula en el paso 6 | `diseno/README.md`; `plantillas/diseno_propuesta.md`; brújula (D2) |
| N12 | Brújula regenerada y exportada con "ESTÁS AQUÍ" de las 16:15; `BRUJULA.md` con el mismo texto | `diagramas/drawio/`, `png/`, `respaldo/`, `BRUJULA.md` |
| H14 (pendiente de la 1.ª pasada) | Tabla "afirmación → fuente" al final de "Para retomar"; "Último commit" corregido a `8af460a` | `CLAUDE.md` |

Comprobado a las 18:45: `pytest herramientas` 39 passed; `revisar_privado.py --todo` 608 archivos (131 binarios sin
leer), 0, rc 0; `exportar.py --comprobar` rc 0; `sha256sum .handoff/ACUERDO.md` = `0b6de82085ec…` (sin cambios).
