# Ronda 004 — reporte de QA

<!-- Lo escribe solo QA (Gemini). Desarrollo no lo edita. -->

## Resumen (máximo 5 líneas)

- **Veredicto global:** NO PASA
- **Conteo:** 8 PASA · 3 NO PASA · 2 NO PROBADO
- **Bloqueantes:** H1 (`gemelo/aco_gemelo/visor/ventana.py:47`: al achicar la ventana verticalmente, el blitting difiere en 169–804 px del dibujo completo porque `self._encima` omite la leyenda y la caja de la madre, contradiciendo `REPRODUCIR.md:164-165`); H2 (`gemelo/aco_gemelo/visor/reproductor.py:39-53`: `fin()` y `siguiente()` al último cuadro mientras reproduce dejan `reproduciendo=True`, botón `⏸` y temporizador activo hasta el siguiente tic).

---

- **Fecha y hora:** 2026-12-02 20:48 -0500
- **Commit base revisado:** `79f2c0a` (cambios de la ronda 004 sin commit en el árbol de trabajo; más revisión del comentario F-032 en `79f2c0a`)
- **Entrega revisada:** `rondas/004-para_qa.md`
- **Carpeta de trabajo:** `%TEMP%/aco-qa/ronda-004/` (`C:\Users\Usuario\AppData\Local\Temp\aco-qa\ronda-004\`)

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
?? .handoff/rondas/004-para_qa.md
?? gemelo/aco_gemelo/cuadros.py
?? gemelo/aco_gemelo/visor/
?? gemelo/docs/informes/revision_r004.md
?? gemelo/tests/test_visor.py
```

## Veredicto por punto

| # | Punto revisado | Estado | Evidencia (comando o archivo) |
|---|---|---|---|
| 1 | Pruebas nuevas del visor (`gemelo/tests/test_visor.py`) | PASA | `pytest tests/test_visor.py -q` en `gemelo/` de la copia: `11 passed in 24.35s` (`EXIT=0`) |
| 2 | Suite completa del gemelo | PASA | `pytest -q` en `gemelo/` de la copia: `361 passed in 323.11s (0:05:23)` (`EXIT=0`) |
| 3 | Suite del oráculo | PASA | `pytest oraculo -q` desde la raíz de la copia: `7 passed in 11.62s` (`EXIT=0`) |
| 4 | Pruebas previas de `.handoff/pruebas_qa/` (rondas 000–003) | PASA | `pytest .handoff/pruebas_qa -q` desde la raíz de la copia (antes de añadir las de ronda 004): `98 passed in 169.54s (0:02:49)` (`EXIT=0`) |
| 5 | Grupo 1: nada publicado cambió (`comparar.py --completo`, `analisis.ipynb`, figuras/PNG/GIF) | PASA | `reproducir/comparar.py --completo`: 5/5 `PASA` (`EXIT=0`); `nbconvert --execute --inplace analisis.ipynb`: `RC=0`, `9/9` imágenes, `0` diferencias en salidas de texto, `0` diffs byte a byte en `notebooks/figuras/` (10/10), `docs/imagenes/` (2/2) y `reproducir/esperado/` (3/3) |
| 6 | Grupo 2: ventana en pantalla real (controles visibles al abrir `572×648`, maximizada `1366×705` y achicada; dibujo correcto al redimensionar) | NO PASA | Todos los 9 controles son visibles al abrir (`572×648`), maximizada (`1366×705`), `480×420` y `380×320`, y el blitting tiene `0` px de diferencia en `572×648`, `1366×705`, `450×500` y tras minimizar/restaurar; falla **H1** al achicar a `480×420`/`380×320`/`572×300` (169–804 px distintos del dibujo completo) y observación **H3** por falta de `minsize` bajo `380 px` de ancho |
| 7 | Grupo 3: manejo con ratón y teclado (reproducir hasta el final, pausar, tick a tick, Inicio/Fin, deslizador mientras reproduce, velocidad, foco tras clic en botón/deslizador/Combobox) | NO PASA | Clic en botones y deslizador no roba el foco y `<space>` no se anula; atajos `<Left>`, `<Right>`, `<Home>`, `<End>`, `<plus>`, `<minus>`, deslizador mientras reproduce y fin por temporizador funcionan bien; falla **H2** al pulsar `Fin` (`⏭`/`<End>`) o `siguiente` (`▶|`/`<Right>`) llegando al final mientras reproduce; observación **H4** sobre el foco del `Combobox` con `<Down>` |
| 8 | Grupo 4: ensayos distintos (`ausente`, `rescate`, `difusion`, `verificadora_fallo` en `aleatorio.yaml --semilla 3`, `abortado` 1 y 3 ticks con/sin madre, `limite`, `puente_doble`, `hilos_sincronos`, `hilos`, más CLI `visor`) | PASA | 12/12 casos en `probe_c2.py` y `test_qa_004_visor_y_borde.py`: `diff_png=0` y `max_blit_diff=0` en inicio/medio/fin; CLI real `python -X utf8 -m aco_gemelo visor --config configs/default.yaml` abre ventana (`7,42 s`) y cierra limpio (`rc=0`); YAML con semilla `-3` da `rc=2` y con `--semilla 3` da `rc=0` |
| 9 | Grupo 5: velocidad real frente a la pedida (1, 2, 4 y 8 cuadros/s) | PASA | Medición con bucle real `mainloop`/`after` sobre `configs/default.yaml`: inicial (`572×648`) `0,99 · 1,96 · 3,88 · 7,42` cuadros/s; maximizada (`1366×705`) `0,97 · 1,93 · 3,81 · 7,40` cuadros/s (coherente con lo reportado por Desarrollo) |
| 10 | Grupo 6: importar el gemelo (y generar PNG/GIF) no fija el backend de matplotlib ni carga Tkinter ni `pyplot`; `cuadros` no importa `matplotlib` | PASA | Subprocesos en `test_qa_004_visor_y_borde.py`: `cuadros` → `matplotlib=False, tkinter=False`; tras `matplotlib.use('TkAgg')`, importar `aco_gemelo`, `visual`, `visor`, `__main__` y correr `png_final` + `animar` deja backend `tkagg` y `tkinter=False, pyplot=False, backend_tkagg=False` |
| 11 | Grupo 7: afirmaciones de `gemelo/REPRODUCIR.md` §2.7, docstrings y cambio F-032 en `reproducir/comparar.py` | NO PASA | El cambio F-032 en `79f2c0a` es solo comentario y las cifras/controles coinciden; pero `REPRODUCIR.md:164-165` afirma *"en la ventana, al tamaño que tenga, lo que se ve es idéntico a dibujar el cuadro entero de ese tamaño"*, contradicho por **H1**; además detalles menores en **H5** |
| 12 | Escalas de pantalla distintas de 100 % (DPI alto), entorno sin pantalla real, u otro sistema operativo / máquina | NO PROBADO | Solo probado en este Windows 10 con pantalla `1366×768` al 100 % y Python 3.12.7 (`aco-gemelo`) |
| 13 | Interacción con ratón físico de humano y teclas físicas del teclado numérico (`KP_Add`/`KP_Subtract`) | NO PROBADO | Probado sobre ventana real de Tk con `event_generate` y cierre `WM_CLOSE`; en Windows Tk `event_generate` no tiene keycode para `KP_Add`/`KP_Subtract` (`TclError: no keycode for keysym "KP_Add"`), aunque `+`/`-` principales sí se verificaron |

## Hallazgos (del más grave al más leve)

### H1 — Al achicar la ventana verticalmente, el *blitting* difiere del dibujo completo (omite la leyenda y la caja de la madre de `self._encima`)

- **Gravedad:** bloquea
- **Dónde:** `gemelo/aco_gemelo/visor/ventana.py:47-49` (y afirmación en `gemelo/REPRODUCIR.md:164-165`)
- **Escenario que lo demuestra:** Para respetar el orden de dibujo cuando la ventana se achica y los elementos se superponen, `Visor.__init__` marca como animados `self._encima = [*self.figura.artists, *self.figura.texts]` (líneas punteadas y textos de la madre) y los repinta tras `dibujo.artistas()`. Sin embargo, omite `self.figura.axes[1:]` (el recuadro `caja` de la madre creado en `visual.py:87`) y `self.figura.legends` (la leyenda creada en `visual.py:223`), que en un dibujo completo de matplotlib se pintan encima de los ejes del mundo. Al achicar la ventana a mano a `480×420`, `380×320` o `572×300` (tanto con madre como con `madre.modo: ausente`), el borde inferior y el rótulo del mundo quedan pintados *encima* de la leyenda y del recuadro de la madre en vez de *debajo*, produciendo entre 169 y 804 píxeles distintos respecto al dibujo completo del mismo tamaño exacto en pulgadas y contradiciendo `REPRODUCIR.md:164-165` (*"en la ventana, al tamaño que tenga, lo que se ve es idéntico a dibujar el cuadro entero de ese tamaño"*).
- **Comando exacto:**
  ```powershell
  # Desde %TEMP%\aco-qa\ronda-004\
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_004_hallazgos_visor.py -k h1 -q -p no:cacheprovider -W ignore
  ```
- **Salida:**
  ```
  AssertionError: Difieren 169 píxeles entre blitting y dibujo completo en 480x420+20+20 (pista_de_baile)
  AssertionError: Difieren 716 píxeles entre blitting y dibujo completo en 380x320+20+20 (pista_de_baile)
  AssertionError: Difieren 632 píxeles entre blitting y dibujo completo en 572x300+20+20 (pista_de_baile)
  AssertionError: Difieren 804 píxeles entre blitting y dibujo completo en 380x320+20+20 (ausente)
  ```
- **Qué debería dar:** `0` píxeles de diferencia entre el blitting de la ventana y el dibujo completo del mismo tamaño al achicar la ventana (incluyendo `self.figura.axes[1:]` y `self.figura.legends` en `self._encima` en el orden de dibujo de matplotlib, o acotando el tamaño mínimo junto con el repintado correcto de la leyenda y la caja de la madre).

### H2 — Saltar al último cuadro con `fin()` (`⏭`/`<End>`) o `siguiente()` (`▶|`/`<Right>`) mientras reproduce deja el visor "reproduciendo" hasta el siguiente tic

- **Gravedad:** bloquea
- **Dónde:** `gemelo/aco_gemelo/visor/reproductor.py:39-53` (`ir_a`, `siguiente`, `fin`) y `gemelo/aco_gemelo/visor/ventana.py:149-156`
- **Escenario que lo demuestra:** `Reproductor.tic()` detiene la reproducción cuando alcanza el último cuadro (`if self.al_final: self.reproduciendo = False`, líneas 75–76), pero `ir_a()`, `siguiente()` y `fin()` no lo hacen. Si el ensayo está reproduciendo (por ejemplo a 1 cuadro/s) y el usuario pulsa `⏭` (`fin`) o `<End>`, o llega al último cuadro con `▶|` (`siguiente`), el estado queda inconsistente (`al_final == True` y `reproduciendo == True`): el botón sigue mostrando `⏸`, la etiqueta muestra `cuadro 760 de 760 · reproduciendo · 1 cuadros/s` y `_programar()` arma un temporizador pendiente por hasta 1 segundo hasta que el siguiente `_tic()` lo pausa. Si el usuario pulsa `<space>` en ese intervalo esperando volver a empezar (como documenta `reproductor.py:56`), solo lo pausa en lugar de reiniciar. Como `Reproductor` es la base compartida para el visor en vivo (ronda 005) y pygame (ronda 006), conviene corregirlo en `Reproductor`.
- **Comando exacto:**
  ```powershell
  # Desde %TEMP%\aco-qa\ronda-004\
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_004_hallazgos_visor.py -k h2 -q -p no:cacheprovider -W ignore
  ```
- **Salida:**
  ```
  FAILED .handoff/pruebas_qa/test_qa_004_hallazgos_visor.py::test_qa_004_h2_reproductor_detiene_al_saltar_al_final_mientras_reproduce
  AssertionError: fin() dejó reproduciendo=True en el último cuadro
  FAILED .handoff/pruebas_qa/test_qa_004_hallazgos_visor.py::test_qa_004_h2_visor_fin_mientras_reproduce_actualiza_boton_y_cancela_temporizador
  AssertionError: assert not True  (visor.reproductor.reproduciendo)
  # En sonda sobre configs/default.yaml a 1 cuadro/s:
  # After Fin while playing (immediate): idx=760/760 playing=True btn=⏸ estado='cuadro 760 de 760 · reproduciendo · 1 cuadros/s' timer=after#11
  ```
- **Qué debería dar:** Al quedar `self.al_final` tras `ir_a()`, `siguiente()` o `fin()`, `Reproductor` debe poner `self.reproduciendo = False` de inmediato; en `Visor`, el botón debe pasar a `▶`, la etiqueta a `en pausa` y `_temporizador` quedar en `None`.

### H3 — Sin `minsize`, achicar la ventana a menos de `380 px` de ancho recorta el selector de velocidad fuera de la ventana

- **Gravedad:** no bloquea
- **Dónde:** `gemelo/aco_gemelo/visor/ventana.py:57-66` (`__init__`, `_ajustar_a_pantalla`) y `:70-94` (`_controles`)
- **Escenario que lo demuestra:** La barra de controles pide `380×90 px` (`botones` pide `368×25 px`), pero `Visor` no fija `raiz.minsize(...)` (Windows deja `(120, 1)`). Si el usuario achica la ventana a mano por debajo de `380 px` de ancho (p. ej. `300×260` o `220×200`), el `ttk.Combobox` (`selector_velocidad`) se sale del borde derecho de la ventana (`in_win=False`).
- **Comando exacto:**
  ```powershell
  # Desde %TEMP%\aco-qa\ronda-004\gemelo
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -X utf8 -c "import tkinter as tk; from dataclasses import replace; from aco_gemelo.config import cargar, config_ensayo, crear_mundo; from aco_gemelo.motor import Simulacion; from aco_gemelo.visor.ventana import Visor; d=cargar('configs/default.yaml'); d['ensayo']['limite']=10; d['agente']['viajes']=1; m=crear_mundo(d,0); c=replace(config_ensayo(d,0),registrar=True); r=Simulacion(m,c).correr(); rz=tk.Tk(); v=Visor(rz,m,r,c.n_agentes); rz.update(); rz.geometry('300x260+20+20'); rz.update(); rz.update(); print('minsize=', rz.minsize(), 'win_right=', rz.winfo_rootx()+rz.winfo_width(), 'combo_right=', v.selector_velocidad.winfo_rootx()+v.selector_velocidad.winfo_width()); rz.destroy()"
  ```
- **Salida:**
  ```
  minsize= (120, 1) win_right= 328 combo_right= 400
  # En probe_b.py (300x260+20+20):
  # controls_total=9 issues=[('TCombobox', '', '47x21@353,229', 'in_win=False', 'in_scr=True')]
  ```
- **Qué debería dar:** Fijar `raiz.minsize(barra.winfo_reqwidth(), ...)` (al menos el ancho pedido por `barra` y un alto mínimo para controles + lienzo) para que ningún control pueda quedar recortado al achicar a mano.

### H4 — El `Combobox` de velocidad conserva el foco tras elegir velocidad y `<Down>` despliega su lista capturando los atajos de teclado

- **Gravedad:** no bloquea
- **Dónde:** `gemelo/aco_gemelo/visor/ventana.py:85-89` y `:169-170`
- **Escenario que lo demuestra:** A diferencia de los botones (`takefocus=False`, línea 80) y del deslizador (`takefocus=False`, línea 91), `self.selector_velocidad` (`ttk.Combobox`) conserva `takefocus='ttk::takefocus'` y `_velocidad_elegida` no devuelve el foco a `self.raiz`. Tras elegir una velocidad en el desplegable, el foco queda en el `Combobox`: mientras siga cerrado, `<space>`, `<Left>`, `<Right>`, `<plus>` y `<minus>` sí llegan a `raiz`; pero si el usuario pulsa `<Down>`, el `Combobox` abre su lista emergente (`popdown`) y los atajos `<space>`, `<Left>`, `<Right>`, `<Home>` y `<End>` dejan de responder hasta cerrarla.
- **Comando exacto:**
  ```powershell
  # Sonda probe_diag.py sobre %TEMP%\aco-qa\ronda-004\gemelo
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -u -X utf8 "$env:TEMP\aco-qa\ronda-004-probes\probe_diag.py" "$env:TEMP\aco-qa\ronda-004" "$env:TEMP\aco-qa\ronda-004-probes"
  ```
- **Salida:**
  ```
  Focus on Combobox: .!frame.!frame.!combobox (class=TCombobox)
    combo <Down>        : (0, 4, False, '4') -> (0, 4, False, '4')
    combo <Right>       : (0, 4, False, '4') -> (0, 4, False, '4')
    combo <Left>        : (0, 4, False, '4') -> (0, 4, False, '4')
    combo <End>         : (0, 4, False, '4') -> (0, 4, False, '4')
    combo <Home>        : (0, 4, False, '4') -> (0, 4, False, '4')
    combo <space>       : (0, 4, False, '4') -> (0, 4, False, '4')
  Combobox takefocus: ttk::takefocus
  ```
- **Qué debería dar:** Opcionalmente añadir `takefocus=False` a `self.selector_velocidad` y devolver el foco (`self.raiz.focus_set()`) al final de `_velocidad_elegida`.

### H5 — Pequeñas inconsistencias documentales sin efecto en ejecución

- **Gravedad:** no bloquea
- **Dónde:** `gemelo/aco_gemelo/__main__.py:1-9` y `.handoff/rondas/004-para_qa.md:31`
- **Escenario que lo demuestra:**
  1. La docstring inicial de `gemelo/aco_gemelo/__main__.py` lista `run`, `batch` y `experimentos`, pero no incluye la nueva orden `visor`.
  2. `.handoff/rondas/004-para_qa.md:31` atribuye el cambio de solo comentario de F-032 en `gemelo/reproducir/comparar.py` al commit `815e629`, cuando en realidad se realizó en `79f2c0a` (verificado con `git show 79f2c0a -- gemelo/reproducir/comparar.py`: cambia únicamente `# ... (≈ 5 min)` por `# ... (≈ 3–4 min en total)`, sin efecto en el comportamiento).
- **Comando exacto:**
  ```powershell
  git show 79f2c0a -- gemelo/reproducir/comparar.py
  ```
- **Salida:**
  ```
  -    python -X utf8 reproducir/comparar.py --completo   # además, los 18 CSV de los experimentos publicados (≈ 5 min)
  +    python -X utf8 reproducir/comparar.py --completo   # además, los 18 CSV de los experimentos publicados (≈ 3–4 min en total)
  ```
- **Qué debería dar:** Añadir la línea de uso de `visor` en la docstring de `gemelo/aco_gemelo/__main__.py` (el texto de `004-para_qa.md` no se reescribe por ser memoria de la ronda).

## Pruebas nuevas en `pruebas_qa/`

| Archivo | Qué prueba | Resultado con el código actual |
|---|---|---|
| `test_qa_004_hallazgos_visor.py` | 6 pruebas reproducibles de los hallazgos bloqueantes: 4 casos de **H1** (blitting al achicar a `480×420`, `380×320`, `572×300` con madre y `380×320` sin madre frente al dibujo completo del mismo tamaño en pulgadas) y 2 casos de **H2** (`fin()` y `siguiente()` al último cuadro mientras reproduce en `Reproductor` y en la ventana `Visor`). Las pruebas con Tkinter se saltan si no hay pantalla | NO PASA (`6 failed in 12.34s`) |
| `test_qa_004_visor_y_borde.py` | 13 pruebas de borde: `cuadros` sin `matplotlib`/`tkinter`; `png_final` + `animar` sin fijar backend ni cargar Tkinter/`pyplot`; CLI `visor` con semilla inválida, archivo inexistente y reemplazo `--semilla`; visibilidad de los 9 controles (inicial, maximizada, `480×420`, `380×320`); teclado y `<space>` tras clic en botones y deslizador; reproducción hasta el final con temporizador real y reinicio con `<space>`; 7 ensayos distintos (`ausente`, `verificadora_fallo` en `aleatorio.yaml --semilla 3`, `abortado` 1 y 3 ticks, `limite`, `puente_doble`, `hilos_sincronos`) verificando PNG y blitting. Las pruebas con Tkinter se saltan si no hay pantalla | PASA (`13 passed in 39.19s`) |

Comandos ejecutados en la copia (`%TEMP%/aco-qa/ronda-004/`, desde la raíz):
```
C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_004_visor_y_borde.py -q -p no:cacheprovider -W ignore
# 13 passed in 39.19s

C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_004_hallazgos_visor.py -q -p no:cacheprovider -W ignore
# 6 failed in 12.34s (reproducen H1 y H2)
```

## Lo que no se pudo comprobar

- Comportamiento del visor con escalas de pantalla distintas del 100 % (DPI alto en Windows), en otra máquina, en Linux/macOS o en un entorno sin pantalla real (donde las pruebas con Tkinter deben saltarse vía `tk.TclError`).
- Manejo con ratón físico de un usuario y teclas físicas del teclado numérico (`KP_Add` / `KP_Subtract`): en Windows Tk `event_generate` no dispone de keycode para esos keysyms, aunque `+`/`-` del teclado principal sí se comprobaron en la ventana real.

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
?? .handoff/rondas/004-para_qa.md
?? .handoff/rondas/004-reporte_qa.md
?? gemelo/aco_gemelo/cuadros.py
?? gemelo/aco_gemelo/visor/
?? gemelo/docs/informes/revision_r004.md
?? gemelo/tests/test_visor.py
```
