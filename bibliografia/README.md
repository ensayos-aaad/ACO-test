# bibliografia/ — fuentes externas del proyecto

Creada el 2026-12-08 con la aprobación del operador ("procede"), dentro del bloque H (`PLAN-MEJORAS.md`, H2: síntesis
con referencias comprobadas). No es `referencia/`: esa carpeta es la copia de solo lectura de `UdeA-IoT/ESP-ACO`.

## Qué hay

| Archivo | Qué es | ¿Va a GitHub? |
|---|---|---|
| `BIBLIOGRAFIA.md` | Una ficha por fuente: cita, DOI, cuándo se comprobó, acceso, qué temas del mapa técnico y qué código sostiene | Sí |
| `biblio.bib` | Las mismas fuentes en BibTeX (para Zotero u otro gestor) | Sí |
| `pdf/` | Los PDF, uno por fuente, con el nombre de su ficha: `R-001.pdf`, `R-002.pdf`… | **No** (`.gitignore`) |

## Reglas

1. **Ninguna fuente entra sin DOI o enlace comprobado.** Se comprueba en Crossref (`https://api.crossref.org/works/<DOI>`)
   o abriendo el enlace. Se anota la fecha. Comprobar los metadatos no es leer el texto: eso va en la columna "Leída".
2. **Primero la ficha, después la cita.** Un `R-NNN` que aparezca en `ESTUDIO.md`, en una síntesis o en el código
   tiene que existir antes en `BIBLIOGRAFIA.md`.
3. **Cada ficha dice qué sostiene:** tema del mapa técnico (`gemelo/docs/divulgacion/08_mapa_tecnico.md`) y archivo y
   función del código. Si el vínculo es indirecto (por ejemplo, la fórmula llegó a través de un libro que cita el
   artículo), se dice.
4. **Los PDF no se suben** al repositorio, que es público: casi todos tienen derechos de autor. Se guardan en `pdf/`, en
   el equipo del operador, y en el cuaderno de NotebookLM del bloque. Excepción: un artículo de acceso abierto cuya
   licencia permita redistribuirlo, anotado así en la ficha y con la aprobación del operador.
5. **Cómo se consiguen los PDF:** por el acceso institucional del operador o por la versión que publican los autores.
   Claude no los descarga de sitios no oficiales.
6. Los ID no se reutilizan. Una ficha que resulte errónea no se borra: se marca "retirada" con el motivo.

El protocolo de búsqueda de fuentes nuevas se acuerda en la sesión 2 del bloque 1 (`ESTUDIO.md`).
