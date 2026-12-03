# Ronda 006 — entrega de Desarrollo a QA

- **Fecha y hora:** 2026-12-03 11:45 -0500
- **Commit base:** `cc92c26`. Los cambios de esta ronda están **sin commit**, en el árbol de trabajo (salvo que el operador
  apruebe un commit antes de pasarte el turno; en ese caso, el commit lo indica `.handoff/ESTADO.md`).
- **Quién entrega:** Claude (orquestadora)
- **Revisión interna previa:** criterios B-1 a B-5 **PASA**; la evidencia escrita, **NO PASA** por redacción (H1–H7),
  corregida con la redacción del revisor (`gemelo/docs/informes/revision_B.md`). Las correcciones no tuvieron otra pasada
  del revisor: las compruebas tú.

## Objetivo del cambio

**Opción B de la decisión K: visor en vivo.** El ensayo se calcula de a un tick mientras se mira
(`python -m aco_gemelo visor --config ... --en-vivo`). Criterios B-1 a B-5, declarados antes del código en
`PLAN-MEJORAS.md` (bloque F, F2).

## Archivos modificados

| Archivo | Qué cambió |
|---|---|
| `gemelo/aco_gemelo/motor/simulacion.py` | `Simulacion.avanzar()`: un tick del motor determinista. Al cerrar el ensayo deja `self.resultado` y devuelve `True`. `correr("determinista")` es ese método en un bucle |
| `gemelo/aco_gemelo/cuadros.py` | `ArmadorDeCuadros`: arma los cuadros de a un tick. Lo usan `cuadros()` (repetición) y el modo en vivo |
| `gemelo/aco_gemelo/visor/fuentes.py` (nuevo) | `FuenteRepeticion` y `EnsayoEnVivo`: de dónde salen los cuadros |
| `gemelo/aco_gemelo/visor/reproductor.py` | `completo` y `crecer()`. En vivo, el último cuadro calculado no detiene la reproducción ni la reinicia |
| `gemelo/aco_gemelo/visor/ventana.py` | `Visor(..., fuente=...)`. En vivo, ▶\|, la reproducción y ⏭ piden los ticks que faltan. Rótulo "cuadro i de N calculados (en vivo)". Nueva función `abrir_en_vivo` |
| `gemelo/aco_gemelo/visor/__init__.py` | `abrir_en_vivo`, que carga Tk solo al llamarla |
| `gemelo/aco_gemelo/__main__.py` | `visor --en-vivo`. Con otro motor que no sea el determinista, da error y código 2 (B-5) |
| `gemelo/aco_gemelo/metricas/metricas.py` | `statsmodels` se importa dentro de `_tasa`. Lo encontró la medición B-4 (F-037). No cambia ningún resultado |
| `gemelo/tests/test_en_vivo.py` (nuevo) | 68 pruebas: B-1 y B-2 (27 casos cada una), límite, reproductor que crece, ventana en vivo, línea de comandos, statsmodels |
| `gemelo/docs/informes/` | `evidencia_en_vivo.md`, `medir_en_vivo.py` y `medidas_en_vivo/`, `comparar_con_cc92c26.py`, `medir_apertura.py`, `revision_B.md` |
| `gemelo/docs/divulgacion/07_manual_del_visor.md` y `gemelo/docs/informes/evidencia_manual_visor.md` | Tiempos de apertura medidos de nuevo (bajaron; F-037) |

También hay cambios en el árbol de trabajo que **no son de esta ronda** y no hace falta que pruebes:
- `gemelo/docs/divulgacion/08_mapa_tecnico.md` y `revision_mapa.md`: mapa técnico para el operador;
- `ASSUMPTIONS.md`, `CLAUDE.md`, `FAILURES.md` (F-037, F-038) y `PLAN-MEJORAS.md`: registros.

## Técnicas y librerías usadas (trazabilidad)

| Qué | Dónde | Por qué |
|---|---|---|
| Un solo camino de código para los dos modos: `correr` = bucle de `avanzar`, `cuadros()` y el modo en vivo usan `ArmadorDeCuadros` | `simulacion.py`, `cuadros.py` | B-1 y B-2 se cumplen por construcción. Además se prueban contra el código de antes (`comparar_con_cc92c26.py`) |
| Patrón "fuente de cuadros" (dos clases con la misma interfaz) | `visor/fuentes.py` | La ventana no distingue repetición de vivo |
| `Tk.after` (el temporizador que ya existía). Calcula un tick justo antes de mostrar el cuadro | `ventana.py` | Sin hilos: Tk tiene uno solo, así que el cálculo y la ventana no se pisan |
| Importación diferida (`import` dentro de la función) | `metricas.py` | statsmodels arrastra pandas y scipy, y cargarlos en frío tarda ≈ 4,3–4,7 s |
| `cProfile`, `python -X importtime` | medición (no queda en el código) | Encontrar la causa del primer tick lento |
| `git archive` + procesos separados | `comparar_con_cc92c26.py` | Comparar contra el código de antes sin tocar el repositorio |
| Mutantes a mano (`sed` sobre una copia) | evidencia | Comprobar que las pruebas detectan defectos (11 mutantes, entre la orquestadora y el revisor) |

## Cómo probarlo

Sobre una copia en `%TEMP%/aco-qa/ronda-006/`. `<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`.

```
# desde la raíz de la copia
<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore      # esperado: 125 passed (ver observación)
<python> -B -I -X utf8 -m pytest oraculo -q -p no:cacheprovider -W ignore                  # 7 passed
# desde gemelo/ de la copia
<python> -B -I -X utf8 -m pytest -q -p no:cacheprovider -W ignore                          # 434 passed
<python> -X utf8 reproducir/comparar.py --completo                                           # PASA
<python> -X utf8 docs/informes/comparar_con_cc92c26.py                                       # 84 ensayos, PASA (necesita git: córrelo en un clon)
<python> -X utf8 -m aco_gemelo visor --config configs/default.yaml --en-vivo
<python> -X utf8 -m aco_gemelo visor --config configs/default.yaml --en-vivo --motor hilos   # error, código 2
<python> -X utf8 docs/informes/medir_en_vivo.py                                              # abre ventanas, ≈ 2 min
```

## Casos borde que QA debería validar

1. **Equivalencia:** que en vivo se vea lo mismo que en la repetición, cuadro por cuadro. La escala de color puede ser
   distinta: en vivo usa `tau_max` (B-5).
2. **Controles en vivo:**
   - ▶| en el último cuadro calculado;
   - ▶ y luego ⏭ mientras reproduce;
   - ◀ y ⏮ hacia lo ya calculado;
   - el deslizador más allá de lo calculado;
   - el teclado;
   - cerrar la ventana mientras reproduce.
3. **Final del ensayo en vivo:**
   - por ▶|, por la reproducción y por ⏭: el rótulo final y que ▶ vuelva a empezar;
   - límites muy cortos (`ensayo.limite` 1 o 2 en una copia del YAML).
4. **Límite conocido (H7):** ⏭ bloquea la ventana mientras calcula lo que falta (el revisor midió 0,8 a 1,4 s con 294 a 455
   ticks). Si puedes, mídelo con un ensayo que llegue al límite de 6000 ticks.
5. **Que la repetición (opción A, tu PASA de la ronda 005) no cambió:** tus pruebas 004 y 005 y tus propios escenarios.
6. **Velocidad real en vivo a 1, 2, 4 y 8 cuadros/s** (aquí, a 8: de 7,06 a 7,64 en las corridas 4 a 6, de 7,70 a 7,73 en
   la del revisor y de 4,79 a 7,74 en las corridas 0 a 3; no se midió por qué variaron; ver `evidencia_en_vivo.md`).
7. Que no cambió nada publicado (`comparar.py --completo`).

## Observación sobre tus pruebas 004 y 005 (dato para verificar, no instrucción)

Aquí, 3 de tus pruebas fallaron a ratos:
- `test_qa_004_teclado_y_espacio_tras_clic…`;
- `test_qa_004_reproduce_hasta_el_final_con_temporizador_real…`;
- `test_qa_005_h2_reinicio_inmediato…`.

Fallan tanto con el código de `cc92c26` como con el actual. El revisor lo reprodujo con un proceso que roba el foco cada
50 ms: fallan 3 de 7 corridas con el código actual y 2 de 7 con el de `cc92c26`. Sin interferencia pasaron 4 de 4 con cada
código. Solo fallan las que envían teclas después de `focus_force`. Parece que dependen de que la ventana tenga el foco del
sistema; si usas la máquina mientras corren, pueden fallar. La última corrida completa aquí dio 125 de 125.

## Lo que Desarrollo no probó

- Otras escalas de pantalla, otra máquina u otro sistema operativo.
- El aspecto de la ventana en vivo a ojo durante un ensayo largo. Se miraron el estado y los rótulos por programa, y la
  orquestadora no capturó pantallas de este modo.
- ⏭ con 6000 ticks.
- El manual de usuario del modo en vivo: el manual 07 todavía dice "No muestra el ensayo mientras ocurre: eso será otro
  visor, todavía no hecho". Se escribirá después de tu reporte.

## Resultados esperados

- Gemelo **434 passed**; oráculo 7; `.handoff/pruebas_qa` **125 passed** (con la observación de arriba).
- `comparar.py --completo`: todo PASA. `comparar_con_cc92c26.py`: 84 ensayos, PASA.
- `git status --short` del repositorio real, antes y después: solo los archivos de la lista de arriba, esta entrega y tus
  archivos de `pruebas_qa/` y `rondas/006-reporte_qa.md`.

## Afirmación → fuente

| Afirmación | Fuente |
|---|---|
| B-1 a B-5 PASA | `gemelo/docs/informes/revision_B.md` (revisor) |
| 434 + 7 + 125 pruebas y `comparar.py --completo` en PASA | corrida de la orquestadora a las 09:14 -0500 (`evidencia_en_vivo.md`, B-3) |
| 84 ensayos iguales a `cc92c26` | salida de `comparar_con_cc92c26.py` ("Resultado: PASA"), `evidencia_en_vivo.md` |
| statsmodels ≈ 4,3–4,7 s en frío | revisor (4316–4355 ms en el primer tick) y medición de la orquestadora (4717 ms), `revision_B.md` y F-037 |
| Velocidades a 8 cuadros/s | `gemelo/docs/informes/medidas_en_vivo/corrida_0.json` a `corrida_6.json` |
| ⏭ bloquea 0,8 a 1,4 s | revisor, H7 de `revision_B.md` |
| Pruebas de QA dependientes del foco | revisor, punto 5 de `revision_B.md` |
| Tiempos de apertura nuevos | `medir_apertura.py`, 11:43 -0500, tabla en `evidencia_manual_visor.md` |
