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


## G. Método: diseño antes del código, Gemini como par de diseño y menos carga para el operador (decisión L de `DECISIONES-PRUEBA.md`)

Propuesto por Claude a partir de ideas del operador (2026-12-04, conversación previa al plan de NetLogo) y **aprobado por
el operador** ("procede", 2026-12-04 14:47 -0500). Se prueba primero en un **piloto, la ronda de diseño D-001 (NetLogo)**;
queda fijo solo con la ADR-005, tras la retrospectiva del piloto.

- [ ] **G1 Diagramas antes del código.** draw.io es la fuente (`diagramas/drawio/`), exportado a PNG (`diagramas/png/`,
  sin `-e`: con el diagrama incrustado el PNG sale ilegible). En los diagramas clave (secuencias y lo que pasa por una
  puerta), respaldo en PlantUML (`diagramas/respaldo/`, `.puml` + PNG) y en Mermaid dentro del `.md`. Tres tipos:
  componentes, secuencia y estados. Cada elemento marcado EXISTE (archivo:línea) / NUEVO / POR DECIDIR. Obligatorio en
  bloques y artefactos nuevos y en cambios de arquitectura. El operador aprueba diagrama y criterios juntos, con una
  columna "¿Lo entiendo?"; sin aprobación no hay código; si al implementar el diagrama tiene que cambiar, se consulta.
  Criterio fijo de cada bloque: "el código hace lo que dice el diagrama aprobado" (revisor y QA). Al cerrar, se conserva
  el aprobado y se agrega el de lo que quedó. `diagramas/exportar.py` vuelve a exportar y detecta PNG viejos. Solo se
  dibuja lo nuevo; los diagramas del gemelo existente van al baúl (decisión L1).
- [ ] **G2 Gemini como par de diseño.** Rondas D-NNN en `.handoff/diseno/` (8 pasos, `.handoff/diseno/README.md` y
  `diagramas/BRUJULA.md`: preguntas → propuesta de Claude con su huella sha256, que el operador anota en `HUELLA` de
  `ESTADO.md` → propuesta de Gemini a ciegas, cuya huella el operador anota antes de que Gemini abra la de Claude →
  crítica de Gemini → crítica de Claude → revisión de hechos de las dos, con las dos huellas recomprobadas → acuerdo
  consolidado → decisión del operador). Gemini no decide y no hace commit; escribe solo sus archivos de
  `.handoff/diseno/D-NNN/` y solo en su turno (lugares de escritura: `.handoff/ACUERDO.md`, sección 3).
- [ ] **G3 Sobres cerrados.** Los mensajes entre las IA los escribe quien envía, en texto plano y completo; el operador los
  pega sin editar. El sobre apunta a archivos (lee X, escribe Y, terminas cuando Z) y lleva identificador y huella, que
  quien recibe copia en la primera línea de su archivo. La verdad está en los archivos.
- [ ] **G4 Carga del operador.** `ESTADO.md` con `PASO` y `TE TOCA HACER` (una acción), que escribe Claude en su turno
  (cuando termina Gemini, Claude lo pasa al recibir el turno); `TURNO`, `RONDA` y `HUELLA`, solo el operador. Cuatro puertas de decisión
  (preguntas de diseño, acuerdo, commit, desacuerdos), cada una con una pregunta, opciones y recomendación. "No lo
  entiendo" es una parada válida. `relevo.py` (opcional), después del piloto.
- [ ] **G5 Armonía.** Papeles fijos; nadie habla en nombre de otro; se critica la propuesta, no al autor, con evidencia;
  la última palabra técnica la tienen los datos, medidos por el revisor; una sola ronda abierta a la vez.
- [ ] **G6 Baúl de ideas en remojo** (`BAUL.md`): separado de `IDEAS.md` y de `FAILURES.md`; nada se borra; se repasa en
  cada retrospectiva y cuando algo bloquea.
- [ ] **G7 Kaizen, indicadores nuevos:** desviaciones respecto del diagrama aprobado; veces de "no lo entiendo" y vueltas;
  errores de relevo; efecto de las rondas de diseño en los hallazgos de QA; entradas del baúl promovidas, en remojo y
  descartadas.
- [ ] **G8 Orden:** (1) aprobación ✅; (2) estructura: baúl, plan, `.handoff/diseno/` y plantillas, `diagramas/`,
  manual del operador, bitácora, prompt de Gemini en borrador, `.gitignore` — hecha; revisor NO PASA
  (`revision_bloque_G.md`), corregida (2026-12-04), falta la segunda pasada; (2b) commit de la estructura, con
  aprobación; (3) piloto D-001; (4) retrospectiva en `KAIZEN.md` y ajuste en `USO-DEL-PROTOCOLO.md` §7; (5) ADR-005 y
  `.handoff/README.md`; (6) commit del piloto y de la ADR-005, con aprobación. Entre (2) y (2b) se firmó el acuerdo de
  trabajo de las tres partes (`.handoff/ACUERDO.md`), que ya rige.
- [ ] **G9 Manual del operador** (`MANUAL-OPERADOR.md`): caché de preguntas rápidas por situación, respuestas de 3
  líneas como máximo que apuntan a archivos; cada pregunta de proceso nueva se agrega al cerrar la sesión; lo verifica el
  revisor. Kaizen: aciertos y fallos de la caché.
- [ ] **G10 Cortes de sesión sin trabajo perdido.** Punto de guardado al cerrar cada paso ("Para retomar"); los informes
  de los agentes, a archivo apenas llegan; los reportes de Gemini, por secciones y marcados "INCOMPLETO" si se cortan;
  antes de una tarea larga se avisa cuánto tarda. Sin commit automático.
- [ ] **G11 Señal `uso N`.** El operador lee `/usage` y escribe `uso N`. Para Claude (consulta a la documentación de Claude Code,
  2026-12-04): el porcentaje del plan solo llega al script de la línea de estado (`rate_limits.five_hour.used_percentage`);
  ni las órdenes, ni los hooks, ni las variables de entorno lo exponen. Un script de línea de estado podría escribirlo en un
  archivo que Claude lea: cambia la configuración, va al baúl (B-016) y no se toca sin aprobación. Quien recibe `uso N`
  aplica la regla (menos de 80 %, normal; 80–89 %, nada largo; 90 % o más, cierre de emergencia) y, si es su turno,
  anota una línea en `.handoff/BITACORA-SESION.md`; si no lo es, la anota quien tenga el turno siguiente, con la hora en
  que se recibió. Antes de una tarea larga, la IA pide el número.
- [ ] **G12 Privacidad.** Nada privado en el repositorio (claves, tokens, `.env`, credenciales, configuración local,
  datos personales, capturas con escritorio u otras ventanas). `.gitignore` ampliado; antes de cada commit, lista
  explícita de archivos (sin `git add -A` ni `.`) y escaneo de patrones (`herramientas/revisar_privado.py`). Si algo se
  filtra: primero se cambia la clave, luego se limpia (decide el operador).

## H. Ponerse al día: pagar la deuda técnica del operador antes del hardware (idea del operador, 2026-12-05)

Origen: idea del operador en `IDEAS.md` (2026-12-05 16:14), aprobada por el operador ("Sí, así") el mismo día. Motivo:
la deuda técnica "ya está muy alta" (`ASSUMPTIONS.md`, 2026-12-03; B-031 del baúl) y las decisiones del hardware
(B1–B5 de `ESTADO-PREHARDWARE.md`) no deben tomarse "con bendición".

**Principio:** quien explica no evalúa. Claude explica; Gemini pregunta (como Desarrollo y QA).

- [x] **H1. Línea base.** El operador marca la columna "¿Lo entiendo?" de `gemelo/docs/divulgacion/08_mapa_tecnico.md`
      (107 filas: Sí / A medias / No). Claude cuenta el resultado; es el número de partida.
      **Hecho (2026-12-05 17:22 -0500): 107 de 107 en No** (decisión del operador: "por ahora solo opera la fe";
      conteo en la sección 9 del mapa).
- [x] **H2. Compuerta declarada antes de empezar** (la fija el operador; propuesta: quiz de cada bloque ≥ 80 % y las
      filas del mapa que tocan el hardware en "Sí" o "A medias"). Hasta cumplirla, B1–B5 no se deciden.
      **Pendiente (operador, 2026-12-05 17:24 -0500, en vez de fijar el umbral):** «Definir estrategia de mejora para resolver el grave problema de deuda tecnica del operador».
      **Decisión del operador (2026-12-05 21:17 -0500, opción A): la estrategia es una formalización dentro del H.**
      Cada bloque de H3 se estudia como una pregunta de investigación (idea del operador en `IDEAS.md`, 21:07):
      1. pregunta; 2. protocolo de búsqueda declarado antes de buscar (bases, cadenas, criterios de inclusión);
      3. búsqueda por bola de nieve y una ficha por fuente, que lee el operador; 4. síntesis en el reporte técnico;
      5. vigilancia tecnológica continua (alertas y boletín mensual). Métodos de partida, citados de memoria y sin
      comprobar: revisión sistemática de Kitchenham y Charters (2007), bola de nieve de Wohlin (2014), norma
      UNE 166006:2018; referencias en BibTeX (Zotero). **Regla:** ninguna referencia entra sin su DOI o enlace
      comprobado (el revisor lo comprueba; F-028). El mapa técnico se vuelve a contar al cerrar cada pregunta.
      El hardware espera a que termine el estudio de los 5 bloques. Borrador con inventario, tablero y pizarra en
      claude.ai (privados del operador).
      **Umbral fijado por el operador (2026-12-05 21:18 -0500), por cada uno de los 5 bloques:** quiz de Gemini ≥ 80 %, los temas
      del mapa técnico de ese bloque en Sí o A medias, y su síntesis escrita con referencias comprobadas por el revisor.
      El hardware (B1–B5) se desbloquea cuando los 5 bloques lo cumplen.
- [ ] **H3. Bloques**, en el orden en que los necesita el hardware; cada uno es una sesión de pair programming invertido
      (el operador maneja, la IA navega):
  1. El modelo de Deneubourg y la feromona → B5.
  2. El protocolo (mensajes, bits, JSON o binario) → B1, B2.
  3. El agente y la madre → B3.
  4. El diseño D-001 y NetLogo → B-028.
  5. El método (pruebas, mutantes, paridad, QA) → leer los informes sin depender de la fe.
- [ ] **H4. Por bloque:** Claude prepara la explicación con diagrama y guía al operador mientras él corre comandos o
      cambia parámetros; Gemini prepara un quiz en NotebookLM con los archivos del bloque; opcional, una página de
      práctica de Claude (artefacto privado en claude.ai). Las respuestas equivocadas vuelven como la siguiente
      explicación, sin corregirlas al paso.
- [ ] **H5. Registro** de cada sesión (fecha, bloque, resultado del quiz, qué quedó flojo) y repaso de la línea base.
- [ ] **H6. Privacidad:** a NotebookLM o a claude.ai solo van archivos del repositorio, pasados antes por
      `herramientas/revisar_privado.py`; ninguna captura de pantalla sin mirarla antes (F-041).

Las sesiones se registran en `ESTUDIO.md` (creado en T0, 2026-12-05 22:08 -0500), que es también la única puerta del operador.
