# ESTUDIO — bloque H: ponerse al día

La única puerta del operador para el bloque H. Lo demás está en `PLAN-MEJORAS.md` (sección H), `CRONOGRAMA.md` y el
mapa técnico (`gemelo/docs/divulgacion/08_mapa_tecnico.md`). Lo prepara Claude; el operador solo lee esta página.

**Cómo se usa una sesión (30 minutos):**
1. Mira "Hoy toca".
2. Corre lo de "Para ver" y mira lo que pasa (unos 5 minutos).
3. Lee la ficha (5 líneas). Si algo no se entiende, se pregunta en el chat.
4. Haz el quiz de sesión en el cuaderno de NotebookLM del bloque (Gemini).
5. Marca la sesión en el tablero de rutina de claude.ai (privado del operador; decidido el 2026-12-08). Es una vista
   cómoda: lo que manda es este archivo.
6. Al cerrar, Claude anota la sesión en el registro y tú apruebas el commit. En el corte de cada viernes, Claude
   compara tus marcas del tablero con este registro.

Palabra de freno: **"pausa"**. Se para, se anota dónde quedamos y no se acumula nada.

---

## Hoy toca

**Sesión 1 del bloque 1 — miércoles 2026-12-09: Dom-1, el puente doble de Deneubourg.**

### Para ver

Desde `gemelo/`, con el Python del entorno (`C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`):

```
python -X utf8 -m aco_gemelo visor --config configs/puente_doble.yaml
```

Qué mirar: por cuál de las dos ramas acaba pasando la colonia. Después repítelo con otra semilla (por ejemplo
`--semilla 7`) y fíjate si la colonia elige la misma rama.

Lo que dice la configuración (`configs/puente_doble.yaml`): la rama larga mide el doble que la corta (`r: 2`: 4 y 8
movimientos), salen 6 agentes de a una por tick, no hay madre ni evaporación (`rho: 0.0`) y cada agente hace 50 idas y
vueltas con depósito antes de quedarse.

### Ficha Dom-1

| | |
|---|---|
| **Qué es** | Nido y comida unidos por dos ramas; la colonia acaba usando una (mapa técnico, Dom-1). |
| **Por qué lo usamos** | Para validar el gemelo contra los notebooks de la referencia (decisión C3). |
| **Dónde está** | `gemelo/aco_gemelo/mundo/escenarios.py`, función `puente_doble()`; `gemelo/configs/puente_doble.yaml`; notebooks en `referencia/ACO/experimento_doble-puente/`. |
| **Fuente** | R-002: Deneubourg, J.-L.; Aron, S.; Goss, S.; Pasteels, J. M. (1990). *The self-organizing exploratory pattern of the argentine ant.* Journal of Insect Behavior, 3(2), 159–168. https://doi.org/10.1007/BF01417909 — **metadatos comprobados** en Crossref el 2026-12-05; el texto no se leyó (Springer pide inicio de sesión). |
| **Pregunta para llevarte** | Si las dos ramas fueran iguales, ¿cuál elegiría la colonia? (Es el tema de la sesión 4, Dom-3.) |

---

## Plan del bloque 1 (21 sesiones, del 9 al 23 de diciembre)

Orden de `CRONOGRAMA.md` (sección 2). Primero se ve algo; el protocolo de búsqueda va en la sesión 2.

| Sesión | Fecha | Tema |
|---|---|---|
| 1 | 2026-12-09 | Dom-1 Puente doble de Deneubourg |
| 2 | 2026-12-09 | Protocolo de búsqueda del bloque (lo propone Claude, lo aprueba el operador) |
| 3 | 2026-12-10 | Dom-2 Regla de elección (fórmula 1.1 / Ant System) |
| 4 | 2026-12-10 | Dom-3 Ruptura de simetría y puntos fijos |
| 5 | 2026-12-11 | Dom-4 Feromona y evaporación |
| 6 | 2026-12-11 | Dom-5 Estigmergia |
| 7 | 2026-12-14 | Dom-6 S-ACO: depósito a la vuelta, sin bucles |
| 8 | 2026-12-14 | Dom-7 Depósito según la calidad |
| 9 | 2026-12-15 | Dom-8 Celdas pisadas en el viaje |
| 10 | 2026-12-15 | Dom-9 Memoria K y retroceso |
| 11 | 2026-12-16 | Dom-12 Percepción cuantizada (4 bits) |
| 12 | 2026-12-16 | Dom-13 8 vecinos sin cortar esquinas |
| 13 | 2026-12-17 | Dom-14 BFS (ruta óptima) |
| 14 | 2026-12-17 | Dom-16 Salidas escalonadas y viajes repetidos |
| 15 | 2026-12-18 | Ing-12 Oráculo que ejecuta las celdas |
| 16 | 2026-12-18 | Est-9 Tolerancias declaradas antes |
| 17 | 2026-12-21 | Est-10 Montecarlo del oráculo y estadístico x |
| 18 | 2026-12-21 | Deu-9 C3 NO PASA |
| 19 | 2026-12-22 | Síntesis del bloque (1 de 2) |
| 20 | 2026-12-22 | Síntesis del bloque (2 de 2) |
| 21 | 2026-12-23 | Quiz del bloque (Gemini; compuerta: ≥ 80 %) |

---

## Registro de sesiones

| Fecha | Sesión | Tema | Qué se hizo | Quiz | Quedó flojo | Commit |
|---|---|---|---|---|---|---|
| 2026-12-05 | T0 | Preparación | Claude: este archivo y los temas NL-1 a NL-8 en el mapa (sección 8.1). Gemini: paquete de fuentes del bloque 1 (huellas comprobadas por Claude) y, según su entrega (pegada por el operador en el chat; Claude la leyó a las 22:19), las 7 piezas del bloque 1 (cuaderno, 51 preguntas de sesión, quiz del bloque de 12 con clave aparte, 17 tarjetas, mapa mental, hoja de avance, 4 alertas). Los enlaces son privados del operador: **Claude no los vio**; quiz del bloque NO PROBADO; audio no generado | — | — | el de T0 |

---

## Referencias del bloque 1 (comprobadas por Claude en Crossref)

Desde el 2026-12-08 las fichas viven en `bibliografia/BIBLIOGRAFIA.md` (R-001 a R-004, con lo que sostienen en el código); esta tabla queda como registro de la comprobación.

Las 4 que Gemini citó desde las fuentes del bloque y dejó "sin comprobar". Comprobados los metadatos, no el texto.

| Referencia | DOI | Comprobada |
|---|---|---|
| Goss, S.; Aron, S.; Deneubourg, J. L.; Pasteels, J. M. (1989). *Self-organized shortcuts in the Argentine ant.* Naturwissenschaften, 76(12), 579–581 | https://doi.org/10.1007/BF00462870 | 2026-12-05 22:19 |
| Deneubourg, J.-L.; Aron, S.; Goss, S.; Pasteels, J. M. (1990). *The self-organizing exploratory pattern of the argentine ant.* Journal of Insect Behavior, 3(2), 159–168 | https://doi.org/10.1007/BF01417909 | 2026-12-05 (antes, ficha Dom-1) |
| Dorigo, M.; Stützle, T. (2004). *Ant Colony Optimization.* The MIT Press (monografía; ISBN electrónico 9780262256032) | https://doi.org/10.7551/mitpress/1290.001.0001 | 2026-12-05 22:19 |
| Grassé, P.-P. (1959). *La reconstruction du nid et les coordinations interindividuelles chez Bellicositermes natalensis et Cubitermes sp. La théorie de la stigmergie…* Insectes Sociaux, 6(1), 41–80 | https://doi.org/10.1007/BF02223791 | 2026-12-05 22:19 |

Para la compuerta, el revisor las vuelve a comprobar en la síntesis del bloque.
