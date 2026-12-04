# Ronda 009 — entrega de Desarrollo a QA

- **Fecha y hora:** 2026-12-03 23:38 -0500
- **Commit base:** `30e92d2`. **Los cambios de esta ronda están en el commit `c238910`**, aprobado por el operador
  ("Commit + quitar .pyc") antes de pasarte el turno. Esta línea se agregó después y queda sin commit hasta el siguiente.
  En ese commit el `.pyc` versionado por error (H7 de la revisión de la 008) dejó de estar en git.
- **Quién entrega:** Claude (orquestadora)
- **Revisión interna previa:** el revisor revisó la corrección (`gemelo/docs/informes/revision_p7.md`, entre las 23:24
  y las 23:34 -0500).
  - Código: **PASA** en P-7 para los dos visores, medido en pantalla: `coords()` del deslizador Tk y píxeles del
    marcador pygame.
  - Dejó 2 hallazgos leves de la prueba: H1 (faltaba ▶ con 0 cuadros; un mutante suyo sobrevivía) y H2 (valores
    esperados que no se comprobaban; Tk medido con la regla y no con `coords()`).
  - Los dos quedaron corregidos, sin otra pasada del revisor.

## Objetivo del cambio

Tu hallazgo H1 de la ronda 008: en vivo, con 0 de 0 cuadros, el marcador de avance abría a la derecha. El revisor midió
que el visor Tk hacía lo mismo (`revision_qa008.md`): un `ttk.Scale` con `from == to` pone el deslizador a la derecha.
Por eso no era una diferencia entre visores, y tu reporte decía que Tk empezaba a la izquierda. **El operador decidió
corregirlo en los dos.** Criterio P-7, declarado antes del código en `PLAN-MEJORAS.md` (F3):

- con `ultimo == 0`, el marcador va **a la izquierda** mientras el ensayo no ha terminado y **a la derecha** si ya
  terminó (límite 0 en vivo), en los dos visores;
- en los demás estados la posición no cambia: índice ÷ último.

## Archivos modificados

| Archivo | Qué cambió |
|---|---|
| `gemelo/aco_gemelo/visor/reproductor.py` | Propiedad nueva `fraccion`: la regla única de posición del marcador |
| `gemelo/aco_gemelo/visor/pygame_visor.py` | `_controles` dibuja el marcador en `b.x + b.width * fraccion` |
| `gemelo/aco_gemelo/visor/ventana.py` | `mostrar`: tope del deslizador al menos 1 y, con un solo cuadro, valor = `fraccion` |
| `gemelo/tests/test_pygame.py` | 3 pruebas P-7: `fraccion` del reproductor y paridad Tk frente a pygame, estado por estado (Tk con `coords()`, pygame con píxeles) |
| `gemelo/docs/informes/mutantes_pygame.py` | Mutantes m12–m15 de P-7 (m13 muta el visor Tk) |
| `gemelo/docs/informes/revision_qa008.md`, `revision_p7.md` | Revisión de tu reporte 008 y de la corrección |
| Registros | `PLAN-MEJORAS.md` (P-7), `CHANGELOG.md`, `ARTEFACTOS.md`, `CLAUDE.md`, `.handoff/ESTADO.md` (historial) |

## Técnicas y librerías usadas (trazabilidad)

| Qué | Dónde | Por qué |
|---|---|---|
| Una sola regla de posición en el `Reproductor` (sin ventana) | `reproductor.py`, `fraccion` | Que los dos visores no puedan divergir |
| `ttk.Scale.coords()` en una ventana invisible (`-alpha 0`) | `test_pygame.py`, `_posicion_tk` | Medir dónde se dibuja de verdad el deslizador Tk (H2 de la revisión) |
| Lectura de píxeles (`Surface.get_at`) | `test_pygame.py`, `_posicion_pygame` | Medir dónde se dibuja el marcador pygame |
| Mutantes a mano en una copia temporal | `mutantes_pygame.py` (m12–m15) | Que la prueba detecte el defecto en cada visor y en la regla |

## Cómo probarlo

Sobre una copia en `%TEMP%/aco-qa/ronda-009/`. `<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`.

```
# desde la raíz de la copia
<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore      # 175 passed
<python> -B -I -X utf8 -m pytest oraculo -q -p no:cacheprovider -W ignore                  # 7 passed
# desde gemelo/ de la copia
<python> -B -I -X utf8 -m pytest -q -p no:cacheprovider -W ignore                          # 536 passed (~8 min)
<python> -B -I -X utf8 -m pytest tests/test_pygame.py -q -p no:cacheprovider -W ignore -k p7   # 3 passed
<python> -B -X utf8 reproducir/comparar.py --completo                                        # PASA
<python> -B -X utf8 docs/informes/comparar_con_cc92c26.py                                    # PASA, distintos: ninguno
<python> -B -X utf8 docs/informes/mutantes_pygame.py                                         # 18 DETECTADO (~6 min)
<python> -X utf8 -m aco_gemelo visor --config configs/default.yaml --en-vivo                  # Tk: mirar el deslizador al abrir
<python> -X utf8 -m aco_gemelo visor --config configs/default.yaml --en-vivo --pygame         # pygame: mirar el marcador al abrir
```

## Casos borde que QA debería validar

1. En vivo, al abrir con 0 de 0 cuadros: el marcador a la izquierda en los **dos** visores, a la vista, en la ventana
   real.
2. ▶ con 0 cuadros, antes del primer tic: sigue a la izquierda.
3. Límite 0 en vivo (el ensayo abre terminado): a la derecha en los dos, también tras ▶, ▶| y ⏭.
4. Tk con un solo cuadro y tope 1: hacer clic o arrastrar el deslizador no debe calcular ni saltar; vuelve a su sitio.
   El revisor lo midió con eventos, no con un ratón físico.
5. Al crecer de 1 a 2 cuadros, y en repetición, la posición sigue siendo índice ÷ último, como antes.
6. Que nada más cambió: tus 175 pruebas, los comparadores y los 14 mutantes de la ronda 008.

## Lo que Desarrollo no probó

- La ventana real visible: Tk se midió en una ventana invisible y pygame con el controlador `dummy`.
- Ratón y teclado físicos.
- Otras configuraciones y semillas además de `default.yaml` con semilla 0 en las pruebas P-7.
- Lo que tu reporte 008 dejó fuera (pantallas, DPI y una excepción a mitad del ensayo) sigue sin probar.

## Resultados esperados

- Gemelo **536 passed** (533 + 3 de P-7); oráculo 7; `.handoff/pruebas_qa` **175 passed** (23:53–23:55 -0500).
  - Dos pruebas tuyas de la ronda 004 fallaron una vez cada una en dos corridas anteriores (23:43 y 23:47):
    `test_qa_004_reproduce_hasta_el_final_con_temporizador_real_y_reinicia` y
    `test_qa_004_teclado_y_espacio_tras_clic_en_botones_y_deslizador`.
  - La primera, corrida sola 20 veces, falló 0 de 20 con el código nuevo y 1 de 20 con el de `30e92d2` (`indice == 1`
    tras el espacio: es la carrera con el temporizador real que anotaste en la ronda 007). Esa prueba es en repetición,
    donde la posición del deslizador no cambió.
  - La segunda ya había fallado a las 18:21 con el código de la ronda 008 (`evidencia_pygame.md`).
- `comparar.py --completo` PASA y `comparar_con_cc92c26.py` PASA.
- `mutantes_pygame.py`: los 18 en DETECTADO (los 14 de la ronda 008 y m12–m15).
- `git status --short` del repositorio real, antes y después: limpio salvo lo que el operador indique.

## Afirmación → fuente

| Afirmación | Tipo | Fuente |
|---|---|---|
| Tk ponía el deslizador a la derecha con `from == to` | dato | `revision_qa008.md`, punto 1 (`coords()` = (593, 13) de 600 px) |
| Tras la corrección, los dos visores siguen P-7 en 12 estados medidos | dato | `revision_p7.md`, punto 1 (tabla) |
| Clic y arrastre con tope 1 no calculan ni saltan | dato | `revision_p7.md`, punto 2 (`p7_clic.py`) |
| Una sola regla para los dos visores | mecanismo | `reproductor.py` (`fraccion`); `pygame_visor.py` (`_controles`); `ventana.py` (`mostrar`) |
| m12–m15 detectados | cifra | `mutantes_pygame.py`, corrida de 23:36–23:37 -0500 |
| 536 + 7 + 175 pruebas, comparadores PASA, 17 mutantes DETECTADO | cifra | corrida de la orquestadora, 22:58–23:21 -0500, antes de corregir H1 y H2 de la revisión (solo cambió la prueba P-7); después, prueba P-7, `test_pygame`, `test_visor`, `test_en_vivo` y `pruebas_qa` de nuevo (ver `CHANGELOG.md`) |
