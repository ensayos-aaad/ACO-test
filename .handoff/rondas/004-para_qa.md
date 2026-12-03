# Ronda 004 — entrega de Desarrollo a QA

- **Fecha y hora:** 2026-12-02 17:54 -0500
- **Commit base:** `79f2c0a`. Los cambios de esta entrega están **sin commit**, en el árbol de trabajo (`git diff 79f2c0a` y
  los archivos sin seguimiento de `git status`).
- **Quién entrega:** Claude (orquestadora)
- **Revisión interna previa:** NO PASA → corregida antes de entregar (`gemelo/docs/informes/revision_r004.md`, F-033). La
  versión corregida no tuvo otra pasada del revisor: esta ronda es esa comprobación.

## Objetivo del cambio

**Opción A de la decisión K** (`DECISIONES-PRUEBA.md`, bloque F1 de `PLAN-MEJORAS.md`): un **visor de repetición** que corre un
ensayo y lo muestra cuadro a cuadro en una ventana, con Tkinter y matplotlib incrustado, **sin dependencias nuevas**. Para eso,
el dibujo dejó de fijar el modo "Agg" para todo el proceso y los datos de cada tick pasaron a un módulo sin dependencias
gráficas. Es la base de B (visor en vivo, ronda 005) y de pygame (ronda 006). **No cambia la lógica del gemelo ni nada
publicado.**

## Archivos

| Archivo | Qué cambió |
|---|---|
| `gemelo/aco_gemelo/cuadros.py` (nuevo) | `Cuadro`, `cuadros`, `feromona_maxima`, `texto_cuadro`: los datos por tick, sin matplotlib |
| `gemelo/aco_gemelo/visual/visual.py`, `__init__.py` | Sin `matplotlib.use("Agg")`; API orientada a objetos (`nueva_figura`, `preparar_figura`, `dibujar`); `dibujar` partido en `_ejes`, `_estatico`, `_dinamico`; `DibujoIncremental` para el visor; `_pastilla` con `add_artist` |
| `gemelo/aco_gemelo/visor/` (nuevo) | `reproductor.py` (lógica sin ventana), `ventana.py` (Tkinter, blitting), `__init__.py` |
| `gemelo/aco_gemelo/__main__.py` | Orden `visor` (`--config`, `--semilla`, `--motor`) |
| `gemelo/tests/test_visor.py` (nuevo) | 11 pruebas |
| `gemelo/REPRODUCIR.md` | §2.7 "ver un ensayo en una ventana"; 361 pruebas |
| `gemelo/notebooks/analisis.ipynb` | Solo un comentario de la celda de configuración |
| Registros | `DECISIONES-PRUEBA.md` (K), `PLAN-MEJORAS.md` (F), `IDEAS.md` (dos ideas del operador, **no son parte de la revisión**), `ARTEFACTOS.md`, `CLAUDE.md`, `FAILURES.md` (F-033) |

**Pendiente de rondas anteriores, sin efecto en el comportamiento (F-032):** en `815e629` cambió solo un comentario de
`gemelo/reproducir/comparar.py` (tiempo de `--completo`: "≈ 3–4 min en total"). Se anota aquí para que QA lo vea.

## Técnicas y librerías usadas (trazabilidad, a pedido del operador)

| Qué | Dónde | Por qué |
|---|---|---|
| `tkinter` y `tkinter.ttk` (biblioteca estándar, Tk 8.6) | `visor/ventana.py` | Ventana, controles nativos, temporizador `after()` y teclado |
| `matplotlib.backends.backend_tkagg.FigureCanvasTkAgg` | `visor/ventana.py` | Lienzo de matplotlib dentro de la ventana |
| `matplotlib.figure.Figure` + `FigureCanvasAgg` (API orientada a objetos) | `visual/visual.py` | Dibujar y guardar archivos sin fijar el modo de dibujo de todo el proceso |
| **Blitting** (`copy_from_bbox`, `restore_region`, `draw_artist`, `blit`, artistas "animados") | `visor/ventana.py`, `visual.DibujoIncremental` | Repintar solo lo que cambia: de ≈ 430 a ≈ 70–90 ms por cuadro |
| `add_artist` en lugar de `add_patch` | `visual._pastilla` | `add_patch` recalcula los límites de datos con curvas de Bézier en cada pastilla (era casi todo el tiempo de un cuadro); los límites ya están fijos |
| Rearmar el temporizador antes de dibujar | `visor/ventana.py` (`_tic`) | Que el intervalo no sume el tiempo de dibujo |
| Lógica separada de la interfaz | `visor/reproductor.py` | Probarla sin pantalla y reutilizarla en B y en pygame |

## Cómo probarlo

Sobre una copia en `%TEMP%/aco-qa/ronda-004/`. `<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`.

```
# desde gemelo/ de la copia
<python> -B -I -X utf8 -m pytest tests/test_visor.py -q -p no:cacheprovider -W ignore
<python> -B -I -X utf8 -m pytest -q -p no:cacheprovider -W ignore
<python> -X utf8 reproducir/comparar.py --completo
<python> -X utf8 -m aco_gemelo visor --config configs/default.yaml        # abre la ventana
# desde la raíz de la copia
<python> -B -I -X utf8 -m pytest oraculo .handoff/pruebas_qa -q -p no:cacheprovider -W ignore
```

## Casos borde que QA debería validar

1. **Que no cambió nada publicado:** `comparar.py --completo` en PASA; los PNG y GIF que ya existían, iguales; el notebook muestra
   sus figuras.
2. **La ventana en la pantalla real:** que se vean todos los controles al abrir, maximizada y con la ventana achicada a mano; que
   el dibujo siga correcto al cambiar el tamaño.
3. **Manejo:** reproducir hasta el final, pausar, tick a tick, Inicio y Fin, mover el deslizador mientras reproduce, cambiar la
   velocidad; con el ratón y con el teclado, también **después de hacer clic en un botón** (que el espacio no se anule).
4. **Ensayos distintos:** sin madre (`madre.modo: ausente`), con madre, un ensayo que termina abortado o con
   `verificadora_fallo` (por ejemplo `configs/aleatorio.yaml --semilla 3`), el puente doble, y `--motor hilos_sincronos`.
5. **La velocidad real** frente a la pedida.
6. **Que importar el gemelo no fije el modo de dibujo** ni cargue Tkinter.
7. Las afirmaciones nuevas de la guía (§2.7) y de las docstrings, contra lo que hace el código.

## Lo que Desarrollo no probó

- Otras escalas de pantalla (DPI distinto de 100 %), otra máquina u otro sistema operativo.
- El manejo con ratón real: el revisor y Desarrollo lo probaron por código y con el bucle de Tk.
- Que el último cuadro sea idéntico al PNG **dentro de la ventana a tamaño completo**: en esta pantalla (768 px) Windows no deja
  una ventana tan alta; se comprueba por partes (`tests/test_visor.py`).

## Resultados esperados

- `tests/test_visor.py`: 11 passed. Suite del gemelo: **361 passed**. Oráculo: 7. `.handoff/pruebas_qa`: 98.
- `comparar.py --completo`: todo PASA (3 de la referencia, 9/9 y 9/9 CSV publicados).
- Velocidad real en la máquina de desarrollo: 0,99, 2,00, 3,92 y 7,75 cuadros/s para 1, 2, 4 y 8 pedidos.
- `git status --short` del repositorio real, antes y después: solo los archivos de esta entrega, este archivo y (al final) tu
  reporte y `pruebas_qa/`.
