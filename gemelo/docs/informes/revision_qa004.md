# Reproducción de los hallazgos de QA — ronda 004 (visor de repetición)

**Autor:** agente `revisor` · **Fecha:** 2026-12-02 · **Revisado:** `.handoff/rondas/004-reporte_qa.md` (Gemini) sobre el árbol
sin commit sobre `79f2c0a`. No se modificó el repositorio.

| | Se reproduce | Gravedad de QA | Lectura del revisor |
|---|---|---|---|
| H1 | Sí, con las mismas cifras (169, 716, 632, 804 px) y la causa que da QA | bloquea | Efecto leve en pantalla; lo grave es la frase de la guía y de la docstring de `test_visor.py` |
| H2 | Sí (`fin()`, `<End>` y `siguiente()` desde el penúltimo, a 1 cuadro/s) | bloquea | Sobrecalificado: se corrige solo en ≤ 1/velocidad s; conviene arreglarlo porque `Reproductor` se reutiliza |
| H3 | Sí (a 300 × 260, el selector sale de la ventana) | no bloquea | De acuerdo |
| H4 | Sí (con la lista abierta por `<Down>`, los atajos no responden) | no bloquea | De acuerdo; es el comportamiento normal de un Combobox de Tk |
| H5 | Sí, los dos puntos | no bloquea | De acuerdo |

- **H1, causa comprobada:** los píxeles distintos caen 100 % en la leyenda (y 6 sobre la caja de la madre en 572 × 300). En el
  dibujo completo la leyenda (zorder 5) y la caja de la madre van después de los ejes del mundo; en el blitting quedaban en el
  fondo. Agregando en memoria `figura.axes[1:]` y `figura.legends` a lo que se repinta, la diferencia baja a 0 px en las 8
  combinaciones. Umbral: unos 370 px de alto de figura (ventana de unos 460 px); al abrir en 1366 × 768 la figura mide 558 px.
  La prueba de Desarrollo achicaba 120 px (a unos 452 × 528), por encima del umbral: no lo detectaba (patrón de F-028).
  Costo del arreglo: de ~47–50 a ~75–78 ms de mediana por cuadro.
- **Pruebas de QA:** `test_qa_004_hallazgos_visor.py`, 6 failed, exactamente H1 (4) y H2 (2); con el arreglo en memoria pasan
  las 6, más las 13 de borde y las 11 de `test_visor.py`. `test_qa_004_visor_y_borde.py`, 13 passed, ninguna por casualidad;
  límites: 380 × 320 pasa con 8 px de margen y depende de la fuente; las de "ensayos distintos" comparan solo al tamaño inicial.
- **Afirmaciones del reporte:** gravedad de H2 sobrecalificada; el punto 13 (`KP_Add`) es solo a medias, aunque el NO PROBADO se
  sostiene; la salida de H4 no mostraba la lista abierta (confirmado aparte).
- **No comprobado:** la suite completa (regenera figuras versionadas), `comparar.py --completo`, otras escalas de DPI, ratón y
  teclado numérico reales, el arreglo de H4, el costo del arreglo de H1 con la ventana maximizada.

**Atendido por la orquestadora (2026-12-02):** H1 (se repinta todo lo de la figura que va encima del mundo, en el orden del
dibujo completo), H2 (`ir_a` detiene la reproducción al llegar al último), H3 (`minsize`), H4 (`takefocus=False` y el foco
vuelve a la ventana), H5 (docstring de `__main__.py`). Pruebas nuevas por debajo del umbral; velocidad real 0,99/1,99/3,96/7,87.
