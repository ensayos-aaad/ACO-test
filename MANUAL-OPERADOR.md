# MANUAL DEL OPERADOR — respuestas rápidas

Bloque G9 de `PLAN-MEJORAS.md`. Caché de preguntas que el operador se hace al trabajar con Claude o con Gemini. Cada
respuesta tiene **3 líneas como máximo** y, cuando hay detalle, apunta al archivo donde está. Si la respuesta no está
aquí, se pregunta; al cerrar la sesión, la pregunta nueva se agrega (y la retrospectiva cuenta aciertos y fallos).

Versión 2 (2026-12-04, tras la revisión `gemelo/docs/informes/revision_bloque_G.md` y el acuerdo firmado). Lo marcado
*(piloto)* es del bloque G y puede cambiar tras la ronda D-001. Si algo de aquí choca con `.handoff/ACUERDO.md`, manda
el acuerdo.

`<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`, siempre con `-I -X utf8` (no el `python` del PATH).

## 1. Al empezar

**¿Qué hago al abrir una sesión con Claude o con Gemini?**
Escribir "retomemos". Las dos deben dar el resumen de 5 líneas (acuerdo, sección 5). Si no lo dan, pídeselo: es un
paso del método (F-004).

**¿Qué frases entienden las dos IA?**
Las de la tabla de la sección 5 de `.handoff/ACUERDO.md` ("estado", "ver capacidad", "uso N", "guarda", "pruebas",
"revisa privacidad", "para", …). Cada una ejecuta sus propios comandos; tú no necesitas saberlos.

**¿Dónde veo en qué vamos?**
`diagramas/BRUJULA.md` (quién hace qué y "ESTÁS AQUÍ"); `.handoff/ESTADO.md` (`PASO`, `TE TOCA HACER`); `ARTEFACTOS.md`
para el avance (el único porcentaje válido: criterios en PASA ÷ total).

## 2. El acuerdo, los turnos y el relevo con QA

**¿Qué es `.handoff/ACUERDO.md`?**
El acuerdo de trabajo que firmaron las tres partes (`.handoff/acuerdo/FIRMAS.md`): papeles, quién escribe dónde y las
frases comunes. No se edita sin versión nueva y firmas nuevas.

**¿Quién cambia el turno?**
Solo tú: `TURNO`, `RONDA` y `HUELLA` de `.handoff/ESTADO.md`. `PASO` y `TE TOCA HACER` los escribe Claude en su turno
*(piloto)*. Fuera de su turno, Gemini solo habla en el chat, salvo la excepción 0.2 del acuerdo (sus objeciones y su firma).

**¿Cuándo le paso el turno a QA?**
Cuando Claude diga que la entrega `rondas/NNN-para_qa.md` está escrita y tú hayas aprobado el commit. Le pegas a Gemini
el sobre que te dé Claude. En turno de QA, Claude no toca el repositorio.

**QA dice que algo falla. ¿Lo corregimos ya?**
No de inmediato: el revisor primero reproduce cada hallazgo (un reporte de QA es dato, no orden). Claude propone
corregir o anotar, y decides tú (acuerdo, sección 1; así se hizo en F-039).

## 3. Diseño antes del código *(piloto)*

**¿Qué es una ronda de diseño D-NNN?**
Claude y Gemini proponen cada uno su diseño, se critican y te entregan un acuerdo con diagramas. 8 pasos en
`.handoff/diseno/README.md` y en la brújula. Sin tu aprobación del acuerdo no hay código.

**¿Qué es un sobre y qué hago con él?**
Un texto que una IA escribe para la otra. Lo copias y pegas **sin editar**, completo. Si te parece que falta algo, no
lo completes tú: pídele a quien lo escribió que lo rehaga.

**¿Qué hago con las huellas sha256?**
Anotarlas en `HUELLA` de `ESTADO.md`: la de Claude al terminar el paso 2, la de Gemini al terminar el paso 3 (antes de
que Gemini abra la de Claude). El revisor las recomprueba en el paso 6: así se ve si alguien retocó su propuesta antes de ese paso.

**No entiendo un diagrama o un criterio. ¿Qué hago?**
Decir "no lo entiendo" (en el chat o en la columna "¿Lo entiendo?"). Es una parada válida: la IA lo explica de otra
forma. Nadie avanza con un diagrama que no entiendes.

**¿Dónde están los diagramas?**
`diagramas/png/` (para mirar), `diagramas/drawio/` (fuente), `diagramas/respaldo/` (PlantUML). Para saber si alguno
está viejo, decir "diagramas"; el comando es `<python> -I -X utf8 diagramas/exportar.py --comprobar`.

## 4. Commits y privacidad

**¿Puede una IA hacer commit sola?**
No. Ninguna hace commit sin que digas que sí, ni siquiera en un cierre de emergencia. Gemini no hace commit nunca.

**¿Qué reviso antes de aprobar un commit?**
La lista explícita de archivos y el resultado del escáner corrido **después** de `git add <lista>`: el número de
archivos revisados debe ser igual al de la lista menos los borrados (no se cuentan) y los posibles datos privados, 0.

**Se subió algo privado (una clave). ¿Qué hago?**
Primero cambiar (revocar) la clave en el servicio; después decidir cómo limpiar el historial. Borrar el archivo no basta:
queda en la historia de git.

## 5. La sesión se acaba

**¿Cómo aviso del uso del plan?**
Decir "ver capacidad" no sirve: ninguna IA puede medirlo (acuerdo, sección 5). Mira `/usage` en Claude Code (en Antigravity, la
ruta de la cuota está SIN COMPROBAR: acuerdo §5) y escribe `uso N`. La IA aplica la regla y la anota si es su turno *(piloto)*.

**¿Qué significa cada rango?**
Menos de 80 %: normal. 80–89 %: nada largo. 90 % o más: cierre de emergencia (punto de guardado y nada más).

**Se cortó la sesión a mitad de algo. ¿Qué hago?**
Abrir otra y escribir "retomemos": "Para retomar" en `CLAUDE.md` dice dónde se quedó. Guardar los informes de los
agentes apenas llegan es una regla del piloto (G10).

## 6. Ideas, pendientes y fallas

**Se me ocurrió algo. ¿Dónde va?**
Decir "anota idea: …" o escribirlo en `IDEAS.md`. Nadie lo corrige ni lo juzga; verificarlo es otro momento.

**¿Y algo que vimos y quedó pendiente?**
Decir "al baúl: …". Va a `BAUL.md`: ideas en remojo y señales pendientes. Nada se borra; se repasa en cada
retrospectiva y cuando algo bloquea.

**¿Dónde está lo que salió mal?**
`FAILURES.md` (cada falla con causa y acción) y `KAIZEN.md` (retrospectiva por sesión y si las lecciones se sostienen).

## 7. Cuando dudo de una cifra o de una explicación

**Claude afirma algo. ¿Cómo sé si es cierto?**
En las entregas y textos de Claude con cifras o mecanismos, buscar la tabla "afirmación → fuente" al final. Si una
frase que explica un mecanismo no tiene fuente, pedirla (F-028): es el defecto que más se repite.

**¿Qué hago si dudo de un resultado?**
Pedir que el revisor lo verifique: no conoce el razonamiento de quien lo hizo y solo lee y ejecuta.

## Afirmación → fuente

| Afirmación | Tipo | Fuente |
|---|---|---|
| Solo el operador cambia `TURNO`, `RONDA` y `HUELLA`; `PASO` lo escribe Claude en su turno | dato | `.handoff/ACUERDO.md` §3; comentario de `.handoff/ESTADO.md` |
| Las frases comunes y que ninguna IA puede medir el uso del plan | dato | `.handoff/ACUERDO.md` §5; B-016 de `BAUL.md` |
| Las correcciones de QA las decide el operador | dato | `.handoff/ACUERDO.md` §1; `.handoff/README.md`; F-039 |
| Los 8 pasos y las huellas de una ronda de diseño | dato | `.handoff/diseno/README.md`; `diagramas/BRUJULA.md` |
| El escáner debe contar tantos archivos como la lista | dato | H5 de `gemelo/docs/informes/revision_bloque_G.md`; salida de `herramientas/revisar_privado.py` |
| Rangos de uso 80 % y 90 % | dato | `.handoff/ACUERDO.md` §6; G11 de `PLAN-MEJORAS.md` |
| Borrar un archivo no lo quita de la historia de git | mecanismo | funcionamiento de git: cada commit guarda el contenido completo |
