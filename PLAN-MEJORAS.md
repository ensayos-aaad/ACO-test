# PLAN — correcciones y mejoras antes del artefacto 16

**Fecha:** 2026-11-18 · **Origen:** el análisis del trabajo de Gemini (`otras/ANALISIS-gemini-artefacto9.md`) y
el pedido del operador de mejorar la explicabilidad del notebook, en particular con fotogramas del conocimiento de la
madre. Estado: **propuesta, sin aprobar**. Se marca `[x]` al terminar cada punto.

Actualizado 2026-11-18 22:51 -0500 con lo que Gemini hizo mejor (G10, G11, C4).

Notación: **(G#)** = idea tomada de Gemini · ⚠ = toca el comportamiento del gemelo y cambia resultados.

## A. Corregir primero

- [x] **A1 ⚠ F-020:** que la madre **no rescate a la verificadora**. Propuesta: la verificadora marca su `ESTADO`
      con `FLAG_VERIFICACION` (la flag ya existe en el protocolo v0.2) y la madre la excluye. Prueba de regresión.
- [x] **A2** Repetir los planes `modos` y `rescate` (30 semillas) con la corrección; dejar el antes y el después en
      `FAILURES.md`. El notebook actualiza sus conclusiones solo.
- [x] **A3** Agregar una nota de corrección a F-010, F-013 y F-018 (no se borran) y revisar la conclusión de F-019.

## B. Mejoras del motor (tomadas de Gemini)

- [x] **B1** Enviar `INICIO` al empezar el ensayo **(G2)**. El mensaje ya existe; ahora se ejercita y su costo se cuenta.
- [x] **B2** Cerrar como **abortado** (`FIN` motivo 3) cuando ninguna agente puede seguir **(G3)**.
- [x] **B3** Registrar la **memoria máxima** de la madre durante el ensayo, no solo la final **(G4)**.
- [x] **B4** Vaciar los mensajes pendientes antes de cerrar, para que la madre registre la verificación aunque haya retardo **(G5)**.
- [x] **B5** Aplicar las acciones en orden canónico (por agente) **(G6)**.
- [x] **B7** Modo de hilos **en paso fijo** (sincronizados por tick) como tercer motor, solo para probar que con madre da lo mismo que el determinista **(G10)**. El motor de hilos asíncrono se conserva para la demostración.
- [x] **B6** Escenario **personalizado** en el YAML (obstáculos, inicio y meta escritos a mano) **(G1)**, con su prueba.

**Estado de B + C (2026-11-19 23:40 -0500): PASA del revisor** (`gemelo/docs/informes/revision_F025.md`). Primero NO PASA
(F-023); sus 8 puntos se corrigieron (F-024); la corrección trajo un defecto nuevo (N1/N2, F-025), ya corregido. Efecto de B4, a saber: la lectura final puede traer,
con retardo, mensajes que cambian la memoria de la madre (`memoria_madre`, `memoria_madre_max`), pero **no**
`conocimiento`, que se mide al cerrar el último tick, igual que el último cuadro de `mapa_madre`.

## C. Métricas nuevas

- [x] **C1** **Bytes totales** por ensayo, incluido el tráfico mundo ↔ agente, en el CSV y en el resumen **(G7)**.
- [x] **C2** Tabla de tamaño de **JSON frente a binario** por mensaje, calculada con nuestros codificadores **(G8)**.
- [x] **C4** **Medir los mecanismos, no solo el resultado** (lección de F-020/F-021): en el CSV, rescates enviados, usados e ignorados (y por qué), reclutamientos, rutas pedidas y heredadas, y ticks por fase (exploración y verificación).
- [x] **C3** Con `registrar`, guardar tick a tick **lo que la madre sabe del mundo** (celdas conocidas y obstáculos).
      Es la base de los fotogramas de D3.

## D. Notebook: explicabilidad

- [x] **D1** Sección inicial **"Cómo funciona un ensayo"**: una corrida comentada con semilla fija (mundo, ruta óptima,
      fases colonia → verificadora → cierre), antes de las estadísticas.
- [x] **D2** **Mapas de color de la feromona final con los trazos** de las exploradoras, la ruta verificada y la óptima;
      sin madre frente a con madre, en el mismo mundo y semilla **(G9)**.
- [x] **D3** **Fotogramas del conocimiento global de la madre:** 6 a 8 cuadros en el tiempo que muestran qué celdas
      conoce la madre (y cuáles cree obstáculo) frente al mundo real, a medida que le llegan los `FRAGMENTO`, más la
      curva de conocimiento en el tiempo. También como GIF en `notebooks/figuras/`.
- [x] **D4** Tamaño por mensaje, binario frente a JSON, con la línea del límite de ESP-NOW (250 B) **(G8)**.
- [x] **D5** Tráfico total apilado por familia y por modo de la madre **(G7)**.
- [x] **D6** Bajo cada figura, **"qué mirar"** en dos líneas, y un glosario corto (convergencia, verificadora, rezagada, Δt).
- [x] **D8** **Informes cortos por experimento** (objetivo, configuración, tabla, diagnóstico), al estilo de `docs/01–04` de Gemini, pensados para el experto en sistemas embebidos **(G11)**.
- [x] **D7** Todo regenerable desde el repositorio: cada figura sale de código o datos del repo (lo que no llegó del
      trabajo de Gemini). Mantener la prueba `tests/test_notebook.py` al día.

**Estado de D (2026-11-20 04:49 -0500): cerrado.** Tres pasadas del revisor (`gemelo/docs/informes/revision_D.md`): lo técnico pasó desde la
primera; los NO PASA fueron por textos que afirmaban más de lo que el dato sostiene (F-028). La última frase corregida usa
la redacción del revisor y, por decisión del operador, no tuvo una cuarta pasada.

## E. Registros

- [ ] **E1** `DECISIONES-PRUEBA.md`, ronda 4: qué se toma de Gemini y qué no, con el porqué.
- [x] **E2** `ESTADO-PREHARDWARE.md`: sumar el dato de JSON (no cabe en ESP-NOW) a los bloqueantes B2 y B3, y el nuevo
      experimento del rescate a X1.
- [ ] **E3** Si el operador tiene los **notebooks de Gemini en la nube**, agregarlos a `otras/gemini/` para citarlos
      con su autoría.
- [ ] **E4** Sincronizar al final de cada bloque (A, B + C, D, E), con aprobación.

## Orden propuesto

**A → B + C → D → artefacto 17 → E → artefacto 16.** A va primero porque cambia resultados que el notebook muestra;
C3 debe existir antes que D3; D va antes del 17 porque la guía muestra las figuras del notebook.

**Cambio de orden aprobado por el operador (2026-11-18 23:46 -0500):** la guía de reproducción (artefacto 17) va **antes** de la
demostración con NetLogo (16). El 17 no depende del 16 (documenta la fase 1, que ya existe), cierra la fase 1 con algo
entregable y el revisor puede verificarla siguiéndola desde cero. Al hacer el 16 se le agrega su sección a la guía.

## F. Interfaz gráfica para ver la colonia (decisión K de `DECISIONES-PRUEBA.md`, 2026-12-02 16:55 -0500)

Orden elegido por el operador: **A → B → pygame → artefacto 16 (NetLogo)**.

- [x] **F1 (A)** Visor de repetición: Tkinter + matplotlib incrustado. `visual/` sin el modo "Agg" global; `cuadros()` en un módulo sin dependencias gráficas. Ronda 004 de QA (NO PASA, F-034) y su corrección, ronda 005.
- [x] **F2 (B)** Visor en vivo: el motor expone "avanzar un tick" y el visor lo pide con su temporizador. Criterios B-1 a B-5 PASA (revisor, `revision_B.md`). Ronda 006 de QA: PASA con H1 y H2 leves (F-039), corregidos (fuente un tick por delante); ronda 007 de QA: **PASA**, 0 hallazgos nuevos.

  **Criterios de B, declarados antes de implementar (2026-12-03 06:59 -0500):**
  - **B-1 Mismo ensayo.** `Simulacion.avanzar()` llamado tick a tick hasta que termina da un `Resultado` **igual campo a
    campo** al de `correr("determinista")`, en `default.yaml`, `aleatorio.yaml`, `puente_doble.yaml`, sin madre y con
    pérdida y retardo, con al menos 3 semillas cada uno.
  - **B-2 Mismos cuadros.** Los cuadros armados en vivo son iguales (`Cuadro` a `Cuadro`) a los de `cuadros()` sobre el
    resultado del ensayo entero, en los mismos casos.
  - **B-3 Nada publicado cambia.** Pruebas del gemelo, del oráculo y de QA en PASA; `reproducir/comparar.py --completo` en
    PASA (18 CSV publicados idénticos).
  - **B-4 La ventana en vivo.** Muestra el cuadro 0 sin esperar a que el ensayo termine (tiempo hasta el primer cuadro,
    medido); controles visibles en 1366 × 768; velocidad real medida a 1, 2, 4 y 8 cuadros/s, con su método (F-035);
    cerrar la ventana cancela el temporizador. Retroceder muestra los cuadros ya calculados; ⏭ calcula hasta el final.
  - **B-5 Límites declarados.** En vivo solo con el motor determinista (con otro, error claro). La escala de color de la
    feromona en vivo es fija, `tau_max` del mundo, porque el máximo del ensayo no se conoce hasta el final: los **datos**
    son iguales a los de la repetición (B-2), los **píxeles** pueden no serlo.
- [x] **F3** Visor en pygame sobre los mismos datos (antes, comprobar que se instala sin mover el entorno). Ronda 008 (la 007 fue la corrección de la 006). pygame 2.6.1 instalado por pip sin mover el entorno (K6, 2026-12-03 15:37). Criterios propuestos por Claude (2026-12-03 15:38 -0500) y **aprobados por el operador** ("Aprobar y empezar", 2026-12-03 15:40 -0500):
  - **P-1 Mismos datos:** el visor pygame toma los cuadros de las mismas fuentes que el visor Tk (`FuenteRepeticion`, `EnsayoEnVivo`) y el mismo `Reproductor`. La secuencia de cuadros que muestra es idéntica, índice por índice, a la del visor Tk en los 27 casos de B-1, en repetición y en vivo.
  - **P-2 Mismo ensayo en vivo:** en vivo, el resultado al terminar es igual campo por campo al de `Simulacion.correr()`, sin paso extra al cerrar (como B-1 y H2).
  - **P-3 Fluidez medida:** con el mundo por defecto, en esta máquina y con su pantalla, la velocidad real de repetición es ≥ 95 % de la pedida hasta 30 cuadros/s. Se mide con el reloj, con método declarado (F-035).
  - **P-4 Controles y pantalla:** las mismas teclas que el visor Tk (espacio, ←, →, Inicio, Fin, + y −) y cerrar la ventana. La ventana cabe entera en la pantalla real (F-033).
  - **P-5 Casos límite:** límite 0, límite 1 y el último cuadro, en los dos modos, probados antes de entregar a QA (Kaizen de la S7).
  - **P-6 Sin efectos sobre lo demás:** pygame se importa solo al abrir este visor; el resto del gemelo y el visor Tk no cambian (suite completa, `comparar.py --completo` y `comparar_con_cc92c26.py` en PASA).
  - **Estado (2026-12-03 19:35 -0500):** código hecho; P-1 a P-6 en PASA según el revisor (`gemelo/docs/informes/revision_pygame.md`), que dio NO PASA a la prueba de P-1 (H1) y a textos, todo corregido (`evidencia_pygame.md`). Entregado a QA como ronda 008 (`.handoff/rondas/008-para_qa.md`). Se marca [x] cuando QA dé PASA.
  - **Ronda 008 de QA (2026-12-03 22:25 -0500): PASA**, con H1 cosmético (en vivo, con 0 de 0 cuadros, el marcador de
    avance abre a la derecha). El revisor (`gemelo/docs/informes/revision_qa008.md`) lo reprodujo y midió que el visor Tk
    hace lo mismo (`ttk.Scale` con `from == to` pone el deslizador a la derecha): no es una diferencia entre visores. El
    operador decidió corregirlo **en los dos visores** (2026-12-03 22:55 -0500). Criterio declarado antes del código
    (2026-12-03 22:56 -0500):
  - **P-7 Marcador de avance con 0 cuadros (H1 de QA 008).** Con `ultimo == 0`, el marcador queda **a la izquierda**
    mientras el ensayo no ha terminado y **a la derecha** si ya terminó (límite 0 en vivo), en el visor Tk y en el
    pygame. En los demás estados la posición no cambia (índice ÷ último). Se comprueba con una prueba de paridad Tk frente
    a pygame en los estados medidos por el revisor (abrir, ▶|, ◀, límite 0 al abrir y con ▶), que falle sin la
    corrección (un mutante por visor); suite completa, `comparar.py --completo` y `comparar_con_cc92c26.py` en PASA. Va
    a QA como ronda 009; F3 se marca [x] cuando QA dé PASA.
  - **Estado de P-7 (2026-12-03 23:38 -0500):** hecho en los dos visores (`Reproductor.fraccion`). Revisor: código PASA,
    medido en pantalla; 2 hallazgos leves de la prueba, corregidos (`gemelo/docs/informes/revision_p7.md`). Mutantes
    m12–m15 DETECTADO. Entrega `.handoff/rondas/009-para_qa.md`.
  - **Ronda 009 de QA (2026-12-04 08:54 -0500): PASA**, 0 hallazgos, con ventanas visibles; 16 pruebas nuevas de QA
    (191 en total), reproducidas por la orquestadora (2026-12-04 12:21 -0500). **F3 cerrado.** El manual del visor pygame
    (sección nueva del manual 07) va con el cierre.

