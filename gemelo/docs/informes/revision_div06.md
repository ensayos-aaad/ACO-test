# Revisión de la divulgación 06 y del manual del visor (07)

- **Fecha:** 2026-12-02 · **Revisor:** agente `revisor` (Claude Opus 5.5), sin conocer el razonamiento de quien escribió.
- **Textos:** `gemelo/docs/divulgacion/06_mirar_la_colonia.md` y `gemelo/docs/divulgacion/07_manual_del_visor.md`
  (divulgador), sobre la evidencia del experimentador (`gemelo/docs/informes/evidencia_manual_visor.md`,
  `gemelo/docs/divulgacion/imagenes/visor/`).
- Informe guardado por la orquestadora tal como lo entregó el revisor (con formato ajustado). Las correcciones se
  aplicaron con la redacción propuesta aquí.

## Veredicto

| Texto / punto | Veredicto |
|---|---|
| **07_manual_del_visor.md** | **NO PASA**: un paso del recorrido guiado lleva a otro cuadro, el estadístico de C3 está mal descrito y hay un "no se ha medido" que sí se midió |
| **06_mirar_la_colonia.md** | **NO PASA**: no hay cifras equivocadas, pero tres frases explican mal el mecanismo o las cifras de rendimiento (F-028) |
| 1. Órdenes por la línea de comandos (salida literal) | PASA |
| 2. Los "verás esto" del manual, las respuestas de los ejercicios y las imágenes | PASA, salvo E1 a E3 |
| 3. Controles y atajos frente a `ventana.py` | PASA |
| 4. Cifras del 06 | Todas coinciden con su fuente. La comparación de tiempos en ms está mal planteada (A2) |
| 5. F-028, F-018 y el motor `hilos` | Hallazgos A1 a A5 y E3. Ningún ejercicio usa `hilos` |

**Cómo se comprobó.** Tres scripts del revisor (en el scratchpad de la sesión, no versionados): `envoltura.py` corre la
orden real y cierra la ventana en cuanto se dibuja; `recorrido.py` lleva el `Visor` a cada cuadro con eventos de teclado
y con los botones invocados por posición; `tiempos.py` mide cuánto tarda cada cuadro. El `git status` quedó igual que al
empezar.

**Lo que coincide con el manual:**
- Salida literal de la terminal: `aleatorio.yaml --semilla 3` (nunca se había corrido así) imprime
  `Ensayo listo: verificadora_fallo, 440 ticks. Abriendo el visor...`; `docs/divulgacion/imagenes/visor/default_sin_madre.yaml`
  imprime `Ensayo listo: verificada, 619 ticks. ...` con título `... · madre: ausente`; `default.yaml` imprime
  `... 760 ticks ...`, título `Gemelo ACO · default.yaml · semilla 2026 · madre: pista_de_baile` y estado
  `cuadro 0 de 760 · en pausa · 8 cuadros/s`. En las tres: geometría `572x648+0+0` y tamaño mínimo `(380, 290)`.
- Cifras de los seis casos: ticks, tick de asentamiento, cuadro en que aparece la verificadora, ruta y óptima, posición
  de I y F, obstáculos, mundo y `recluta_enviados` (73, 30, 22, 43, 0, 0); orden de asentamiento 591, 592, 627, 637, 694
  y 739.
- Rutas: la de 2026 sube por la derecha a la fila 0 y baja por la columna 0; la del puente doble va por la fila de abajo.
- Viajes: cada agente hizo 10 viajes (`viajes_hechos` = [10]×6).
- Motores: `hilos_sincronos` da 760/739/20 y 309/296/12. `hilos` con la semilla 2026 cambia de una vez a otra: 719 ticks
  verificada, luego 826 y 809 con la verificadora fallida.
- Imágenes: 12 PNG abiertos (las 5 del recorrido guiado, 6 de los ejercicios y la barra de controles); todas muestran lo
  que dice el texto.
- Controles: orden inicio, atrás, reproducir, adelante, fin; teclas, velocidades 1/2/4/8 con 1000/500/250/125 ms y tope
  en los extremos; espacio en el último cuadro vuelve al 0; Fin mientras reproduce deja `en pausa` y ▶; el deslizador
  pausa; botones, selector y deslizador con `takefocus=0`.
- Pruebas en una copia: 366 del gemelo pasan. De oráculo y QA (132): 130 pasan, 1 omitida y 1 fallida por un artefacto
  de la copia (no se copió `bosquejo/`); al repetirlas, las 27 de QA del visor pasan.

## Errores (cifra o instrucción que no funciona)

| # | Frase literal | Qué dice la fuente | Redacción propuesta |
|---|---|---|---|
| E1 | 07:104 «Ahora pulsa **→** diez veces, hasta el cuadro 749.» | El paso 3 termina en el cuadro 738. Con eventos reales: Fin, ←×21 da 739; ← da 738; →×10 da `cuadro 748 de 760` (`recorrido.py`) | «Ahora pulsa **→** once veces, hasta el cuadro 749.» |
| E2 | 07:333-335 «la colonia mandó el 80 % o más de su tráfico por la rama corta en el 48 % de los ensayos» | x de C3 es la fracción de agentes asentadas cuya ruta final pasa por la rama corta, no el tráfico (`oraculo/TOLERANCIAS.md:25-27`, `oraculo/comparar.py:37-58`); el tráfico es solo el dato informativo de J6 | «… con este mismo archivo y 100 semillas (0 a 99), el 80 % o más de las agentes (5 o 6 de las 6) terminó con su ruta por la rama corta en el 48 % de los ensayos, frente al 75 % del notebook de referencia. Ese criterio, C3, da **NO PASA**.» |
| E2b | 07:393-394 «esa cifra mide otra cosa (el tráfico de la colonia, no la ruta de la verificadora)» | Igual que E2 | «esa cifra mide otra cosa (la ruta final de las seis agentes, no la de la verificadora)» |
| E3 | 07:364 «Con otra semilla, el par podría salir distinto; no se ha medido.» | Sí se midió: `gemelo/experimentos/datos/modos/`, mundo L, base `default.yaml`, semillas 0 a 29, pista de baile frente a ausente: con madre la colonia se asienta antes en 20 de 30 pares; sin madre, en 10 (la orquestadora lo recontó: 20, 0 empates) | «Con otras semillas el par sale distinto: en el experimento de los modos (mismo mundo L, semillas 0 a 29), la colonia con madre se asentó antes que sin madre en 20 de los 30 pares, y sin madre antes en 10.» |

## Afirmaciones de más (F-028)

| # | Frase literal | Qué dice la fuente | Redacción propuesta |
|---|---|---|---|
| A1 | 06:43-44 «Guarda una vez la imagen de lo que no cambia y, en cada cuadro, pinta encima solo lo que se mueve…» | Las piezas fijas están marcadas como "animadas" (`visual.py:197-198`), igual que la caja de la madre y la leyenda (`ventana.py:49-53`); `_pintar_encima` repinta todas en cada cuadro (`ventana.py:118-121`). Medido: 46 piezas repintadas por cuadro (29 fijas del mundo y 6 de encima). Lo que se ahorra es crear las piezas de nuevo | Párrafo sobre el *blitting* que restaura el fondo y repinta las piezas sin crearlas de nuevo, incluidas rejilla, obstáculos, caja de la madre y leyenda (aplicado tal cual) |
| A2 | 06:50-52 «La entrega a QA habla de unos 430 ms … frente a unos 70 a 90 … entre 47 y 50 ms … y entre 75 y 78 después.» | Ver "Discrepancia de los ms" | Párrafo que separa las cifras por versión y método (aplicado tal cual) |
| A2b | 06:39-40 «Según la medición de Desarrollo, dibujar el cuadro entero cada vez tardaba más que eso» | Cierto: 131–139 ms (código actual) y 198–220 ms (con `add_patch`), los dos por encima de 125 | «Dibujar el cuadro entero cada vez tarda más que eso: Desarrollo anotó unos 430 ms; en la revisión de este texto, entre 130 y 220 ms según la versión.» |
| A3 | 06:121-123 «basta con guardar lo que no cambia y repintar lo que se mueve. Con eso la velocidad real quedó cerca de la pedida» | Causa equivocada: con el *blitting* ya hecho salían 4,83 cuadros/s para 8 pedidos (`revision_r004.md:24`); lo que la acercó fue rearmar el temporizador antes de dibujar (`revision_r004.md:45`, `ventana.py:201-202`) | Viñeta con las dos condiciones (cuadro en menos de 125 ms y temporizador rearmado antes de dibujar), aplicada tal cual |
| A4 | 06:34-35 «nada de lo publicado podía cambiar. Para eso, el código … se separó en un módulo…» | Relación causal equivocada: la red de seguridad fueron las pruebas, el comparador y los 18 CSV (`DECISIONES-PRUEBA.md` K3); `cuadros.py` se separó para reutilizarlo (`cuadros.py:3-5`) | Aplicada tal cual |
| A5 | 06:4-5 «Hacerla rápida costó poco.» | La velocidad fue uno de los hallazgos de F-033 (4,83 de 8) | «Hacerla rápida pidió cambiar la manera de dibujar y el temporizador. Que se viera entera en la pantalla y dijera la verdad sobre sí misma costó dos revisiones.» |
| A6 | 07:362-363 «ninguna diferencia entre los modos de la madre resultó significativa…» | F-018 probó la tasa de verificación (Fisher) y la varianza del tiempo (Levene), no todas las diferencias | «ninguna diferencia en la tasa de verificación resultó significativa después de corregir por comparaciones múltiples, y la madre tampoco redujo la varianza del tiempo (F-018, F-022).» |

### Discrepancia de los ms

Mediana sobre 92 cuadros (del 300 al 755), ventana de 572 × 648 y lienzo de 572 × 558, dos corridas:

| Qué se midió | Mediana |
|---|---|
| Repintado actual (`mostrar()`) | 74 / 68 ms |
| Repintado actual + `update_idletasks` | 77 / 71 ms |
| Repintado como antes de F-034 (`_encima` = solo líneas y textos de la madre) | 44 / 42 ms |
| Cuadro entero (`dibujar` + `canvas.draw`) con el código actual | 139 / 131 ms |
| Cuadro entero con el `add_patch` de antes | 198 / 220 ms |

- El revisor de la ronda 004 (47–50 antes, 75–78 después) se reproduce.
- El "70–90" de Desarrollo no corresponde a la versión de antes de F-034 (≈ 43 ms); coincide con el costo actual.
- Explicación compatible, deducida y no medida: Desarrollo midió antes de corregir F-033, con el lienzo más grande; las
  velocidades de entonces implican unos 80 ms por cuadro (1/4,83 − 0,125 ≈ 0,082 s; 1/3,0 − 0,25 ≈ 0,083 s).
- **Los 430 ms no se reproducen**, ni con la manera vieja de agregar las pastillas (≈ 200–220 ms), y el método no está
  registrado.
- Son mediciones distintas, de versiones y métodos distintos; el texto no debe ponerlas como "antes y después" de lo
  mismo.

## Detalles menores

| # | Frase literal | Propuesta |
|---|---|---|
| M1 | 07:302-304 «Por el formato del código, la terminal debería decir […] Esta orden no se ejecutó…» | Ya se ejecutó y sale idéntica: «La terminal dice `Ensayo listo: verificadora_fallo, 440 ticks. Abriendo el visor...`.» |
| M2 | 07:370-371 «… pon las dos ventanas lado a lado.» | Cada orden ocupa la terminal y las dos ventanas se abren en `+0+0` (`ventana.py:74`): indicar dos terminales y arrastrar una ventana |
| M3 | 07:358 «Sin madre no hubo reclutamiento: 0 mensajes» | «… 0 mensajes `RECLUTA`; con madre, el ensayo por defecto envió 73.» |
| M4 | 07:377-378 «Sin madre mide 15: va por las filas de abajo, en zigzag.» | «Sin madre mide 15: sale a la derecha, baja por ese costado y vuelve a la meta en zigzag por las filas de abajo.» |
| M5 | 06:80-82 «Para que el dibujo siguiera saliendo idéntico al PNG con la ventana más pequeña…» | Comprobación partida en dos (`revision_r004.md:40-42`), aplicada tal cual |
| M6 | 07:28 «no escribe nada en el repositorio» | Sin `-B`, Python escribe `__pycache__` (ignorado por git): «no cambia ningún archivo del repositorio» |

## Fuera de los textos

- `visual.py:180-181`: el docstring de `DibujoIncremental` decía «Así cada cuadro no redibuja la madre ni la leyenda»;
  desde el arreglo de F-034 sí las redibuja (`ventana.py:49-53, 118-121`). Corregido por la orquestadora (solo docstring).

## Lo que no se pudo comprobar

- El manejo con teclado y ratón reales, y las teclas del teclado numérico (`KP_Add` no se puede generar con
  `event_generate` en Windows).
- Cómo midieron sus cifras Desarrollo (430 y 70–90) y el revisor de `revision_qa004.md` (47–50 y 75–78): ninguno dejó el
  método escrito.
- Maximizar o achicar la ventana a mano, otra escala de pantalla y otro sistema operativo.
- El tiempo de apertura en frío: 6,7–7,3 s hasta la ventana dibujada, dentro del "6 a 15 s" del manual, pero por debajo de
  los 13,5–14,4 s del experimentador para `default.yaml`.
- Las 125 de QA en una sola corrida limpia (una falló por la carpeta no copiada y una se omitió de forma intermitente).

## Nota de la orquestadora

Además de las correcciones del revisor, en el manual (sección "ideas abiertas") la frase «no tienen respuesta medida:
nadie ha corrido estos casos» era otra afirmación de más del mismo tipo que E3: el experimento de los modos ya corrió las
semillas 0 a 29 del mundo L en los cuatro modos de la madre. Se reemplazó por una referencia a esos datos.
