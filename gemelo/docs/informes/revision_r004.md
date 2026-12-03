# Revisión interna previa — ronda 004 de QA (visor de repetición, opción A de la decisión K)

**Autor:** agente `revisor` · **Fecha:** 2026-12-02 · **Revisado:** cambios sin commit sobre `79f2c0a`, sobre una copia.

**Veredicto: NO PASA.** Lo publicado no cambió y el dibujo es correcto; fallaban la visibilidad de los controles y la
velocidad, más textos y pruebas. Todo atendido por la orquestadora antes de entregar (ver al final).

| Punto | Veredicto | Evidencia |
|---|---|---|
| 1. Nada de lo publicado cambió | PASA | `comparar.py` 3/3 y `--completo` (9/9, 9/9); notebook en copia: 16/16 salidas idénticas, 9 imágenes |
| 2. `add_artist` en vez de `add_patch` | PASA | 14 casos (3 configuraciones × 4 modos + 2 abortados), PNG y cada cuadro del GIF idénticos byte a byte con `79f2c0a`; límites de los ejes sin cambios; `dibujar` de 163 a 11 ms |
| 3. Importar no fija el modo de dibujo | PASA | Ni pyplot, ni tkinter, ni `backend_tkagg`; `cuadros` no carga matplotlib; el notebook muestra sus 9 figuras |
| 4. El visor | NO PASA | H1, H2. Funcional: último cuadro idéntico al PNG en 8 casos (con y sin madre, `hilos_sincronos`, puente doble, abortados de 3 y 1 tick, `verificadora_fallo`); cuadros intermedios idénticos al dibujo completo; fondo recapturado al cambiar el tamaño; fin de la reproducción y deslizador correctos |
| 5. Mutantes | PASA con huecos | 13 de 18 mueren; sobreviven 3 que importan (H5) |
| 6. Textos | NO PASA | H2, H3, H4 |
| 7. Suite | PASA | 357 + 7 + 98 |

## Hallazgos

- **H1 (grave para el uso):** `ventana.py:40-43` empaquetaba el lienzo (con `expand`) antes que los controles; en 1366 × 768
  los controles quedaban con 1 px de alto o bajo la barra de tareas, y maximizada no se veía ninguno. La suite no miraba
  si los controles se ven. Ojo: al empaquetar primero los controles, el lienzo se achica y la prueba "idéntico al PNG" deja
  de valer tal como estaba.
- **H2 (medio):** el temporizador se rearmaba después de dibujar: pedidos 1, 2, 4 y 8 daban 0,87, 1,62, 3,0 y 4,83 cuadros/s;
  la etiqueta, la guía y un comentario prometían la pedida.
- **H3 (leve, F-028):** la docstring de `visual.py` decía que el modo "Agg" impedía abrir ventanas; un lienzo de Tkinter
  incrustado sí funcionaba con él; lo bloqueado eran las ventanas de `pyplot` (y el notebook, F-027).
- **H4 (leve):** la guía decía que `test_visor.py` compara con `reproducir/esperado/final_default.png`; compara con un PNG
  regenerado.
- **H5 (leve):** sobrevivían los mutantes "usa la semilla del archivo" (la prueba solo miraba el título), "ignora `--motor`" y
  "no recaptura el fondo al cambiar el tamaño".
- **H6 (leve):** cifras viejas en `CLAUDE.md` y `ARTEFACTOS.md`; la fila `gemelo/` sin `cuadros` ni `visor`; "▶" por "▶|".
- **H7 (observación, 1 de 3 corridas):** `invalid command name "…_tic"` al abrir varias ventanas seguidas en un proceso.
- **No comprobado:** teclas con el foco en un widget (el espacio podría pulsar el botón y además el atajo); otras escalas de
  DPI o sin pantalla; el uso con ratón real.

## Atendido por la orquestadora antes de entregar (2026-12-02)

- **H1:** los controles se empaquetan antes que el lienzo y la ventana se ajusta a la pantalla (en 1366 × 768 queda de
  572 × 648, con todos los controles a la vista). Windows no deja una ventana más alta que la pantalla, así que la prueba de
  igualdad se partió en dos: el dibujo por partes a tamaño completo es idéntico al PNG final, y en la ventana, al tamaño que
  tenga, el repintado es idéntico a un dibujo completo del mismo tamaño. Esto destapó un detalle de orden (las líneas y los
  textos de la madre van encima del rótulo del tick en el dibujo completo; al achicarse se superponían en 4 píxeles),
  corregido repintándolos después.
- **H2:** el temporizador se rearma antes de dibujar; medido: 0,99, 2,00, 3,92 y 7,75 cuadros/s.
- **H3, H4, H6:** textos corregidos (redacción del revisor en H3; en H4, la guía describe las dos comprobaciones).
- **H5:** pruebas nuevas que matan esos mutantes (semilla y motor usados de verdad; fondo recapturado al cambiar el tamaño).
- **H7 y el foco:** se cancela el temporizador al cerrar la ventana (con prueba) y los botones y el deslizador no toman el foco
  del teclado.
