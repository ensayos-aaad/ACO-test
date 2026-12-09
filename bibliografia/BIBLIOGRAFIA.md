# Bibliografía del proyecto

Reglas en `README.md`. "Comprobada" = metadatos comprobados en Crossref, no el texto leído. "Acceso" se anota cuando
alguien lo comprueba; "sin comprobar" no quiere decir cerrado.

## Fichas

| ID | Cita | DOI | Comprobada | Acceso | Temas del mapa | Qué sostiene en el proyecto | PDF en `pdf/` | Leída por el operador |
|---|---|---|---|---|---|---|---|---|
| R-001 | Goss, S.; Aron, S.; Deneubourg, J. L.; Pasteels, J. M. (1989). *Self-organized shortcuts in the Argentine ant.* Naturwissenschaften, 76(12), 579–581. | [10.1007/BF00462870](https://doi.org/10.1007/BF00462870) | 2026-12-05 22:19 | sin comprobar | Dom-1 | El experimento del puente doble con hormigas reales: `gemelo/aco_gemelo/mundo/escenarios.py`, `puente_doble()` (l. 87); `gemelo/configs/puente_doble.yaml`. Citada en `deneubourg_puente_doble.ipynb` (celda de introducción) y en `gemelo/docs/divulgacion/01_la_colonia_y_la_madre.md`. **Observación para Dom-6:** la p. 579 dice que *I. humilis* marca con feromona a la ida y a la vuelta, y el modelo del artículo deposita en los dos sentidos; el gemelo deposita solo a la vuelta (S-ACO, decisión I4) | Sí (2026-12-08; sha256 `8be5e252…9d9c27c`; Claude comprobó título, autores y páginas en la p. 1) | No |
| R-002 | Deneubourg, J.-L.; Aron, S.; Goss, S.; Pasteels, J. M. (1990). *The self-organizing exploratory pattern of the argentine ant.* Journal of Insect Behavior, 3(2), 159–168. | [10.1007/BF01417909](https://doi.org/10.1007/BF01417909) | 2026-12-05 | sin comprobar | Dom-1, Dom-2, Dom-3 | La fórmula de elección (k + m)^α. **Vínculo indirecto:** el notebook la toma "tal como se cita en" R-003 (cap. 1, §1.1.2 y ejercicio 1.5). En el código: `gemelo/aco_gemelo/agente/agente.py`, `Agente.elegir()` (l. 276); prueba `gemelo/tests/test_agente.py`, `test_la_regla_de_decision_reproduce_la_formula_de_deneubourg` (l. 213); oráculo `oraculo/oraculo.py`, `p1` (deneubourg [5]); criterios C1–C4 (`oraculo/TOLERANCIAS.md`) | No | No |
| R-003 | Dorigo, M.; Stützle, T. (2004). *Ant Colony Optimization.* The MIT Press. ISBN electrónico 9780262256032. | [10.7551/mitpress/1290.001.0001](https://doi.org/10.7551/mitpress/1290.001.0001) | 2026-12-05 22:19 | sin comprobar | Dom-1, Dom-2, Dom-3, Dom-6 | Cap. 1 como fuente primaria de la referencia: §1.1 puente doble y ec. (1.1) (`deneubourg_puente_doble.ipynb`); §1.2–1.3 S-ACO (`referencia/ACO/s-aco/README.md`). En el código: lo mismo que R-002, más el ciclo S-ACO de la agente: `agente.py`, `_actualizar_posicion()` (l. 322) y `decidir()` | No | No |
| R-004 | Grassé, P.-P. (1959). *La reconstruction du nid et les coordinations interindividuelles chez Bellicositermes natalensis et Cubitermes sp. La théorie de la stigmergie: essai d'interprétation du comportement des termites constructeurs.* Insectes Sociaux, 6(1), 41–80. | [10.1007/BF02223791](https://doi.org/10.1007/BF02223791) | 2026-12-05 22:19 | sin comprobar | Dom-5 | El concepto de estigmergia: las agentes no se envían mensajes entre sí, leen la feromona (`gemelo/aco_gemelo/madre/madre.py`, modo `AUSENTE` como "estigmergia pura", l. 9). Citada en `referencia/papers/1/README.md` y `CONTEXT.md` §5.1. En la referencia hay material relacionado: `referencia/papers/1/stigmergy.pdf` (no es el artículo de 1959) | No | No |

## Citadas en el proyecto, todavía sin ficha

Aparecen en los documentos, pero nadie las ha comprobado. Entran como fichas cuando su bloque las necesite.

| Cita como aparece | Dónde | Bloque |
|---|---|---|
| Bonabeau, Theraulaz y Deneubourg (1996), umbral de respuesta s² / (s² + θ²) | `DECISIONES-PRUEBA.md` I8; `agente.py`, `prob_explotar()` (l. 121) | 3 (Dom-10) |
| Holland y Melhuish (1999), estigmergia con robots | `CONTEXT.md` (l. 153) | 5 o fuera del H |
| Karaboga (2005) | `gemelo/docs/informes/revision_mapa.md` (l. 107) | por definir |
