# Ronda 008 — reporte de QA

<!-- Lo escribe solo QA (Gemini). Desarrollo no lo edita. -->

## Resumen (máximo 5 líneas)

- **Veredicto global:** **PASA**
- **Conteo:** 12 PASA · 0 NO PASA · 0 NO PROBADO (teclado/ratón con dedo físico humano queda anotado en "Lo que no se pudo comprobar"; sí se probó la ventana real SDL2 con mensajes Win32)
- **Bloqueantes:** ninguno (1 hallazgo cosmético leve no bloqueante: H1, el marcador de la barra de avance abre a la derecha en cuadro 0 de 0 en vivo)
- **Pruebas (clon `%TEMP%/aco-qa/ronda-008/`):** gemelo 533 passed · oráculo 7 passed · QA 157/157 previas + 18/18 nuevas en `test_qa_008_visor_pygame.py` · `comparar.py --completo` PASA · `comparar_con_cc92c26.py` 84/84 PASA · `mutantes_pygame.py` 14/14 DETECTADO.
- **Instalación limpia y ventana real:** `conda env create -f gemelo/environment.yml -n aco-qa-008` instaló `pygame 2.6.1` por `pip` y pasó 90/90 (`test_entorno.py` + `test_pygame.py`); `medir_pygame.py` dio proporción mínima 99,48 % (hasta 30,303 cuadros/s) y `cabe: true`; `⏭` con 6000 ticks en pygame bloqueó 12,8–14,2 s y cerró en pausa limpia.

---

- **Fecha y hora:** 2026-12-03 22:25 -0500
- **Commit base revisado:** `30e92d2` (sobre `6ea8c5d`)
- **Entrega revisada:** `.handoff/rondas/008-para_qa.md`
- **Carpeta de trabajo:** `%TEMP%/aco-qa/ronda-008/` (clon local aislado de `d:\experimento\ACO-test`)

## `git status --short` antes de la ronda

```
 M .handoff/ESTADO.md
 M .handoff/rondas/008-para_qa.md
 M CLAUDE.md
 M gemelo/tests/__pycache__/test_entorno.cpython-312-pytest-7.4.4.pyc
```

(Exactamente los 3 archivos anunciados en el aviso del operador —`008-para_qa.md`, `CLAUDE.md` y el `.pyc` versionado de H7— más `.handoff/ESTADO.md` modificado por el operador al pasar el turno.)

## Veredicto por punto

| # | Punto revisado | Estado | Evidencia (comando o archivo) |
|---|---|---|---|
| 1 | **P-1 Mismos datos y paridad Tk vs pygame** (repetición y en vivo, cuadro a cuadro) | **PASA** | `test_pygame.py` (27 casos con espía `_espiar` de lo que se pinta); `test_qa_008_visor_pygame.py`: paridad cuadro a cuadro entre `Visor` (Tk) y `VisorPygame` en repetición y en vivo (`default_verificada`, `aleatorio_verificadora_fallo`, `puente_doble`, `abortado`), comparando `Cuadro`, `texto_estado`, rótulo y `Resultado`. |
| 2 | **P-2 Mismo ensayo en vivo sin paso extra** | **PASA** | `test_pygame.py` (`test_p2_*` en los 6 cierres `CIERRES`); `test_qa_008_en_vivo_navegacion_y_barra_no_calculan_de_mas_ni_de_menos` (`limite=5`, `len(cuadros)` y `sim.tick` exactos sin calcular de más ni de menos al ir atrás y volver adelante). |
| 3 | **P-3 Fluidez medida en ventana real (hasta 30 cuadros/s, ≥ 95 %)** | **PASA** | `docs/informes/medir_pygame.py --repeticiones 1` (post-correcciones de `revision_pygame.md`, `default.yaml`, semilla 2026): repetición **1,000 / 2,000 / 4,000 / 8,000 / 14,922 / 30,303** (mín. **99,48 %**); en vivo **1,000 / 2,000 / 4,001 / 8,000 / 14,925 / 30,287** (mín. **99,50 %**). |
| 4 | **P-4 Controles y ventana real (teclado, ratón, Esc, X, cabe en pantalla)** | **PASA** | Ventana real en 1366 × 768 (`area_de_trabajo` 1366 × 728): `(395, 24, 971, 721)`, `cabe: true`. Mensajes Win32 reales al `HWND` de `VisorPygame`: `VK_RIGHT` simple (`idx=1`), mantenida 750 ms (`idx=10` por `set_repeat(500, 33)`), `VK_LEFT` mantenida 750 ms (`idx=3`), `VK_END` (`40`), `VK_HOME` (`0`), `VK_SPACE` (`repro=True/False`), `VK_ADD`/`VK_SUBTRACT`, tecla `+` y `-` de teclado en español real (`HKL=0x080a`, `VK_OEM_PLUS` → `KeyDown(43, '+')` `vel=15`; `VK_OEM_MINUS` → `KeyDown(45, '-')` `vel=8`), `VK_ESCAPE` (`abierta=False`), `WM_CLOSE` (`abierta=False`), 5 botones por clic izquierdo Win32 y arrastre de barra de avance. |
| 5 | **P-5 Casos límite (límites 0 y 1, último cuadro, ruta verificada)** | **PASA** | `test_pygame.py` (`test_p5_*`) y `test_qa_008_visor_pygame.py`: límite 0 en vivo abre cerrado y `▶` queda en pausa; límite 0 en repetición por CLI `--pygame` da código 2 y el mismo error O1 que Tk (`no se corrió con 'registrar' o su límite es 0`); límite 1 en ambos modos sin paso extra y reinicio con `▶`; la ruta verificada aparece al final y desaparece al retroceder 1 cuadro. |
| 6 | **P-6 Sin efectos sobre lo demás (pygame diferido, Tk y publicados intactos)** | **PASA** | En clon `ronda-008`: `oraculo` **7 passed** (8,81 s), `.handoff/pruebas_qa` **157 passed** (152,16 s) antes de agregar 008, `gemelo` **533 passed** (487,79 s, con `test_notebook.py`), `comparar.py --completo` **PASA** (18/18 CSV + texto + CSV + PNG), `comparar_con_cc92c26.py` **84/84 PASA**. `test_qa_008_visor_pygame_en_vivo_no_carga_matplotlib_tkinter_ni_statsmodels` confirma además que `VisorPygame` en vivo no carga `matplotlib`, `tkinter`, `statsmodels`, `pandas` ni `scipy`. |
| 7 | **Instalación limpia desde cero (`conda env create -f gemelo/environment.yml -n aco-qa-008`)** | **PASA** | `CREATE_EXIT:0`: instaló `pygame==2.6.1` por la sección `pip` (`pygame-2.6.1-cp312-cp312-win_amd64.whl`, SDL `2.28.4`, Python `3.12.7`). Dentro de `aco-qa-008`: `pytest tests/test_entorno.py tests/test_pygame.py` → **90 passed in 226,68 s** (`PYTEST_EXIT:0`). Borrado limpio con `conda env remove -n aco-qa-008 -y` (`REMOVE_EXIT:0`). |
| 8 | **Mutantes (`docs/informes/mutantes_pygame.py`)** | **PASA** | **14 de 14 DETECTADO** (`m1` a `m11`, más `a`, `b` y `c` de H1; `EXIT:0`). |
| 9 | **Bloqueo de `⏭` con 6000 ticks en pygame en vivo (ventana real)** | **PASA** | `default.yaml`, `limite=6000`, `viajes=500`, 6001 cuadros (`motivo='limite'`): `ausente` **14,207 s**, `pista_de_baile` **12,774 s**, `rescate` **12,942 s**; en los tres termina con `reproduciendo=False` y `final=True` (comparable a los 13,6–15,6 s de Tk). |
| 10 | **Correcciones de `revision_pygame.md` (H1–H8)** | **PASA** | H1: espía `_espiar` en `test_pygame.py` y mutantes `a`, `b`, `c` detectados (27 failed cada uno). H2: `evidencia_pygame.md:26`. H3: `evidencia_pygame.md:9-13` y `pygame_visor.py:7-9`. H4: `pygame.key.set_repeat(500, 33)` en `pygame_visor.py:104`, prueba `test_p4_mantener_una_tecla_la_repite` y mutante `m11` detectado. H5: `docs/informes/mutantes_pygame.py` versionado. H6: `CLAUDE.md` actualizado con encabezado `19:37 -0500` e historial al día. H7: `.pyc` excluido de `30e92d2`. H8: citas corregidas en `evidencia_pygame.md:116-117`. |
| 11 | **Diferencias intencionales con el visor Tk** | **PASA** | Revisadas (velocidades hasta 30, sin leyenda ni combobox de velocidad, `Esc` cierra, tamaño fijo/fondo blanco, `set_repeat(500, 33)`): razonables, coherentes con el objetivo de fluidez a 30 cuadros/s y declaradas en el docstring y en la evidencia. |
| 12 | **CLI `--pygame` y manejo de errores** | **PASA** | `--pygame` con `limite=0` (repetición), `--pygame --en-vivo --motor hilos` / `hilos_sincronos`, `--semilla -1` y archivo inexistente: todos devuelven código 2 con mensaje claro en `stderr`. |

## Hallazgos (del más grave al más leve)

### H1 — En vivo, al abrir en el cuadro 0 de 0 calculados, el marcador de la barra de avance se dibuja en el extremo derecho (100 %)

- **Gravedad:** no bloquea (cosmético leve)
- **Dónde:** `gemelo/aco_gemelo/visor/pygame_visor.py:293-295`
- **Escenario que lo demuestra:** Al abrir `VisorPygame` en modo en vivo sobre cualquier ensayo con ticks pendientes (`default.yaml`), `reproductor.ultimo == 0` y `fuente.terminado == False`. La expresión `x = b.x + (b.width * self.reproductor.indice / ultimo if ultimo else b.width)` dibuja el círculo marcador (`C["borde"]`) en `b.x + b.width` (extremo derecho) aunque el ensayo apenas va por el tick 0 sin terminar. Al avanzar al cuadro 1 y retroceder al cuadro 0, el marcador salta al extremo izquierdo (`b.x`). En el visor Tk (`ttk.Scale(from_=0, to=0)`), el marcador comienza a la izquierda.
- **Comando exacto:** (desde `%TEMP%/aco-qa/ronda-008/gemelo/`)
  ```
  C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -c "import os, sys; os.environ['SDL_VIDEODRIVER']='dummy'; sys.path.insert(0,'.'); from dataclasses import replace; from aco_gemelo.config import cargar, config_ensayo, crear_mundo; from aco_gemelo.visor.fuentes import EnsayoEnVivo; from aco_gemelo.visor.pygame_visor import VisorPygame, C; d=cargar('configs/default.yaml'); m=crear_mundo(d,0); v=VisorPygame(m, EnsayoEnVivo(m, replace(config_ensayo(d,0), registrar=True)), 'x'); b=v.barra_avance; print('ultimo=', v.reproductor.ultimo, 'terminado=', v.fuente.terminado, 'px_izq=', v.pantalla.get_at((b.x, b.centery))[:3], 'px_der=', v.pantalla.get_at((b.right - 1, b.centery))[:3], 'color_borde=', C['borde']); v.cerrar()"
  ```
- **Salida:**
  ```
  ultimo= 0 terminado= False px_izq= (213, 219, 227) px_der= (47, 59, 76) color_borde= (47, 59, 76)
  ```
- **Qué debería dar:** Cuando `ultimo == 0` y `not self.fuente.terminado`, resulta más intuitivo dibujar el marcador a la izquierda (`b.x`), reservando `b.x + b.width` para `self.fuente.terminado` (como `limite=0`). No afecta funcionalidad ni ningún criterio P-1 a P-6.

### Nota sobre la prueba intermitente previa de QA (no es defecto del producto)

Al correr las 175 pruebas de `.handoff/pruebas_qa` ya con `test_qa_008_visor_pygame.py` agregada, falló una prueba previa de la ronda 005 (`test_qa_005_h2_reinicio_inmediato_desde_fin_y_siguiente_mientras_reproduce`, línea 153: `assert (4 == 0)` en la corrida de 175 y `assert (1 == 0)` al repetirla sola; en la corrida inicial de las 157 pruebas había pasado). El motivo es el mismo observado en la ronda 007 en `test_qa_004_reproduce_hasta_el_final`: `<space>` sí reinicia a 0 a 8 cuadros/s (125 ms), pero `raiz.update()` alcanza a disparar 1 o más tics de matplotlib antes de devolver el control. No es regresión de la ronda 008 ni defecto del visor Tk ni de pygame.

## Mediciones solicitadas

### 1. Velocidad real y tamaño en ventana real (`medir_pygame.py --repeticiones 1`, post-correcciones)

Pantalla 1366 × 768, área de trabajo `(0, 0, 1366, 728)`, `configs/default.yaml`, semilla 2026, Python 3.12.7, pygame 2.6.1, SDL 2.28.4 (2026-12-03 21:46 -0500):
- Ventana real (ambos modos): `(395, 24, 971, 721)` (`tamano_cliente`: `560 × 658`, `celda`: `57`) → **`cabe: true`**.

| Pedida (cuadros/s) | Repetición: real (proporción) | En vivo: real (proporción) |
|---:|---:|---:|
| 1 | 1,000 (1,0000) | 1,000 (0,9999) |
| 2 | 2,000 (1,0000) | 2,000 (1,0000) |
| 4 | 4,000 (1,0000) | 4,001 (1,0002) |
| 8 | 8,000 (1,0000) | 8,000 (1,0000) |
| 15 | 14,922 (0,9948) | 14,925 (0,9950) |
| 30 | 30,303 (1,0101) | 30,287 (1,0096) |

### 2. Bloqueo de `⏭` con 6000 ticks en pygame en vivo (ventana real)

Configuración idéntica a la ronda 007 (`configs/default.yaml`, semilla 0, `limite = 6000`, `agente.viajes = 500`, `registrar = True`, reproduciendo al llamar `v.fin()`):

| Modo de madre | Ticks | Motivo | Cuadros | Bloqueo `v.fin()` (pygame) | Con `una_vuelta()` | Referencia Tk (ronda 007) | Estado final |
|---|---:|---|---:|---:|---:|---:|---|
| `ausente` | 6000 | `limite` | 6001 | 14,207 s | 14,216 s | 13,600 s | `reproduciendo=False`, `final=True` |
| `pista_de_baile` | 6000 | `limite` | 6001 | 12,774 s | 12,783 s | 14,757 s | `reproduciendo=False`, `final=True` |
| `rescate` | 6000 | `limite` | 6001 | 12,942 s | 12,952 s | 15,635 s | `reproduciendo=False`, `final=True` |

## Pruebas nuevas en `pruebas_qa/`

| Archivo | Qué prueba | Resultado con el código actual |
|---|---|---|
| `test_qa_008_visor_pygame.py` | 18 pruebas: paridad cuadro a cuadro Tk vs pygame en repetición y en vivo (`default_verificada`, `aleatorio_verificadora_fallo`, `puente_doble`, `abortado`); navegación y arrastre de barra en vivo sin calcular ticks de más ni de menos (`len(cuadros)` y `sim.tick`); atajos de teclado en vivo incluidos `+`/`-` por carácter (teclado español), `set_repeat(500, 33)` y `Esc`; ratón (botones, arrastre en vivo e ignorancia de clic derecho/rueda); aparición/desaparición de ruta verificada al retroceder desde el último cuadro; CLI `--pygame` (errores con código 2, incluido límite 0 en repetición igual a O1); aislamiento sin cargar `matplotlib`, `tkinter`, `statsmodels`, `pandas` ni `scipy`. | **PASA** (18 passed in 22,80 s) |

Comando ejecutado en el clon (`%TEMP%/aco-qa/ronda-008/`):
`C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_008_visor_pygame.py -v -p no:cacheprovider -W ignore`

## Lo que no se pudo comprobar

- Interacción humana física con un teclado/ratón real (sí se comprobó la ventana real de pygame con mensajes Win32 entregados al `HWND` pasando por `TranslateMessage` con el layout activo `es-MX` `0x080a` y el `set_repeat` real de SDL2, pero no hubo pulsación física humana).
- Otras pantallas, resoluciones distintas a 1366 × 768, escalas DPI distintas u otros sistemas operativos.
- Comportamiento ante una excepción inesperada a mitad de un ensayo en vivo.

## `git status --short` después de la ronda

```
 M .handoff/ESTADO.md
 M .handoff/rondas/008-para_qa.md
 M CLAUDE.md
 M gemelo/tests/__pycache__/test_entorno.cpython-312-pytest-7.4.4.pyc
?? .handoff/pruebas_qa/test_qa_008_visor_pygame.py
?? .handoff/rondas/008-reporte_qa.md
```
