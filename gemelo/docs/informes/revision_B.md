# Revisión interna de la opción B (visor en vivo), antes de la ronda 006

Informe del revisor (sesión 7, 2026-12-03), guardado por la orquestadora. Revisó el árbol de trabajo sin commit sobre
`cc92c26`. No modificó nada del repositorio (`git status` igual antes y después); deseleccionó `tests/test_notebook.py`.

## Veredicto por criterio (`PLAN-MEJORAS.md`, F2)

| Criterio | Veredicto | Cómo lo comprobó |
|---|---|---|
| **B-1** Mismo ensayo | **PASA** | 108 ensayos contra el código de `cc92c26` (`git archive`): 3 configuraciones × semillas 0, 1, 2 y 7 × 9 variantes (archivo, sin madre, pérdida 0,2 con retardo 1–3, rescate, difusión, rescate con pérdida, límites 0, 1 y 60). `Resultado.__dict__` viejo igual al de `correr` nuevo y al de `avanzar` tick a tick en los 108. Los 4 modos de madre; motivos verificada, verificadora_fallo y límite. Abortado, aparte con el caso de `test_motor.py:172`: igual, y con el `FIN` entregado. El subconjunto de 36 de la orquestadora da lo que ella dice. |
| **B-2** Mismos cuadros | **PASA** (medido por el revisor); la suite cubre menos de lo declarado | Cuadros en vivo iguales a `cuadros()` en los 96 casos con ticks. Con límite 0, `cuadros()` lanza `ValueError` y en vivo hay 1 cuadro: no hay con qué comparar. |
| **B-3** Nada publicado cambia | **PASA** | 409 del gemelo (1 deseleccionada), 7 del oráculo, 125 de QA; `comparar.py --completo` PASA (modos 9/9, rescate 9/9 CSV). |
| **B-4** La ventana en vivo | **PASA** en lo funcional | `medir_en_vivo.py` (08:49): primer cuadro 498 y 417 ms; velocidad real 0,99–1,00 / 1,99 / 3,89–3,94 / 7,70–7,73; repetición a 8, 7,90–7,91; controles visibles, 572 × 648. Redacción de la evidencia: H1, H4, H5. |
| **B-5** Límites declarados | **PASA** | `--en-vivo --motor hilos`: "Error: --en-vivo usa el motor determinista…", código 2. Escala `tau_max` (prueba). |
| Evidencia, regla F-028 | **NO PASA** | H1 (mecanismo no sostenido), H2 (sección inexistente), H4 y H5 (método). |

## Lo pedido en particular

1. `avanzar()` es equivalente al bucle viejo, también al cerrar (FIN, límite, abortado).
2. La repetición (opción A) no cambia: con `completo=True`, `ir_a`, `alternar` y `tic` hacen lo mismo; en la repetición no se
   llama a `crecer`. Pasan `test_visor.py` y las 27 pruebas de QA del visor.
3. Casos límite, todos bien: termina en un ▶| (rótulo final, se detiene; otro ▶| no hace nada); ⏭ mientras reproduce
   (336 de 336, en pausa, sin temporizador, rótulo final); deslizador a 500 con 11 cuadros calculados (recorta a 10 y
   pausa; no puede moverse durante un cálculo: Tk tiene un solo hilo); límites 0, 1 y 2 (1, 2 y 3 cuadros, "se agotó el
   límite", sin errores, también con ⏭, ▶|, ◀, ⏮); último cuadro por `_tic` (el rótulo final aparece un intervalo después,
   en el mismo cuadro; ninguna prueba cubre ese camino).
4. La medición B-4 cumple F-035 en lo esencial, con H4 y H5.
5. Pruebas de QA intermitentes: la atribución al foco se sostiene y no hay señal de que B empeore algo. Sin interferencia,
   4/4 corridas pasan con el código actual y 4/4 con `cc92c26` (más una corrida completa de 125); no reprodujo el "2 de 3".
   Con un proceso que roba el foco cada 50 ms: fallan 3 de 7 corridas con el código actual y 2 de 7 con `cc92c26` (en los
   dos órdenes). Solo fallan pruebas que envían teclas tras `focus_force`. El diff no toca el teclado ni el foco. La parte
   de los temporizadores no la aisló.

## Hallazgos

- **H1 (media, F-028).** "En vivo, eso congelaba la ventana en el primer ▶" (evidencia, `metricas.py`, docstring de la
  prueba). El tick de 4717 ms salió de `costo_tick` (sin ventana); `__main__.py:22` importa `metricas` al arrancar. Medido
  con el `metricas.py` viejo: por el camino de la orden, arranque 6477 ms y primer tick 1,2 ms; sin importar `__main__`,
  primer tick 4355 y 4316 ms (con la corrección, 7,7 y 9,2 ms); arranque con la corrección, 583 ms. Redacción propuesta:
  "Si el visor en vivo se abre en un proceso que todavía no cargó `metricas` (por ejemplo `medir_en_vivo.py` o las
  pruebas), el primer ▶ esperaba esa carga (≈ 4,3–4,7 s en el primer tick, medido sin ventana). Con
  `python -m aco_gemelo visor --en-vivo` la espera ocurría al arrancar, antes de abrir la ventana, porque `__main__.py`
  importa `metricas`. Con la corrección, el arranque de la orden baja de ≈ 6,5 s a ≈ 0,6 s (medido importando
  `aco_gemelo.__main__`)." Consecuencia no medida de extremo a extremo: los tiempos de apertura del manual 07 ("entre unos
  6 y 15 segundos") probablemente quedaron viejos.
- **H2 (media-baja).** "Después del cambio: ver la sección final": esa sección no existe.
- **H3 (baja).** B-2 en la suite usa solo la semilla 2 y la variante "archivo"; los 27 casos de B-1 comparan `avanzar` con
  `correr`, que ya es `avanzar` en un bucle; la equivalencia con el bucle viejo descansa en un script del scratchpad.
  Propuesta: parametrizar B-2 y guardar en `docs/informes/` el script contra `cc92c26`.
- **H4 (baja, F-035).** A 8 cuadros/s se contaron 40–52 cuadros (no 40); las corridas 0 a 3 las hizo una versión anterior
  del script (modificado a las 07:43:03), sin declararlo; el costo del tick se mide sin ventana.
- **H5 (baja).** La lectura a 8 cuadros/s elige el corte. Redacción propuesta: "Las 8 mediciones a 8 cuadros/s de las
  corridas 0 a 3 van de 4,79 a 7,74; las 6 de las corridas 4 a 6, de 7,06 a 7,64. En 5 de las 8 primeras el bucle contó
  entre 42 y 52 cuadros (en las corridas 4 a 6, 40 o 41): la ventana no alcanzaba a dibujar a tiempo. No se midió por qué."
  Perfil por cuadro del revisor: `mostrar` 72–73 ms de mediana en vivo y en repetición; el tick suma 2–4 ms; velocidad
  real 7,70–7,74 en vivo frente a 7,90–7,93 en repetición.
- **H6 (leve, higiene de pruebas).** `test_reproducir_en_vivo…` llama a `v._tic()` con un temporizador pendiente, que queda
  huérfano: 458 mensajes "invalid command name …_tic" junto a `test_visor.py`, frente a 1 sin ella. No es defecto del
  producto.
- **H7 (observación).** ⏭ en vivo bloquea la ventana mientras calcula: 826–1405 ms para ensayos de 294–455 ticks; con
  6000 ticks, más (no medido). La evidencia no lo menciona.

## Mutantes

Reprodujo m1–m5 con equivalentes propios y agregó 6 (ir_a sin `completo`; tic que se detiene en el último calculado;
`_tic` sin `_calcular`; `final` sin `terminado`; límite `<=`; `siguiente` sin `_calcular`): las pruebas detectan los 11
(m4 solo por `test_al_cerrar_todas_reciben_el_fin`).

## Lo que no pudo comprobar

`test_notebook.py`; las cifras exactas de 4717 ms y 6,4 s (solo en la consola; reprodujo el fenómeno: 4316–4355 ms, e
importar statsmodels solo, 4590 ms); el "2 de 3" de QA en la situación de la orquestadora; el aspecto de la ventana a ojo;
otras pantallas; ⏭ con 6000 ticks.

## Lo que hizo la orquestadora con esto (2026-12-03 09:04 -0500)

H1, H2, H4, H5 y H7: corregidos en `evidencia_en_vivo.md` con la redacción del revisor (H1 también en `metricas.py` y en la
prueba). H3: B-2 parametrizado en los 27 casos de B-1 y `docs/informes/comparar_con_cc92c26.py` (84 ensayos, PASA). H6:
`_tic_a_mano` cancela el temporizador pendiente (0 mensajes "invalid command name" con `test_en_vivo.py` y `test_visor.py`
juntos; 84 pruebas en PASA). Pendiente: los tiempos de apertura del manual 07 (H1).
