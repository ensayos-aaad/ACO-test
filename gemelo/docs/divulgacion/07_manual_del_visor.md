# Manual del visor

*Una guía para quien nunca ha visto el proyecto: cómo abrir la ventana que muestra a la colonia, qué mirar en ella y
unos ejercicios para practicar. La historia de cómo se hizo está en [«Mirar la colonia»](06_mirar_la_colonia.md).*

Antes de empezar, una advertencia honesta. Todo lo que este manual dice que "verás" se midió en **una sola máquina**:
Windows 10 Pro, pantalla de 1366 × 768 píxeles, Python 3.12.7. Las capturas son pantallazos reales de esa ventana. En otra
pantalla, otra escala u otro sistema operativo, algo puede verse distinto (sección 6).

## 1. Qué es el visor y qué necesita

Seis agentes salen de un nido y buscan una meta en una cuadrícula, dejando feromona como las hormigas. Arriba, una
"madre" recibe sus noticias, como una colmena recibe la danza de sus exploradoras. Todo eso pasa en el **gemelo**, una
copia en software del sistema que algún día correrá en microcontroladores ESP32 y una Raspberry Pi.

El **visor de repetición** es una ventana para mirar un ensayo de ese gemelo. Primero corre el ensayo entero, en
segundos. Después te deja recorrerlo **cuadro a cuadro**: hacia adelante, hacia atrás, saltando a cualquier momento o
reproduciéndolo como una película. Si quieres ver el ensayo mientras se calcula, sin esperar a que termine, el mismo
visor tiene un **modo en vivo**, que se abre con `--en-vivo` (sección 8).

Un **tick** es un paso del reloj del gemelo: el turno en que las agentes deciden y actúan. El **cuadro** *t* muestra el
mundo al empezar el tick *t*. El cuadro 0 es el inicio y el último es el estado final.

Necesitas:

- El entorno de programas del proyecto, llamado `aco-gemelo`. Cómo crearlo está en la
  [guía de reproducción](../../REPRODUCIR.md), secciones 2.1 y 2.2.
- Estar en la carpeta `gemelo/` del repositorio, con el entorno activado.
- Una pantalla. El visor no necesita librerías nuevas (Tkinter viene con Python) y no cambia ningún archivo del repositorio.

## 2. Abrirlo

Desde la carpeta `gemelo/`:

```
python -X utf8 -m aco_gemelo visor --config configs/default.yaml
```

`--config` dice qué ensayo correr; `configs/default.yaml` es la configuración por defecto: el mundo en forma de L del
plano de ensayo, semilla 2026, 6 agentes y la madre en modo "pista de baile". El `-X utf8` evita que la consola de Windows
falle con los acentos.

Durante unos segundos **no pasa nada en pantalla**: el gemelo está corriendo el ensayo. Luego la terminal escribe:

```
Ensayo listo: verificada, 760 ticks. Abriendo el visor...
```

Ese mensaje avisa de que la ventana viene en camino. ¿Cuánto tarda? En la máquina de prueba, con esta configuración, el
mensaje apareció entre 1,9 y 2,4 segundos después de dar la orden, y la ventana quedó dibujada entre 4,6 y 5,1 segundos
(3 repeticiones). Con las otras configuraciones de este manual, la ventana tardó entre 3,6 y 5,6 segundos. Cuenta con
**unos 4 a 6 segundos**. (Medido el 2026-12-03 con `gemelo/docs/informes/medir_apertura.py`. La primera versión de este
manual decía "entre unos 6 y 15 segundos". Desde entonces, el gemelo dejó de cargar al arrancar una biblioteca de
estadística que el visor no usa, lo que acorta el arranque (F-037); cuánto de la diferencia se debe a eso y cuánto al
estado de la máquina no se midió.)

La ventana abre así:

- El título dice `Gemelo ACO · default.yaml · semilla 2026 · madre: pista_de_baile`.
- Está en el **cuadro 0**, **en pausa**, con la velocidad en **8 cuadros por segundo**. La línea de abajo lo dice:
  `cuadro 0 de 760 · en pausa · 8 cuadros/s`. "De 760" es el número del último cuadro; como se empieza en 0, son 761.
- En la pantalla de 768 píxeles de alto, la ventana se abrió en la esquina superior izquierda, con 572 × 648 píxeles.

Para terminar, cierra la ventana. El comando acaba y la terminal queda libre.

## 3. Un recorrido guiado

Con la ventana recién abierta, sigue estos pasos.

### Paso 1. El punto de partida (cuadro 0)

No toques nada todavía.

![Cuadro 0 del ensayo por defecto: el mundo en L, las seis agentes juntas en el inicio I con la etiqueta 6, el mapa en blanco y la línea de estado «cuadro 0 de 760 · en pausa · 8 cuadros/s»](imagenes/visor/default_cuadro0.png)

Verás:

- Arriba del mapa, el rótulo `tick 0 · asentadas 0`.
- Las seis agentes apiladas en el inicio, el círculo rojo con la **I**. Como comparten celda, se dibujan como una sola
  pastilla verde con el número **6**.
- El mapa en blanco: todavía nadie ha dejado feromona.
- La meta, el círculo morado con la **F**, abajo a la izquierda. Los obstáculos forman la L.

### Paso 2. A mitad del ensayo (cuadro 380)

Arrastra el deslizador (la barra horizontal de abajo) hasta la mitad. Luego afina con las flechas **←** y **→** del
teclado hasta que la línea de estado diga `cuadro 380 de 760`.

Otra manera: pulsa la **barra espaciadora** para reproducir y otra vez para pausar. A 8 cuadros por segundo, el ensayo
completo dura unos 95 segundos (es una cuenta, 760 ÷ 8; no se cronometró).

![Cuadro 380: seis agentes repartidas por el mapa, feromona verde clara en casi todas las celdas y el rótulo «tick 380 · asentadas 0»](imagenes/visor/default_mitad.png)

Verás el rótulo `tick 380 · asentadas 0`. Las agentes están repartidas, yendo y viniendo, y casi todo el mapa tiene un
verde claro: es la feromona que han dejado. Ninguna se ha quedado todavía en la meta.

### Paso 3. La colonia se asienta (cuadro 739)

Pulsa la tecla **Fin** (o el quinto botón) para ir al último cuadro. Después pulsa **←** 21 veces, hasta el cuadro 739.

![Cuadro 739: las seis agentes juntas en la meta F con la etiqueta 6 y el rótulo «tick 739 · asentadas 6»](imagenes/visor/default_asentadas.png)

Verás `tick 739 · asentadas 6`: las seis agentes ya terminaron sus viajes y se quedaron en la meta. Cada una fue y volvió
varias veces dejando feromona antes de asentarse. Pulsa **←** una vez más: en el cuadro 738 la sexta todavía no llega.

### Paso 4. La verificadora en camino (cuadro 749)

Ahora pulsa **→** once veces, hasta el cuadro 749.

![Cuadro 749: la verificadora, una pastilla ámbar con la letra V, va por la parte de arriba del mapa; las seis agentes siguen en F](imagenes/visor/default_verificando.png)

En el cuadro 740 apareció una agente nueva, la **verificadora**: la pastilla de borde ámbar con la letra **V**. Su trabajo
es llegar a la meta siguiendo solo el rastro de feromona, sin explorar. Si llega, la colonia dejó un camino que otra
puede seguir. En el 749 va por la parte de arriba del mapa.

### Paso 5. El final (cuadro 760)

Pulsa **Fin**.

![Cuadro 760: una línea verde punteada une I con F dando un rodeo por arriba; la V y el 6 están sobre F; el rótulo dice «tick 760 · camino verificado · ruta 20 / óptima 8»](imagenes/visor/default_final.png)

El rótulo cambia: `tick 760 · camino verificado · ruta 20 / óptima 8`. La línea verde punteada es el camino que siguió la
verificadora: 20 movimientos, cuando el más corto posible mide 8. Da un rodeo por la derecha del mapa y sube hasta la
fila de arriba antes de bajar a la meta. Esa línea solo se dibuja en el último cuadro.

Que la ruta mida 2,5 veces la óptima no es un error del visor. Es lo que dio este ensayo, y un solo ensayo no dice qué
tan bien funciona la colonia ni la madre.

## 4. Los controles

![La barra de controles: cinco botones pequeños, el selector de velocidad con el valor 8, el deslizador a la mitad y la línea «cuadro 380 de 760 · en pausa · 8 cuadros/s»](imagenes/visor/barra_de_controles.png)

En Windows 10 los dibujos de los botones se ven como símbolos pequeños dentro de recuadros. Por eso aquí se describen por
su posición, de izquierda a derecha:

| Botón | Qué hace | Tecla |
|---|---|---|
| 1.º | Ir al inicio (cuadro 0) | **Inicio** |
| 2.º | Un cuadro atrás | **←** |
| 3.º | Reproducir o pausar (su dibujo cambia entre "reproducir" y "pausa") | **barra espaciadora** |
| 4.º | Un cuadro adelante | **→** |
| 5.º | Ir al final | **Fin** |

A la derecha de los botones, **"velocidad (cuadros/s):"** y un selector con cuatro valores: **1, 2, 4 u 8** cuadros por
segundo. Empieza en 8. Las teclas **+** y **−** (también las del teclado numérico) suben o bajan un paso; en los extremos
no cambia.

Debajo está el **deslizador**: arrástralo para ir a cualquier cuadro. Moverlo pone la reproducción en pausa.

La última línea es el **estado**: `cuadro i de N · en pausa` (o `reproduciendo`) `· V cuadros/s`. En el modo en vivo,
mientras el ensayo no termina, dice `cuadro i de N calculados (en vivo)` (sección 8.2).

Detalles que conviene saber, leídos en el código:

- Si reproduces estando en el último cuadro, empieza otra vez desde el 0 (en vivo, solo cuando el ensayo ya terminó;
  antes, sigue calculando: sección 8.2).
- Al llegar al último cuadro, por cualquier camino, la reproducción se detiene (en vivo, solo al último cuadro del
  ensayo, no al último calculado).
- Los botones y el deslizador no se quedan con el teclado: después de usarlos, las teclas siguen funcionando. Después de
  elegir una velocidad en el selector, el teclado vuelve a la ventana.
- Entre cuadro y cuadro hay 1000, 500, 250 o 125 milisegundos, según la velocidad. En la máquina de desarrollo, la
  velocidad real medida fue de 0,99, 1,99, 3,96 y 7,87 cuadros por segundo para 1, 2, 4 y 8 pedidos. Para este manual
  no se volvió a medir.

## 5. Cómo leer el dibujo

| Lo que ves | Qué es |
|---|---|
| La cuadrícula con borde oscuro | El mundo. Cada cuadro pequeño es una celda. La fila de arriba es la fila 0 |
| Celdas gris oscuro con rayas diagonales | Obstáculos: nadie pasa por ahí |
| Círculo rojo con **I** | El inicio, el nido |
| Círculo morado con **F** | La meta, la fuente de alimento |
| Pastilla blanca con borde verde y tres puntos | Una agente. Si hay varias en la misma celda, una sola pastilla con su número (por ejemplo, **6**) |
| Pastilla con borde ámbar y la letra **V** | La verificadora. Aparece cuando la colonia ya se asentó |
| Fondo de las celdas, de blanco a verde | La feromona de esa celda: cuanto más verde, más feromona |
| Línea verde punteada gruesa | El camino de la verificadora. Solo en el último cuadro y solo si llegó |
| Caja azul "Madre · control central" | La madre y su modo (por ejemplo, "modo: pista de baile"), con dos líneas punteadas, "actualiza cada Δt" y "observa la colonia" |
| Leyenda bajo el mapa | obstáculo, inicio (I), meta (F), agente, verificadora, feromona |
| Rótulo sobre el mapa | `tick T · asentadas K`: el tick y cuántas agentes ya se quedaron en la meta |
| Rótulo del último cuadro | `tick T`, cómo terminó y las rutas: "camino verificado · ruta L / óptima O"; si no verificó, solo "· óptima O" |
| Línea de estado, debajo de los controles | El cuadro, si reproduce o está en pausa, y la velocidad |
| Título de la ventana | El archivo de configuración, la semilla y el modo de la madre; en vivo, además, `· en vivo` |

Algunas cosas que se prestan a confusión:

- **La escala del verde es fija para todo el ensayo.** En la repetición, el verde más intenso corresponde a la feromona
  más alta que hubo en cualquier momento de ese ensayo (en vivo es otra, sección 8.2). Por eso, en el ensayo por defecto, el mapa del final se ve más claro que el de la
  mitad. La configuración tiene evaporación (`rho` = 0,01), que es una explicación probable; no se midió por separado.
- **La caja de la madre no cambia de un cuadro a otro.** Dice en qué modo está la madre, no lo que la madre sabe.
- **Sin madre no hay caja.** Si el modo es `ausente`, la caja no se dibuja y el mapa queda más grande.
- Además del final "camino verificado", el rótulo puede decir "la verificadora falló", "se agotó el límite" o "abortado:
  ninguna agente puede seguir".

## 6. Si algo no se ve así

**La pantalla es pequeña.** Si la ventana no cabe a lo alto, se achica sola y el dibujo se ve más pequeño. Puedes
cambiarle el tamaño o maximizarla; no se deja achicar por debajo de **380 × 290 píxeles**, para que los controles sigan a
la vista. Al cambiar el tamaño, el dibujo sigue siendo correcto: QA (el control de calidad externo del proyecto) lo midió
en 32 combinaciones de ensayo y tamaño, incluida la ventana maximizada, sin un solo píxel de diferencia con un dibujo
completo del mismo tamaño. Para este manual no se probó a mano maximizarla ni achicarla.

**Tarda en abrir.** Es normal que pasen varios segundos sin nada en pantalla: primero se corre el ensayo. El mensaje
"Ensayo listo…" avisa de que la ventana viene. En la máquina de prueba, entre 3,6 y 5,6 segundos en total (medido el
2026-12-03; antes de F-037, entre 6 y 14,4). En el modo en vivo no aparece "Ensayo listo…" y la ventana tarda menos
(sección 8.1).

**El teclado no responde.** Las teclas van a la ventana que tiene el foco. Prueba haciendo clic sobre el dibujo (es lo
habitual en Windows; no se midió para este manual). Si dejaste abierta la lista del selector de velocidad, elige un valor
o ciérrala: en la revisión de la ronda 004, con esa lista abierta los atajos no respondían, que es lo normal en ese tipo
de selector. Ojo: las teclas se leyeron en el código y QA las probó con eventos generados por
programa; nadie las ha pulsado todavía en una prueba registrada con un teclado real.

**Faltan los acentos o sale un error de codificación.** Repite el comando con `-X utf8`, como está arriba.

**Aparece una línea que empieza por `Error:`.** Por el código, así avisa el gemelo de una configuración que no existe o
que no es válida. Revisa la ruta que diste en `--config`. En el modo en vivo también aparece si se pide `--motor hilos`
o `hilos_sincronos` (sección 8.1).

**El resultado cambia de una vez a otra.** El gemelo tiene varios *motores*, maneras de ejecutar a las agentes. El de
por defecto da siempre lo mismo con la misma semilla, y también `--motor hilos_sincronos` (medido con las semillas 2026 y
7: los mismos ticks, el mismo asentamiento y la misma ruta). Pero `--motor hilos` **no es repetible cuando hay madre**:
dos ejecuciones con la semilla 2026 dieron 758 ticks y "camino verificado" con ruta 33 en una, y 805 ticks con la
verificadora fallida en la otra. Son solo dos: bastan para ver que cambia, no para decir cuánto. Si quieres comparar con este manual, no uses `--motor hilos`.

**Lo que nadie ha probado:**

- Otra resolución de pantalla (solo 1366 × 768).
- Una escala de pantalla distinta del 100 % (la ampliación que el sistema aplica al texto y las ventanas).
- Otro sistema operativo, como Linux o macOS.
- Los modos de la madre `rescate` y `difusion` en el visor (no se capturaron).
- La reproducción en movimiento: las capturas son cuadros quietos.

## 7. Sesión de práctica

Cada ejercicio trae el comando, una pregunta y la respuesta medida, escondida hasta que la abras. Todos se corren desde
`gemelo/`, con el motor por defecto: el resultado es el mismo cada vez. El ejercicio 8, del modo en vivo, está en la
sección 8.5.

### Ejercicio 1. Otra semilla

La **semilla** es el número que fija todo el azar del ensayo. Cambiarla es como repetir el experimento con otras
hormigas.

```
python -X utf8 -m aco_gemelo visor --config configs/default.yaml --semilla 7
```

**Pregunta:** ¿es el mismo mundo? ¿Dónde quedan el inicio y la meta? ¿Cuántos ticks dura y qué ruta encuentra la
verificadora?

<details><summary>Ver la respuesta</summary>

La terminal dice `Ensayo listo: verificada, 309 ticks. Abriendo el visor...`.

Los obstáculos en L son los mismos, pero el inicio y la meta cambian de lugar: **I** en la columna 6, fila 2, y **F** en
la columna 2, fila 1 (contando desde 0, la fila 0 arriba). Con la semilla 2026 estaban en (4, 4) y (0, 6).

El ensayo dura **309 ticks** y termina con `camino verificado · ruta 12 / óptima 4`. La ruta mide 3 veces la óptima; con
la semilla 2026 era 2,5 veces.

![Final con la semilla 7: inicio a la derecha, meta arriba a la izquierda, ruta punteada que da vueltas cerca del inicio; rótulo «tick 309 · camino verificado · ruta 12 / óptima 4»](imagenes/visor/default_semilla7_final.png)

</details>

### Ejercicio 2. ¿Cuándo se asienta la colonia?

Con la misma orden del ejercicio 1 (semilla 7):

**Pregunta:** ¿en qué cuadro aparece por primera vez `asentadas 6`? ¿Y en cuál aparece la verificadora?

Pista: pulsa **Fin** y retrocede con **←** mirando el rótulo.

<details><summary>Ver la respuesta</summary>

En el **cuadro 296** (`tick 296 · asentadas 6`). La verificadora aparece en el cuadro siguiente, el 297.

![Cuadro 296 con la semilla 7: las seis agentes en la meta y el rótulo «tick 296 · asentadas 6»](imagenes/visor/default_semilla7_asentadas.png)

Para ir más lejos, con el ensayo por defecto (sin `--semilla`): las agentes se van asentando de a una en los cuadros
**591, 592, 627, 637, 694 y 739**. Es el primer cuadro en que el rótulo dice `asentadas 1`, `2`, … `6`.

</details>

### Ejercicio 3. Un mundo al azar

```
python -X utf8 -m aco_gemelo visor --config configs/aleatorio.yaml
```

**Pregunta:** ¿cómo es este mundo? ¿Encontró la verificadora el camino más corto?

<details><summary>Ver la respuesta</summary>

La terminal dice `Ensayo listo: verificada, 221 ticks. Abriendo el visor...`.

Es una cuadrícula de 8 × 8 con 13 obstáculos repartidos al azar. La colonia se asienta en el cuadro 216. La verificadora
llega por una ruta de **4 movimientos, igual a la óptima**: `ruta 4 / óptima 4`.

![Final del mundo aleatorio: obstáculos dispersos, una columna de celdas verde intenso entre I y F y una ruta punteada casi recta de 4 pasos; rótulo «tick 221 · camino verificado · ruta 4 / óptima 4»](imagenes/visor/aleatorio_final.png)

</details>

### Ejercicio 4. Cuando la verificadora falla

```
python -X utf8 -m aco_gemelo visor --config configs/aleatorio.yaml --semilla 3
```

**Pregunta:** ¿cómo termina este ensayo? ¿Qué falta en el último cuadro?

<details><summary>Ver la respuesta</summary>

La terminal dice `Ensayo listo: verificadora_fallo, 440 ticks. Abriendo el visor...`.

Las seis agentes se asientan en el cuadro 431, pero la verificadora no llega. El último cuadro dice
`tick 440 · la verificadora falló · óptima 6`. **No hay línea punteada**, y la **V** queda lejos de la meta.

![Final con la semilla 3 en el mundo aleatorio: las seis agentes en F, la V lejos, cerca del inicio, sin ruta punteada; rótulo «tick 440 · la verificadora falló · óptima 6»](imagenes/visor/aleatorio_semilla3_final.png)

</details>

### Ejercicio 5. El puente doble

Es el experimento clásico de las hormigas: dos caminos entre el nido y la comida, uno corto y otro largo.

```
python -X utf8 -m aco_gemelo visor --config configs/puente_doble.yaml
```

**Pregunta:** ¿por qué no aparece la caja de la madre? ¿Por qué rama fue la verificadora?

<details><summary>Ver la respuesta</summary>

La terminal dice `Ensayo listo: verificada, 539 ticks. Abriendo el visor...`.

No hay caja porque esta configuración fija la madre en modo `ausente`: el puente doble se usa para comparar la regla de
la feromona con los notebooks de referencia, sin madre. El mundo es de 3 × 5. La colonia se asienta en el cuadro 534 y la
verificadora llega por `ruta 4 / óptima 4`: la rama corta, por abajo, que además se ve más verde.

![Final del puente doble: mundo de 3 por 5 con una columna de obstáculos en el centro, la fila de abajo verde intenso y la ruta punteada por abajo; rótulo «tick 539 · camino verificado · ruta 4 / óptima 4»](imagenes/visor/puente_doble_final.png)

Cuidado con generalizar. En la comparación con la referencia, con este mismo archivo y 100 semillas (0 a 99), el 80 % o
más de las agentes (5 o 6 de las 6) terminó con su ruta por la rama corta en el 48 % de los ensayos, frente al 75 % del
notebook de referencia. Ese criterio, C3, da **NO PASA**.

</details>

### Ejercicio 6. Sin madre

Una copia de la configuración por defecto con la madre en modo `ausente` está en la carpeta de las imágenes de este
manual:

```
python -X utf8 -m aco_gemelo visor --config docs/divulgacion/imagenes/visor/default_sin_madre.yaml
```

**Pregunta:** es el mismo mundo y la misma semilla que en el recorrido guiado. ¿Qué cambia en la ventana y en el
resultado?

<details><summary>Ver la respuesta</summary>

La terminal dice `Ensayo listo: verificada, 619 ticks. Abriendo el visor...`.

En la ventana: no hay caja de la madre y el mapa se ve más grande. El título termina en `madre: ausente`.

En el resultado: 619 ticks en vez de 760, colonia asentada en el cuadro 603 en vez del 739, y ruta de 15 en vez de 20 (la
óptima sigue siendo 8). Sin madre no hubo reclutamiento: 0 mensajes `RECLUTA`; con madre, el ensayo por defecto envió 73.

![Final sin madre: sin caja azul, mapa más grande, ruta punteada de 15 pasos en zigzag por la parte de abajo; rótulo «tick 619 · camino verificado · ruta 15 / óptima 8»](imagenes/visor/default_sin_madre_final.png)

**Esto no demuestra que la madre estorbe.** Es un solo par de ensayos. En los experimentos del proyecto, con 30 semillas
por condición, ninguna diferencia en la tasa de verificación resultó significativa después de corregir por
comparaciones múltiples, y la madre tampoco redujo la varianza del tiempo (F-018, F-022). Con otras semillas el par
sale distinto: en el experimento de los modos (mismo mundo L, semillas 0 a 29), la colonia con madre se asentó antes que
sin madre en 20 de los 30 pares, y sin madre antes en 10.

</details>

### Ejercicio 7. Comparar dos rutas

Abre el ensayo por defecto y el del ejercicio 6, cada uno en su propia terminal (cada orden ocupa la terminal hasta que
cierres su ventana). Las dos ventanas se abren en la esquina superior izquierda, una encima de la otra: arrastra una a
la derecha. Ve al último cuadro de cada una (**Fin**).

**Pregunta:** ¿por dónde va cada ruta? ¿Alguna es la más corta?

<details><summary>Ver la respuesta</summary>

Con madre, la ruta mide 20: sube hasta la fila de arriba y da un rodeo antes de bajar a la meta. Sin madre mide 15: sale
a la derecha, baja por ese costado y vuelve a la meta en zigzag por las filas de abajo. **Ninguna es la óptima de 8.**

![Final del ensayo por defecto, con madre: la ruta de 20 pasos con un rodeo por arriba](imagenes/visor/default_final.png)

![Final del ensayo sin madre: la ruta de 15 pasos en zigzag por abajo](imagenes/visor/default_sin_madre_final.png)

</details>

### Para explorar por tu cuenta

Estas preguntas **no tienen respuesta en este manual**: nadie las comprobó en el visor. Para las semillas 0 a 29 del
mundo L y los cuatro modos de la madre hay datos del experimento de los modos (`gemelo/experimentos/datos/modos/`,
columnas `ticks_asentadas`, `largo_verificado` y `largo_optimo`), con los que puedes comparar lo que veas.

- **Otras semillas.** Prueba `--semilla 1`, `2`, `3`… con `configs/default.yaml`. ¿Cuántas veces la ruta sale igual a la
  óptima? ¿Cambian de lugar el inicio y la meta en todas?
- **El puente doble con otras semillas.** ¿Cuántas veces va la verificadora por la rama corta? Compáralo con el 48 % del
  ejercicio 5, sabiendo que esa cifra mide otra cosa (la ruta final de las seis agentes, no la de la verificadora).
- **Otros modos de la madre.** Copia `configs/default.yaml` a un archivo nuevo fuera de `configs/` y cambia `modo:` por
  `rescate` o `difusion` (la clave está en la sección `madre:`). ¿Cambia la caja de la madre? ¿Cambia el resultado? Para
  este manual solo se capturó el modo pista de baile.

## 8. Modo en vivo

Hay dos maneras de mirar un hormiguero. Una es ver la grabación de un día entero: puedes adelantarla, volver atrás o
saltar al final, porque todo ya pasó. La otra es acercarse al vidrio de un hormiguero de cristal mientras las hormigas
caminan: lo que ves está ocurriendo ahora, y nadie puede mostrarte lo que todavía no hicieron.

Las secciones anteriores describen la grabación: el visor corre el ensayo entero y después te lo deja recorrer. El
**modo en vivo** es el vidrio: el gemelo calcula el ensayo tick a tick mientras lo miras, sin esperar a que termine. La
ventana, los botones y el dibujo son los mismos; cambia de dónde salen los cuadros. Este modo pasó la revisión de QA, el
control de calidad externo del proyecto: veredicto PASA en las rondas 006 y 007.

### 8.1 Abrirlo

Desde la carpeta `gemelo/`, la misma orden de la sección 2 con `--en-vivo` al final:

```
python -X utf8 -m aco_gemelo visor --config configs/default.yaml --en-vivo
```

La terminal escribe:

```
Abriendo el visor en vivo (el ensayo se calcula mientras se mira)...
```

Aquí **no aparece** "Ensayo listo…": el ensayo todavía no se ha corrido; se irá calculando en la ventana.

¿Cuánto tarda? En la máquina de prueba, con esta configuración, el mensaje apareció a 0,5 segundos de dar la orden en las
3 repeticiones, y la ventana quedó dibujada a 3,2, 3,3 y 3,2 segundos. La misma configuración en repetición, medida el
mismo día con el mismo método, tardó entre 4,6 y 5,1 segundos. Esas cifras se midieron antes del cambio del tick por
delante (sección 8.2); el revisor midió de nuevo con el código actual, a las 15:15 -0500 del 2026-12-03: la ventana en
vivo, a 2,9 · 2,9 · 3,1 s, y en repetición, a 4,3 · 4,3 · 4,2 s. En vivo no hace falta correr el ensayo entero antes de
abrir; cuánto de la diferencia se debe a eso no se midió por separado, y el estado de la máquina no se controló.

**Solo funciona con el motor por defecto**, el determinista (si no escribes `--motor`, es el que se usa). Con los otros
dos, la orden no abre la ventana y escribe un error:

```
Error: --en-vivo usa el motor determinista; no se puede con --motor hilos
```

o, con `--motor hilos_sincronos`:

```
Error: --en-vivo usa el motor determinista; no se puede con --motor hilos_sincronos
```

En los dos casos el programa termina con el **código 2**: el número con que un programa le avisa al sistema que acabó
con un error (un script que lo llame puede leerlo).

Para terminar, cierra la ventana, como en la repetición. Cerrarla detiene el temporizador que va pidiendo los ticks
(lo comprueban las pruebas del gemelo).

### 8.2 Qué cambia frente a la repetición

**El título avisa.** Termina en `· en vivo`:
`Gemelo ACO · default.yaml · semilla 2026 · madre: pista_de_baile · en vivo`.

**La línea de estado cuenta lo calculado, no el total.** Dice `cuadro i de N calculados (en vivo)`. Aquí *N* no es el
último cuadro del ensayo, como en la repetición: es el último que el visor puede mostrarte hasta ahora (por dentro, el
gemelo ya tiene calculado uno más, que mostrará en el paso siguiente). El total no se conoce hasta que el ensayo termina.
Por eso, recién abierta, la ventana dice `cuadro 0 de 0 calculados (en vivo)`, y el deslizador aparece en el extremo
derecho: su recorrido va de 0 a 0.

**Reproduciendo desde el borde, el cuadro que ves es el último disponible.** La línea dice, por ejemplo, `cuadro 389 de 389
calculados`. Cada paso de la reproducción muestra el cuadro que el gemelo ya tenía listo y le pide el tick siguiente, como
quien mira por el vidrio.

**Volver atrás no calcula nada.** El segundo botón (tecla **←**), el primero (tecla **Inicio**) y el deslizador te
llevan a cuadros que ya están calculados, sin pedir ninguno nuevo. Entonces *i* queda por debajo de *N*:
`cuadro 384 de 389 calculados`. Si avanzas otra vez con **→**, recorres primero lo ya calculado; solo al llegar al borde
cada pulsación calcula un tick más. Y si vuelves a reproducir, la reproducción pasa por lo ya calculado y sigue
calculando: no se detiene en el borde mientras el ensayo no haya terminado.

**El último botón calcula todo lo que falta.** El quinto botón (tecla **Fin**) no salta a un final que ya existe: le
pide al gemelo que calcule, de una vez, todos los ticks que faltan hasta que el ensayo termine. Mientras lo hace, la
ventana no responde (sección 8.4).

**Al terminar, la línea de estado pierde "(en vivo)".** En el ensayo por defecto queda
`cuadro 760 de 760 · en pausa · 8 cuadros/s`, igual que en la repetición. El **título**, en cambio, conserva
`· en vivo` hasta que cierres la ventana.

**Los colores pueden no coincidir con la repetición, aunque los datos sí.** En la repetición, el verde más intenso
corresponde a la feromona más alta de todo el ensayo (sección 5). En vivo ese máximo no se conoce hasta el final, así que
la escala es fija: `tau_max`, el tope de feromona que puede tener una celda (1,0 en `configs/default.yaml`). En el ensayo
por defecto la feromona más alta fue de unas 0,64 (medido por el revisor), así que en vivo ninguna celda llega al verde
más intenso. Los datos de cada cuadro son los mismos que en la repetición, pero el mismo cuadro se ve con un verde más
claro.

**El ensayo es el mismo.** Calcular de a un tick no cambia el resultado. Un script del repositorio lo comprueba en 84
ensayos (tres configuraciones, semillas 0, 1, 2 y 7 y siete variantes; entre ellos salen los cuatro modos de la madre y
tres maneras de terminar): el resultado calculado tick a tick fue igual, campo por campo, al del ensayo corrido entero, y
los cuadros en vivo iguales a los de la repetición. QA lo repitió en la ronda 007 (84 de 84). Antes del cambio del tick
por delante, el revisor comparó por su cuenta el resultado (no los cuadros) en 108 casos, también iguales. El ensayo por
defecto en vivo terminó como en
la repetición: `verificada`, 760 ticks, ruta 20 frente a una óptima de 8, y la madre envió 73 mensajes `RECLUTA`.

### 8.3 Las capturas

Las cuatro son pantallazos reales del ensayo por defecto (semilla 2026, madre en pista de baile), tomados en una sola
corrida, en este orden: recién abierta; reproduciendo; tras pausar y volver atrás; tras pulsar el último botón.

**Recién abierta (cuadro 0).**

![Ventana en vivo recién abierta: título terminado en «en vivo», las seis agentes apiladas en I con la etiqueta 6, mapa en blanco, rótulo «tick 0 · asentadas 0», deslizador en el extremo derecho y línea de estado «cuadro 0 de 0 calculados (en vivo) · en pausa · 8 cuadros/s»](imagenes/visor/en_vivo_a_cuadro0.png)

Qué mirar: el título termina en `· en vivo`; la línea de abajo dice `cuadro 0 de 0 calculados (en vivo)`; el deslizador
está pegado a la derecha, porque de 0 a 0 no hay recorrido. El dibujo es el mismo del paso 1 de la sección 3.

**Reproduciendo (cuadro 389).**

![Ventana en vivo reproduciendo: agentes repartidas por el mapa, feromona verde clara casi en todas las celdas, rótulo «tick 389 · asentadas 0», tercer botón con el dibujo de pausa y línea de estado «cuadro 389 de 389 calculados (en vivo) · reproduciendo · 8 cuadros/s»](imagenes/visor/en_vivo_b_reproduciendo.png)

Qué mirar: `cuadro 389 de 389`, los dos números iguales: reproduciendo desde el borde, el cuadro que ves es el último
disponible. El tercer botón muestra el dibujo de pausa. La captura se pidió en el cuadro 380, pero mientras el script
traía la ventana al frente para fotografiarla (espera al menos medio segundo) la reproducción siguió corriendo, y salió
el 389.

**Tras pausar y volver cinco cuadros (cuadro 384).**

![Ventana en vivo en pausa tras retroceder: agentes en otras posiciones, rótulo «tick 384 · asentadas 0», deslizador un poco a la izquierda del extremo y línea de estado «cuadro 384 de 389 calculados (en vivo) · en pausa · 8 cuadros/s»](imagenes/visor/en_vivo_d_atras.png)

Qué mirar: `cuadro 384 de 389`. El 389 no cambió: volver atrás no calculó nada nuevo. El deslizador quedó un poco a la
izquierda del extremo. Las agentes están en otras posiciones que en la captura anterior; es lo esperado, porque es otro
cuadro.

**Tras pulsar el último botón (cuadro 760).**

![Ventana en vivo al terminar: ruta verde punteada con rodeos de I a F, la V ámbar y el 6 junto a F, rótulo «tick 760 · camino verificado · ruta 20 / óptima 8», fondo verde muy claro y línea de estado «cuadro 760 de 760 · en pausa · 8 cuadros/s»; el título conserva «en vivo»](imagenes/visor/en_vivo_c_final.png)

Qué mirar: la línea de estado ya no dice "calculados (en vivo)", pero el título sí conserva `· en vivo`. El rótulo es el
del paso 5 de la sección 3: `tick 760 · camino verificado · ruta 20 / óptima 8`. Compárala con esa captura: el fondo verde
de esta se ve todavía más claro que en esa captura, que ya era clara (sección 5), por la escala fija de la sección 8.2.
En esta corrida, pasar del cuadro 389 al 760 (371 cuadros nuevos) tomó 0,95 segundos contando el dibujo del final, con
la ventana quieta mientras tanto; es una sola medición.

### 8.4 Problemas conocidos

**Con un ensayo largo, el último botón congela la ventana.** El quinto botón (o **Fin**) calcula todo lo que falta sin
devolverle el control a la ventana: mientras calcula, no responde a nada. Con el ensayo por defecto se nota poco (los
0,95 segundos de arriba). Con un ensayo largo, sí. QA lo midió con una variante de la configuración por defecto
(semilla 0, cada agente con 500 viajes y un límite de 6000 ticks, que el ensayo alcanzó en los tres casos) y, según QA,
sin otros procesos pesados corriendo a la vez. Con la versión actual del visor, la ventana quedó bloqueada:

| Modo de la madre | Ventana bloqueada |
|---|---|
| `ausente` | 13,600 s |
| `pista_de_baile` | 14,757 s |
| `rescate` | 15,635 s |

En los tres casos, al terminar, la ventana quedó en pausa y sin el temporizador activo. Antes de la corrección de la
ronda 006 (la que hizo que el visor calcule un tick por delante de lo que muestra), las cifras con 6000 ticks habían sido de 12,2 a 13,2 segundos (QA) y de
10,9 segundos (el revisor, una corrida en modo `ausente`). Las de la ronda 007 salieron más altas. Con una medición por
modo y sin controlar el estado de la máquina, no se sabe si la diferencia es real: el revisor, alternando el código de
antes y el de ahora sin ventana (modo `ausente`, dos corridas de cada uno), midió 10,3 y 10,7 s antes y 11,0 y 10,5 s
ahora, sin una diferencia sistemática. Lo práctico: si el ensayo es largo y pulsas **Fin**, espera; la ventana no se
colgó.

**El tiempo de apertura.** De 3,2 a 3,3 segundos hasta ver la ventana, en 3 repeticiones en una sola máquina, antes del
cambio del tick por delante; con el código actual, el revisor midió 2,9 · 2,9 · 3,1 s (sección 8.1). En otra máquina
puede ser distinto.

**La velocidad a 8 cuadros por segundo puede quedarse corta.** En la medición de la opción B, a 1, 2 y 4 cuadros/s la
velocidad real en vivo fue de 0,96 a 1,00, de 1,90 a 2,02 y de 3,61 a 3,96. A 8 fue más irregular: de 4,79 a 7,74 en
unas corridas y de 7,06 a 7,64 en otras; no se midió por qué. Mediciones posteriores dieron 7,70–7,73 (revisor) y 7,75
y 7,69 (QA, ronda 006). Esas cifras son de antes del cambio del tick por delante y
no se volvieron a medir.

**Lo que nadie ha probado en vivo:**

- El momento en que el ensayo termina solo mientras se reproduce: no se capturó (en la corrida de las capturas se llegó
  al final con el último botón). Las pruebas del gemelo comprueban que al terminar no se calcula ningún tick de más.
- Qué pasa si un tick falla a mitad del ensayo: ni Desarrollo ni QA lo probaron.
- Otra pantalla, otra escala u otro sistema operativo: como el resto de este manual, solo Windows 10 a 1366 × 768.

### 8.5 Ejercicio 8. ¿Termina igual en vivo?

```
python -X utf8 -m aco_gemelo visor --config configs/default.yaml --en-vivo
```

Pulsa la **barra espaciadora** y deja reproducir unos segundos. Páusala y pulsa **←** cinco veces. Luego pulsa **Fin**.

**Pregunta:** después de las cinco **←**, ¿por qué los dos números de la línea de estado son distintos? Después de
**Fin**, ¿termina el ensayo igual que en el recorrido guiado de la sección 3? ¿Qué desaparece de la línea de estado y qué
se queda en el título?

<details><summary>Ver la respuesta</summary>

Tras las cinco **←**, el primer número es el cuadro que ves y el segundo el último que el visor puede mostrarte hasta
ahora; volver atrás no calcula nada, así que el segundo no cambia. En la corrida medida decía `cuadro 384 de 389 calculados (en vivo) · en pausa ·
8 cuadros/s`. Tus números dependerán de cuándo pausaste.

Tras **Fin**, la ventana se queda quieta un momento (0,95 segundos en la corrida medida, contando el dibujo del final) y
llega al cuadro 760:
`tick 760 · camino verificado · ruta 20 / óptima 8`, el mismo final de la repetición. La línea de estado pasa a
`cuadro 760 de 760 · en pausa · 8 cuadros/s`, sin "calculados (en vivo)"; el título sigue terminando en `· en vivo`. El
verde se verá más claro que en la captura del paso 5 (sección 8.2).

Un matiz honesto: en la pantalla esto se comprobó una sola vez, pulsando **Fin** desde el cuadro 384. Que el final no
dependa de cuándo pulses **Fin** lo sostienen las comparaciones de la sección 8.2, que piden los ticks de a uno y
comparan con el ensayo corrido entero.

</details>

### 8.6 Afirmación → fuente (sección 8)

| Afirmación | Fuente |
|---|---|
| Orden `--en-vivo`, mensaje exacto de la terminal, sin "Ensayo listo" | `gemelo/docs/informes/evidencia_manual_en_vivo.md` §3; `imagenes/visor/medidas_en_vivo.json` (`terminal_abrir`) |
| Errores exactos con `--motor hilos` y `hilos_sincronos`, código 2 | `evidencia_manual_en_vivo.md` §3; `medidas_en_vivo.json` (`terminal_hilos`, `terminal_hilos_sincronos`); `PLAN-MEJORAS.md` F2, B-5 |
| Sin `--motor`, la orden en vivo abre la ventana | `medidas_en_vivo.json` (`terminal_abrir`: sin `--motor`, la ventana seguía abierta a los 6 s) |
| Apertura: mensaje a 0,5 s, ventana a 3,2 · 3,3 · 3,2 s; repetición A 4,6–5,1 s; máquina no controlada; medidas a las 11:43, antes del tick por delante | `gemelo/docs/informes/evidencia_manual_visor.md` §4 (actualización de la sesión 7, filas "A default" y "A en vivo"); `gemelo/docs/informes/revision_manual_en_vivo.md` (evidencia, "Apertura") |
| Apertura medida de nuevo con el código actual (15:15 -0500): en vivo 2,9 · 2,9 · 3,1 s; repetición A 4,3 · 4,3 · 4,2 s | `revision_manual_en_vivo.md` (evidencia, "Apertura, medida de nuevo"; H9.4) |
| QA dio PASA al modo en vivo en las rondas 006 y 007 | `.handoff/rondas/006-reporte_qa.md` y `007-reporte_qa.md` (veredicto global); `PLAN-MEJORAS.md` F2 |
| La repetición corre el ensayo entero antes de abrir; en vivo no | `gemelo/docs/informes/evidencia_en_vivo.md`, B-4 ("Primer cuadro") |
| Cerrar la ventana detiene el temporizador | `PLAN-MEJORAS.md` F2, B-4; `evidencia_en_vivo.md`, B-4 (lo cubren las pruebas) |
| Título con `· en vivo`, también al final | `medidas_en_vivo.json` (`titulo`); `evidencia_manual_en_vivo.md` §2 |
| Textos de la línea de estado de las cuatro capturas | `medidas_en_vivo.json` (`capturas[*].texto_estado_al_pedir`) |
| *N* es el último que el visor puede mostrar; por dentro hay uno más calculado; "0 de 0" al abrir; deslizador de 0 a 0 | `evidencia_manual_en_vivo.md` §2 y §4; `revision_manual_en_vivo.md` H1 (con `26 de 31`, `sim.tick` = 32) |
| Reproduciendo desde el borde, i = N; el gemelo va un tick por delante | `medidas_en_vivo.json` (389 de 389); `fuentes.py`, docstring de `EnsayoEnVivo` |
| Las frases de §4, §5 y §6 que no valían en vivo (reiniciar desde 0, detenerse en el último, estado, título, escala, apertura, `Error:`) | `revision_manual_en_vivo.md` H2 (`reproductor.py`, `alternar` e `ir_a` con `completo=False`) |
| La reproducción y → en el borde piden ticks al gemelo | `gemelo/aco_gemelo/visor/ventana.py` (docstring del módulo); `.handoff/rondas/007-reporte_qa.md`, punto 5 |
| ←, Inicio y el deslizador no calculan de más; → recorre primero lo calculado | `.handoff/rondas/007-reporte_qa.md`, punto 5; `evidencia_en_vivo.md`, B-4; `PLAN-MEJORAS.md` F2, B-4 |
| Al reproducir de nuevo no se detiene en el borde si el ensayo no terminó | `evidencia_en_vivo.md`, mutante m3 y su prueba `test_el_reproductor_en_vivo_no_se_detiene_en_el_ultimo_calculado` |
| El último botón (tecla Fin) calcula todo lo que falta y bloquea la ventana | `evidencia_en_vivo.md`, B-4 y "Límite conocido"; `ventana.py` (`<End>` → `fin`) |
| Al terminar desaparece "calculados (en vivo)" | `medidas_en_vivo.json` (`en_vivo_c_final.png`); `evidencia_manual_en_vivo.md` §2 |
| Escala fija `tau_max` en vivo, máximo del ensayo en la repetición; datos iguales, píxeles quizá no | `PLAN-MEJORAS.md` F2, B-5; `evidencia_en_vivo.md`, B-5 |
| `tau_max` = 1,0, tope de feromona por celda; feromona más alta del ensayo por defecto ≈ 0,64; en vivo el verde es más claro | `revision_manual_en_vivo.md` H5 (`mundo.py:185`, `configs/default.yaml:17`; media de verde − rojo 12,3 frente a 9,0) |
| El final en vivo, todavía más claro que el del paso 5, que ya era claro | `revision_manual_en_vivo.md` H5 ("Relacionado"); `evidencia_manual_en_vivo.md` §4 |
| 84 ensayos iguales (3 configuraciones × semillas 0, 1, 2 y 7 × 7 variantes; salen 4 modos y 3 motivos) | `evidencia_en_vivo.md`, B-1; `revision_manual_en_vivo.md` H3 |
| 108 casos del revisor: solo el resultado, antes del tick por delante | `evidencia_en_vivo.md`, B-1; `revision_manual_en_vivo.md` H3 |
| QA repitió la comparación: 84 de 84 | `.handoff/rondas/007-reporte_qa.md`, resumen y punto 4 |
| Final en vivo: verificada, 760 ticks, ruta 20 / óptima 8, 73 `RECLUTA` | `medidas_en_vivo.json` (`resultado`); `evidencia_manual_en_vivo.md` §2 |
| Orden de la corrida de capturas; captura (b) en el 389 porque la reproducción siguió mientras el script traía la ventana (espera de al menos 0,5 s) | `evidencia_manual_en_vivo.md` §1 y §2; `revision_manual_en_vivo.md` H6.1 (`capturar_en_vivo.py`, `al_frente`) |
| 384 de 389 tras cinco ←; deslizador a la izquierda del extremo | `medidas_en_vivo.json` (`en_vivo_d_atras.png`); `evidencia_manual_en_vivo.md` §2 |
| ⏭ del cuadro 389 al 760 (371 cuadros nuevos) en 0,95 s contando el dibujo del final (una medición) | `medidas_en_vivo.json` (`segundos_fin`); `evidencia_manual_en_vivo.md` §2; `revision_manual_en_vivo.md` H6.2 |
| ⏭ con 6000 ticks: 13,600 / 14,757 / 15,635 s, según QA sin otros procesos pesados, cierre en pausa | `.handoff/rondas/007-reporte_qa.md` (resumen y punto 7, tabla de la medición); `revision_manual_en_vivo.md` H8 |
| Comparación del revisor sin ventana (`ausente`, 2 corridas): 10,3 y 10,7 s antes, 11,0 y 10,5 s ahora, sin diferencia sistemática | `revision_manual_en_vivo.md` H4 |
| Configuración de esa medición (semilla 0, 500 viajes, límite 6000, motivo `limite`) | `.handoff/rondas/007-reporte_qa.md` (sección "Medición solicitada") |
| Antes del cambio: 12,2–13,2 s (QA) y 10,9 s (revisor, `ausente`) | `evidencia_en_vivo.md`, B-4; `.handoff/rondas/007-reporte_qa.md` (columna "Referencia ronda 006") |
| Velocidad real en vivo a 1/2/4/8 cuadros/s, anterior al tick por delante | `evidencia_en_vivo.md`, B-4 (tabla y "Después de la ronda 006 de QA") |
| A 8 cuadros/s, mediciones posteriores: 7,70–7,73 (revisor), 7,75 y 7,69 (QA, ronda 006) | `evidencia_en_vivo.md`, B-4 ("Medición del revisor"); `.handoff/rondas/006-reporte_qa.md` (default y aleatorio); `revision_manual_en_vivo.md` H7 |
| Fin del ensayo sin ticks de más (pruebas); no capturado en pantalla | `evidencia_manual_en_vivo.md` §4; `evidencia_en_vivo.md` (pruebas `test_h2_*`) |
| Un tick que falla a mitad del ensayo: no probado | `.handoff/rondas/007-reporte_qa.md` ("Lo que no se pudo comprobar") |

## Lo que aprendimos

- En repetición, el visor corre un ensayo completo y lo muestra cuadro a cuadro: el cuadro *t* es el mundo al empezar el
  tick *t*, y la ruta de la verificadora solo se dibuja en el último. En vivo, lo calcula mientras lo miras y llega al
  mismo final; cambian la línea de estado, el título, quizá el tono del verde y lo que hacen el último botón y la
  reproducción al llegar al borde.
- Con el motor por defecto, la misma orden da siempre el mismo ensayo, así que las respuestas de los ejercicios se pueden
  comprobar. Con `--motor hilos` y madre, no.
- Un par de ensayos se puede mirar con atención, pero no sirve para concluir si la madre ayuda o estorba.

## Lo que todavía no sabemos

- Si la ventana se ve y responde igual en otra pantalla, con otra escala o en otro sistema operativo: todo se midió en un
  Windows 10 a 1366 × 768.
- Cómo responde con un teclado y un ratón reales en manos de una persona: los atajos se leyeron en el código y se
  probaron con eventos generados por programa.
- Qué muestran los modos `rescate` y `difusion` en el visor (no se capturaron) y qué hace la ventana en vivo si un tick
  falla a mitad del ensayo (nadie lo probó). Tampoco si el bloqueo del último botón con 6000 ticks cambió de verdad entre
  la ronda 006 y la 007 (las cifras de QA subieron; una comparación corta del revisor sin ventana no mostró diferencia).

## Fuentes

- Mediciones, salidas de la terminal, tiempos de apertura, tamaños, controles, ejercicios y NO PROBADO:
  `gemelo/docs/informes/evidencia_manual_visor.md` (secciones 1 a 7).
- Cifras por caso y línea de estado de cada captura: `gemelo/docs/divulgacion/imagenes/visor/medidas.json`.
- Capturas: `gemelo/docs/divulgacion/imagenes/visor/` (`default_*`, `default_semilla7_*`, `aleatorio_*`,
  `aleatorio_semilla3_*`, `puente_doble_*`, `default_sin_madre_*`, `barra_de_controles.png`).
- Comando, mensaje de la terminal, título y `Error:`: `gemelo/aco_gemelo/__main__.py` (`_visor`, `main`).
- Controles, teclas, foco, tamaño mínimo y ajuste a la pantalla: `gemelo/aco_gemelo/visor/ventana.py`;
  velocidades, intervalos y comportamiento al final: `gemelo/aco_gemelo/visor/reproductor.py`.
- Rótulos y definición de cuadro: `gemelo/aco_gemelo/cuadros.py`; colores, leyenda y caja de la madre:
  `gemelo/aco_gemelo/visual/visual.py`.
- Velocidad real 0,99/1,99/3,96/7,87, instalación y uso: `gemelo/REPRODUCIR.md` (§2.2, §2.7, §2.8).
- Redimensionar sin diferencias (32 combinaciones) y NO PROBADOS de QA: `.handoff/rondas/005-reporte_qa.md`.
- Lista abierta del selector y teclas: `gemelo/docs/informes/revision_qa004.md` (H4).
- Puente doble y C3: `gemelo/configs/puente_doble.yaml`, `oraculo/RESULTADOS.md` (C3).
- Madre y significación: `FAILURES.md` (F-018, F-022).
- Modo en vivo (sección 8): `gemelo/docs/informes/evidencia_manual_en_vivo.md`,
  `gemelo/docs/divulgacion/imagenes/visor/medidas_en_vivo.json` y las capturas `en_vivo_*.png`;
  `gemelo/docs/informes/evidencia_manual_visor.md` §4 (apertura, sesión 7); `gemelo/docs/informes/evidencia_en_vivo.md`
  (B-1 a B-5, velocidad, bloqueo de ⏭); `.handoff/rondas/007-reporte_qa.md` (bloqueo con 6000 ticks, puntos 4, 5 y 7);
  `PLAN-MEJORAS.md` (F2, criterios B-1 a B-5); `.handoff/rondas/006-reporte_qa.md` (veredicto y velocidad);
  `gemelo/docs/informes/revision_manual_en_vivo.md` (mediciones y redacción del revisor: apertura con el código actual,
  `tau_max`, comparación del bloqueo, H1 a H9). Detalle frase por frase en la tabla de la sección 8.6.
