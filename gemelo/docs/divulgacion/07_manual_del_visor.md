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
reproduciéndolo como una película. No muestra el ensayo mientras ocurre: eso será otro visor, todavía no hecho.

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

La última línea es el **estado**: `cuadro i de N · en pausa` (o `reproduciendo`) `· V cuadros/s`.

Detalles que conviene saber, leídos en el código:

- Si reproduces estando en el último cuadro, empieza otra vez desde el 0.
- Al llegar al último cuadro, por cualquier camino, la reproducción se detiene.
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
| Título de la ventana | El archivo de configuración, la semilla y el modo de la madre |

Algunas cosas que se prestan a confusión:

- **La escala del verde es fija para todo el ensayo.** El verde más intenso corresponde a la feromona más alta que hubo
  en cualquier momento de ese ensayo. Por eso, en el ensayo por defecto, el mapa del final se ve más claro que el de la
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
2026-12-03; antes de F-037, entre 6 y 14,4).

**El teclado no responde.** Las teclas van a la ventana que tiene el foco. Prueba haciendo clic sobre el dibujo (es lo
habitual en Windows; no se midió para este manual). Si dejaste abierta la lista del selector de velocidad, elige un valor
o ciérrala: en la revisión de la ronda 004, con esa lista abierta los atajos no respondían, que es lo normal en ese tipo
de selector. Ojo: las teclas se leyeron en el código y QA las probó con eventos generados por
programa; nadie las ha pulsado todavía en una prueba registrada con un teclado real.

**Faltan los acentos o sale un error de codificación.** Repite el comando con `-X utf8`, como está arriba.

**Aparece una línea que empieza por `Error:`.** Por el código, así avisa el gemelo de una configuración que no existe o
que no es válida. Revisa la ruta que diste en `--config`.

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
`gemelo/`, con el motor por defecto: el resultado es el mismo cada vez.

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

## Lo que aprendimos

- El visor corre un ensayo completo y lo muestra cuadro a cuadro: el cuadro *t* es el mundo al empezar el tick *t*, y la
  ruta de la verificadora solo se dibuja en el último.
- Con el motor por defecto, la misma orden da siempre el mismo ensayo, así que las respuestas de los ejercicios se pueden
  comprobar. Con `--motor hilos` y madre, no.
- Un par de ensayos se puede mirar con atención, pero no sirve para concluir si la madre ayuda o estorba.

## Lo que todavía no sabemos

- Si la ventana se ve y responde igual en otra pantalla, con otra escala o en otro sistema operativo: todo se midió en un
  Windows 10 a 1366 × 768.
- Cómo responde con un teclado y un ratón reales en manos de una persona: los atajos se leyeron en el código y se
  probaron con eventos generados por programa.
- Qué muestran los modos `rescate` y `difusion` en el visor: no se capturaron.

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
