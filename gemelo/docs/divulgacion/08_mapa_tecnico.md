# Mapa técnico del gemelo: qué usa, dónde está y por qué

¿Cuántas ideas, técnicas y librerías caben en una colonia de seis hormigas de software? Este mapa enumera las que
salieron del inventario de imports y de la lectura del código, cada una con su dirección en el código y, cuando existe,
el registro que la justifica.

## 1. Cómo usar este mapa

- Cada fila termina en la columna **¿Lo entiendo?**, vacía. Márcala con **Sí**, **A medias** o **No**.
- Cuenta los **No** y los **A medias** en la tabla de la sección 9: ese número es la **línea base de tu deuda técnica**
  (tu idea del 2026-12-02 en `IDEAS.md`). Repite el conteo más adelante; si baja, la deuda baja.
- "l. N" es el número de línea en el código del commit `cc92c26`. "Sin registro" quiere decir que no se encontró
  ninguna decisión ni falla escrita que lo justifique.
- Lo que no es evidente por la columna "Dónde" lleva su fuente en la tabla final "Afirmación → fuente".

## 2. Si solo lees diez

En este orden; entre paréntesis, la fila donde está el detalle.

1. El mundo: cuadrícula, 8 vecinos, feromona por celda y su evaporación (Dom-4, Dom-13).
2. Lo que ve una agente: su celda y 8 vecinas, con la feromona en 16 niveles (Dom-12).
3. La regla de elección (k + nivel)^α, la fórmula 1.1 de Deneubourg (Dom-2).
4. El ciclo de la agente: ida sin depositar, vuelta depositando y sin bucles (Dom-6).
5. Salidas escalonadas y viajes repetidos: sin ellos no hay retroalimentación en el tiempo y el puente doble no rompe la simetría (Dom-16; F-014, F-015).
6. La verificadora y el criterio de convergencia G1 (Dom-15).
7. El canal: la única vía por la que se hablan los actores (Ing-6).
8. La madre y sus cuatro modos (Dom-17 a Dom-20).
9. El motor determinista y los generadores de azar con semilla (Ing-1, Ing-5).
10. El oráculo y los criterios C1–C5 (Ing-12, Est-2, Est-3, Est-9).

## 3. Conceptos del dominio (hormigas, abejas y agentes)

| ID | Nombre | Qué es (una línea) | Dónde | Por qué se usó | Para saber más | ¿Lo entiendo? |
|---|---|---|---|---|---|---|
| Dom-1 | Puente doble de Deneubourg | Nido y comida unidos por dos ramas; la colonia acaba usando una | `aco_gemelo/mundo/escenarios.py`, `puente_doble()` (l. 87); `configs/puente_doble.yaml` | Decisión C3: validar el gemelo contra los notebooks | Dorigo & Stützle cap. 1 §1.1 (el libro no está en el repositorio); `referencia/ACO/experimento_doble-puente/` | No |
| Dom-2 | Regla de elección (fórmula 1.1 / Ant System) | Probabilidad de ir a una vecina proporcional a (k + nivel de feromona)^α | `agente/agente.py`, `Agente.elegir()` (l. 298) | D1 eligió Ant System τ^α; con η = 1, τ₀ = k, depósito de 1 por hormiga y ρ = 0 (las condiciones del puente doble) es la fórmula de Deneubourg, salvo el redondeo a 16 niveles (nota D1 + C3; nota tras I15; J3). En el puente doble, 1 nivel = 20 depósitos, y k = 1 nivel (los 20 depósitos de Deneubourg) (J3) | `CONTEXT.md` §2.1; `deneubourg_puente_doble.ipynb` [5] | No |
| Dom-3 | Ruptura de simetría y puntos fijos | Con ramas iguales la colonia elige una al azar; el reparto 50/50 es inestable si α > 1 (f'(1/2) = α) | `oraculo/comparar.py`, `main()` (C2, C4); `oraculo/oraculo.py`, `derivada_en_medio()` (l. 87) | Criterios C2 y C4 (`oraculo/TOLERANCIAS.md`) | `deneubourg_puente_doble.ipynb` [9]; `oraculo/RESULTADOS.md` | No |
| Dom-4 | Feromona y evaporación | Número por celda libre con tope `tau_max`; cada tick, τ ← (1 − ρ)·τ | `mundo/mundo.py`, `depositar()` (l. 179), `evaporar()` (l. 187); se llama en `motor/simulacion.py`, `ActorMundo.cerrar_tick()` (l. 195) | E1, E2 (en las celdas); I3 (ρ = 0,01 en la cuadrícula, 0 en el puente doble) | `referencia/ACO/s-aco/README.md` §4.3 | No |
| Dom-5 | Estigmergia | Comunicación indirecta: las agentes no se envían mensajes entre sí (la familia 1 no está implementada, Deu-5); leen la feromona que dejaron otras. Con madre, además reciben de ella rutas y mapa. | Del mundo solo reciben `PERCEPCION` (`simulacion.py`, l. 172); de la madre, `RECLUTA`, `RUTA`, `MAPA` y `FIN` (`agente.py`, `paso()`, l. 174–187) | `CONTEXT.md` §6.4 (interpretación A-003, sin aprobar) | `referencia/ACO/hormigas-artificiales/modelo_estocastico_a_discreto.md`; `referencia/papers/1/stigmergy.pdf` (`CONTEXT.md` l. 44) | No |
| Dom-6 | S-ACO: depósito a la vuelta, sin bucles | Ida sin depositar; la ruta se recorta al repetir una celda; regresa al nido depositando | `agente.py`, `_actualizar_posicion()` (l. 336) y `decidir()`, estado VOLVIENDO (l. 243–254) | I4 (reemplaza a H3) e I5 | `referencia/ACO/s-aco/README.md` §4.1–4.3 | No |
| Dom-7 | Depósito según la calidad | En la cuadrícula, cada celda de la vuelta recibe round(255/L) unidades de 1/255 (≈ 1/L; L = movimientos de la ruta); en el puente doble, 1 depósito constante (I6) | `agente.py`, `_deposito()` (l. 465; cálculo en l. 469); escala en `config.py`, `_MUNDO` (l. 25); `configs/puente_doble.yaml` | I6 | `referencia/ACO/s-aco/README.md` §4.3 | No |
| Dom-8 | Celdas pisadas en el viaje | La agente prefiere celdas que no pisó; si ya pisó todas, solo evita la de la que viene | `agente.py`, `elegir()` (l. 291–293) | F-016 | F-016 | No |
| Dom-9 | Memoria K y retroceso | Si su ruta llega a K = 64 movimientos (ruta sin bucles), vuelve al nido sin depositar y empieza de nuevo | `agente.py`, `decidir()` (l. 230) | I9 | I9 | No |
| Dom-10 | Roles por umbral de respuesta | Explotadora con P = s² / (s² + θ²), θ = 8 (θ = 0 en el puente doble: siempre explota); si no, exploradora al azar | `agente.py`, `prob_explotar()` (l. 118) | D4, I8 | Bonabeau, Theraulaz y Deneubourg (1996), citado en I8; no está en el repositorio | No |
| Dom-11 | Programa de agente (AIMA) | Percepto → acción; la agente no conoce el mundo ni la meta | `agente.py`, `decidir()` (l. 214) | B1 ("lo más real al llevarlo a los micros") | Russell & Norvig cap. 2: diapositivas en `referencia/simuladores/netlogo/aspiradora/chapter02.pdf`; `CONTEXT.md` §6 | No |
| Dom-12 | Percepción cuantizada (4 bits) | La agente ve la feromona en 16 niveles (0–15), no el valor real | `mundo.py`, `feromona_q4()` (l. 195), `percibir()` (l. 201); campo `fero` de 4 bits en `protocolo/codec.py` (l. 166) | E3; J8 la mantiene aunque es causa secundaria de C3 NO PASA | `oraculo/INVESTIGACION-C3.md`; F-017 | No |
| Dom-13 | 8 vecinos sin cortar esquinas | Un paso diagonal solo vale si las dos celdas ortogonales están libres | `mundo.py`, `mover()` (l. 117) | C2, C2.1 | Sin otra fuente en el repositorio | No |
| Dom-14 | BFS (ruta óptima) | Búsqueda en anchura: la ruta más corta, contra la que se mide a la colonia | `mundo.py`, `bfs()` (l. 142) | G1 (calidad = ruta verificada ÷ BFS) | Código de AIMA: `referencia/simuladores/netlogo/aspiradora/aima/search.py`, `breadth_first_graph_search` (l. 238) | No |
| Dom-15 | Verificadora y convergencia (G1) | Sale cuando todas se asentaron y solo sigue el rastro más fuerte; si llega, la colonia convergió | `agente.py`, `_elegir_verificadora()` (l. 304); `simulacion.py`, `_avanzar_fase()` (l. 258), `_resultado()` (l. 318) | D3 (idea del operador), D3.1, I12, G1 | F-009, F-018; notebook `analisis.ipynb`, sección 1 | No |
| Dom-16 | Salidas escalonadas y viajes repetidos | Sale una agente por tick; cada una hace `viajes` idas y vueltas antes de asentarse | `simulacion.py`, `_soltar()` (l. 250); `agente.py` (l. 245–252) | J1, J2, J7 (`viajes` = 10 es suposición de Claude) | F-015, F-016 | No |
| Dom-17 | La madre | Nodo central que no ve el mundo: sabe lo que le informan, actúa cada Δt y tiene memoria limitada en bytes | `madre/madre.py`, `Madre.paso()` (l. 152), `memoria_usada()` (l. 106), `_ajustar_memoria()` (l. 120) | F1, F3, I15; `CONTEXT.md` §8 | `PROTOCOLO.md` (familias 2 y 3) | No |
| Dom-18 | Danza y pista de baile (abejas) | La agente que llega "baila" su ruta (`DANZA`); la madre anuncia las mejores con peso ∝ 1/largo (`RECLUTA`) | `agente.py`, `_llegar()` (l. 445); `madre.py`, `_pista_de_baile()` (l. 199) | F1 a | Docstring de `madre.py` (l. 10–11); sin fuente biológica en el repositorio | No |
| Dom-19 | Rescate | La madre manda la mejor ruta, una vez, a cada rezagada (experiencia < umbral × promedio) | `madre.py`, `rezagadas()` (l. 216), `_rescatar()` (l. 227) | F1, F2, I14; hipótesis de `referencia/resumen.pdf` | `CONTEXT.md` §7 (Holland & Melhuish, 1999) | No |
| Dom-20 | Difusión y mapa de la madre | Las agentes envían su mapa en bloques de 4 × 4 (`FRAGMENTO`); la madre difunde `MAPA` y la mejor ruta | `agente.py`, `_informar_mapa()` (l. 424); `madre.py`, `_difundir()` (l. 238) | F1 (prompt de Claude Design) | `analisis.ipynb`, sección 3 | No |
| Dom-21 | Conocimiento del mundo | Fracción de celdas que la madre conoce y clasifica bien (libre u obstáculo) | `metricas/metricas.py`, `conocimiento_del_mundo()` (l. 28) | `CONTEXT.md` §8 (métrica pedida por el operador) | `analisis.ipynb`, Figura 3 | No |
| Dom-22 | Máquina de estados de la agente | Siete estados: IDA, VOLVIENDO, SIGUIENDO, ASENTADA, RETROCESO, ESPERANDO y FALLIDA; varios comparten el mismo código de protocolo (0 a 3). Con madre, el reclutamiento sigue `RECLUTA` → `PIDE_RUTA` → `RUTA` | `agente.py`, `Estado` (l. 66–82) y reclutamiento (l. 380–404); `madre.py`, `_pista_de_baile()` (l. 199–214) | I4 e I5 (el ciclo); artefacto 7 (reclutamiento, `CLAUDE.md`, 2026-11-16 21:27) | Dom-6, Dom-9 y Dom-16 (partes del ciclo) | No |

## 4. Técnicas de ingeniería

| ID | Nombre | Qué es (una línea) | Dónde | Por qué se usó | Para saber más | ¿Lo entiendo? |
|---|---|---|---|---|---|---|
| Ing-1 | Generadores de azar propios por semilla | Cada fuente de azar tiene su `random.Random`: el mundo, cada agente y cada emisor del canal; nadie usa el azar global | `config.py` (l. 145); `agente.py` (l. 136); `canal/canal.py`, `_rng_de()` (l. 194) | B1 (planificador con semilla), C5; F-023 y F-025 | Documentación oficial de Python (`random`) | No |
| Ing-2 | Reproducible entre procesos | La semilla del canal es un texto, que da lo mismo en cualquier proceso; un `hash()` no | Comentario en `canal.py` (l. 190–193); `tests/test_reproducibilidad.py` (l. 47) | F-026 (observación 1); ronda 001 de QA | F-026 | No |
| Ing-3 | Semillas negativas rechazadas | `Random(-3)` da lo mismo que `Random(3)`: una semilla negativa repetiría el mundo de la positiva | `motor/simulacion.py`, `ConfigEnsayo.__post_init__` (l. 97); `config.py` (l. 128) | F-026 (observación 2), F-029, F-030 | F-030 | No |
| Ing-4 | Paso no bloqueante | Cada actor tiene `paso(ahora)`: lee, decide y devuelve el control, como el `loop()` de un micro | `agente.py`, `paso()` (l. 171); `madre.py`, `paso()` (l. 152) | B1 | `CONTEXT.md` §6.3 (ejemplos 5 y 6 de la referencia) | No |
| Ing-5 | Tres motores | Determinista (un hilo, orden fijo), hilos (uno por agente y uno para la madre) e hilos síncronos (barreras) | `simulacion.py`, `correr()` (l. 373), `_correr_determinista()` (l. 411), `_correr_hilos()` (l. 431), `_GrupoSincrono` (l. 486) | B1; artefacto 8; B7 de `PLAN-MEJORAS.md` (idea de Gemini) | Docstring de `simulacion.py` (l. 13–27) | No |
| Ing-6 | Canal en memoria con cola de prioridad | Buzón por actor ordenado por tick y emisor; simula alcance, retardo y pérdida | `canal.py`, `CanalMemoria` (l. 79), `enviar()` (l. 136; `heapq` en l. 158), `recibir()` (l. 162) | Artefacto 5; F-023 (1) y F-024 (1) | Docstring de `canal.py` (l. 1–22) | No |
| Ing-7 | Interfaz abstracta del canal | Clase base: una versión MQTT podrá reemplazar a la de memoria sin tocar agentes ni madre | `canal.py`, `Canal(ABC)` (l. 58) | Fase 2 de `CONTEXT.md` §8 | Documentación oficial de Python (`abc`) | No |
| Ing-8 | Protocolo desde una sola tabla | Cada mensaje se declara una vez; los codificadores binario y JSON salen de esa tabla | `protocolo/codec.py`, `_DEFINICIONES` (l. 158), `a_binario()` (l. 394), `a_json()` (l. 428) | Artefacto 3; se apartó de B2 al hacer los dos formatos a la vez (`CLAUDE.md`, 2026-11-16 20:58) | `PROTOCOLO.md` | No |
| Ing-9 | Empaquetado por bits | Campos de n bits, el más significativo primero; una celda en 1 byte; un bloque de 4 × 4 en 16 bits | `codec.py`, `_Escritor` (l. 231), `celda_a_byte()` (l. 34), `celdas_a_bloque()` (l. 47) | `PROTOCOLO.md` (l. 26): "Todo cabe en un paquete ESP-NOW (≤ 250 bytes)"; después, `protocolo/tamanos.py` (l. 1–12) | `analisis.ipynb`, Figura 7 | No |
| Ing-10 | Configuración YAML validada | Todo el ensayo sale de un YAML; una clave desconocida es error; las claves válidas salen de las dataclasses | `config.py`, `_revisar()` (l. 39), `cargar()` (l. 48), `config_ensayo()` (l. 66) | Artefacto 9; F-023 (4), F-029 | `gemelo/configs/*.yaml` (comentados) | No |
| Ing-11 | Ensayos en paralelo con procesos | Plan = todas las combinaciones de factores × semillas; los ensayos se reparten entre procesos | `experimentos.py`, `condiciones()` (l. 85), `correr_plan()` (l. 134; procesos en l. 148) | Artefacto 14 | `gemelo/experimentos/README.md` | No |
| Ing-12 | Oráculo que ejecuta las celdas | Lee el notebook de `referencia/`, extrae la función con `ast` y la ejecuta sin copiarla | `oraculo/oraculo.py`, `celda()` (l. 40), `funcion()` (l. 49), `ejecutar()` (l. 61) | Artefacto 12; `CONTEXT.md` §3 | `oraculo/TOLERANCIAS.md`, `oraculo/README.md` | No |
| Ing-13 | Contadores de mecanismos | Se cuentan envíos, usos y descartes de rescates y rutas, en vez de deducirlos del resultado | `simulacion.py`, `_mecanismos()` (l. 297) | F-021, F-022 (C4 del plan) | F-021 | No |
| Ing-14 | Registro tick a tick y cuadros | Con `registrar`, se guardan posiciones, feromona y mapa de la madre en cada tick; `cuadros()` los rearma sin librerías gráficas | `simulacion.py`, `ActorMundo.aplicar_acciones()` (l. 190–191, las posiciones) y `_registrar_tick()` (l. 276); `cuadros.py`, `cuadros()` (l. 27) | K3 | Docstring de `cuadros.py` | No |
| Ing-15 | matplotlib orientado a objetos | Cada figura con su propio lienzo, sin fijar el modo "Agg" para todo el proceso | `visual/visual.py`, `nueva_figura()` (l. 244), `animar()` (l. 263) | F-027, K3 | Documentación oficial de matplotlib | No |
| Ing-16 | Visor Tkinter + matplotlib incrustado | Ventana con controles `ttk` y el dibujo en un lienzo `FigureCanvasTkAgg` | `visor/ventana.py`, `Visor` (l. 26, l. 55) | K1 | `gemelo/docs/divulgacion/07_manual_del_visor.md` | No |
| Ing-17 | Blitting | Guarda una imagen de fondo; en cada cuadro la restaura y repinta encima las piezas marcadas como animadas | `ventana.py`, `_guardar_fondo()` (l. 113), `_repintar()` (l. 123); `visual.py`, `DibujoIncremental` (l. 172) | K1; F-033, F-034 | Documentación oficial de matplotlib | No |
| Ing-18 | Temporizador rearmado antes de dibujar | El tic siguiente se programa antes de pintar, para que el dibujo no alargue el intervalo | `ventana.py`, `_tic()` (l. 198) | F-033 (H2) | F-035 | No |
| Ing-19 | Pruebas con mutantes | El revisor inyecta un defecto a propósito (un «mutante») y comprueba que la prueba falla; la suite no corre los mutantes: se corren a mano. | `gemelo/docs/informes/revision_F023/mut_b*.py`, `revision_F025/mut_hash.py` y `mut_n1.py`; pruebas que los vigilan: `tests/test_reproducibilidad.py` (`mut_hash`), `tests/test_motor.py` (l. 294, `mut_b7`) | F-024 (5), F-025, F-031 | `gemelo/docs/informes/` (revisiones) | No |
| Ing-20 | Comparador de la guía | Corre las órdenes de referencia de la guía (`run` y `batch`; con `--completo`, los dos planes) en una carpeta temporal y compara texto línea a línea y PNG byte a byte en todos los canales | `gemelo/reproducir/comparar.py`, `_comparar_texto()` (l. 66), `_mismos_pixeles()` (l. 48) | Artefacto 17; F-031 | `gemelo/REPRODUCIR.md` | No |
| Ing-21 | Línea de comandos | Órdenes `run`, `batch`, `experimentos` y `visor` | `aco_gemelo/__main__.py`, `main()` (l. 117) | Artefacto 9 | Docstring de `__main__.py` (l. 1–10) | No |
| Ing-22 | Cómo se cierra un ensayo | Un ensayo termina por uno de cuatro motivos: `verificada`, `verificadora_fallo`, `limite` o `abortado`; es la columna `motivo` de todos los CSV | `simulacion.py`, campo `motivo` (l. 111) y `_resultado()` (l. 318–329); límite por defecto, 2000 ticks (l. 80) | I11 (límite de ticks); J4 y J7 (6000 ticks en las configuraciones); B2 de `PLAN-MEJORAS.md` (`abortado`) | Dom-15 | No |
| Ing-23 | Familias y banderas del protocolo | Cuatro familias de mensajes (0 a 3) con tráfico contado aparte; banderas: `FLAG_ACK` (entrega garantizada), `FLAG_RESCATE` (la ruta es un rescate) y `FLAG_VERIFICACION` (el mensaje es de la verificadora) | `canal.py`, `resumen()` (l. 182) y `FLAG_ACK` (l. 15–16); `protocolo/codec.py`, `FLAG_RESCATE` (l. 27; la usa `madre.py`, l. 232); `FLAG_VERIFICACION` en `agente.py` (l. 196–199) y `madre.py` (l. 170–173) | `FLAG_VERIFICACION` es la corrección de F-020; familias: `PROTOCOLO.md` (`CLAUDE.md`, 2026-11-16 20:09) | `PROTOCOLO.md`; F-020 | No |
| Ing-24 | Estado del visor separado de Tk | La lógica del visor (qué cuadro se muestra, pausa, velocidad) vive aparte de la ventana, para probarla sin pantalla | `aco_gemelo/visor/reproductor.py`, `Reproductor` | K (docstring del módulo) | Ing-16 | No |

## 5. Estadística

| ID | Nombre | Qué pregunta responde | Dónde | Por qué se usó | Para saber más | ¿Lo entiendo? |
|---|---|---|---|---|---|---|
| Est-1 | Intervalo de Wilson al 95 % | ¿Entre qué valores está la tasa real, si 25 de 30 colonias convergieron? | `metricas/metricas.py`, `_tasa()` (l. 79) | Artefacto 10; por qué Wilson y no otro: sin registro | Documentación oficial de statsmodels (`proportion_confint`) | No |
| Est-2 | Prueba binomial bilateral | ¿"Gana la rama de abajo 34 de 75 veces" es compatible con una moneda justa? | `oraculo/comparar.py` (l. 107, `binomtest`) | C2 (`TOLERANCIAS.md`) | Documentación oficial de scipy | No |
| Est-3 | Frecuencia frente a binomial (\|z\| ≤ 4) | ¿La agente elige la rama corta con la probabilidad que da `p1` del oráculo? Se mide con k = 20 y 1 nivel = 1 depósito (`comparar.py`, l. 74 y 80), no con la escala vigente del puente doble (k = 1, 1 nivel = 20 depósitos, J3). | `oraculo/comparar.py`, `c1()` (l. 86–87) | C1 (`TOLERANCIAS.md`) | `oraculo/RESULTADOS.md` | No |
| Est-4 | Prueba exacta de Fisher | ¿Difieren dos tasas de convergencia (con y sin rescate)? | `analisis.ipynb`, sección 6, celda de pruebas (`fisher_exact`) | F-018, F-019 | Documentación oficial de scipy | No |
| Est-5 | Brown-Forsythe (Levene centrada en la mediana) | ¿Difieren las varianzas del tiempo de convergencia? | Misma celda (`levene(..., center="median")`) | Hipótesis de `resumen.pdf`; los tiempos no son normales (notebook, sección 6) | F-019 | No |
| Est-6 | Mann-Whitney U | ¿Difiere el tiempo típico, sin suponer normalidad? | Misma celda (`mannwhitneyu`) | Notebook, sección 6 | Documentación oficial de scipy | No |
| Est-7 | Corrección de Bonferroni | Multiplica cada p por el número de comparaciones (6) para no tomar el azar por efecto | Misma celda (`* len(pruebas)`) | F-018: nada es significativo tras corregir | `analisis.ipynb`, sección 6 | No |
| Est-8 | Exploratorio frente a confirmatorio | Pruebas elegidas después de mirar los datos solo sugieren; confirmar exige datos nuevos y pruebas declaradas antes | Advertencia en `analisis.ipynb`, sección 6 | F-019; falta el experimento confirmatorio de ~100 semillas | F-019 | No |
| Est-9 | Tolerancias declaradas antes | Los umbrales de PASA / NO PASA se escriben antes de medir y no se mueven | `oraculo/TOLERANCIAS.md` | Método de `PROMPT-ZERO.md`; J6 | `oraculo/TOLERANCIAS.md` | No |
| Est-10 | Montecarlo del oráculo y estadístico x | ¿En qué fracción de colonias gana la rama corta? En el oráculo, x es la fracción de las hormigas 501–1000 que eligen la corta; en el gemelo, la de agentes asentadas cuya ruta final pasa por ella. Sin esto no se entienden C2, C3 ni Deu-9 | `oraculo/oraculo.py`, `montecarlo()` (l. 95–111): N = 1000, semilla numpy 2026, 5 bins de 0–20 % a 80–100 %. La dinámica con retardo, deneubourg [7] (A2), está en `dinamica()` (l. 80) | A3 y parte B de `oraculo/TOLERANCIAS.md` (l. 17, l. 25–27) | `montecarlo_aco.ipynb` [4]; `oraculo/RESULTADOS.md` | No |

## 6. Librerías

Versiones de `gemelo/environment.yml`.

| ID | Nombre y versión | Qué es (una línea) | Dónde se usa | Por qué se usó | Para saber más | ¿Lo entiendo? |
|---|---|---|---|---|---|---|
| Lib-1 | Python 3.12.7 | El lenguaje del gemelo, el oráculo y el notebook | Todo | A4 (entorno propio) | Documentación oficial de Python | No |
| Lib-2 | numpy 1.26.4 | Cálculo con arreglos | `oraculo/oraculo.py` (lo pide el código de los notebooks), `oraculo/comparar.py`, notebook | Los notebooks de `referencia/` lo usan | Documentación oficial de numpy | No |
| Lib-3 | scipy 1.13.1 | Pruebas estadísticas | `oraculo/comparar.py` (`binomtest`); notebook (`fisher_exact`, `levene`, `mannwhitneyu`) | Est-2, Est-4 a Est-6; `CHECKLIST-ENTORNO.md` §1 (l. 20: "pruebas estadísticas para C1–C3") | Documentación oficial de scipy | No |
| Lib-4 | matplotlib 3.9.2 | Gráficos y animaciones | `visual/visual.py`, `visor/ventana.py`, `oraculo/oraculo.py`, notebook | Artefacto 11; K1 | Documentación oficial de matplotlib | No |
| Lib-5 | pandas 2.2.3 | Tablas de datos | Solo el notebook (lee los CSV de los experimentos) | Artefacto 15 | Documentación oficial de pandas | No |
| Lib-6 | statsmodels 0.14.2 | Estadística | Solo el intervalo de Wilson: `metricas.py` (l. 20, l. 81) | Est-1; `CHECKLIST-ENTORNO.md` §1 (l. 24: "intervalos de confianza para proporciones") | Documentación oficial de statsmodels | No |
| Lib-7 | sympy 1.13.2 | Cálculo simbólico | `oraculo/oraculo.py` (f'(1/2) de la celda [9]), `oraculo/test_oraculo.py` | C4; versión fijada por F-008 | Documentación oficial de sympy | No |
| Lib-8 | networkx 3.3 | Grafos | Ningún módulo del gemelo, del oráculo ni del notebook lo usa; solo `tests/test_entorno.py` (l. 20–25) lo importa, para comprobar su versión, como hace con todo lo que lista `environment.yml`. | Sin registro (ver Deu-1) | Documentación oficial de networkx | No |
| Lib-9 | pyyaml 6.0.1 | Lee archivos YAML | `config.py` (l. 51), `experimentos.py` (l. 38) | Ing-10 | Documentación oficial de PyYAML | No |
| Lib-10 | pillow 10.4.0 | Imágenes | `reproducir/comparar.py`, `_mismos_pixeles()`; escritor de GIF en `visual.py` (l. 292) y en el notebook | Ing-20; artefacto 11 | Documentación oficial de Pillow | No |
| Lib-11 | pytest 7.4.4 | Ejecuta las pruebas automáticas | `gemelo/tests/`, `oraculo/test_oraculo.py`, `.handoff/pruebas_qa/` | Artefacto 13 | Documentación oficial de pytest | No |
| Lib-12 | nbconvert 7.16.4 | Ejecuta un notebook de principio a fin | `tests/test_notebook.py` (l. 9, l. 34); orden `python -m nbconvert` | F-027; `CHECKLIST-ENTORNO.md` §1 (l. 26: "ejecutar notebooks sin interfaz") | Documentación oficial de nbconvert | No |
| Lib-13 | ipykernel 6.28.0 | Núcleo de Jupyter para Python | Solo `tests/test_entorno.py` lo importa (comprueba la versión); `tests/test_notebook.py` pide el núcleo `python3` (l. 34), que es lo que instala ipykernel. | Sin registro; la necesidad se ve en `tests/test_notebook.py` (l. 34) | Documentación oficial de ipykernel | No |
| Lib-14 | jupyterlab 4.2.5 | Entorno para abrir y editar notebooks | Solo `tests/test_entorno.py` lo importa, para comprobar su versión; ningún código lo usa. | Sin registro | Documentación oficial de JupyterLab | No |
| Lib-15 | tkinter (Tk 8.6) | Ventanas y controles; viene con Python, no está en `environment.yml` | `visor/ventana.py` | K1 ("sin dependencias nuevas") | Documentación oficial de Python (`tkinter`) | No |
| Lib-31 | nbformat | Lee notebooks como datos; no está en `environment.yml` y no es de la biblioteca estándar | `tests/test_notebook.py` (l. 8, l. 31) | Sin registro | Documentación oficial de nbformat | No |

**Biblioteca estándar de Python** (sin instalar nada).

| ID | Módulo | Para qué aquí | Dónde | Por qué se usó | Para saber más | ¿Lo entiendo? |
|---|---|---|---|---|---|---|
| Lib-16 | `random` | Generadores con semilla | Ing-1 | Ing-1 | Documentación oficial de Python | No |
| Lib-17 | `heapq` | Cola de prioridad | `canal.py` (l. 158, l. 169) | Ing-6 | Documentación oficial de Python | No |
| Lib-18 | `threading` | Hilos, candado (`Lock`) y barreras (`Barrier`) | `canal.py` (l. 122); `simulacion.py` (l. 432, l. 501) | Ing-5 | Documentación oficial de Python | No |
| Lib-19 | `concurrent.futures` | Procesos en paralelo (`ProcessPoolExecutor`) | `experimentos.py` (l. 148) | Ing-11 | Documentación oficial de Python | No |
| Lib-20 | `ast` | Lee código Python como árbol, sin ejecutarlo | `oraculo/oraculo.py` (l. 51) | Ing-12 | Documentación oficial de Python | No |
| Lib-21 | `fractions` | Fracciones exactas (r del puente doble, "1/255") | `escenarios.py` (l. 108); `config.py` (l. 36) | Sin registro del porqué | Documentación oficial de Python | No |
| Lib-22 | `dataclasses`, `enum` | Configuraciones (`ConfigAgente`, `ConfigEnsayo`…) y estados (`Estado`, `Modo`, `Clase`) | `agente.py` (l. 66, l. 86), `madre.py` (l. 41), `mundo.py` (l. 34), `simulacion.py` (l. 59) | Ing-10 | Documentación oficial de Python | No |
| Lib-23 | `collections.deque` | Cola del BFS | `mundo.py` (l. 154) | Dom-14 | Documentación oficial de Python | No |
| Lib-24 | `abc` | Clase base del canal | `canal.py` (l. 58) | Ing-7 | Documentación oficial de Python | No |
| Lib-25 | `json` | Formato JSON del protocolo; leer los notebooks | `protocolo/codec.py`; `oraculo/oraculo.py` (l. 42) | Ing-8, Ing-12 | Documentación oficial de Python | No |
| Lib-26 | `argparse`, `csv` | Línea de comandos y archivos CSV | `argparse`: `__main__.py` y `reproducir/comparar.py`; `csv`: `experimentos.py`, `_guardar()` (l. 112) | Ing-21, Ing-20, Ing-11 | Documentación oficial de Python | No |
| Lib-27 | `subprocess`, `tempfile`, `shutil` | Correr la guía en otro proceso y en una carpeta temporal | `reproducir/comparar.py` (l. 31, l. 84, l. 105) | Ing-20 | Documentación oficial de Python | No |
| Lib-28 | `statistics` | Media y varianza poblacional de un lote | `metricas.py`, `resumen()` (l. 103–104) | Artefacto 10 | Documentación oficial de Python | No |
| Lib-29 | `functools.lru_cache`, `contextlib`, `io` | Guardar el Montecarlo ya calculado; capturar lo que imprime una celda | `oraculo/oraculo.py` (l. 100, l. 65) | Ing-12 | Documentación oficial de Python | No |
| Lib-30 | Otros: `typing`, `pathlib`, `copy`, `itertools`, `math`, `time`, `sys`, `os`, `re`, `importlib` | Tipos, rutas de archivos, copias, combinaciones, cálculo, tiempo; `re` e `importlib`, para comprobar las versiones del entorno | Varios; `re` e `importlib` en `tests/test_entorno.py` | — | Documentación oficial de Python | No |

## 7. Herramientas del proceso

| ID | Nombre | Qué es (una línea) | Dónde | Por qué se usó | Para saber más | ¿Lo entiendo? |
|---|---|---|---|---|---|---|
| Her-1 | conda y `environment.yml` | Crea el entorno `aco-gemelo` con las versiones fijas | `gemelo/environment.yml` | A4; F-005 (se usó otro intérprete), F-008 (sympy) | `CHECKLIST-ENTORNO.md`; `gemelo/REPRODUCIR.md` | No |
| Her-2 | pytest | 366 pruebas del gemelo y 7 del oráculo (según `CLAUDE.md` al cierre de la sesión 6); las 125 de QA, aparte | `gemelo/tests/`, `oraculo/`, `.handoff/pruebas_qa/` | Artefacto 13 | `CLAUDE.md`, "Comandos" | No |
| Her-3 | nbconvert desde la línea de comandos | Ejecuta el notebook de análisis y guarda sus salidas | `python -m nbconvert --to notebook --execute --inplace analisis.ipynb` | F-027 (`python -m jupyter nbconvert` corría con otro Python) | F-027 | No |
| Her-4 | git | Historial del proyecto; ningún commit sin aprobación del operador | Repositorio `ensayos-aaad/ACO-test`; `.gitattributes` (GIF y MP4 como binarios) | Reglas de `CLAUDE.md` | `CHANGELOG.md` | No |
| Her-5 | Agentes de Claude | Revisor (solo lee y ejecuta pruebas), experimentador y divulgador | `.claude/agents/` | Bloque A (`CLAUDE.md`, 2026-11-18 23:25) | `CLAUDE.md`, "Equipo de agentes"; F-028 | No |
| Her-6 | QA externo (Gemini) | Otra IA audita cada entrega por rondas y escribe sus propias pruebas | `.handoff/` | ADR-004 | `.handoff/README.md` | No |
| Her-7 | Retrospectiva Kaizen | Al cerrar cada sesión: 3 puntos y si se sostuvo lo decidido antes | `KAIZEN.md` | F-036 | `PROMPT-ZERO.md` §4 | No |

## 8. Deuda técnica ya visible

Solo lo que tiene registro o se comprueba en el código.

| ID | Nombre | Qué es (una línea) | Dónde | Registro | Para saber más | ¿Lo entiendo? |
|---|---|---|---|---|---|---|
| Deu-1 | `networkx` sin uso | Declarado en el entorno. Ningún módulo del gemelo, del oráculo ni del notebook lo usa; solo `tests/test_entorno.py` (l. 20–25) lo importa, para comprobar su versión, como hace con todo lo que lista `environment.yml`. | `environment.yml` (l. 16); tabla de `REPRODUCIR.md` (l. 24) | Inventario mecánico de la sesión 7; en `referencia/` aparece en notebooks y textos de TSP (`ACO/metaheuristic-ACO/`) y en el código de AIMA (`simuladores/netlogo/aspiradora/aima/`), que el oráculo no ejecuta; por qué se agregó: sin registro | Lib-8 | No |
| Deu-2 | La prueba del notebook regenera figuras versionadas | Correr las pruebas reescribe archivos que están en git | `tests/test_notebook.py` | `CLAUDE.md`, "Abierto o pendiente" | — | No |
| Deu-3 | Nombres de figuras que no coinciden | Las nueve figuras tienen nombre y número distintos: los archivos `f1`–`f4` llevan el título "Figura 4/5/6/9" y `f5` → Figura 1, …, `f9` → Figura 8 | `gemelo/notebooks/figuras/`; donde el lector lo nota: `01_la_colonia_y_la_madre.md` (l. 118–139) | `CLAUDE.md`, "Abierto o pendiente" | — | No |
| Deu-4 | `Agente` armado a mano no valida la semilla | Solo `ConfigEnsayo` y `crear_mundo` rechazan semillas inválidas | `agente.py` (l. 136) | `CLAUDE.md`, "Abierto o pendiente" | Ing-3 | No |
| Deu-5 | Mensajes sin implementar | `BALIZA`, `ALERTA`, `SIGUEME` y `STOP`: la familia 1 (agente ↔ agente) tiene tráfico 0 | `agente.py` (l. 28) | `CLAUDE.md` (E1); `analisis.ipynb`, Figura 8 | `PROTOCOLO.md` | No |
| Deu-6 | Las agentes no leen `INICIO` | La madre lo envía; solo cuenta como tráfico | `simulacion.py` (l. 76, l. 231) | Docstring de `ConfigEnsayo` | — | No |
| Deu-7 | Confirmaciones sin modelar | Un mensaje con ACK no se pierde, pero el tráfico de las confirmaciones no se cuenta | `canal.py` (l. 15–16) | Docstring de `canal.py`; `CLAUDE.md`, 2026-11-16 21:00 | — | No |
| Deu-8 | Motor de hilos libre no determinista con madre | Con madre, el momento en que actúa depende del sistema operativo | `simulacion.py` (l. 25–27) | Artefacto 8 | Ing-5 | No |
| Deu-9 | C3 NO PASA | Con r = 2, la fracción de ensayos con x ≥ 0,8 es 0,48 en el gemelo y 0,75 en el oráculo (tolerancia 0,15); x es, en el gemelo, la fracción de agentes cuya ruta final pasa por la rama corta y, en el oráculo, la de las hormigas 501–1000 que la eligen | `oraculo/RESULTADOS.md` | J8 (se dejó así, con la causa documentada); F-017 | `oraculo/INVESTIGACION-C3.md`; Est-10 | No |
| Deu-10 | Aprobado "con bendición" | Rondas A–G, I, J; `PROTOCOLO.md` v0.3; ADR-001 y ADR-002; tolerancias sin aprobación explícita | `DECISIONES-PRUEBA.md`, `DECISIONS.md`, `oraculo/TOLERANCIAS.md` (l. 4–5) | `ASSUMPTIONS.md`; `CLAUDE.md` | — | No |
| Deu-11 | Falta el experimento confirmatorio | Ningún efecto de la madre es significativo con 30 semillas | `gemelo/experimentos/` | F-018, F-019 (≈ 100 semillas por condición) | Est-8 | No |
| Deu-12 | La verificadora falla a menudo | Falla en 3 a 12 de cada 30 ensayos según modo y mundo | `agente.py`, `_elegir_verificadora()` | `CLAUDE.md`, "Abierto o pendiente" | F-009, F-018 | No |
| Deu-13 | El motor corre el ensayo entero | `Simulacion.correr()` no expone "avanzar un tick", que necesita el visor en vivo | `simulacion.py`, `correr()` (l. 373) | `CLAUDE.md`, "Siguiente paso" (ronda 006) | K3 | No |

Nota sobre Deu-13: el mapa cita `cc92c26`. La opción B (en curso, sin commit) agrega `Simulacion.avanzar()`; cuando se
confirme, esta fila quedará vieja y las líneas de `simulacion.py` desde la 228 dejarán de coincidir con el código.

**Observado al hacer este mapa, sin registro todavía** (el revisor confirmó las dos, `gemelo/docs/informes/revision_mapa.md`):

- I10 (la madre abandona una ruta tras 12 intentos sin mejorar) está decidida, pero no aparece en `madre.py`: buscar
  "abandon", "intentos" e "I10" en `aco_gemelo/` no da resultados. Confirmada: `ConfigMadre` (`madre.py`, l. 50–67) no
  tiene ese parámetro, la madre olvida rutas solo por presupuesto de memoria (`_ajustar_memoria`, l. 120–126) y no hay
  registro de que se aplazara.
- La parte B de `oraculo/TOLERANCIAS.md` describe el puente doble con k = 20; la configuración vigente usa k = 1 y
  `tau_max` = 300 (J3, que dejó los umbrales sin cambios) y así lo reporta `oraculo/RESULTADOS.md`. Además, `comparar.c1()`
  todavía mide con k = 20 y `tau_max` = 15 (`oraculo/comparar.py`, l. 74 y 80): C1 se mide con la escala anterior a J3, y
  C2 a C4 con la vigente. `TOLERANCIAS.md` (l. 5–6) pide declarar una versión nueva si algo queda mal planteado, y no se
  declaró.

**Revisado y descartado como deuda:** `oraculo/oraculo.py` (l. 27) fija `matplotlib.use("Agg")` para su proceso, a
propósito: la celda deneubourg [7] termina en `plt.show()` y A2 de `oraculo/TOLERANCIAS.md` pide ejecutarla «con
matplotlib sin ventana». Solo lo importan `oraculo/comparar.py` y `oraculo/test_oraculo.py`; ningún archivo de `gemelo/`
lo importa.

## 8.1 NetLogo y el diseño D-001 (temas agregados el 2026-12-05)

El mapa se hizo sobre el commit `cc92c26`, antes del artefacto 16. Estas 8 filas se agregaron en la preparación (T0) del
bloque H (`CRONOGRAMA.md`, supuesto S6); las rutas son de `gemelo/` en el commit `68d1d42` y se citan por función, no
por línea.

| ID | Nombre | Qué es (una línea) | Dónde | Por qué se usó | Para saber más | ¿Lo entiendo? |
|---|---|---|---|---|---|---|
| NL-1 | NetLogo como mundo del gemelo | NetLogo tiene el mundo y el reloj: obstáculos, feromona, movimientos y evaporación viven en los patches; el `Mundo` de Python solo arma el escenario | `netlogo/aco_mundo.nlogox`; `netlogo/puente.py` (docstring) | Meta de la fase 1: demostración con NetLogo (ADR-003); criterio 16.1 | `.handoff/diseno/D-001/07-acuerdo.md`; `diagramas/png/D-001_componentes_netlogo.png` | |
| NL-2 | Extensión `py` de NetLogo | NetLogo arranca el Python del entorno (variable `ACO_PYTHON` o campo "ruta de Python") y le pasa los datos de cada tick | `aco_mundo.nlogox` (`extensions [ py ]`, `py:setup`) | Usar `Agente` y `Madre` sin reescribirlos (D-001); criterio 16.2 | `REPRODUCIR.md` §2.9 | |
| NL-3 | NetLogo sin ventana (BehaviorSpace) | Corre ensayos con el Java que trae NetLogo y un experimento de BehaviorSpace, sin abrir la ventana | `netlogo/correr_netlogo.py` (`_correr_experimento`, `correr`) | Decisión 4 B de D-001; en la máquina de desarrollo `JAVA_HOME` apunta a una carpeta que no existe (docstring) | `correr_netlogo.py` (docstring) | |
| NL-4 | Adaptador `puente.py` | Clase `Puente`: un viaje por tick y uno de cierre; recibe las `PERCEPCION` y devuelve las `ACCION`, solo como bytes del protocolo validados | `netlogo/puente.py` (`Puente`, `leer_trama`) | Decisiones 1 B (no tocar `motor/simulacion.py`) y 2 A (listas de enteros); criterios 16.1 y 16.3 | `diagramas/png/D-001_secuencia_acordada.png`; Ing-8, Ing-9 | |
| NL-5 | Paridad idéntica con el gemelo | Compara con `==`, tick a tick, NetLogo y el gemelo determinista en 70 casos, más los bytes de cada `PERCEPCION` y una tabla de reglas | `netlogo/comparar_paridad.py` (`comparar_caso`, `diferencia_de_reglas`) | Criterio 16.4; H1 y H2 de `docs/informes/revision_netlogo.md`; opción A del operador | `docs/informes/evidencia_netlogo.md`; `diagramas/png/D-001_flujo_paridad.png` | |
| NL-6 | Mutantes de la paridad | 5 cambios hechos a propósito en el modelo (redondeo, evaporar antes, cortar esquinas, otro orden de las acciones, vecina sin bits); la paridad debe fallar con cada uno | `netlogo/mutantes_paridad.py` (`MUTANTES`) | Criterio 16.4 | Ing-19 | |
| NL-7 | Tope de aviso de 10 ms por tick | Mide los ms de cada tick y cuenta los que pasan de 10 ms; señala, no reprueba | `aco_mundo.nlogox` (`tope-ms`, `lentos`); `correr_netlogo.py` (`TOPE_MS`) | Decisión 3 (A + B) de D-001; criterio 16.5 | `docs/informes/medidas_netlogo/` | |
| NL-8 | Método de diseño D-001 | Ronda de diseño antes del código: preguntas, propuestas de Claude y Gemini a ciegas con huella sha256 (detecta cambios posteriores; no prueba que se escribió a ciegas, L2), críticas, revisión de hechos y acuerdo | `.handoff/diseno/D-001/`; `.handoff/diseno/README.md` | Bloque G (decisión L), piloto aprobado por el operador en D8 | `diagramas/BRUJULA.md`; B-028 del baúl | |

## 9. Conteo (línea base de la deuda técnica)

| Sección | Filas | No | A medias |
|---|---|---|---|
| 3. Conceptos del dominio | 22 | 22 | 0 |
| 4. Técnicas de ingeniería | 24 | 24 | 0 |
| 5. Estadística | 10 | 10 | 0 |
| 6. Librerías (incluida la biblioteca estándar) | 31 | 31 | 0 |
| 7. Herramientas del proceso | 7 | 7 | 0 |
| 8. Deuda técnica ya visible | 13 | 13 | 0 |
| **Total** | **107** | **107** | **0** |
| 8.1 NetLogo y el diseño D-001 (agregada después de la línea base) | 8 | sin marcar | sin marcar |

Fecha del conteo: 2026-12-05 17:22 -0500 (H1 del bloque H de `PLAN-MEJORAS.md`). Las 107 filas en **No**, por decisión del
operador, con sus palabras: "Rellena No, estoy en deuda tecnica, demasiada informacion y por ahora solo opera la fe". Repetirlo más adelante con la misma tabla.

## Lo que aprendimos

- El gemelo descansa sobre unas pocas ideas del libro de Dorigo y Stützle (la regla de Deneubourg, S-ACO) y muchas
  decisiones propias del proyecto, casi todas con su registro en `DECISIONES-PRUEBA.md` o en `FAILURES.md`.
- Varias piezas de ingeniería sirven a una misma promesa: la misma semilla da el mismo resultado en el motor
  determinista y en el de hilos síncronos, en cualquier proceso (Ing-1 a Ing-3 y el orden de entrega del canal, Ing-6);
  el motor de hilos libre no la garantiza con madre (Deu-8).
- Las pruebas estadísticas publicadas (notebook, sección 6, y `gemelo/docs/informes/experimento_modos.md`) son
  exploratorias: ninguna diferencia con la madre es significativa tras corregir por Bonferroni.

## Lo que todavía no sabemos

- Cuánta deuda técnica tiene el operador: la línea base sale cuando marque la última columna.
- Por qué se eligieron el intervalo de Wilson, `networkx` y `jupyterlab`: no hay registro.
- Qué hacer con las dos observaciones confirmadas de la sección 8 (I10 sin implementar; C1 medido con la escala anterior
  a J3, sin versión nueva de las tolerancias): lo decide el operador.

## Fuentes

- Código: `gemelo/aco_gemelo/` (commit `cc92c26`), `oraculo/oraculo.py`, `oraculo/comparar.py`,
  `gemelo/reproducir/comparar.py`, `gemelo/tests/test_reproducibilidad.py`, `gemelo/tests/test_notebook.py`,
  `gemelo/tests/test_entorno.py`, `gemelo/notebooks/analisis.ipynb`, `gemelo/environment.yml`,
  `gemelo/configs/puente_doble.yaml`.
- Registros: `DECISIONES-PRUEBA.md` (rondas A–K), `DECISIONS.md` (ADR-003, ADR-004), `FAILURES.md` (F-005 a F-036),
  `CONTEXT.md` (§2, §3, §6, §7, §8), `ARTEFACTOS.md`, `oraculo/TOLERANCIAS.md`, `oraculo/RESULTADOS.md`,
  `CLAUDE.md`, `IDEAS.md` (2026-12-02), `PROTOCOLO.md`, `PLAN-MEJORAS.md` (B2, B7), `CHECKLIST-ENTORNO.md` (§1).
- Informes: `gemelo/docs/informes/experimento_modos.md`, `gemelo/docs/informes/revision_mapa.md` (revisión de este mapa).
- Inventario mecánico de imports de la sesión 7 (orquestadora, con `ast`).

## Afirmación → fuente

Solo las explicaciones de mecanismo que no se ven en la columna "Dónde".

| Afirmación | Fuente |
|---|---|
| Nadie en `aco_gemelo/` usa el azar global | Búsqueda de `random.random(`, `random.choice(`, `random.seed(`, `np.random` en `gemelo/aco_gemelo/`: sin resultados |
| Con pérdidas o retardo, un generador compartido hacía que el orden de los hilos decidiera el resultado del motor de hilos síncronos | F-023, punto 1 |
| Cada emisor tiene su generador "como cada micro tendría su propio azar" | `canal.py`, docstring (l. 18–21) |
| Dos fórmulas de semilla iguales hacían que la red de una agente sacara los mismos números que sus decisiones | F-025 (N1, N2); comentario en `canal.py` (l. 190–193) |
| Una semilla de texto es determinista; un `hash()` de texto depende de `PYTHONHASHSEED` | `canal.py` (l. 193); `tests/test_reproducibilidad.py` (l. 3–6) |
| Con −3 solo se repetía el mundo de la 3, no las decisiones | F-030 |
| Con η = 1, τ₀ = k, depósito de 1 y ρ = 0, Ant System es la regla de Deneubourg (salvo el redondeo a niveles) | `DECISIONES-PRUEBA.md`, nota D1 + C3 (l. 40), nota tras I15 (l. 103–110) y J3 (l. 122) |
| 1 nivel = 20 depósitos, y k = 1 nivel (los 20 depósitos de Deneubourg) | J3 |
| Depositar a la ida crea bucles que se refuerzan solos | I4 |
| Sin recordar las celdas pisadas, en el mundo aleatorio solo 10 de 30 colonias se asentaban (con la semilla 1, una agente quedaba atrapada en un callejón) | F-016 |
| La percepción de 16 niveles es causa secundaria de C3; la principal, pocas decisiones | F-017 |
| La cola entrega en orden fijo aunque las agentes corran en hilos | `canal.py`, docstring (l. 18–21); F-024, punto 1 |
| El motor de hilos libre no garantiza el mismo resultado con madre | `simulacion.py`, docstring (l. 25–27) |
| Los resultados en lote no dependen de cuántos procesos se usen | `experimentos.py`, docstring (l. 12–13) |
| El blitting repinta también las piezas fijas; la velocidad la acercó el temporizador, no el blitting | F-035; F-033 (H2) |
| El comparador anterior era ciego al color (con RGBA, Pillow solo miraba el canal alfa) | F-031; `reproducir/comparar.py` (l. 51–52) |
| Brown-Forsythe porque los tiempos no son normales | `analisis.ipynb`, sección 6 |
| La familia 1 tiene tráfico 0 porque esos mensajes no están implementados | `analisis.ipynb`, "Qué mirar" de la Figura 8 |
| `networkx` solo lo importa `tests/test_entorno.py`, para comprobar su versión | Inventario de la sesión 7; búsqueda de "networkx"; `tests/test_entorno.py` l. 20–25 |
| x se define distinto en el gemelo (agentes asentadas cuya ruta final pasa por la corta) y en el oráculo (hormigas 501–1000 que la eligen) | `oraculo/TOLERANCIAS.md` (l. 25–27) |
| C1 se mide con la escala anterior a J3 (k = 20, 1 nivel = 1 depósito); C2 a C4, con la vigente | `oraculo/comparar.py` (l. 74 y 80); `configs/puente_doble.yaml`; `oraculo/RESULTADOS.md` (l. 4) |
| El oráculo fija "Agg" a propósito: la celda deneubourg [7] termina en `plt.show()` | `oraculo/TOLERANCIAS.md`, A2 (l. 16); `gemelo/docs/informes/revision_mapa.md`, E3 |
| `FLAG_VERIFICACION` evita que la madre tome a la verificadora por rezagada | `agente.py` (l. 196–197, comentario); `madre.py` (l. 172); F-020 |
| Las pruebas de la madre con Bonferroni están en el notebook (rescate) y en el informe de modos (los demás modos) | `analisis.ipynb`, celdas 28–29; `gemelo/docs/informes/experimento_modos.md` (l. 19, 37) |
