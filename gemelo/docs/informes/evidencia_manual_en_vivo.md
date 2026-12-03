# Evidencia medida para la sección "Modo en vivo" del manual del visor

Redactado: 2026-12-03 15:05 -0500 (experimentador). Código del gemelo y manual sin tocar; sin commit.
Es un registro de lo que se ve y se mide, sin hipótesis ni pruebas estadísticas. Una sola máquina, una sola corrida de captura.

## 1. Método

- **Entorno:** Windows 10 Pro 10.0.18363, pantalla 1366 × 768 (`winfo_screenwidth/height`), Python 3.12.7 (entorno
  `aco-gemelo`), matplotlib 3.9.2, Pillow 10.4.0, Tk 8.6.
- **Script:** `docs/divulgacion/imagenes/visor/capturar_en_vivo.py` (desde `gemelo/`:
  `python -X utf8 -W ignore docs/divulgacion/imagenes/visor/capturar_en_vivo.py`; tarda ≈ 70 s porque reproduce de verdad).
  Construye la ventana igual que `visor.abrir_en_vivo` (`Visor(raiz, mundo, titulo=..., fuente=EnsayoEnVivo(mundo, config))`,
  `ventana.py`) sobre `configs/default.yaml` con la semilla del archivo (2026), 6 agentes, madre `pista_de_baile`. Captura con
  `PIL.ImageGrab` recortando al rectángulo visible (`DwmGetWindowAttribute(9)` menos 1 px por lado), el mismo método de
  `capturar.py`. La reproducción usa el temporizador real de Tk a 8 cuadros/s (valor inicial); no se llevó la ventana a un
  cuadro con `ir_a`. Escribe `en_vivo_*.png` y `medidas_en_vivo.json` (todo lo de abajo sale de ese archivo).
- **Orden en la corrida:** (a) recién abierta; ▶ y se deja reproducir; (b) captura reproduciendo; ⏸; (d) ◀ cinco veces y captura;
  (c) ⏭ y captura. Los nombres siguen las letras del pedido, no el orden de la corrida.
- **Revisión de los PNG:** abiertos uno por uno con la herramienta de lectura de imágenes: los cuatro muestran solo la ventana
  "Gemelo ACO · default.yaml · semilla 2026 · madre: pista_de_baile · en vivo" (barra de título, dibujo, leyenda, controles); ningún
  borde de escritorio ni otra ventana. Los cuatro miden **572 × 678 px** (igual que los del visor de repetición; geometría de
  la ventana 572 × 648 + 0 + 0 por el ajuste a la pantalla de 768 px).

## 2. Capturas

| Archivo | Qué muestra | Cuadro | Texto exacto de la barra de estado | Botón ▶/⏸ |
|---|---|---|---|---|
| `en_vivo_a_cuadro0.png` | Ventana recién abierta, en pausa: seis agentes apiladas en I con la etiqueta "6", mapa en blanco, caja de la madre arriba; "tick 0 · asentadas 0". El deslizador está en el extremo derecho (su rango es 0 a 0). | 0 de 0 | `cuadro 0 de 0 calculados (en vivo) · en pausa · 8 cuadros/s` | ▶ |
| `en_vivo_b_reproduciendo.png` | Mientras reproduce, a mitad del ensayo: agentes repartidas, feromona verde clara casi por todo el mapa; "tick 389 · asentadas 0". | 389 de 389 | `cuadro 389 de 389 calculados (en vivo) · reproduciendo · 8 cuadros/s` | ⏸ |
| `en_vivo_d_atras.png` | Tras pausar y pulsar ◀ cinco veces: se ve el cuadro 384, ya calculado, con otra disposición de agentes; "tick 384 · asentadas 0". El deslizador queda un poco a la izquierda del extremo. | 384 de 389 | `cuadro 384 de 389 calculados (en vivo) · en pausa · 8 cuadros/s` | ▶ |
| `en_vivo_c_final.png` | Tras ⏭: ensayo terminado, ruta punteada verde de 20 pasos con rodeos, "V" ámbar y "6" sobre F; "tick 760 · camino verificado · ruta 20 / óptima 8". | 760 de 760 | `cuadro 760 de 760 · en pausa · 8 cuadros/s` | ▶ |

Lo que cambia en la barra al pasar de en vivo a terminado: desaparece "calculados (en vivo)". El **título de la ventana**
conserva "· en vivo" también al final (`titulo` en `medidas_en_vivo.json`; lo arma `__main__._visor`).

- **Por qué 389 y no 380:** el script esperó el cuadro 380 y pidió la captura, que trae la ventana al frente (≈ 1 s con el
  temporizador corriendo a 8 cuadros/s) antes de fotografiar; por eso el cuadro mostrado es el 389. La captura (b) y la (d)
  parten del mismo punto: el último calculado era el 389 (en `d`, 389 es el "N" de "384 de 389").
- **En (b), "cuadro i de N" con i = N:** reproduciendo en vivo, el cuadro mostrado es siempre el último calculado (el motor va un
  tick por delante de lo que se ve, `fuentes.py`, docstring de `EnsayoEnVivo`). Solo al volver atrás con ◀ aparece i < N, como en (d).
- **Resultado del ensayo (el mismo que la repetición del caso A de `evidencia_manual_visor.md`):** motivo `verificada`,
  760 ticks, ruta verificada de 20 pasos (21 celdas) frente a una óptima de 8; contadores de mecanismos: `recluta_enviados` 73,
  `rutas_heredadas` 5, `rescates_enviados` 0 (no se disparó ningún rescate).
- **Duración medida de ⏭ en esa corrida:** 0,95 s, desde el cuadro 384 (último calculado 389) hasta el 760, es decir, calcular
  371 ticks con la ventana bloqueada. Es una sola medición, incidental; el bloqueo con 6000 ticks (12,2–13,2 s, QA; 10,9 s,
  revisor; 13,6–15,6 s en la ronda 007 de QA) está en `evidencia_en_vivo.md` y `.handoff/rondas/007-reporte_qa.md`.
- **Tiempo de reproducir de 0 a 389 a 8 cuadros/s:** 51,5 s (≈ 7,6 cuadros/s; la cifra incluye las esperas del script, no es
  una medición de velocidad: la velocidad real está en `evidencia_en_vivo.md`, B-4).

## 3. Terminal (`medidas_en_vivo.json`, claves `terminal_*`)

Órdenes lanzadas como subproceso, desde `gemelo/`, con `python -u -X utf8 -W ignore -m aco_gemelo ...`.

| Orden | Salida | Código de salida |
|---|---|---|
| `visor --config configs/default.yaml --en-vivo` | stdout: `Abriendo el visor en vivo (el ensayo se calcula mientras se mira)...`; stderr vacío | la ventana seguía abierta a los 6 s (se terminó el proceso a la fuerza; no hay código) |
| `visor --config configs/default.yaml --en-vivo --motor hilos` | stderr: `Error: --en-vivo usa el motor determinista; no se puede con --motor hilos`; stdout vacío | **2** |
| `visor --config configs/default.yaml --en-vivo --motor hilos_sincronos` | stderr: `Error: --en-vivo usa el motor determinista; no se puede con --motor hilos_sincronos`; stdout vacío | **2** |

**Diferencia con el pedido:** el mensaje de apertura exacto es el de la primera fila (con "(el ensayo se calcula mientras se
mira)"), no `Abriendo el visor en vivo...` a secas. Con la orden en vivo no aparece "Ensayo listo": el ensayo no está corrido.

**Tiempos de apertura** (citados, no re-medidos): `evidencia_manual_visor.md`, §4, actualización de la sesión 7 (3 repeticiones,
11:43 -0500, `medir_apertura.py`): en vivo, el mensaje aparece a 0,5 · 0,5 · 0,5 s de lanzar la orden y la ventana está
dibujada a 3,2 · 3,3 · 3,2 s (caso A, 2026). Esa nota advierte que la máquina no se controló.

## 4. Lo que no se pudo capturar o se comportó distinto de lo esperado

- La barra de estado del cuadro 0 dice **"cuadro 0 de 0 calculados (en vivo)"**: el "0" final es el último cuadro calculado,
  no el total del ensayo (no se conoce hasta el final). Es lo que pedía el rótulo; conviene explicarlo en el manual.
- No se capturó el momento en que el ensayo termina por sí solo mientras se reproduce (se llegó al final con ⏭). El cuadro 760
  se muestra, según el diseño, sin un paso extra; no se probó aquí en pantalla (lo cubren las pruebas `test_h2_*`).
- No se capturó la ventana bloqueada durante un ⏭ largo (6000 ticks): una captura de una ventana congelada no aporta; el dato es el tiempo.
- La escala de color en vivo es la fija `tau_max` del mundo y la de la repetición es el máximo del ensayo (B-5 de
  `evidencia_en_vivo.md`): los colores del final en vivo (c) pueden no coincidir con `default_final.png`. No se comparó
  píxel a píxel; a ojo, el fondo verde de (c) es muy claro.
- La captura (b) cae en el cuadro 389, no en el 380, por lo dicho arriba.
- Las agentes del cuadro 384 no se corresponden con las de 389 de (b): es lo esperado (son cuadros distintos), no una
  inconsistencia.

## 5. Afirmación → fuente

| Afirmación | Fuente |
|---|---|
| Textos exactos de la barra de estado de las cuatro capturas | `medidas_en_vivo.json`, `capturas[*].texto_estado_al_pedir` y `_al_terminar` (iguales en las cuatro); coinciden con el texto de los PNG leídos |
| "calculados (en vivo)" aparece solo mientras no termina | `ventana.py`, `mostrar` (`vivo = "" if self.fuente.terminado else " calculados (en vivo)"`); capturas (a), (b), (d) frente a (c) |
| Reproduciendo, i = N | `medidas_en_vivo.json` (389 de 389); `fuentes.py`, docstring de `EnsayoEnVivo` |
| Mensaje de apertura y errores, códigos 2 | `medidas_en_vivo.json`, claves `terminal_*`; `__main__.py` (`_visor`) |
| Ensayo: verificada, 760 ticks, ruta 20 / óptima 8, mecanismos | `medidas_en_vivo.json`, `resultado`; igual que el caso A de `evidencia_manual_visor.md` §1 |
| El título conserva "en vivo" al final | `medidas_en_vivo.json`, `titulo`; `__main__.py` (`_visor`, argumento `titulo`) |
| Solo se ve la ventana en los PNG | lectura de los cuatro PNG (mirada a ojo, no verificación de píxeles por programa como en `evidencia_manual_visor.md` §0) |
| 572 × 678 px y geometría 572 × 648 | `medidas_en_vivo.json`, `tamano_px` y `geometria` |
| Tiempos de apertura en vivo 0,5 s / 3,2–3,3 s | `evidencia_manual_visor.md` §4 (tabla de la sesión 7) |
| ⏭ con 6000 ticks: 12,2–13,2 s (QA), 10,9 s (revisor), 13,6–15,6 s (ronda 007) | `evidencia_en_vivo.md`; `.handoff/rondas/007-reporte_qa.md` (no re-leído por el experimentador: cifra del encargo) |
| ⏭ de 371 ticks: 0,95 s | `medidas_en_vivo.json`, `segundos_fin` (una medición) |
| Versiones y pantalla | consola de la corrida (`sys.version`, `matplotlib.__version__`, `PIL.__version__`, `TkVersion`); `medidas_en_vivo.json`, `pantalla` |
