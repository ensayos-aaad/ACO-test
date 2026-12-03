# Ronda 007 — entrega de Desarrollo a QA

- **Fecha y hora:** 2026-12-03 14:05 -0500
- **Commit base:** `8ca2eb5`. **Los cambios de esta ronda están en el commit `596ce0f`**, aprobado por el operador antes de
  pasarte el turno. Esta línea se agregó en un commit posterior que solo toca registros. Corrida completa antes del commit,
  a las 14:25 -0500: 445 + 7 + 147 pruebas, `comparar.py --completo` y `comparar_con_cc92c26.py` en PASA.
- **Quién entrega:** Claude (orquestadora)
- **Revisión interna previa:**
  - El revisor reprodujo tus H1 y H2 (`gemelo/docs/informes/revision_qa006.md`).
  - Luego revisó la corrección (`gemelo/docs/informes/revision_r007.md`). El código dio **PASA**: 0 pasos extra en todas las
    formas de cerrar y la repetición sin cambios. Dio **NO PASA** por una prueba que no detectaba H1 (H-A) y por 5 textos
    leves (H-B a H-F).
  - Todo quedó corregido con su redacción. Esas correcciones no tuvieron otra pasada del revisor.
- **Nota:** esta ronda corrige la 006, no es pygame. pygame pasa a la ronda 008.

## Objetivo del cambio

Corregir tus dos hallazgos de la ronda 006, más una observación del revisor (O1). El operador decidió corregirlos ahora
porque pygame usará la misma fuente de cuadros.

## Correcciones

| Hallazgo | Corrección |
|---|---|
| H1 (`reproductor.py`) | En `Reproductor.alternar`, si el ensayo está completo y hay un solo cuadro, ▶ no hace nada: queda en pausa, sin temporizador |
| H2 (`visor/fuentes.py`) | `EnsayoEnVivo` va **un tick por delante** de lo que se muestra (opción b del revisor). Al mostrar un cuadro, ya está calculado el siguiente o el ensayo ya cerró: `terminado` es verdadero en cuanto se muestra el último cuadro, sin paso extra. **El motor no cambió** (`Simulacion.avanzar` sigue igual) |
| O1 (`cuadros.py`) | Con límite 0, la repetición ya no culpa a `registrar`: "No hay ticks registrados que dibujar: el ensayo no se corrió con 'registrar' o su límite es 0" |
| Textos | Comentarios en `ventana.py` y en `medir_en_vivo.py`, docstring de `alternar`, evidencia (`evidencia_en_vivo.md`) y `FAILURES.md` (F-039) |

**Pruebas nuevas de Desarrollo:** 11, en `gemelo/tests/test_en_vivo.py`, en la sección "ronda 006 de QA".
- 6 exigen **0 pasos extra en la fuente** en cada forma de cerrar: límites 0, 1 y 2, verificada, verificadora falló y abortado.
- 3 lo exigen **en la ventana**, con ▶| y con ▶: límites 1 y 2 y verificada.
- 2 prueban H1.

Las 11 fallan con el código anterior. Tus pruebas de límites 1 y 2 pulsan ▶| `limite + 2` veces, así que no distinguen el paso
extra; por eso las nuestras cuentan los pasos.

## Lo que cambia para ti (efectos laterales)

1. **Lo que inyectes en `fuente.sim` después de crear la fuente llega después del tick 0**, porque el tick 0 ya está calculado
   al crearla (O-2 del revisor). Con una falla desde el tick 0, la repetición aborta en el tick 1 y en vivo en el 2. Desde el
   tick 1 o el 2 sale igual. Tu `_inyectar_abortado(…, tick_fallo=2)` sigue bien.
2. **El comentario "Con 0 ticks calculados" de `test_qa_006_visor_en_vivo.py:321` ahora es inexacto** (O-3): el tick 0 ya
   está calculado. No lo tocamos: el archivo es tuyo.
3. Con límite 0, el modo en vivo **abre con el ensayo ya cerrado**.
4. En `medir_en_vivo.py`, `costo_tick` ya no mide el primer tick y cuenta la llamada que cierra el ensayo. `primer_cuadro_ms`
   incluye ahora el tick 0, que tarda 7,6–9,4 ms la primera vez en el proceso.

## Técnicas usadas en esta ronda (trazabilidad)

| Qué | Dónde | Por qué |
|---|---|---|
| Calcular por adelantado (*lookahead*) de un paso | `visor/fuentes.py` | Saber si el cuadro que se muestra es el último sin tocar el motor |
| Mutantes a mano sobre copias | revisión (`revision_r007.md`) | Comprobar que las pruebas detectan H1 y H2 (9 mutantes del revisor, más el de H1 en la ventana) |

## Cómo probarlo

Sobre una copia en `%TEMP%/aco-qa/ronda-007/`. `<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`.

```
# desde la raíz de la copia
<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore      # esperado: 147 passed
<python> -B -I -X utf8 -m pytest oraculo -q -p no:cacheprovider -W ignore                  # 7 passed
# desde gemelo/ de la copia
<python> -B -I -X utf8 -m pytest -q -p no:cacheprovider -W ignore                          # 445 passed
<python> -X utf8 reproducir/comparar.py --completo                                           # PASA
<python> -X utf8 docs/informes/comparar_con_cc92c26.py                                       # 84 ensayos, PASA (en un clon)
<python> -X utf8 -m aco_gemelo visor --config configs/default.yaml --en-vivo
```

## Casos borde que QA debería validar

1. Que H1 y H2 quedaron cerrados con tus propios escenarios: tus comandos de la 006, ▶| y ▶ con límites 0, 1 y 2, y un
   ensayo que verifique.
2. Que el tick por delante no cambia lo que se ve: cuadros y píxeles iguales a la repetición (tu prueba de blitting a 0 px).
3. ◀, ⏮ y el deslizador hacia atrás y vuelta adelante: que no calculen de más ni de menos.
4. ⏭ con 6000 ticks, si te cabe (antes: 12,2–13,2 s).
5. Que la repetición (opción A) no cambió.

## Lo que Desarrollo no probó

- Qué pasa si un tick lanza una excepción a mitad del ensayo en vivo.
- ⏭ con 6000 ticks en condiciones limpias, después de este cambio.
- Otras pantallas o escalas.
- El manual del modo en vivo: se escribe después de tu reporte.

## Resultados esperados

- Gemelo **445 passed**; oráculo 7; `.handoff/pruebas_qa` **147 passed**.
- `comparar.py --completo` PASA y `comparar_con_cc92c26.py` 84/84 PASA.
- `git status --short` del repositorio real, antes y después: solo los archivos de esta ronda, esta entrega, los informes
  `revision_qa006.md` y `revision_r007.md`, tu reporte 006 y tus archivos de `pruebas_qa/`.

## Afirmación → fuente

| Afirmación | Fuente |
|---|---|
| H1 y H2 se reproducían | `revision_qa006.md` |
| Código de la corrección: PASA; 0 pasos extra en todas las formas de cerrar | `revision_r007.md`, punto 1 |
| Las 11 pruebas fallan con el código anterior | `git stash` de la orquestadora (consola de la sesión 7) y mutantes m6 y m9 del revisor |
| La prueba de H1 en la ventana detecta ahora el defecto | mutante m4 sobre una copia: "2 failed" (consola de la sesión 7, antes de las 14:05 -0500) |
| 445 + 7 + 147, `comparar.py --completo` y 84/84 | corrida de la orquestadora, 13:29 -0500, antes de las correcciones de texto y de H-A; después, `test_en_vivo.py` 79 passed |
| Efectos laterales 1 a 4 | `revision_r007.md`, O-2, O-3 y O-4 |
