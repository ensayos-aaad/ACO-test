# Ronda 009 — reporte de QA

<!-- Lo escribe solo QA (Gemini). Desarrollo no lo edita. -->

## Resumen (máximo 5 líneas)

- **Veredicto global:** **PASA**
- **Conteo:** 8 PASA · 0 NO PASA · 0 NO PROBADO (ratón/teclado con dedo físico humano, otras pantallas/DPI y excepción a mitad de ensayo quedan en "Lo que no se pudo comprobar")
- **Bloqueantes:** ninguno (0 hallazgos nuevos)
- **Pruebas (copia `%TEMP%/aco-qa/ronda-009/`):** gemelo 536 passed · oráculo 7 passed · QA 191/191 passed (175 previas + 16 nuevas en `test_qa_009_marcador_avance_p7.py`) · `comparar.py --completo` PASA · `comparar_con_cc92c26.py` 84/84 PASA · `mutantes_pygame.py` 18/18 DETECTADO.
- **Ventanas reales visibles (Tk sin `-alpha 0` y pygame SDL2 `windows`):** marcador verificado a la vista (capturas `PrintWindow` y superficie SDL2) y por coordenadas/píxeles en 0/0 al abrir, ▶ antes del primer tic, límite 0 tras todos los controles, clics/arrastres con tope 1 y crecimiento 1 → 2 → 3 cuadros.

---

- **Fecha y hora:** 2026-12-04 08:54 -0500
- **Commit base revisado:** `c238910` (sobre `30e92d2`)
- **Entrega revisada:** `.handoff/rondas/009-para_qa.md`
- **Carpeta de trabajo:** `%TEMP%/aco-qa/ronda-009/` (copia aislada de `d:\experimento\ACO-test`)

## `git status --short` antes de la ronda

```
 M .handoff/ESTADO.md
 M .handoff/rondas/009-para_qa.md
 M CLAUDE.md
```

(Coincide exactamente con los 3 archivos anunciados en el mensaje de entrega: `.handoff/ESTADO.md` modificado por el operador al pasar el turno, `.handoff/rondas/009-para_qa.md` con la cita del commit `c238910` y `CLAUDE.md` con la entrada de historial de las 23:56.)

## Veredicto por punto

| # | Punto revisado | Estado | Evidencia (comando o archivo) |
|---|---|---|---|
| 1 | **Ventana real visible (Tk y pygame): abrir 0/0 en vivo y ▶ antes del primer tic → marcador a la izquierda** | **PASA** | Script en copia temporal sobre ventanas reales visibles (Tk sin `-alpha 0`, pygame con SDL driver `windows`): al abrir (`limite=30`), Tk `to=1, val=0.000, coords=(7, 13)` en `(7, 553)` (`frac=0,0000`) y pygame `frac=-0,0010`; tras `▶` a 1 cuadro/s antes del primer tic (`repro=True`, `ultimo=0`), Tk `coords=(7, 13)` (`frac=0,0000`) y pygame `frac=-0,0010`. Confirmado visualmente en capturas (`PrintWindow` en Tk y superficie SDL2 en pygame) con el botón en `⏸` y el deslizador/marcador a la izquierda. |
| 2 | **Ventana real visible (Tk y pygame): límite 0 en vivo → marcador a la derecha al abrir y tras `▶`, `▶\|`, `⏭`, `◀`, `⏮`** | **PASA** | En ventana real visible con `limite=0`: Tk `to=1, val=1.000, coords=(553, 13)` (`frac=1,0000`) y pygame `frac=0,9990`, al abrir y tras cada acción (`alternar`, `siguiente`, `fin`, `anterior`, `inicio`), siempre con `repro=False`, `indice=0`, `sim.tick=0`, `len(cuadros)=1`. Confirmado visualmente en capturas de ambos visores y en `test_qa_009_limite_0_en_vivo_todos_los_controles_en_ambos_visores` (`default.yaml` semilla 0 y `aleatorio.yaml` semilla 2). |
| 3 | **Tk con un solo cuadro (`to == 1`): clic y arrastre en el deslizador no calculan ni saltan (y lo mismo en pygame)** | **PASA** | En ventana real visible de Tk espiando `_deslizador_movido` (comprobando `llamadas >= 1` en cada evento `event_generate`): clic a 90 %, clic a 50 % y arrastre real del pulgar de extremo a extremo (8 pasos `<B1-Motion>`) en pausa, durante `▶` (antes del primer tic) y en límite 0. En todos: `sim.tick` y `len(cuadros)` no cambian (no calcula), durante `▶` pausa y cancela `_temporizador`, y el deslizador vuelve a `0.0` (`coords=(7, 13)`) o `1.0` (`coords=(553, 13)` en límite 0). En pygame con ventana real SDL2 y mensajes Win32 `SendMessageW` (`WM_MOUSEMOVE`/`WM_LBUTTONDOWN`/`WM_LBUTTONUP`) espiando `_avance_en`: `llamadas >= 1` (clic y arrastre de 9 pasos), pausa si reproducía, sin calcular ticks y marcador firme en su extremo. Cubierto en `test_qa_009_tk_un_solo_cuadro_clic_y_arrastre_no_calcula_ni_salta` y `test_qa_009_pygame_un_solo_cuadro_clic_y_arrastre_no_calcula_ni_salta`. |
| 4 | **Crecimiento de 1 a 2 y 3 cuadros (por `▶\|` y temporizador/reloj real), límite 1 y repetición (`índice ÷ último`)** | **PASA** | En ventana real visible (por temporizador Tk a 8 cuadros/s y reloj pygame a 15 cuadros/s), al crecer de 0/0 → 1/1 → 2/2 el marcador pasa a `1,0000` (Tk `coords=(553, 13)`, pygame `0,9990`) y al retroceder a 1/2 queda exactamente al centro: Tk `coords=(280, 13)` (`frac=0,5000`), pygame `frac=0,4990` (confirmado en capturas). En límite 1 en vivo: 0/0 sin terminar (`0,0`) → `▶` (`0,0`) → `▶\|` 1/1 terminado (`1,0`) → `◀` 0/1 (`0,0`) → `⏭` (`1,0`) → `▶` reinicia a 0/1 (`0,0`). En repetición (`default`, `aleatorio`, `limite=1`): `indice / ultimo` coincide en ambos visores. |
| 5 | **Paridad en otras configuraciones y semillas (más allá de `default.yaml`, semilla 0)** | **PASA** | `test_qa_009_tk_y_pygame_paridad_marcador_varias_configs_y_semillas` verifica Tk (`coords()`) frente a pygame (píxeles) en `aleatorio.yaml` (semilla 2), `puente_doble.yaml` (semilla 1), `default.yaml` sin madre (semilla 7) y escenario `abortado` en vivo: paridad exacta en abrir 0/0, `▶` antes del tic y toda la navegación posterior. |
| 6 | **Regla única `Reproductor.fraccion` y correcciones de `revision_p7.md` (H1 y H2)** | **PASA** | Auditado `git diff 30e92d2..c238910 -- gemelo/aco_gemelo/`: `reproductor.py:43-50` define `fraccion`; `pygame_visor.py:293` usa `b.x + b.width * self.reproductor.fraccion`; `ventana.py:155-157` fija `to = max(1, ultimo)` y `set(i if ultimo else fraccion)`. `test_pygame.py:514-592` (`pytest -k p7`: **3 passed in 5,61 s**) incorpora `▶` con 0 cuadros antes del primer tic (H1), expectativas explícitas `IZQUIERDA`/`DERECHA`/`PROPORCIONAL` y medición Tk con `coords()` (H2). |
| 7 | **Suites existentes, comparadores y mutantes (sin regresiones)** | **PASA** | En `%TEMP%/aco-qa/ronda-009/`: `oraculo` **7 passed** (9,35 s); `gemelo` **536 passed** (481,29 s); `.handoff/pruebas_qa` **191 passed** (144,18 s, 175 previas + 16 nuevas; ver nota abajo sobre la primera pasada de las 2 pruebas de foco de la 004); `reproducir/comparar.py --completo` **PASA** (texto + lote + PNG + 18/18 CSV); `docs/informes/comparar_con_cc92c26.py` **PASA** (84 ensayos, `Distintos: ninguno`); `docs/informes/mutantes_pygame.py` **18/18 DETECTADO** (`m1`–`m15` + `a`, `b`, `c`). |
| 8 | **Limpieza de `.pyc` versionado (H7 de ronda 008)** | **PASA** | `git show --stat c238910` elimina `gemelo/tests/__pycache__/test_entorno.cpython-312-pytest-7.4.4.pyc` (`4034 -> 0 bytes`); `git ls-files "*.pyc"` no devuelve ningún `.pyc` bajo `gemelo/` (solo los 4 de `referencia/`, que es de solo lectura). |

## Hallazgos (del más grave al más leve)

Ninguno.

### Notas de contexto y transparencia

- **Sobre H1 de la ronda 008:** El reporte de QA 008 afirmó sin medirlo que Tk empezaba a la izquierda con `ttk.Scale(from_=0, to=0)`; la medición del revisor (`revision_qa008.md`) mostró que ambos visores abrían a la derecha. Con `c238910`, la regla única `Reproductor.fraccion` queda cumplida y verificada visualmente y por medición en ambos visores.
- **Sobre las dos pruebas intermitentes de foco de la ronda 004:** En la primera corrida de las 175 pruebas previas de `.handoff/pruebas_qa` (corriendo en paralelo con `comparar.py`), fallaron `test_qa_004_teclado_y_espacio_tras_clic_en_botones_y_deslizador` y `test_qa_004_reproduce_hasta_el_final_con_temporizador_real_y_reinicia` (173 passed, 2 failed). Re-ejecutadas aisladas pasaron **2/2 en 5,29 s**, y en la corrida final completa sin procesos competidores pasaron **191/191 en 144,18 s**. No es regresión de la ronda 009.

## Pruebas nuevas en `pruebas_qa/`

| Archivo | Qué prueba | Resultado con el código actual |
|---|---|---|
| `test_qa_009_marcador_avance_p7.py` | 16 pruebas: transiciones de `Reproductor.fraccion` (incluidos `▶` sin tic, `crecer(1, True)` y crecimiento 1 → 2 → 3 → 5); paridad Tk (`coords()`) vs pygame (píxeles) en `aleatorio.yaml` s2, `puente_doble.yaml` s1, `default.yaml` sin madre s7 y `abortado`; límite 0 en vivo tras los 5 controles (`▶`, `▶\|`, `⏭`, `◀`, `⏮`); límite 1 en vivo con reinicio desde el final; clic y arrastre del pulgar en Tk con `to == 1` (pausa, durante `▶` y límite 0) sin calcular ni saltar; clic y arrastre en pygame con un solo cuadro; crecimiento 1 → 2 → 3 por `_tic()` y modo repetición (`default`, `aleatorio`, `limite=1`). | **PASA** (16 passed in 17,93 s) |

Comandos ejecutados en la copia (`%TEMP%/aco-qa/ronda-009/`):
- `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_009_marcador_avance_p7.py -v -p no:cacheprovider -W ignore` → `16 passed in 17.93s`
- `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore` → `191 passed in 144.18s (0:02:24)`

## Lo que no se pudo comprobar

- Interacción física humana con ratón y teclado reales (en ventana real visible se usaron eventos `event_generate` en Tk —confirmando que `SendMessageW`/`PostMessageW` al sub-HWND de `ttk.Scale` no dispara el binding interno de Tk— y mensajes Win32 `SendMessageW` al `HWND` de SDL2 en pygame, verificando en ambos casos que las llamadas llegaron a `_deslizador_movido` y `_avance_en`).
- Otras pantallas, resoluciones distintas a la máquina actual, escalas DPI distintas u otros sistemas operativos.
- Comportamiento ante una excepción inesperada a mitad de un ensayo en vivo.

## `git status --short` después de la ronda

```
 M .handoff/ESTADO.md
 M .handoff/rondas/009-para_qa.md
 M CLAUDE.md
?? .handoff/pruebas_qa/test_qa_009_marcador_avance_p7.py
?? .handoff/rondas/009-reporte_qa.md
```
