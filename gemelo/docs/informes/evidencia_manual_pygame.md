# Evidencia medida para la sección del visor pygame del manual

Redactado: 2026-12-04 13:36 -0500 (experimentador). Código del gemelo, pruebas y manual sin tocar; sin commit.
Es un registro de lo que se ve y se mide, sin hipótesis ni pruebas estadísticas. Una sola máquina.

## 1. Método

- **Entorno:** Windows 10 Pro 10.0.18363, pantalla 1366 × 768, Python 3.12.7 (`aco-gemelo`), pygame 2.6.1 (`medidas_pygame.json`).
- **Capturas:** `docs/divulgacion/imagenes/visor/capturar_pygame.py` (desde `gemelo/`:
  `python -B -X utf8 -W ignore docs/divulgacion/imagenes/visor/capturar_pygame.py`; ≈ 15 s). Abre `VisorPygame` con ventana real
  (controlador de video `windows`, no `dummy`; `medidas_pygame.json`, `controlador_de_video`) sobre `configs/default.yaml`
  con la semilla del archivo (2026), como la orden `visor --pygame` (`__main__._visor`). Lleva al visor a cada estado con sus
  métodos y guarda `v.pantalla` con `pygame.image.save`. Esa superficie es solo el área de dibujo: no trae barra de título,
  borde ni escritorio. Por eso las PNG **no muestran el título de la ventana**; está en `medidas_pygame.json`.
- **Reproducción de (b):** con el reloj real del visor (`una_vuelta`, 30 cuadros/s) hasta el cuadro 380 (mitad de 760): 12,6 s
  (`segundos_hasta_mitad` de `medidas_pygame.json`; decía 13,0 s, cifra que no está en los datos: corregida por la
  orquestadora el 2026-12-04, antes de la revisión). Los demás estados se alcanzan con `fin()` y abriendo ventanas nuevas.
- **Comprobación de que no se ve el escritorio:** (1) por construcción, lo dicho arriba; (2) por programa, los 2436 píxeles
  del contorno de cada PNG (primera y última fila y columna) son blancos puros (0 de 2436 distintos, en las cinco); (3) las
  cinco abiertas una por una con la herramienta de lectura de imágenes: solo se ve el visor.
- Las cinco miden **560 × 658 px** (`v.tamano`; celda 57 px, ancho mínimo de ventana 560).

## 2. Capturas

Todas con el 2026-12-04 entre las 13:35:32 y 13:35:45 -0500 (`hora` en el JSON). Ensayo: motivo `verificada`, 760 ticks, ruta de 20
pasos frente a una óptima de 8, madre `pista_de_baile`, 6 agentes.

| Archivo | Estado | Cuadro | Texto de la línea de estado (exacto) | Rótulo sobre el mapa |
|---|---|---|---|---|
| `pygame_a_cuadro0.png` | Repetición, recién abierta, en pausa. Seis agentes apiladas bajo I ("6"), mapa en blanco; marcador de avance a la izquierda | 0 de 760 | `cuadro 0 de 760 · en pausa · 8 cuadros/s` | `tick 0 · asentadas 0` |
| `pygame_b_mitad.png` | Repetición reproduciendo a 30 cuadros/s; botón ⏸; feromona verde clara en casi todo el mapa; marcador a mitad | 380 de 760 | `cuadro 380 de 760 · reproduciendo · 30 cuadros/s` | `tick 380 · asentadas 0` |
| `pygame_c_final.png` | Repetición, último cuadro (tras `fin()`), pausa; ruta punteada verde con rodeos, "V" ámbar y "6" sobre F; marcador a la derecha | 760 de 760 | `cuadro 760 de 760 · en pausa · 30 cuadros/s` | `tick 760 · camino verificado · ruta 20 / óptima 8` |
| `pygame_d_en_vivo_cuadro0.png` | En vivo al abrir (P-7): marcador de avance a la izquierda | 0 de 0 | `cuadro 0 de 0 calculados (en vivo) · en pausa · 8 cuadros/s` | `tick 0 · asentadas 0` |
| `pygame_e_en_vivo_limite0.png` | En vivo con `limite = 0` (se cambia en `config.limite`, no hay opción de la orden): ensayo ya terminado, marcador a la derecha | 0 de 0 | `cuadro 0 de 0 · en pausa · 8 cuadros/s` | `tick 0 · se agotó el límite · óptima 8` |

Ajustes respecto a lo sugerido: ninguno de fondo. (b) cae exactamente en el cuadro 380 (el script captura dentro del mismo bucle, sin
traer la ventana al frente, así que no hay desfase como el 389 de la captura Tk). En (c) la velocidad sigue en 30 cuadros/s porque se
dejó la elegida para (b).

Lo que se ve y conviene saber al escribir el manual:
- No hay leyenda ni selector de velocidad (la velocidad va en la línea de estado y se cambia con + y −).
- Mientras reproduce, el botón central muestra ⏸ (b); en pausa, ▶ (a, c, d, e).
- En el cuadro 0 de (d) y (e) el mapa es idéntico (píxel a píxel, solo difieren las filas del rótulo, del marcador y de
  la línea de estado). Cambian el rótulo ("se agotó el límite" en e), la línea de estado ("calculados (en vivo)" en d)
  y la posición del marcador (izquierda en d, derecha en e).
- "0 de 0" en (d): el segundo número es el último cuadro calculado, no el total del ensayo (como en el visor Tk).
- El título de la ventana (no visible en las PNG) termina en "· pygame" y, en vivo, en "· en vivo · pygame".

## 3. Tiempo de apertura

Método (`docs/informes/medir_apertura_pygame.py`, 2026-12-04 13:36:04 -0500; datos en `medidas_pygame/apertura.json`): desde `gemelo/`
lanza `python -B -X utf8 -W ignore -m aco_gemelo visor --config configs/default.yaml [--en-vivo] --pygame` y consulta cada ~20 ms las
ventanas visibles del proceso (`EnumWindows`, título que termina en "pygame"). `t_ventana` = la ventana existe; `t_cuadro` = su zona de
dibujo (`ImageGrab`) tiene más de 20 colores distintos, es decir, ya hay mapa dibujado. Tras eso la cierra con `WM_CLOSE`
(los seis procesos salieron con código 0). 3 repeticiones por modo, alternando; máquina sin controlar (otros programas abiertos).

| Modo | t_ventana (s) | t_cuadro, primera lectura con el mapa (s) |
|---|---|---|
| Repetición (corre el ensayo completo antes de abrir) | 2,41 · 2,17 · 2,21 | 2,51 · 2,27 · 2,32 |
| En vivo | 0,96 · 0,88 · 0,90 | 1,07 · 0,98 · 1,00 |

Límites: el sondeo tiene resolución ≈ 20 ms más el costo de `ImageGrab`; el tiempo incluye el arranque del intérprete y de las
importaciones; 3 repeticiones no permiten hablar de dispersión; no se midió el visor Tk con este método (las cifras de
`evidencia_manual_visor.md` §4 usan otro método y no son comparables sin más).

## 4. Lo que no se probó o no se pudo capturar

- No se probó con teclado y ratón de una persona, ni se capturó ninguna interacción con el ratón (arrastre de la barra de avance).
- No se capturó en vivo en un cuadro intermedio ni la ventana durante un ⏭ largo (6000 ticks); no se midió aquí cuánto tarda.
- No se capturó otra configuración (`aleatorio.yaml`, `puente_doble.yaml`) ni otra pantalla: una sola, de 1366 × 768.
- No se compararon píxel a píxel con las capturas del visor Tk: el dibujo no es idéntico (docstring de `pygame_visor.py`).
- La captura por `pygame.image.save` no muestra el marco del sistema; cómo luce la ventana con su título en el escritorio no está fotografiado.
- `t_cuadro` no distingue el mapa de otra ventana que tape la del visor: si la tapa, la zona leída también tiene más
  de 20 colores y `t_cuadro` sale igual (en una corrida del revisor, la ventana nueva apareció detrás de otra y esa
  zona tenía 75 287 colores). En las seis corridas, `t_cuadro` llegó entre 0,10 y 0,11 s después de `t_ventana`, que
  es lo que tarda una lectura de la pantalla: la primera lectura ya dio "dibujada". `t_cuadro` es, entonces, una
  cota: si la ventana estaba a la vista (no se comprobó), a esa hora el mapa ya estaba dibujado.

## 5. Afirmación → fuente

| Afirmación | Tipo | Fuente |
|---|---|---|
| Las cinco PNG miden 560 × 658 px | cifra | `medidas_pygame.json`, `tamano_px`; `PIL` leído por programa |
| Textos de línea de estado y rótulos de la tabla | dato | `medidas_pygame.json`, `texto_estado` y `rotulo_del_dibujo` |
| Controlador de video real, no `dummy` | dato | `medidas_pygame.json`, `controlador_de_video` (`windows`) |
| La PNG es solo el área de dibujo, sin título ni escritorio | mecanismo | `pygame.image.save(v.pantalla)`; contorno blanco 0 de 2436 en las cinco; lectura visual |
| (b) llegó a 380 reproduciendo a 30 cuadros/s en 12,6 s | cifra | `medidas_pygame.json`, `segundos_hasta_mitad` (a 30,3 cuadros/s reales, 380/30,3 = 12,5 s) |
| Ensayo verificado, 760 ticks, ruta 20 / óptima 8, madre pista de baile | dato | `medidas_pygame.json`, `resultado`; igual que `evidencia_manual_en_vivo.md` |
| El marcador va a la izquierda en (d) y a la derecha en (e) | mecanismo | `reproductor.fraccion` (con `ultimo == 0`: 0,0 si no `completo`, 1,0 si `completo`; si no, índice ÷ último); posición vista en las PNG |
| "0 de 0" en vivo: el segundo número es el último cuadro calculado | mecanismo | `pygame_visor.texto_estado` (`r.ultimo`); `medidas_pygame.json` (`ultimo` 0, `terminado` false) |
| No hay leyenda ni selector de velocidad | mecanismo | docstring de `pygame_visor.py` ("Diferencias con el visor Tk"); lectura de las PNG |
| Apertura: repetición 2,17–2,41 s a ventana, 2,27–2,51 s a cuadro; en vivo 0,88–0,96 y 0,98–1,07 s | cifra | `medidas_pygame/apertura.json` (3 repeticiones, 2026-12-04 13:36) |
| Seis procesos cerraron con código 0 tras WM_CLOSE | dato | `medidas_pygame/apertura.json`, `codigo_de_salida` |
| La repetición tarda más porque corre el ensayo antes de abrir | mecanismo | `__main__._visor` (rama sin `--en-vivo`: `ejecutar(...)` antes de `abrir`); orden de magnitud coherente con las cifras, sin medir por separado |
