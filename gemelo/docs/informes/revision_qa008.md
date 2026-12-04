# Revisión del reporte de QA de la ronda 008 (visor pygame, `30e92d2`)

Revisor (agente `revisor`), entregado el 2026-12-03 22:54 -0500. La orquestadora lo guarda tal cual. El revisor no
modificó el repositorio: `git status --short` salió igual antes y después de cada comando. Sus scripts (`tk_scale.py`,
`tk_visor.py`) quedaron en la carpeta temporal de la sesión, fuera del repositorio.

**Resumen:** H1 se reproduce tal como lo describe QA, pero **no es una diferencia con el visor Tk**: el visor Tk pone su
deslizador en el mismo sitio, a la derecha. El reporte dice lo contrario y eso no se sostiene. Las 18 pruebas nuevas de
QA pasan.

## 1. Reproducir H1 y ver qué hace el visor Tk

**pygame: el hallazgo se reproduce.** Comando del reporte, desde `gemelo/`, con `SDL_VIDEODRIVER=dummy`:

```
ultimo= 0 terminado= False px_izq= (213, 219, 227) px_der= (47, 59, 76) color_borde= (47, 59, 76)
```

La salida es idéntica a la de QA. La causa está en `pygame_visor.py:294`:
`x = b.x + (b.width * indice / ultimo if ultimo else b.width)`. Con `ultimo == 0` el marcador queda en el extremo
derecho.

**Tk: lo que dice QA no se cumple.** El reporte afirma que en Tk (`ttk.Scale(from_=0, to=0)`) "el marcador comienza a
la izquierda". No es así: con Tk 8.6.15, un `ttk.Scale` con `from_ == to` pone el deslizador a la derecha. Medido en una
ventana invisible (`-alpha 0`), con `coords()` del deslizador.

Escala sola, de 600 px (`tk_scale.py`):

```
from=0 to=0  value=0  coords=(593, 13)   <- a la derecha
from=0 to=10 value=0  coords=(7, 13)
from=0 to=10 value=10 coords=(593, 13)
```

El `Visor` real de `ventana.py` frente a `VisorPygame`, los dos con `EnsayoEnVivo`, `default.yaml` y semilla 0
(`tk_visor.py`). Los valores son (acción, índice, último, terminado, posición):

```
TK  abrir      0,0,False  coords=(553,13) de 560   | PG abrir      x=538 (b.x=22, b.right=538)
TK  siguiente  1,1,False  (553,13)                 | PG siguiente  x=538
TK  anterior   0,1,False  (7,13)                   | PG anterior   x=22
TK  límite 0 abrir     0,0,True (553,13)           | PG límite 0 abrir     x=538
TK  límite 0 alternar  0,0,True (553,13)           | PG límite 0 alternar  x=538
```

En Tk, `ventana.py:103` crea la escala con `to=self.reproductor.ultimo`, es decir 0, y `ventana.py:152-153` la pone al
día en cada `mostrar()`. Tk resuelve `from == to` con fracción 1 (derecha).

**Veredicto:**

- Comportamiento observado en pygame: **PASA** (se reproduce).
- Que sea una diferencia con Tk: **NO PASA**. Los dos visores dan el mismo resultado, incluido el salto a la izquierda
  al volver de 1 a 0.

## 2. Otros estados con `ultimo == 0`

**Veredicto: PASA.** Hay tres casos:

- **En vivo con límite ≥ 1, al abrir sin terminar.** Es el caso de H1. Dura hasta el primer ▶| o tic; en pausa queda
  así hasta que el usuario actúe. Pasa también con límite 1: el armador lleva un cuadro pendiente, así que `ultimo` es 0
  y el ensayo no está terminado.
- **En vivo con límite 0.** Abre terminado, con un solo cuadro para siempre. Tk y pygame ponen el marcador a la derecha
  (medido arriba). Aquí la derecha se puede defender: el ensayo está completo.
- **Repetición con límite 0.** No se puede abrir: `FuenteRepeticion` lanza `ValueError: No hay ticks registrados que
  dibujar: el ensayo no se corrió con 'registrar' o su límite es 0` (`cuadros.py:59`). Comprobado llamándola
  directamente.

**Posición para tener paridad con Tk:** la derecha cuando `ultimo == 0`, que es lo que hace hoy `pygame_visor.py:294`.

La propuesta de QA (izquierda si el ensayo no ha terminado, derecha si terminó) rompería la paridad. Para tenerla habría
que cambiar también el visor Tk, por ejemplo con `to=max(1, ultimo)`. Eso no se probó.

## 3. Las 18 pruebas nuevas de QA

**Veredicto: PASA.**

```
python -B -I -X utf8 -m pytest .handoff/pruebas_qa/test_qa_008_visor_pygame.py -q -p no:cacheprovider -W ignore
..................   18 passed in 14.63s
```

Son 8 funciones `def test_`; con los parámetros salen 18 casos.

## 4. ¿Corregir H1 ahora o dejarlo anotado?

**Recomendación del revisor: no corregirlo ahora y dejarlo anotado.** La decisión es de la orquestadora y del operador.
Las razones:

- No es un defecto de paridad: pygame copia fielmente a Tk, y la premisa de QA de que Tk empieza a la izquierda es falsa.
- "Corregirlo" solo en pygame introduciría una diferencia nueva con Tk. Corregirlo en los dos toca el visor Tk, que se
  cerró con la opción B. Además obligaría a otra ronda de QA por algo cosmético que no afecta a P-1–P-6 ni a ningún dato.
- Si el operador lo quiere arreglar, conviene juntarlo con el próximo cambio que toque los visores, como una sola regla
  para los dos (posición a la izquierda mientras el ensayo no termine) con una prueba de paridad. Mejor así que como
  cambio de una línea solo en pygame.

## 5. ¿El reporte afirma cosas que no se sostienen?

**Veredicto: NO PASA, solo por una afirmación.** La de H1: "En el visor Tk (`ttk.Scale(from_=0, to=0)`), el marcador
comienza a la izquierda" es falsa según la medición del punto 1. La frase "al avanzar al cuadro 1 y retroceder al 0, el
marcador salta a la izquierda" sí es cierta, y también ocurre en Tk.

Las demás afirmaciones comprobadas se sostienen:

| Afirmación del reporte | Comprobación | Estado |
|---|---|---|
| `pygame_visor.py:104` es `set_repeat(500, 33)` | Es la línea 104 | PASA |
| `pygame_visor.py:7-9`, diferencias con Tk (H3) | Están en 7-8 (la 9 está en blanco) | PASA |
| `evidencia_pygame.md:26` (H2) | Fila P-2: "con ⏭ en un caso (aleatorio, semilla 2) y en el límite 0" | PASA |
| `evidencia_pygame.md:116-117` (H8) | Citan `:429` (`_proximo += intervalo`) y `visor/__init__.py:27-38` (las funciones diferidas); las dos son correctas | PASA |
| Mutantes a, b y c: "27 failed cada uno"; m11 detectado | `mutantes_pygame.py a_pinta_el_cuadro_anterior b_sin_verificadora c_rotulo_nunca_final m11_sin_repeticion_de_teclas` (en una carpeta temporal) da 27 failed en a, b y c, y 1 failed en m11; los cuatro DETECTADO | PASA |
| `test_p4_mantener_una_tecla_la_repite` existe | `test_pygame.py:325` | PASA |
| H7: el `.pyc` quedó fuera de `30e92d2` | `git show --stat 30e92d2` no lista ningún `.pyc` (22 archivos) | PASA |
| 90 pruebas = `test_entorno` + `test_pygame` | 2 + 88 (27 + 61 = 88, según la salida de los mutantes) | Coherente |
| Límite 0 en repetición con `--pygame` da código 2 y el error O1 | Lo cubre `test_qa_008_cli_pygame_repeticion_limite_0_da_error_o1`, que pasa; el mensaje coincide con `cuadros.py:59` | PASA |

## Lo que no se comprobó

- Las cifras de la ventana real: P-3 (proporción mínima 99,48 %), P-4 con mensajes Win32, y el bloqueo de ⏭ de 12,8 a
  14,2 s.
- La instalación limpia con `conda env create`.
- La suite completa de 533 + 7 + 157, `comparar.py --completo` y `comparar_con_cc92c26.py`.
- Los mutantes m1–m10.
- La nota sobre la prueba intermitente `test_qa_005_h2_...`.
- El deslizador de Tk se midió con `coords()` en una ventana invisible, no por píxeles en pantalla. El script
  `tk_scale.py` de la escala sola confirma la regla de Tk.
