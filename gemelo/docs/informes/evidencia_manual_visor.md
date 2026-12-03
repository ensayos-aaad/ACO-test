# Evidencia medida para el manual de usuario del visor de repetición

Redactado: 2026-12-02 22:55 -0500 (experimentador). Código sin tocar; sin commit.
Este documento no tiene hipótesis ni pruebas estadísticas: es un registro de lo que se ve y se mide, ensayo por ensayo.
Todo es **determinista** (motor por defecto), salvo donde se dice lo contrario. Todo lo medido es de **una sola máquina**:
Windows 10 Pro 10.0.18363, pantalla 1366 × 768 (medida: `winfo_screenwidth/height`), Python 3.12.7 del entorno `aco-gemelo`.

## 0. Cómo se capturó (y su límite)

- `docs/divulgacion/imagenes/visor/capturar.py` construye el `Visor` sobre un `tkinter.Tk` (igual que `visor.abrir`,
  `ventana.py:213-217`), corre el ensayo con `ejecutar(..., registrar=True)` del `__main__` (igual que `__main__.py:66`),
  lleva la ventana a cada cuadro con `reproductor.ir_a(i)` + `mostrar()`, y la captura con `PIL.ImageGrab.grab` (pantalla real,
  no `savefig`) usando el rectángulo de la ventana (`GetWindowRect`), con barra de título y controles. Reejecutar:
  `python -X utf8 -W ignore docs/divulgacion/imagenes/visor/capturar.py` desde `gemelo/` (necesita pantalla y que nada tape la
  ventana). Escribe también `medidas.json` con todo lo medido por caso.
- Comprobado abriendo los PNG (herramienta de lectura de imágenes): se ve la ventana "Gemelo ACO · …" con título, dibujo,
  leyenda y controles. Cada PNG de ventana mide **572 × 678 px** (barra de título incluida) y `barra_de_controles.png`
  572 × 90 px. El rectángulo se pide con `DwmGetWindowAttribute(DWMWA_EXTENDED_FRAME_BOUNDS = 9)` (rectángulo visible, sin los
  ~8 px invisibles de Windows 10) y se le quita además 1 px por lado, porque el borde visible de 1 px es semitransparente y
  se mezclaba con el escritorio (se vio al regenerar: la fila superior salía teñida de verde). Verificado por programa en
  los 31 PNG: las columnas extrema izquierda y derecha, la fila superior y la fila inferior solo tienen los colores de la
  ventana (240,240,240 barra de controles; 247,248,250 fondo del dibujo; 255,255,255 barra de título); 0 archivos con
  píxeles ajenos. `medidas.json` lleva los tamaños nuevos. Revisados a ojo `default_mitad`, `puente_doble_final` y
  `barra_de_controles`: sin escritorio. Las esquinas redondeadas de Windows 10 no son relevantes (esquinas cuadradas).
- La ventana de la captura se llevó con `lift()` y `-topmost`; en pantalla real la ventana abre en la posición que decida
  Windows (aquí aparece en 0,0 según `geometry()`; ver §4).
- Las capturas reproducen el cuadro pedido, no una repetición en vivo: no muestran movimiento (ver NO PROBADO).
- `default_sin_madre.yaml` (en la misma carpeta) es una copia de `configs/default.yaml` con `madre.modo: ausente`, generada por
  `capturar.py`; `configs/` no se tocó.

## 1. Casos (comando, salida literal, medidas)

Comandos desde `gemelo/` con el Python del entorno (abreviado `python`). Las líneas "Ensayo listo" son literales de la
terminal (ejecuté cada orden con la ventana cerrada automáticamente; la ventana en sí es la de `visor.abrir`). `ticks`: el
`ticks_total` del resultado; el visor tiene `ticks + 1` cuadros (`cuadros.py:44-62`: cuadro 0 = inicio, cuadro `t` = el mundo
al empezar el tick `t`, último = estado final).

| # | Comando | Salida literal | Ticks / cuadros | Motivo | Asentadas (tick) | Verificadora | Madre | Mundo (I, F, obstáculos) |
|---|---|---|---|---|---|---|---|---|
| A | `python -X utf8 -m aco_gemelo visor --config configs/default.yaml` (semilla 2026 del archivo) | `Ensayo listo: verificada, 760 ticks. Abriendo el visor...` | 760 / 761 | verificada | sí, **tick 739** | llega, ruta 20 / óptima 8 | pista_de_baile | 8×8, I (4,4), F (0,6), 7 obstáculos |
| B | `... visor --config configs/default.yaml --semilla 7` | `Ensayo listo: verificada, 309 ticks. Abriendo el visor...` | 309 / 310 | verificada | sí, **tick 296** | llega, ruta 12 / óptima 4 | pista_de_baile | 8×8, I (6,2), F (2,1), 7 obst. |
| C | `... visor --config configs/aleatorio.yaml` | `Ensayo listo: verificada, 221 ticks. Abriendo el visor...` | 221 / 222 | verificada | sí, **tick 216** | llega, ruta 4 / óptima 4 | pista_de_baile | 8×8, I (5,0), F (6,3), 13 obst. |
| C2 | `... visor --config configs/aleatorio.yaml --semilla 3` | (no se ejecutó por CLI; el resultado sale de la misma función: `verificadora_fallo`, 440 ticks) | 440 / 441 | **verificadora_fallo** | sí, tick 431 | **no llega** (sin ruta punteada), óptima 6 | pista_de_baile | 8×8, I (6,2), F (1,1) |
| D | `... visor --config configs/puente_doble.yaml` | `Ensayo listo: verificada, 539 ticks. Abriendo el visor...` | 539 / 540 | verificada | sí, **tick 534** | llega, ruta 4 / óptima 4 | **ausente** (el YAML lo fija) | 3×5, I (0,3), F (2,3), 3 obst. |
| E | `... visor --config docs/divulgacion/imagenes/visor/default_sin_madre.yaml` | `Ensayo listo: verificada, 619 ticks. Abriendo el visor...` | 619 / 620 | verificada | sí, **tick 603** | llega, ruta 15 / óptima 8 | **ausente** | igual que A |

Coordenadas (x, y): columna y fila desde 0, fila 0 arriba (`visual.py:107-112`). "Asentadas (tick)" = `ticks_asentadas` del
resultado; coincide con el primer cuadro cuyo contador "asentadas" llega a 6 (medido en los 6 casos: `medidas.json`,
`primer_cuadro_con_todas_asentadas`). La verificadora aparece en el cuadro siguiente (A: 740, B: 297, C: 217, C2: 432).
Cómo se fija el modo de la madre: clave `madre.modo` del YAML (`configs/default.yaml`, valores `ausente | pista_de_baile |
rescate | difusion`).

Mecanismos medidos (contadores del `Resultado.mecanismos`, no inferidos): A `recluta_enviados` 73, `rutas_heredadas` 5,
`rescates_enviados` 0; B 30, 5, 0; C 22, 3, 0; D y E: todo 0 (sin madre no hay reclutamiento). Es decir, **en ninguno
de estos ensayos se disparó un rescate**.

### Capturas por caso (cuadro, tamaño de la ventana capturada = 572 × 678 px en todas)

En cada caso: `<nombre>_cuadro0.png` (cuadro 0), `_mitad.png` (cuadro `ultimo // 2`), `_asentadas.png` (primer cuadro con
todas asentadas), `_verificando.png` (punto medio entre el asentamiento y el final) y `_final.png` (último cuadro).

| Caso | Prefijo PNG | cuadro0 | mitad | asentadas | verificando | final |
|---|---|---|---|---|---|---|
| A | `default_` | 0 | 380 | 739 | 749 | 760 |
| B | `default_semilla7_` | 0 | 154 | 296 | 302 | 309 |
| C | `aleatorio_` | 0 | 110 | 216 | 218 | 221 |
| C2 | `aleatorio_semilla3_` | 0 | 220 | 431 | 435 | 440 |
| D | `puente_doble_` | 0 | 269 | 534 | 536 | 539 |
| E | `default_sin_madre_` | 0 | 309 | 603 | 611 | 619 |

Extra: `barra_de_controles.png` (572 × 90 px, recorte de la barra, cuadro 380 del caso A). Los números de C2 salen de
`medidas.json`.

Qué se ve en lo capturado (mirado en los PNG): A cuadro 0, las 6 agentes apiladas en I con la etiqueta "6" y el mapa
sin feromona (blanco); A cuadro 380, agentes repartidas, texto "tick 380 · asentadas 0" y feromona verde clara por casi todo el
mapa; A cuadro 739, las 6 en F con "6" y "tick 739 · asentadas 6"; A final, ruta punteada verde de 20 pasos (con rodeos)
y, sobre F, la pastilla ámbar "V" y la verde "6"; texto "tick 760 · camino verificado · ruta 20 / óptima 8". E final: sin caja
de la madre, ruta de 15. C2 final: "tick 440 · la verificadora falló · óptima 6", sin ruta punteada, la "V" está lejos de F.

## 2. Controles y atajos (de `gemelo/aco_gemelo/visor/ventana.py` y `reproductor.py`)

Botones, de izquierda a derecha (`ventana.py:83-85`): ⏮ inicio (`inicio`), ◀ tick anterior (`anterior`), ▶/⏸ reproducir o
pausar (`alternar`; el texto del botón cambia, `:144`), ▶| tick siguiente (`siguiente`), ⏭ final (`fin`). Después, la
etiqueta "velocidad (cuadros/s):" y un selector de solo lectura con los valores **1, 2, 4, 8** (`VELOCIDADES`,
`reproductor.py:11`), **valor inicial 8** (`VELOCIDAD_INICIAL`, `reproductor.py:12`; el selector lo toma en `ventana.py:95`).
Debajo, un deslizador de 0 al último cuadro (`:98`) y una línea de estado con el formato
`cuadro i de N · en pausa|reproduciendo · V cuadros/s` (`:146-147`). **La ventana arranca en pausa en el cuadro 0**
(`reproductor.py:22-24`; confirmado en el texto de las capturas: "cuadro 0 de 760 · en pausa · 8 cuadros/s").

Teclado (`ventana.py:105-108`): `espacio` reproducir/pausar; `←` y `→` tick a tick; `Inicio` y `Fin`; `+` y `−`
(también `+` y `−` del teclado numérico: `KP_Add`, `KP_Subtract`) para subir o bajar la velocidad un paso de la lista (`reproductor.py:82-88`;
en los extremos se queda quieta).

Comportamientos medidos o leídos en el código, útiles para el manual:
- Reproducir estando en el último cuadro vuelve a empezar desde el 0 (`reproductor.py:58-65`).
- Llegar al último cuadro por cualquier camino detiene la reproducción (`reproductor.py:39-44`).
- Mover el deslizador pausa la reproducción (`ventana.py:182-186`).
- Los botones y el deslizador no toman el foco del teclado (`takefocus=False`, `:88, :93, :99`) y tras elegir velocidad el
  foco vuelve a la ventana (`:180`), para que los atajos sigan funcionando.
- El intervalo entre cuadros es `round(1000 / velocidad)` ms (`reproductor.py:35-37`): 1000, 500, 250 o 125 ms. Duración
  nominal del caso A completo a 8 cuadros/s: 760 cuadros / 8 = 95 s; no se midió la repetición completa en esta tarea (el
  comentario de `reproductor.py:9-10` y `REPRODUCIR.md` §2.7 citan velocidades reales de 0,99, 1,99, 3,96 y 7,87 cuadros/s
  medidas en la máquina de desarrollo en otra ocasión; aquí **no se re-midieron**).

## 3. Qué significa cada elemento del dibujo

Todo sale de `gemelo/aco_gemelo/visual/visual.py` (colores en `COLORES`, `:38-51`) y los textos de `cuadros.py`.

| Elemento | Qué es | Dónde |
|---|---|---|
| Cuadrícula con borde oscuro | El mundo; cada cuadro es una celda; fila 0 arriba | `visual.py:107-117`, `:124-129` |
| Celdas oscuras con rayas diagonales | Obstáculos | `visual.py:130-132` (`#334155`, hatch `///`) |
| Círculo rojo "I" | Inicio (nido) | `visual.py:133`, `:42` (`#dc2626`) |
| Círculo morado "F" | Meta (fuente de alimento) | `visual.py:134`, `:44` (`#6d28d9`) |
| Pastilla blanca con borde verde y tres puntos | Una o más agentes; si hay varias en la misma celda lleva su número ("6") | `visual.py:58-75`, `:146-153`; verde `#15803d` |
| Pastilla con borde ámbar y la letra "V" | La verificadora (aparece al terminar la colonia) | `visual.py:154-156`; ámbar `#d97706` |
| Si I, F o una celda compartida | La pastilla baja o sube dentro de la celda para no tapar la letra (agentes en I/F a altura 0,82; verificadora a 0,18 si comparte celda con I/F o 0,72 si comparte con agentes) | `visual.py:150-155` |
| Fondo blanco → verde | Feromona de la celda, con escala **fija para todo el ensayo**: 1 = la feromona máxima que hubo en cualquier tick de ese ensayo | `visual.py:119-121`; `cuadros.feromona_maxima` (`cuadros.py:65-67`) |
| Línea verde punteada gruesa | Ruta que siguió la verificadora; solo en el último cuadro y solo si la verificadora llegó | `visual.py:140-143`; `ventana.py:136-139` |
| Caja azul "Madre · control central" con "modo: …" y dos líneas punteadas | La madre y su modo (los `_` se muestran como espacio); **no se dibuja si el modo es `ausente`** | `visual.py:85-104`, `:234-238` |
| Leyenda inferior | obstáculo, inicio (I), meta (F), agente, verificadora, feromona | `visual.py:214-224` |
| Título sobre el mundo | Cuadros normales: `tick T · asentadas K` (K = agentes ya asentadas en la meta). Último cuadro: `tick T · <estado> · ruta L / óptima O` (si verificó) o `· óptima O`; estados: "camino verificado", "la verificadora falló", "se agotó el límite", "abortado: ninguna agente puede seguir" | `cuadros.py:70-80` |
| Título de la ventana | `Gemelo ACO · <archivo.yaml> · semilla S · madre: <modo>` | `__main__.py:69-70` |

Nota para el manual: el color de la feromona se normaliza con el máximo **del ensayo**; por eso, al final de un ensayo con
evaporación (`rho` 0,01 en `default.yaml`) el mapa se ve más claro que a mitad (comparar A cuadro 380 y 760 en las capturas; la
causa, la evaporación, es lectura de `default.yaml:rho` y no se aisló con una medición aparte).

## 4. Tiempo de apertura, tamaño y ajuste a pantalla

**Qué incluye cada medida.** (i) Dentro del proceso, ensayo (`ejecutar`) y construcción de la ventana + `update()` (`capturar.py`,
casos A–E, valores de la segunda corrida del script): ensayo 0,53–1,55 s según el caso;
ventana 0,66–0,95 s. (ii) De extremo a extremo, desde que se lanza el proceso hasta que la ventana está dibujada, con
`time.perf_counter` y la orden `visor` real (3 repeticiones por caso; la ventana se cerró sola tras `update()`):

| Caso | "Ensayo listo" aparece a (s) | Ventana dibujada a (s) |
|---|---|---|
| A default (2026) | 10,3 · 10,2 · 10,9 | 13,5 · 14,4 · 13,9 |
| B semilla 7 | 7,6 · 7,9 · 7,5 | 12,6 · 10,4 · 9,9 |
| C aleatorio | 5,1 · 4,7 · 4,2 | 7,1 · 6,6 · 6,0 |
| D puente doble | 5,5 · 5,1 · 4,8 | 7,1 · 6,8 · 6,5 |
| E sin madre | 5,6 · 5,4 · 5,1 | 7,4 · 7,3 · 7,2 |

Lectura: de 6 a 14 s desde la orden. Una parte fija son las importaciones (matplotlib, etc.: 4,6 s medidos en una
ejecución aparte, con caché en frío o tibio no controlado); el resto es el ensayo (más largo en A, 760 ticks) y la
ventana (~1–3 s). La dispersión entre repeticiones (p. ej. B: 9,9 a 12,6 s) muestra que la máquina estaba cargada o con caché
distinta; **no hay una cifra única fiable**: el manual debe decir "entre unos 6 y 15 segundos en esta máquina; el
mensaje 'Ensayo listo…' avisa de que ya viene la ventana". Entre la orden y ese mensaje no hay nada en pantalla.

**Actualización (2026-12-03, sesión 7, F-037).** Desde que `metricas.py` importa `statsmodels` solo al calcular un
intervalo, la orden ya no carga statsmodels, pandas ni scipy al arrancar. Medido de nuevo con el mismo método y la orden
real (`docs/informes/medir_apertura.py`, `-u` para que el mensaje llegue al leerse; 3 repeticiones, 11:43 -0500):

| Caso | "Ensayo listo" aparece a (s) | Ventana dibujada a (s) |
|---|---|---|
| A default (2026) | 2,4 · 1,9 · 2,2 | 5,0 · 4,6 · 5,1 |
| B semilla 7 | 1,1 · 1,1 · 1,2 | 4,2 · 3,7 · 3,7 |
| C aleatorio | 1,0 · 1,0 · 1,0 | 4,0 · 3,6 · 4,0 |
| D puente doble | 1,7 · 2,0 · 1,6 | 4,6 · 5,6 · 4,4 |
| E sin madre | 2,0 · 1,8 · 1,7 | 5,2 · 4,4 · 4,4 |
| A en vivo (`--en-vivo`; mensaje "Abriendo el visor en vivo…") | 0,5 · 0,5 · 0,5 | 3,2 · 3,3 · 3,2 |

No se midió cuánto de la diferencia con la tabla de arriba se debe al cambio y cuánto al estado de la máquina (caché,
carga), que no se controló en ninguna de las dos mediciones.

**Tamaño.** La figura mide 5,2 × 6,4 pulgadas a 110 dpi (`visual.py:227-228`) = 572 × 704 px, más la barra de controles.
`_ajustar_a_pantalla` (`ventana.py:69-74`): si la altura pedida supera `alto de pantalla − 120` px, la ventana se fija en
`ancho_pedido × (alto_pantalla − 120)` en la esquina (0,0). En esta pantalla (768) el límite es 648; la ventana medida
(`geometry()`) fue **572 × 648 + 0 + 0**, y la captura completa (con título, sin bordes invisibles) 572 × 678 px: el dibujo
se ve algo más pequeño que a tamaño completo (la figura se reescala, el lienzo conserva su proporción). La altura pedida original
no se midió, se deduce > 648 porque 704 + controles > 648. **Tamaño mínimo:** `minsize` = (ancho de la barra de controles,
alto de la barra + 200) (`ventana.py:62-64`); medido: **380 × 290 px**. La ventana se puede redimensionar y maximizar (no se
probó maximizar en esta tarea; sí lo probó QA en la ronda 005 según los registros del proyecto).

## 5. Ejercicios de práctica y la respuesta medida

Todos desde `gemelo/`, con `python -X utf8 -m aco_gemelo visor ...`. Las respuestas son exactas para el motor por defecto y
la configuración del repositorio (no cambian de una ejecución a otra, comprobado con 2 ejecuciones idénticas del caso A: el
mismo tick de asentamiento).

1. **Encontrar el tick en que se asienta la colonia** (A, `--config configs/default.yaml`). Pulsar `Fin`, luego `←` o el
   deslizador, hasta ver "asentadas 6". Respuesta: **cuadro 739** ("tick 739 · asentadas 6"; el 738 aún no: la sexta llega ahí).
   Las asentadas van llegando en los cuadros 591, 592, 627, 637, 694 y 739 (primer cuadro con 1, 2, … 6; medido). En el cuadro
   740 aparece la verificadora; en el 760 termina con "camino verificado · ruta 20 / óptima 8" (21 ticks de verificación).
2. **Cambiar la semilla** (`--semilla 7`). Respuesta: otro mundo (I en (6,2), F en (2,1) en vez de (4,4) y (0,6)); 309 ticks,
   colonia asentada en el 296, ruta 12 / óptima 4 (razón 3,0, frente a 2,5 = 20/8 con la semilla 2026).
3. **Cambiar el mundo.** `configs/aleatorio.yaml`: 221 ticks, asentadas en 216, ruta 4 / óptima 4 (13 obstáculos).
   Con `--semilla 3` el mismo archivo da un ensayo donde **la verificadora falla**: 440 ticks, título "la verificadora falló ·
   óptima 6", sin ruta punteada. `configs/puente_doble.yaml`: mundo de 3 × 5, 539 ticks, asentadas en 534, ruta 4 / óptima 4, y
   **no hay caja de la madre** (modo ausente).
4. **Con y sin madre** (misma semilla 2026, mismo mundo). Con `default.yaml`: 760 ticks, asentadas 739, ruta 20, caja de la
   madre visible, 73 mensajes `RECLUTA` enviados. Con el YAML sin madre (`default_sin_madre.yaml`, modo `ausente`): 619 ticks,
   asentadas 603, ruta 15, sin caja de la madre, 0 reclutamientos. **Es un solo par de ensayos**: no sirve para decir que
   la madre ayuda o estorba (F-018: nada es significativo tras corregir; el manual no debe sacar esa conclusión).
5. **Motor** (`--motor hilos_sincronos` y `--motor hilos`). `hilos_sincronos` da **el mismo resultado que el determinista**
   (semilla 2026: 760 / 739 / 20; semilla 7: 309 / 296 / 12; medido). `hilos` **no es reproducible con madre**: dos ejecuciones
   con semilla 2026 dieron 758 ticks, asentadas 724, ruta 33, verificada, y 805 ticks, asentadas 786, **verificadora_fallo**
   (n = 2; basta para mostrar que cambia, no para estimar cuánto). Por eso no se capturaron.
6. **Comparar rutas de un mismo mundo** en los casos A y E (misma semilla y mundo): la ruta punteada de A (20 pasos, sube
   hasta la fila 0 y da un rodeo a la derecha) frente a la de E (15 pasos, baja por la fila inferior en zigzag); ninguna es la
   óptima de 8. Se ven en `default_final.png` y `default_sin_madre_final.png`.

## 6. Hallazgos sobre el visor mientras se capturaba (sin arreglar)

- Los glifos ⏮ ◀ ▶ ▶| ⏭ se ven en la captura como símbolos pequeños dentro de recuadros (con la fuente de Windows 10 usada
  por Tk), no como los iconos nítidos del código fuente; se leen, pero el manual debe describirlos por posición y no por
  forma ("el primer botón: ir al inicio"). Visible en `barra_de_controles.png`.
- Nada raro en el comportamiento del gemelo: 0 rescates en los 6 casos, coherente con F-018/F-022.

## 7. NO PROBADO

- Otra resolución de pantalla (solo 1366 × 768), otro sistema operativo, escalado de pantalla distinto de 100 %
  (`SetProcessDpiAwareness(1)` se pidió en el script; el escalado real del sistema no se consultó).
- La reproducción en vivo (movimiento, velocidades reales 1/2/4/8 cuadros/s): no se capturó vídeo ni se midió la
  velocidad en esta tarea; solo se citan las cifras de `REPRODUCIR.md`.
- Maximizar o achicar a mano la ventana, el selector desplegado (la captura no muestra la lista abierta), el uso del teclado
  (las teclas se leyeron en el código, no se pulsaron con un usuario real).
- `rescate` y `difusion` como modo de madre (no se capturaron); el caso C2 se capturó pero la línea "Ensayo listo" no se
  ejecutó por CLI.
- El tiempo de apertura con la máquina descargada o con caché en frío: las 15 medidas varían un 30–100 % entre repeticiones.
- Que el tamaño de la ventana en `geometry()` (572 × 648) sea el pedido original antes del ajuste.

## 8. Archivos

- `gemelo/docs/divulgacion/imagenes/visor/capturar.py`, `medidas.json`, `default_sin_madre.yaml`
- 31 PNG en la misma carpeta (ver §1) y `barra_de_controles.png`.
