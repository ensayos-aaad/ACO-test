# Revisión de la corrección de H1 y H2 de la ronda 006 (antes de la ronda 007)

Informe del revisor (sesión 7, 2026-12-03), guardado por la orquestadora. Lo revisado estaba sin commit sobre `8ca2eb5`. El
revisor no modificó nada del repositorio. Sus scripts y mutantes están en el scratchpad de la sesión (`r007/`).

**Resultado general:** el código está bien. Lo frenan una prueba que no detecta H1 y cinco textos leves que dicen de más o
quedaron viejos.

## Veredictos

| Punto | Veredicto |
|---|---|
| 1. Es la opción (b), conserva B-1 y B-2; `terminado`, `resultado` y `avanzar` se comportan bien en todos los cierres y caminos | **PASA** |
| 2. La repetición no cambia; H1 no rompe la repetición ni el modo en vivo sin terminar | **PASA** |
| 3. Las 11 pruebas prueban lo que dicen | **NO PASA** (H-A); las otras 10 sí |
| 4. Efectos laterales | **PASA**, con un comentario viejo (H-C) y observaciones |
| 5. F-028 en los textos nuevos | **NO PASA** (H-B a H-F, leves) |

## Evidencia de los puntos 1 y 2

- **Formas de cerrar × caminos de la ventana** (`caminos.py`). Casos: límites 0, 1, 2 y 6000; verificada; verificadora
  asentada justo en el límite (`limite=49`); verificadora falló; abortado.
  - Las pulsaciones de ▶| y los tics necesarios para cerrar son exactamente `ticks_total` (0, 1, 2, 49, 49, 440, 3; con
    6000, 3 desde 5997). No hay paso extra.
  - ⏭ deja el final correcto en todos los casos, y al terminar todo está bien: rótulo final, sin "en vivo", botón ▶, sin
    temporizador y `resultado` igual al esperado.
  - ◀ y el deslizador a 0 no calculan nada. Al volver hacia adelante, siguen haciendo falta exactamente `ticks_total`
    pulsaciones de ▶|.
  - ▶ después del final vuelve a empezar desde 0. Con límite 0, queda en pausa.
- **Límite 6000, solo la fuente:** 6000 llamadas a `avanzar` hasta `terminado`, con resultado y cuadros iguales y sin paso
  extra.
- **B-1 y B-2 fuera de la suite:** 60 casos (3 configuraciones × semillas 3 a 7 × 4 modos de la madre); `distintos: []`.
- **Comparación con `cc92c26`:** `comparar_con_cc92c26.py`, 84 ensayos, PASA.
- **Corridas:**
  - gemelo, 444 passed y 1 deseleccionada (sin `test_notebook.py`);
  - oráculo, 7 passed;
  - QA, 147 passed;
  - `test_visor.py` y `test_visual.py` solas, 29 passed.
- **Repetición:** no puede tener un solo cuadro. Con `limite: 0`, `visor` sale con código 2 y el mensaje nuevo de O1.

## Mutantes (`test_en_vivo.py` completo, sobre copias)

| Mutante | Fallan |
|---|---|
| m1: sin `_calcular_uno()` en `__init__` | 41 (10 de las 11 nuevas y 31 anteriores) |
| m2: `terminado` sin la condición de cuadros pendientes | 0; es equivalente (O-1) |
| m3: `resultado` sin la guarda | 0; es equivalente |
| m4: sin las líneas de H1 | **1, solo `test_h1_un_solo_cuadro_terminado_no_reproduce`** |
| m5: `avanzar` sin `_calcular_uno()` | 39 |
| m6: `fuentes.py` de `8ca2eb5` | 10 |
| m7: H1 que nunca reinicia | `test_fin_en_vivo…` y 2 de `test_visor.py` |
| m8: caso abortado sin inyección efectiva | `[abortado]` falla (`'verificada' == 'abortado'`) |
| m9: `fuentes.py` y `reproductor.py` de `8ca2eb5` | 11 de 11 corridas solas (bajo carga: 10 y 1 omitida, O-5) |

## Hallazgos

- **H-A (media).** `test_h1_en_la_ventana_con_limite_0` no detecta H1.
  - Con m4 pasa. La causa: `raiz.update()` tarda 530–940 ms, porque es el primer dibujo. En ese tiempo vence el
    temporizador de 125 ms y `_tic` pausa el visor solo, que es el mismo síntoma de H1.
  - Con el código anterior la prueba falla, pero por la fuente (`assert vivo.terminado`), no por H1.
  - Corrección propuesta: comprobar el estado justo después de `alternar()`, antes de `update()`, y fijar la velocidad
    en 1 antes de `alternar()`.
- **H-B (leve, F-028).** En la evidencia, "Con un ensayo que llegue al límite de 6000 ticks tardaría más; no se midió"
  contradice el párrafo anterior. Redacción propuesta: "Con 6000 ticks: QA midió de 12,2 a 13,2 s y el revisor 10,9 s
  (párrafo anterior; mediciones anteriores a la fuente con un tick por delante, con el mismo número de ticks)." Además,
  las afirmaciones nuevas no están en la tabla "Afirmación → fuente".
- **H-C (leve).** `medir_en_vivo.py:55` quedó viejo: ahora la última llamada no hace nada y el cierre va en la llamada
  anterior, que sí se cuenta (≈ 1 ms en default y aleatorio, semilla 0).
  - Redacción para la evidencia: "Por eso `costo_tick` ya no mide ese primer tick y, en su lugar, cuenta la llamada que
    cierra el ensayo (≈ 1 ms, medido por el revisor en default y aleatorio, semilla 0)."
  - Comentario: `# el último no hace nada (ya no quedaba cuadro); el cierre va en la llamada anterior`.
- **H-D (leve, F-028).** `ventana.py:225`, "el cuadro siguiente se calcula justo antes de mostrarlo", es falso con (b).
  Propuesta: `# en vivo: pasa a mostrar el cuadro que ya estaba calculado y calcula el siguiente (un tick por delante)`.
  Menor: en el rótulo "cuadro i de N calculados (en vivo)" hay uno más calculado que N.
- **H-E (leve, F-028).** El docstring de `Reproductor.alternar` no menciona la excepción nueva. Propuesta: "Si está en el
  último cuadro de un ensayo completo, reproducir vuelve a empezar, salvo que haya un solo cuadro: entonces queda en pausa."
- **H-F (leve, F-028).** F-039 dice "11 pruebas nuevas …, que exigen 0 pasos extra en cada forma de cerrar". Propuesta:
  "11 pruebas nuevas en `tests/test_en_vivo.py`: 6 exigen 0 pasos extra en la fuente en cada forma de cerrar (límites 0, 1
  y 2, verificada, verificadora falló y abortado), 3 lo exigen en la ventana con ▶| y ▶ (límites 1 y 2 y verificada) y 2
  prueban H1. Las 11 fallan con el código anterior, aunque la de H1 en la ventana falla por la fuente, no por H1 (H-A)."

## Observaciones (no piden cambio)

- **O-1:** "el motor cerró" implica que no queda cuadro pendiente, así que m2 y m3 son equivalentes. Solo importarían si se
  llamara a `fuente.sim.avanzar()` desde fuera.
- **O-2:** lo que se inyecte en `fuente.sim` después de crear la fuente llega después del tick 0. Por ejemplo, con una falla
  desde el tick 0, la repetición aborta en el tick 1 y en vivo en el 2. Desde los ticks 1 y 2 sale igual, y QA inyecta en el
  tick 2. Decirlo en la entrega 007.
- **O-3:** el comentario "Con 0 ticks calculados" de `test_qa_006_visor_en_vivo.py:321` (archivo de QA) ahora es inexacto.
  Mencionárselo a QA; no editarlo.
- **O-4:** `primer_cuadro_ms` de `medir_en_vivo.py` ahora incluye el tick 0. Crear la fuente tarda 7,6–9,4 ms la primera
  vez en el proceso y 1,9–2,7 ms la segunda. "Sin calcular ningún tick" vale solo para la tabla vieja.
- **O-5:** el fixture `raiz` convierte cualquier `TclError` de `tk.Tk()` en "omitida: no hay pantalla". Con varios procesos
  a la vez salió 1 omitida; corridas solas, no. Es un defecto anterior y puede esconder una prueba.

## Lo que no pudo comprobar

- `comparar.py --completo` y `test_notebook.py`.
- ⏭ con 6000 ticks en condiciones limpias (con otros tres procesos, 23,6 s).
- Cerrar la ventana a mano con el temporizador real.
- Qué pasa si un tick lanza una excepción a mitad del ensayo en vivo.
