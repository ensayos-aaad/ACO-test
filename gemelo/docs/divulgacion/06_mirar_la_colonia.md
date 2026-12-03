# Mirar la colonia

*Qué pasó el 2 de diciembre de 2026 (sesión 6), desde [«Una danza para desconocidos»](05_una_danza_para_desconocidos.md):
el gemelo ganó una ventana para ver a las agentes moverse, tick a tick. Hacerla rápida pidió cambiar la manera de dibujar y el
temporizador. Que se viera entera en la pantalla y dijera la verdad sobre sí misma costó dos revisiones.*

## 1. La pregunta

Bajo tierra, un hormiguero es invisible. Por eso quienes estudian hormigas suelen criarlas entre dos láminas de vidrio:
un nido de observación. Las galerías, las obreras y las cámaras de cría quedan a la vista.

El gemelo tenía algo parecido, pero quieto. Cada ensayo podía dejar una imagen del estado final, una animación en GIF y
las figuras del notebook de análisis. Se veía el resultado, no el camino que lleva a él.

El operador pidió ver a las agentes en una ventana antes de pasar a NetLogo, el entorno de simulación de la fase 2. La
pregunta de la jornada fue práctica: **¿se puede mirar la colonia, avanzar y retroceder en el tiempo, sin cambiar nada
de lo que el gemelo ya había demostrado?**

## 2. Qué se eligió

La decisión quedó escrita como **K** en `DECISIONES-PRUEBA.md`, a las 16:55. Se compararon diez opciones de bibliotecas
gráficas, entre ellas pygame, Qt, Streamlit, Dash y Mesa. Ganó **Tkinter con matplotlib incrustado**:

- Tkinter viene con Python. No hubo que instalar nada nuevo en el entorno del proyecto.
- matplotlib es la misma biblioteca que ya dibujaba los PNG y los GIF. La ventana reutiliza ese dibujo, con el mismo
  estilo.
- Los botones son los del sistema operativo.

El operador eligió el orden: **A → B → pygame → NetLogo**. A es un **visor de repetición**: corre un ensayo completo y
después lo muestra cuadro a cuadro. B será un **visor en vivo**, que avanza mientras el ensayo corre. pygame será otro
dibujante sobre los mismos datos. Había otra opción, poner NetLogo antes que pygame, que protegía la meta de diciembre.
Se descartó, y el registro anota la consecuencia aceptada: **el artefacto de NetLogo se retrasa**.

Hubo una condición: nada de lo publicado podía cambiar, y se comprobó con las pruebas, el comparador de la guía (PNG
píxel a píxel) y los 18 CSV publicados. Además, el código que arma los datos de cada tick se separó en un módulo que no
sabe nada de gráficos (`cuadros.py`), para que lo usen la ventana de hoy y los dibujantes que vengan.

## 3. Repintar sin rehacer

Una ventana que muestra 8 cuadros por segundo tiene 125 milisegundos para cada uno. Dibujar el cuadro entero cada vez
tarda más que eso: Desarrollo anotó unos 430 ms; en la revisión de este texto, entre 130 y 220 ms según la versión.

Piense en un teatro. Entre una escena y otra no se reconstruye el decorado: se mueven los actores. La técnica que usa
el visor se llama *blitting*. Al abrir la ventana (o al cambiarle el tamaño) dibuja la figura una vez y guarda esa imagen
de fondo. En cada cuadro la restaura y vuelve a pintar encima las piezas del dibujo, sin crearlas de nuevo: solo cambian
de lugar o de color las agentes, la feromona y el rótulo del tick. Desde la corrección de la sección 5, la rejilla, los
obstáculos, la caja de la madre y la leyenda también se repintan en cada cuadro, para que queden en el mismo orden que
en el dibujo completo.

Hubo un segundo ajuste. Cada agente se dibuja como una "pastilla", y la manera de agregarla al dibujo hacía que la
biblioteca recalculara los bordes del mapa en cada pastilla. Según el comentario del código, eso era casi todo el tiempo
de un cuadro. Se cambió por otra manera de agregarla que no recalcula nada (`visual.py`, `_pastilla`).

¿Cuánto se ganó? La entrega a QA dice "de ≈ 430 a ≈ 70–90 ms por cuadro", sin dejar escrito cómo se midió. En la
revisión de este texto, dibujar el cuadro entero en la ventana tardó unos 130–140 ms de mediana (unos 200–220 con la
manera anterior de agregar las pastillas), y repintar con *blitting*, unos 70. El revisor había medido el repintado:
entre 47 y 50 ms de mediana antes de la corrección de la sección 5 y entre 75 y 78 después. Esa corrección lo hizo más
lento, porque ahora también repinta la caja de la madre y la leyenda. Son cifras de la misma máquina en momentos
distintos.

![La ventana del visor en el cuadro 380 del ensayo de referencia: la madre arriba, el mundo en L con seis agentes repartidas y feromona verde clara en casi todas las celdas, la leyenda y la barra de controles abajo](imagenes/visor/default_mitad.png)

## 4. Lo que vio el revisor: una ventana que no cabía

Antes de entregar a QA, el agente *revisor* (el que verifica sin conocer el razonamiento de quien construyó) abrió la
ventana en la pantalla de la máquina de desarrollo, de 1366 × 768 píxeles. Dio **NO PASA**. El registro lo anota como
F-033:

- **Los controles quedaban fuera de la pantalla.** El dibujo se acomodaba primero y se quedaba con todo el espacio; los
  botones quedaban con 1 píxel de alto o debajo de la barra de tareas. Maximizada, no se veía ninguno. Ninguna prueba
  miraba si los controles se ven.
- **La velocidad prometida no se cumplía.** Se pedían 8 cuadros por segundo y salían 4,83. Con 1, 2 y 4 pedidos salían
  0,87, 1,62 y 3,0. El temporizador esperaba el intervalo completo *después* de dibujar, así que el tiempo de dibujo se
  sumaba a cada cuadro.
- Una explicación en el código decía más de lo que pasaba, y había pruebas con huecos.

Claude, la orquestadora, lo corrigió antes de entregar. Ahora los controles se acomodan primero, y si la ventana no cabe
en la pantalla, se achica. El temporizador se rearma antes de dibujar: medido después, 0,99, 2,00, 3,92 y 7,75 cuadros
por segundo.

Una abeja exploradora no informa dónde *cree* que están las flores, sino dónde estuvo. La lección de F-033 va en esa
dirección: **una interfaz se prueba en la pantalla real**, con sus controles a la vista y su velocidad medida, no solo
en su estado interno.

## 5. Lo que vio QA: una frase que nadie había medido

Como Windows no deja abrir la ventana a tamaño completo en esa pantalla, la comprobación se partió en dos: a tamaño
completo, el dibujo por partes es idéntico al PNG; y en la ventana, lo que se repinta es idéntico a un dibujo completo
del mismo tamaño. La guía de reproducción afirmó que eso valía "al tamaño que tenga" la ventana.

QA es **Gemini**, un modelo de IA de otra empresa que audita el trabajo por rondas (se cuenta en
[«El punto ciego»](04_el_punto_ciego.md)). En su ronda 004 achicó la ventana más de lo que nadie había probado. Por debajo
de unos 460 píxeles de alto, la caja de la madre y la leyenda se montan sobre el mapa. Y el repintado las dejaba debajo,
no encima: entre 169 y 804 píxeles distintos del dibujo completo. Veredicto: **NO PASA**. El registro lo anota como
F-034.

El efecto en pantalla era pequeño, un borde de 3 o 4 píxeles. Lo grave, dice el registro, era **la afirmación**. La
prueba de Claude solo achicaba la ventana 120 píxeles, por encima del punto donde aparece el defecto. Es el patrón que el
registro llama F-028: un texto que afirma más de lo que el dato sostiene.

QA encontró otro defecto: si se saltaba al final mientras la ventana reproducía, quedaba "reproduciendo" hasta el
siguiente tic. QA lo marcó como bloqueante. El revisor reprodujo los cinco hallazgos y matizó la gravedad de este: se
corregía solo en un segundo o menos. Se arregló igual, porque esa lógica se reutilizará en B y en pygame.

Con todo corregido, la ronda 005 dio **PASA** (21:57). QA midió 0 píxeles de diferencia en 32 combinaciones de ensayo y
tamaño, incluida la ventana maximizada y por debajo de los 460 píxeles. La velocidad se conservó: con la ventana
maximizada, 0,98, 1,97, 3,92 y 7,72 cuadros por segundo para 1, 2, 4 y 8 pedidos.

QA dejó dos puntos **NO PROBADOS**: otra escala de pantalla, otra máquina u otro sistema operativo, y el manejo con un
ratón y un teclado numérico de verdad, en manos de una persona. Sus pruebas usaron eventos generados por programa.

## 6. Dónde está el proyecto

- **A, el visor de repetición, está hecho.** Cómo usarlo, paso a paso, está en el
  [manual del visor](07_manual_del_visor.md).
- **B, el visor en vivo,** es la ronda 006. Para hacerlo, el motor tendrá que poder avanzar de a un tick. Habrá que
  probar que avanzar tick a tick da exactamente lo mismo que correr el ensayo entero.
- Después vienen pygame (ronda 007) y el artefacto 16, NetLogo.
- El visor no es un artefacto nuevo: el avance sigue en **45 de 49 criterios en PASA**. Las pruebas: 366 del gemelo, 7
  del oráculo y 125 escritas por QA, todas en PASA. Nada de lo publicado cambió.

Esta jornada no midió nada nuevo sobre la colonia ni sobre la madre. Las preguntas científicas de los textos anteriores,
por ejemplo si la madre mejora de verdad la convergencia, siguen abiertas. Una ventana ayuda a mirar; no reemplaza a cien
ensayos.

## Lo que aprendimos

- Para que la ventana vaya a la velocidad pedida hicieron falta dos cosas: que cada cuadro se dibuje en menos tiempo del
  que hay entre uno y otro (sin crear de nuevo las piezas del dibujo: unos 70–80 ms frente a 125) y que el temporizador
  se rearme antes de dibujar. Con el temporizador viejo salían 4,83 cuadros/s para 8 pedidos; con el nuevo, entre 7,72 y
  7,87, según quién midió y el tamaño de la ventana.
- Una interfaz se prueba en la pantalla donde se va a usar. Las pruebas internas pasaban con los controles fuera de la
  vista (F-033).
- "Idéntico a cualquier tamaño" es una afirmación que hay que medir en el caso límite, no en uno cómodo. QA la midió
  donde nadie había mirado y no se cumplía (F-034).

## Lo que todavía no sabemos

- Si el visor se ve y responde igual en otra pantalla, con otra escala o en otro sistema operativo: solo se probó en
  Windows 10, a 1366 × 768 y escala del 100 %.
- Cómo lo maneja una persona con ratón y teclado reales: el revisor y QA lo probaron con eventos generados por programa.
- Si avanzar de a un tick en vivo (B) dará los mismos resultados que el ensayo entero: es la prueba de la próxima ronda.

## Fuentes

- Decisión K (opciones, orden, consecuencia para NetLogo): `DECISIONES-PRUEBA.md` (sección K); `PLAN-MEJORAS.md` (bloque F).
- Técnicas, cifra de 430 y 70–90 ms, velocidad medida tras F-033: `.handoff/rondas/004-para_qa.md` ("Técnicas y librerías
  usadas", "Resultados esperados"); `gemelo/aco_gemelo/visual/visual.py` (`_pastilla`, `DibujoIncremental`);
  `gemelo/aco_gemelo/visor/ventana.py`, `gemelo/aco_gemelo/visor/reproductor.py`.
- Revisión interna y F-033 (controles, velocidades 0,87/1,62/3,0/4,83): `gemelo/docs/informes/revision_r004.md`;
  `FAILURES.md` (F-033).
- Ronda 004 de QA y F-034 (169–804 píxeles, prueba que achicaba 120 px, gravedad de H2, mediana 47–50 y 75–78 ms):
  `.handoff/rondas/004-reporte_qa.md`, `gemelo/docs/informes/revision_qa004.md`, `FAILURES.md` (F-034).
- Ronda 005 (PASA, 32 combinaciones, velocidades maximizada, NO PROBADOS): `.handoff/rondas/005-reporte_qa.md`.
- Velocidad final 0,99/1,99/3,96/7,87, pruebas y estado: `CHANGELOG.md` (sesión 6), `gemelo/REPRODUCIR.md` §2.7.
- Siguientes pasos (B en la ronda 006, pygame en la 007, NetLogo después) y avance 45/49: `PLAN-MEJORAS.md` (F2, F3),
  `DECISIONES-PRUEBA.md` (K2, K4 y nota final), `CLAUDE.md` ("Para retomar").
- Captura: `gemelo/docs/divulgacion/imagenes/visor/default_mitad.png` y `gemelo/docs/informes/evidencia_manual_visor.md`.
