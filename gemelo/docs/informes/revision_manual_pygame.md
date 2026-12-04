# Revisión: sección 9 del manual 07 (visor pygame) y su evidencia

Revisor (agente `revisor`), 2026-12-04, de 13:40 a 13:54 -0500 (`date`), sobre el trabajo sin commit encima de
`c238910`. La orquestadora lo guarda tal cual; al final anota qué se corrigió. No escribió nada en el repositorio:
`git status --short` dio lo mismo antes y después (8 archivos ` M` y 12 `??`). Sus scripts y capturas están en la carpeta
temporal de la sesión (`conducir2.py`, `ejercicio9.py`, `tk_vivo.py`, `minimizada.py`, `apertura_revisor.json`).

## Veredicto

| Documento | Veredicto |
|---|---|
| `07_manual_del_visor.md`, sección 9 y retoques | **NO PASA**, solo por texto (H1; los demás hallazgos son leves). Todas las cifras coinciden con sus fuentes y el ejercicio 9 se reproduce. |
| Notas de 8.2 y 8.3 y la fila nueva de 8.6 | **PASA** (H9, muy leve) |
| `evidencia_manual_pygame.md` | **NO PASA** (H1, H2 y H3) |
| `medir_apertura_pygame.py` y `apertura.json` | Datos **PASA**. Docstring **NO PASA** (H1). |
| `capturar_pygame.py`, `medidas_pygame.json` y las 5 PNG | **PASA**: se reproducen píxel a píxel (H4, leve). |

## Lo que se comprobó y pasa

**Con la ventana real**, de dos maneras:

- La orden real con mensajes Win32 (`PostMessage`: `VK_ADD`, `VK_SPACE`, `VK_ESCAPE`) y capturas con `PrintWindow`.
- `VisorPygame` dentro de un script, con el controlador `windows` y teclas enviadas como eventos de pygame.

Resultados:

- `visor --pygame`:
  - La terminal escribe `Ensayo listo: verificada, 760 ticks. Abriendo el visor...`.
  - El título es el de la tabla 9.6.
  - La ventana ocupa (395, 24)–(971, 721) dentro del área de trabajo (0, 0)–(1366, 728).
  - Esc la cierra con el código 0.
  - El área de dibujo es **idéntica píxel a píxel** a `pygame_a_cuadro0.png` al abrir, y a `pygame_c_final.png` al
    final y después del tercer +.
- `--en-vivo --pygame`: al abrir, idéntica píxel a píxel a `pygame_d_en_vivo_cuadro0.png`.
- Con mensajes Win32, el + del teclado numérico lleva de 8 a 15 y luego a 30 cuadros/s; se vio en las capturas.

**Ejercicio 9** (en el script, ventana real):

- Velocidad: 8 → 15 → 30. Un tercer + la deja en 30.
- **Medido: 25,18 s** hasta el final; la cuenta del manual da ≈ 25 s.
- Se detiene sola: `cuadro 760 de 760 · en pausa · 30 cuadros/s` y `tick 760 · camino verificado · ruta 20 / óptima 8`.
- Con la barra espaciadora vuelve a `cuadro 0 de 760 · reproduciendo`.
- Con −, baja 15, 8, 4, 2, 1 y se queda en 1.

**Las tres dudas del divulgador:**

- **(a)** Es cierto que un entorno creado antes no tiene pygame: `environment.yml` lo agrega en `30e92d2`. Con la ausencia
  de pygame simulada (`sys.modules['pygame']=None`, sin desinstalarlo), la orden termina con un traceback
  `ModuleNotFoundError` y el **código 1**, no con `Error:` ni con el código 2. Esto va en H5.
- **(b)** En el cuadro 380, las agentes están en las mismas celdas en `default_mitad.png` y en `pygame_b_mitad.png`:
  (4,1), (3,3), (4,3), (3,4), (6,5) y (7,6). Las etiquetas de la caja de la madre existen solo en Tk
  (`visual/visual.py:100-104`); `pygame_visor.py:277-281` no las dibuja. Además, pygame no dibuja el ícono de la madre
  (O3).
- **(c)** "Se detiene sola" está medido (ver ejercicio 9).

**Capturas:**

- Las 5 tienen 0 de 2436 píxeles del contorno que no sean blancos.
- `capturar_pygame.py` corrido en una copia en la carpeta temporal:
  - Las 5 PNG salen **idénticas** a las publicadas.
  - El JSON sale igual, salvo `hora` y `segundos_hasta_mitad` (que vuelve a dar 12,6).
- Entre (d) y (e), los píxeles solo cambian en las filas 78–91 (rótulo), 605–620 (marcador) y 632–644 (línea de estado):
  el mapa es idéntico.

**Notas de 8.2 y 8.3.** Visor Tk real en vivo:

- Al abrir: `to=1`, valor 0,0, `coords=(7, 13)` de 560 px, es decir, a la izquierda.
- Con límite 0: valor 1,0, `coords=(553, 13)`, a la derecha.
- Coincide con lo que dice `ventana.py:152-157`.

**Errores de la línea de comandos:**

- `--en-vivo --pygame --motor hilos` y `hilos_sincronos`: los mensajes exactos de 8.1, con el código 2.
- Límite 0 en repetición: código 2, con `--pygame` y sin él.

**Tabla 9.6.** Cada cifra revisada contra su fuente; todas coinciden:

- Velocidades de QA (008, medición 1).
- ⏭ con 6000 ticks: pygame 14,207 / 12,774 / 12,942 s (008, punto 9); Tk 13,600 / 14,757 / 15,635 s (007).
- Mínimo 99,45 % de la velocidad pedida.
- Ventana: 560 × 658 px, celda 57 px.
- Las citas de `__main__.py` (líneas 68-86, 69-70, 74, 78, 80, 82, 86) y `pygame_visor.py:24`.
- Las seis diferencias con Tk: `008-para_qa.md`, puntos 1–6; Tk no tiene atajo para Esc (`ventana.py:110-114`).

## Hallazgos

### H1 (media). "Primer cuadro dibujado" no mide eso, y el argumento de que la ventana se veía es circular

Dónde: `evidencia_manual_pygame.md:56` y `:72`; `medir_apertura_pygame.py:8-9`; manual `07_manual_del_visor.md:706` y su
fila en 9.6.

Qué pasa:

- En las seis corridas publicadas, `t_cuadro − t_ventana` da 0,10–0,11 s. Una sola lectura de pantalla (`ImageGrab` +
  `set(getdata)`) tarda 0,126 s. O sea: la **primera** lectura ya dio "dibujada", y la columna solo agrega lo que tarda
  el propio método.
- `ImageGrab` lee la pantalla, no la ventana. En la primera corrida del revisor, la ventana nueva del visor apareció
  **detrás de otra ventana** (no se describe su contenido). La zona del visor tenía entonces **75 287 colores**, así que
  `dibujada()` habría dado `True`: un falso positivo, no `None` como dice el docstring.
- Por eso, la frase "aquí lo estuvo en las seis corridas, pues se detectó contenido" no lo demuestra.
- Medición repetida (desde `gemelo/`, `medir_apertura_pygame.py --salida` hacia la carpeta temporal):
  - Repetición: ventana 2,72–2,81 s, cuadro 2,87–2,97 s.
  - En vivo: ventana 1,11–1,18 s, cuadro 1,26–1,33 s.
  - El orden se mantiene (O2).

Redacciones propuestas:

- `evidencia_manual_pygame.md:56`, encabezado de la columna: `t_cuadro, primera lectura con el mapa (s)`
- `evidencia_manual_pygame.md:72`, reemplazar la viñeta por:
  > - `t_cuadro` no distingue el mapa de otra ventana que tape la del visor: si la tapa, la zona leída también tiene más
  >   de 20 colores y `t_cuadro` sale igual (en una corrida del revisor, la ventana nueva apareció detrás de otra y esa
  >   zona tenía 75 287 colores). En las seis corridas, `t_cuadro` llegó entre 0,10 y 0,11 s después de `t_ventana`, que
  >   es lo que tarda una lectura de la pantalla: la primera lectura ya dio "dibujada". `t_cuadro` es, entonces, una
  >   cota: si la ventana estaba a la vista (no se comprobó), a esa hora el mapa ya estaba dibujado.
- `medir_apertura_pygame.py:8-9`, docstring:
  > ``ImageGrab`` lee la pantalla, no la ventana: si otra ventana tapa la del visor, lee esa otra y ``t_cuadro`` sale
  > igual (falso positivo). Solo da ``None`` si en 30 s nunca hay más de 20 colores.
- Manual, línea 706: cambiar el encabezado `Primer cuadro dibujado` por `Primera lectura con el mapa`, y agregar después
  de la tabla, antes de "La repetición tarda más…":
  > La segunda columna llega siempre unos 0,1 s después de la primera: es lo que tarda el script en leer la pantalla una
  > vez, no lo que tarda el visor en dibujar. Solo dice que a esa hora el mapa ya estaba.
- Manual, fila 9.6 "Apertura: …": cambiar "y primer cuadro" por "y primera lectura con el mapa".

### H2 (leve). Frase que se contradice

Dónde: `evidencia_manual_pygame.md:43-44`. Dice "el rótulo y el mapa son idénticos; solo cambian el rótulo…".

Redacción:

> - En el cuadro 0 de (d) y (e) el mapa es idéntico (píxel a píxel, solo difieren las filas del rótulo, del marcador y de
>   la línea de estado). Cambian el rótulo ("se agotó el límite" en e), la línea de estado ("calculados (en vivo)" en d)
>   y la posición del marcador (izquierda en d, derecha en e).

### H3 (leve). La regla de `fraccion` está incompleta

Dónde: `evidencia_manual_pygame.md:84`. Dice "1,0 si completo", pero con más de un cuadro y el ensayo completo la
fracción es índice ÷ último (`reproductor.py:48-50`).

Redacción:

> `reproductor.fraccion` (con `ultimo == 0`: 0,0 si no `completo`, 1,0 si `completo`; si no, índice ÷ último)

### H4 (leve). Duración del script de capturas

Dónde: `capturar_pygame.py:3` dice "tarda ~25 s". Medido: 16,5 s de pared; la evidencia dice ≈ 15 s.

Redacción:

> tarda ≈ 15 s: reproduce de verdad a 30 cuadros/s hasta la mitad, unos 12,6 s

### H5 (leve). "Ya trae" frente a "puede no tenerlo", y lo que se ve si falta pygame

Dónde: manual, líneas 32 y 700-701.

Redacciones:

- Línea 32:
  > El visor pygame de la sección 9 usa pygame, que el archivo del entorno del proyecto incluye desde la ronda 008 (si tu
  > entorno es anterior, mira la sección 9.1).
- Líneas 700-701:
  > Si tu entorno se creó antes, puede no tenerlo: entonces `--pygame` se detiene con un error `ModuleNotFoundError` y el
  > código 1 (comprobado por el revisor ocultando pygame, sin desinstalarlo). Cómo poner el entorno al día no se probó
  > para este manual.

### H6 (leve, de dibujo). En pygame la "i" se ve sin punto

Dónde: manual, línea 750. En las 5 PNG y en la ventana real (la captura de la ventana es idéntica a la PNG) se lee
«tlck», «plsta de balle», «reproduclendo», «verlflcado», «límlte», «óptlma» (`Font(None, …)`). El manual cita el texto
lógico, así que quien compare puede pensar que hay un error. Arreglar el código lo decide la orquestadora.

Redacción para el manual, al final del párrafo de la línea 750:

> Con la letra que usa pygame a ese tamaño, la «i» se ve sin punto, casi como una «l» («tlck», «plsta de balle»); el
> texto es el mismo que en el visor Tk.

### H7 (leve). Límite 0 en repetición: la terminal también anuncia el visor

Dónde: manual, línea 852. Medido con una configuración `limite: 0` en la carpeta temporal: con y sin `--pygame` se
escribe `Ensayo listo: limite, 0 ticks. Abriendo el visor...`, luego el error, y el código es 2.

Redacción:

> La orden escribe `Ensayo listo: limite, 0 ticks. Abriendo el visor...`, pero no abre ninguna ventana: sigue el error
> `No hay ticks registrados que dibujar: el ensayo no se corrió con 'registrar' o su límite es 0` y termina con el
> código 2, igual que el visor Tk.

### H8 (leve). El ejercicio no dice cómo llegar al cuadro 380 en pygame

Dónde: manual, línea 877. Pygame no tiene selector de cuadro, y la barra mide 516 px para 760 cuadros (≈ 1,5 cuadros por
píxel).

Redacción:

> …lleva los dos al cuadro 380 (en el visor pygame, un clic cerca de la mitad de la barra y luego ← o → hasta que la
> línea diga `cuadro 380 de 760`) y compáralos.

### H9 (muy leve). Fecha de la captura de 8.3, fila de 8.6

Dónde: manual, línea 663. Cita la hora de redacción de la evidencia (15:05) como si fuera la fecha de las capturas. Una
fuente más firme es el commit.

Redacción: reemplazar "fecha de las capturas en `evidencia_manual_en_vivo.md` (2026-12-03 15:05)" por:

> la captura entró en el commit `6ea8c5d` (2026-12-03 15:26), anterior al de P-7 (`c238910`); `evidencia_manual_en_vivo.md`
> se redactó a las 15:05

### Observaciones (opcionales, no bloquean)

- **O1.** "Centrada a lo ancho" (líneas 714, 895, 914) es cierto, pero se queda corto. El área de dibujo,
  (403, 55)–(963, 713), tiene su centro en (683, 384), el centro de la pantalla de 1366 × 768. Se podría decir
  "centrada en la pantalla".
- **O2.** Las cifras de apertura no se repiten exactamente: en la corrida del revisor salieron entre un 16 y un 31 % más
  altas (ver H1). El manual ya avisa que no se controló qué más corría en la máquina.
- **O3.** A la caja de la madre en pygame también le falta el ícono que tiene en Tk.

## Lo que no se pudo comprobar

- **Teclado y ratón en manos de una persona.** Se usaron mensajes Win32 y eventos de pygame. No se probó con el ratón.
- **El recorrido completo en vivo con la orden real.** Algo externo minimizó la ventana dos veces y no se determinó la
  causa; puede haber sido actividad en el equipo. Se dejó ahí y se cerró con `WM_CLOSE`. Una prueba aparte, en un
  script, muestra que minimizada sigue reproduciendo: 91 cuadros en 3 s, igual que visible.
- **No se volvió a medir** ⏭ con 6000 ticks ni las velocidades de QA.
- **No se corrieron las pruebas.** `git diff` solo toca documentos; no hay cambios de código desde `c238910`.
- **Otras pantallas, escalas o sistemas operativos.**

---

## Corrección de la orquestadora (2026-12-04 13:57 -0500), sin otra pasada del revisor

- H1 a H8: aplicadas con la redacción del revisor tal cual, en `evidencia_manual_pygame.md`, `medir_apertura_pygame.py`,
  `capturar_pygame.py` y el manual 07 (encabezado de la tabla, párrafo nuevo tras ella y fila de 9.6).
- H9: aplicada; se quitó además el resto de la frase ("frente a `revision_p7.md` (23:24–23:34)"), que la redacción
  nueva ya cubre al ordenar los commits.
- H6: solo se documenta en el manual. Cambiar la letra del visor pygame es código y pediría otra ronda de QA: queda
  anotado como observación (O de dibujo), igual que O1 y O3.
- O1, O2 y O3: no se aplicaron (opcionales).
