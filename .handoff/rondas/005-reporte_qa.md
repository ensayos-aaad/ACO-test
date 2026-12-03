# Ronda 005 — reporte de QA

<!-- Lo escribe solo QA (Gemini). Desarrollo no lo edita. -->

## Resumen (máximo 5 líneas)

- **Veredicto global:** PASA
- **Conteo:** 8 PASA · 0 NO PASA · 2 NO PROBADO
- **Bloqueantes:** ninguno (H1–H5 de la ronda 004 verificados y cerrados; `366` pruebas del gemelo, `7` del oráculo, `117` previas + `8` nuevas de `pruebas_qa`, `comparar.py --completo` 5/5 en `PASA`, blitting con `0` px de diferencia en 32 combinaciones incluida maximizada y por debajo de 460 px, y velocidad real conservada incluso maximizada).

---

- **Fecha y hora:** 2026-12-02 21:57 -0500
- **Commit base revisado:** `79f2c0a` (cambios de las rondas 004 y 005 sin commit en el árbol de trabajo)
- **Entrega revisada:** `rondas/005-para_qa.md`
- **Carpeta de trabajo:** `%TEMP%/aco-qa/ronda-005/` (`C:\Users\Usuario\AppData\Local\Temp\aco-qa\ronda-005\`)

## `git status --short` antes de la ronda

```
 M .handoff/ESTADO.md
 M ARTEFACTOS.md
 M CLAUDE.md
 M DECISIONES-PRUEBA.md
 M FAILURES.md
 M IDEAS.md
 M PLAN-MEJORAS.md
 M gemelo/REPRODUCIR.md
 M gemelo/aco_gemelo/__main__.py
 M gemelo/aco_gemelo/visual/__init__.py
 M gemelo/aco_gemelo/visual/visual.py
 M gemelo/notebooks/analisis.ipynb
?? .handoff/pruebas_qa/test_qa_004_hallazgos_visor.py
?? .handoff/pruebas_qa/test_qa_004_visor_y_borde.py
?? .handoff/rondas/004-para_qa.md
?? .handoff/rondas/004-reporte_qa.md
?? .handoff/rondas/005-para_qa.md
?? gemelo/aco_gemelo/cuadros.py
?? gemelo/aco_gemelo/visor/
?? gemelo/docs/informes/revision_qa004.md
?? gemelo/docs/informes/revision_r004.md
?? gemelo/tests/test_visor.py
```

## Veredicto por punto

| # | Punto revisado | Estado | Evidencia (comando o archivo) |
|---|---|---|---|
| 1 | Pruebas del visor (`gemelo/tests/test_visor.py`) | PASA | `pytest tests/test_visor.py -q` en `gemelo/` de la copia: `16 passed in 26.69s` (`EXIT=0`) |
| 2 | Suite completa del gemelo | PASA | `pytest -q` en `gemelo/` de la copia: `366 passed in 332.46s (0:05:32)` (`EXIT=0`) |
| 3 | Suite del oráculo | PASA | `pytest oraculo -q` desde la raíz de la copia: `7 passed in 10.58s` (`EXIT=0`) |
| 4 | Pruebas previas de `.handoff/pruebas_qa/` (rondas 000–004, incluidas las 6 de H1/H2) | PASA | `pytest .handoff/pruebas_qa -q` desde la raíz de la copia (antes de añadir las de ronda 005): `117 passed in 217.38s (0:03:37)` (`EXIT=0`) — las 6 pruebas de `test_qa_004_hallazgos_visor.py` que fallaban en la ronda 004 ahora pasan |
| 5 | Grupo 1: cierre de H1–H5 con escenarios propios (achicar < 460 px con/sin madre, tamaño mínimo, maximizada, redimensionar durante reproducción, `minsize`, foco del `Combobox`, docstring `__main__.py` y nota F-032) | PASA | `probe_r005.py` y `test_qa_005_verificacion_r004.py` (`8 passed in 24.80s`): **H1** `0` px distintos en 4 ensayos (`pista_de_baile`, `ausente`, `verificadora_fallo`, `puente_doble`) × 8 tamaños (`inicial`, `maximizada`, `480×420`, `420×360`, `380×320`, `380×290`, `572×300`, `700×290`) y al redimensionar reproduciendo; **H3** `minsize=(380, 290)` acota `300×260`/`220×180`/`150×100` dejando los 9 controles visibles (`issues=[]`); **H4** `takefocus=0`, `<<ComboboxSelected>>` y `<MouseWheel>` devuelven foco a `.` y `<Down>`/`<Right>`/`<space>`/`<plus>` responden; **H5** `__main__.py:9` documenta `visor` y `005-para_qa.md:20` corrige `79f2c0a` |
| 6 | Grupo 2: velocidad real tras el arreglo de H1 (inicial, maximizada y achicada) y dibujo al tamaño inicial | PASA | Medición con bucle real `mainloop`/`after` durante 5 s sobre `configs/default.yaml`: inicial (`572×648`) **`0,99 · 1,97 · 3,93 · 7,84`** cuadros/s; maximizada (`1366×705`) **`0,98 · 1,97 · 3,92 · 7,72`** cuadros/s (para 1, 2, 4 y 8 pedidos); achicada mínima (`380×290`, 3–4 s) `0,98 · 1,96 · 3,82 · 7,40` cuadros/s; dibujo inicial `0` px distintos |
| 7 | Grupo 3: el arreglo de H2 no rompe reproducir desde el final ni el temporizador | PASA | `probe_r005.py` y `test_qa_005_verificacion_r004.py`: `fin()`, `siguiente()` y deslizador al último cuadro mientras reproduce detienen de inmediato (`al_final=True`, `reproduciendo=False`, botón `▶`, `_temporizador=None`); pulsar `<space>` acto seguido reinicia en `0`, arma `_temporizador` y avanza cuadros reales con `after()`; `Reproductor(1)` se comporta sin errores |
| 8 | Grupo 4: nada publicado cambió (`comparar.py --completo`) y lanzamiento CLI real de `visor` | PASA | `reproducir/comparar.py --completo`: 5/5 `PASA` (`EXIT=0`); CLI `python -X utf8 -m aco_gemelo visor --config configs/default.yaml` abre la ventana real y cierra limpio con `WM_CLOSE` (`rc=0`, `err=''`) |
| 9 | Grupo 5: otra escala de pantalla (DPI distinto de 100 %), otra máquina u otro sistema operativo | NO PROBADO | Solo probado en este Windows 10 con pantalla `1366×768` al 100 % y Python 3.12.7 (`aco-gemelo`) |
| 10 | Manejo con ratón físico de humano y teclado numérico físico (`KP_Add` / `KP_Subtract`) | NO PROBADO | Probado sobre ventana real de Tk con `event_generate` y cierre `WM_CLOSE` |

## Hallazgos (del más grave al más leve)

Sin hallazgos nuevos (bloqueantes ni no bloqueantes) en esta ronda.

Nota menor (solo informativa, para cuando se actualicen los registros al cerrar el commit): `ARTEFACTOS.md:54` sigue mencionando `98 pruebas del QA externo` (con las rondas 004 y 005 son `125` en `.handoff/pruebas_qa/`).

## Pruebas nuevas en `pruebas_qa/`

| Archivo | Qué prueba | Resultado con el código actual |
|---|---|---|
| `test_qa_005_verificacion_r004.py` | 8 pruebas de regresión sobre H1–H4: `minsize` frente a intentos `300×260` y `220×180` verificando los 9 controles visibles (H3); foco devuelto a la ventana tras `<<ComboboxSelected>>` y respuesta de `<Down>`/`<Right>`/`<space>` (H4); `fin()` y `siguiente()` mientras reproduce + reinicio inmediato con `<space>` y temporizador real (H2 + grupo 3); blitting exacto (`0` px distintos) en `380×290`, `700×290`, maximizada, redimensionando durante reproducción y con `verificadora_fallo` (`aleatorio.yaml --semilla 3`) achicada a `380×290` (H1). Las pruebas con Tkinter se saltan si no hay pantalla | PASA (`8 passed in 24.80s`) |

Comandos ejecutados en la copia (`%TEMP%/aco-qa/ronda-005/`, desde la raíz):
```
C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore
# (antes de añadir test_qa_005_verificacion_r004.py): 117 passed in 217.38s (0:03:37)

C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_005_verificacion_r004.py -q -p no:cacheprovider -W ignore
# 8 passed in 24.80s (total acumulado en .handoff/pruebas_qa: 125 pruebas)
```

## Lo que no se pudo comprobar

- Escalas de pantalla distintas del 100 % (DPI alto en Windows), otra máquina, Linux/macOS o entorno sin pantalla real.
- Uso con ratón físico de un humano y teclado numérico físico (`KP_Add` / `KP_Subtract`).

## `git status --short` después de la ronda

```
 M .handoff/ESTADO.md
 M ARTEFACTOS.md
 M CLAUDE.md
 M DECISIONES-PRUEBA.md
 M FAILURES.md
 M IDEAS.md
 M PLAN-MEJORAS.md
 M gemelo/REPRODUCIR.md
 M gemelo/aco_gemelo/__main__.py
 M gemelo/aco_gemelo/visual/__init__.py
 M gemelo/aco_gemelo/visual/visual.py
 M gemelo/notebooks/analisis.ipynb
?? .handoff/pruebas_qa/test_qa_004_hallazgos_visor.py
?? .handoff/pruebas_qa/test_qa_004_visor_y_borde.py
?? .handoff/pruebas_qa/test_qa_005_verificacion_r004.py
?? .handoff/rondas/004-para_qa.md
?? .handoff/rondas/004-reporte_qa.md
?? .handoff/rondas/005-para_qa.md
?? .handoff/rondas/005-reporte_qa.md
?? gemelo/aco_gemelo/cuadros.py
?? gemelo/aco_gemelo/visor/
?? gemelo/docs/informes/revision_qa004.md
?? gemelo/docs/informes/revision_r004.md
?? gemelo/tests/test_visor.py
```
