# Cambios de la versión 0.1 a la 0.2 del acuerdo

Consolidó Claude, 2026-12-04 15:21 -0500. Fuentes: `objeciones_gemini.md` (huella
`8e703dacb35421ed354bb91257f799539094a761a710009ae62f1891d08752ca`, comprobada a las 15:20) y `objeciones_claude.md`.

**Resumen:** se aceptaron las 17 objeciones (10 de Gemini y 7 de Claude), una de ellas en parte (G2). Ningún
desacuerdo queda para el operador. Lo único que necesita su aprobación son los pasos de después de las firmas (0.6).

| Objeción | Aceptada | Qué cambió en la 0.2 |
|---|---|---|
| G1 Orden de las firmas y choque con `aco-test-qa.md` y `.handoff/README.md` | Sí | 0.5: firmas en orden (Claude, Gemini, operador), cada una tras su sobre. 0.6 (a) y (b): ajustar `.handoff/README.md` y `aco-test-qa.md` tras las firmas. 4.11: qué hacer mientras tanto |
| G2 Qué carga Antigravity e importaciones con tope de 24 000 bytes | En parte | 2.1 corregida con lo que carga Antigravity (Claude lo comprobó en la documentación local). Solo `GEMINI.md`, sin `AGENTS.md`. **No se importa el acuerdo en `GEMINI.md`: se pide leerlo** (C2), por el truncado sin aviso. Gemini proponía importar solo el acuerdo o pedir leerlo; se eligió lo segundo |
| G3 `PASO` lo escribe solo Claude; contradicción con `diseno/README.md:64` | Sí | Sección 3 sin cambios en esa regla. `diseno/README.md:64` se corrige en la corrección del bloque G (H2 del revisor) |
| G4 La bitácora puede aparecer en `git status` al cierre de QA | Sí | Nota al pie de la sección 3; `.handoff/README.md`, en 0.6 (a) |
| G5 La hora en PowerShell | Sí | 4.3: los comandos de Git Bash y de PowerShell, y el formato `-0500` |
| G6 "ver capacidad" para Gemini | Sí | Sección 5, columna de Gemini; ruta de pantalla SIN COMPROBAR |
| G7 "revisa privacidad" sin `git add` revisa 0 archivos | Sí | Sección 5: Gemini con rutas explícitas; Claude tras `git add <lista>`; 4.7 |
| G8 (a) baúl (b) retomemos (c) para (d) pruebas | Sí | Sección 5: las cuatro filas, y la regla "fuera de turno, responde en el chat" |
| G9 Herramientas que faltaban; alcance de "solo si está aquí" | Sí, las dos opciones | Sección 7: la regla vale para los programas externos; filas de conda, PowerShell 7.3.0, paquetes (Pillow, nbconvert, PyYAML) y herramientas de Antigravity |
| G10 Formato de la primera línea | Sí | 4.10 y sección 9: línea 1 exacta `Respuesta a S-<id>`; línea 2 con parte, hora, versión y huella |
| C1 Tamaño máximo del acuerdo | Sí | Encabezado y 2.1 (5): 20 000 bytes como máximo. La 0.2 mide 18 941 |
| C2 `GEMINI.md` pide leer, no importa | Sí | 2.1 (3) |
| C3 El escáner es una red, no una garantía | Sí | 4.7 y la fila del inventario |
| C4 El revisor vuelve a comprobar las huellas en diseño | Sí | 4.10; campo `HUELLA` en la sección 3 |
| C5 La huella se calcula al escribir el sobre | Sí | 4.10 |
| C6 El operador decide qué se hace con cada hallazgo de QA | Sí | Sección 1; `.handoff/README.md`, en 0.6 (a) |
| C7 Choque entre el archivo de reglas propio y el acuerdo | Sí | 4.11 |

**Otros ajustes:**
- Claude declaró su memoria fuera del repositorio (2.1), por la misma razón que se pidió a Gemini.
- Los archivos de objeciones se reemplazan en cada versión y el historial queda en git (0.1).
- La sección 9 agrega "Sin objeciones a la versión X.Y.".

**Advertencia:** el acuerdo está a 1 059 bytes del límite. Antes de agregarle algo habrá que acortar otra parte.
