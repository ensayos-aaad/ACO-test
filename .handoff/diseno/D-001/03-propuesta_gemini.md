Respuesta a S-D001-03
Gemini (Antigravity) · 2026-12-04 20:01 -0500 (del reloj) · versión leída: `.handoff/diseno/D-001/01-preguntas.md` (`e6d2d1ddaa6aa0f28a26d824756fb1e5f1d44978955f431d5133e908f5a6c6d3`), `.handoff/diseno/README.md`, `.handoff/plantillas/diseno_propuesta.md` · huella comprobada: sí

# Ronda D-001 — propuesta de Gemini

- **Escrita a ciegas:** sí (no abrí `02-propuesta_claude.md`, `.handoff/diseno/D-001/02-sondeo/` ni `diagramas/*/D-001_*` antes de emitir y entregar la huella de este archivo; solo consulté `01-preguntas.md`, el código existente del gemelo, los registros del repositorio, `referencia/simulaciones/ejemplo5/mundo2.nlogox` y mi propio sondeo técnico independiente en `%TEMP%/aco-qa/D-001/`).

## Resumen (máximo 5 líneas)

Propongo implementar el artefacto 16 en `gemelo/netlogo/` con un modelo NetLogo 7.0.4 (`aco_mundo.nlogox`) que ejecuta **todas las reglas del mundo en sus patches** (P1 a) y dirige el reloj por tick (P4 a), conectado vía la extensión `py` a un adaptador determinista sin hilos (`gemelo/netlogo/puente.py`) que reutiliza sin cambios `Agente`, `Madre`, `CanalMemoria` y `protocolo` para cualquier YAML y modo de madre (P3 b).
En cada tick, NetLogo empaqueta las `PERCEPCION` (18 bytes c/u) de los agentes activos y las envía en **un solo lote** al puente, recibiendo de vuelta las `ACCION` (9 bytes c/u) codificadas en binario del protocolo real (P5 b), sin usar `Mundo` de Python durante la corrida.
Mi sondeo real con `NetLogo_Console.exe --headless` (NetLogo 7.0.4 + `aco-gemelo` Python 3.12.7) demostró **paridad IEEE-754 exacta** tras 6 000 ticks de evaporación (`diff = 0.000e+00`) y descubrió dos trampas críticas: (1) `round` en NetLogo redondea `0.5` hacia arriba (`[1, 2, 3, 4]`), rompiendo P2 frente a Python (`[0, 2, 2, 4]`), lo cual se resuelve con `redondear-par`; (2) `netlogo-headless.bat` falla con `JAVA_HOME` en Java 8, mientras `NetLogo_Console.exe --headless` corre limpio con su JRE embebido.
También medí el costo del puente (B-018): 1 llamada en lote con cadenas hexadecimales tarda **1,71 ms/tick** (~10,3 s para 6 000 ticks), frente a **5,99 ms/tick** con listas de bytes y **10,19 ms/tick** con 6 llamadas individuales.
El diseño incluye 7 criterios verificables (`N-1` a `N-7`), corredor headless de paridad tick a tick contra `Simulacion.correr()` (P2 a) y 4 puntos `POR DECIDIR` explícitos para el acuerdo.

## Diagramas

### 1. Componentes (solo lo nuevo y sus enlaces con lo existente)

```mermaid
flowchart LR
  subgraph NL["NetLogo 7.0.4 (NUEVO: gemelo/netlogo/aco_mundo.nlogox)"]
    GUI["GUI / BehaviorSpace\nsetup · go · paso · YAML · semilla · modo\n[NUEVO]"]
    PATCH["Patches del mundo\nclase · feromona · evaporar · redondear-par\nobstáculos · 8 vecinos sin cortar esquinas\n[NUEVO]"]
    TURT["Tortugas (agentes + verificadora)\nid · x,y · ok? · bloqueadas\n[NUEVO]"]
    CODNL["Empaquetador binario NetLogo\nPERCEPCION (18 B) · ACCION (9 B)\n[NUEVO]"]
    GUI --> PATCH
    GUI --> TURT
    PATCH <--> CODNL
    TURT <--> CODNL
  end

  EXT["Extensión py de NetLogo 7.0.4\npy:setup -> aco-gemelo/python.exe\n1 cruce en lote/tick (hex o list[int]: POR DECIDIR)\n[EXISTE: NetLogo 7.0.4/extensions/py]"]

  subgraph PY["Proceso Python (aco-gemelo 3.12.7)"]
    PUENTE["PuenteNetLogo\nsetup YAML · fases · reloj pasivo · B4/FIN\n[NUEVO: gemelo/netlogo/puente.py]"]
    CODPY["protocolo.codec\nde_binario · a_binario · Contexto\n[EXISTE: protocolo/codec.py:394-425]"]
    CANAL["CanalMemoria\nbuzones · retardo · pérdida · tráfico fam 0–3\n[EXISTE: canal/canal.py:79-226]"]
    AG["Agente (exploradoras + verificadora)\npaso() no bloqueante\n[EXISTE: agente/agente.py:130-493]"]
    MAD["Madre (4 modos, memoria en bytes)\npaso() cada delta_t\n[EXISTE: madre/madre.py:70-258]"]
    CFG["config.py\ncargar · config_ensayo · crear_mundo (solo geometría en setup)\n[EXISTE: config.py:48-154]"]
  end

  subgraph VER["Verificación y pruebas (fuera de corrida GUI)"]
    RUN["Corredor headless + comparador P2\nNetLogo_Console.exe --headless\n[NUEVO: gemelo/netlogo/correr_netlogo.py]"]
    REF["Simulacion.correr('determinista') + Mundo\nSolo referencia para comparar P2\n[EXISTE: motor/simulacion.py:200-444]"]
    TST["Suite pytest\nunitarias puente + integración headless\n[NUEVO: gemelo/tests/test_netlogo.py]"]
  end

  CODNL <-->|"tramas binarias PERCEPCION/ACCION"| EXT
  EXT <-->|"py:set / py:runresult"| PUENTE
  PUENTE -->|"solo en setup"| CFG
  PUENTE <--> CODPY
  PUENTE <--> CANAL
  CANAL <--> AG
  CANAL <--> MAD
  RUN -->|"invoca headless"| GUI
  RUN -->|"compara tick a tick"| REF
  TST --> PUENTE
  TST --> RUN
```

### 2. Secuencia (setup, un tick en `go` y cierre)

```mermaid
sequenceDiagram
  participant OP as Operador / Headless
  participant NL as NetLogo (aco_mundo.nlogox)
  participant PY as PuenteNetLogo (puente.py)
  participant CH as CanalMemoria + codec
  participant AG as Agentes + Madre

  OP->>NL: setup (YAML, semilla, modo, ruta-python)
  NL->>PY: py:setup (aco-gemelo) + iniciar(config, semilla, modo)
  PY->>PY: cargar YAML, crear geometría inicial, instanciar Canal, Agentes, Madre (INICIO si con_madre)
  PY-->>NL: geometría inicial (ancho, alto, obstaculos, inicio, meta, rho, tau_max, unidad_deposito, n_agentes, limite) + activos_t0
  NL->>NL: resize-world 0..ancho-1 0..alto-1, inicializar patches (pycor = alto-1-y) y tortugas en inicio

  loop Cada tick (botón go o step)
    NL->>NL: Si terminado? -> stop
    NL->>NL: Para cada id en activos (ordenado): construir PERCEPCION binaria (18 B, redondear-par)
    NL->>PY: paso_tick(tramas_PERCEPCION_lote) [1 solo cruce por tick]
    PY->>CH: canal.avanzar(t); de_binario(trama) -> validar + actualizar pos[dst] + canal.enviar(PERCEPCION)
    loop Cada actor en orden fijo (exploradoras + verificadora si existe)
      PY->>AG: agente.paso(t) (recibe PERCEPCION/madre, envía ACCION y ESTADO/FRAGMENTO/DANZA)
    end
    PY->>CH: recibir(ID_MUNDO) -> ordenar ACCION por src -> a_binario(msg) (9 B c/u)
    PY->>AG: madre.paso(t) (lee canal y actúa si toca delta_t)
    PY->>PY: t += 1; revisar _avanzar_fase() para siguiente tick (soltar, lanzar verificadora o cerrar)
    alt Ensayo continúa
      PY-->>NL: {acciones_binarias, nuevos_activos, lanzar_verificadora?, terminado: false}
      NL->>NL: Aplicar cada ACCION en orden por src (depositar saturado en tau_max, mover 8-vecinos sin cortar esquinas, ok?, bloqueadas)
      NL->>NL: Evaporar feromona en patches libres: tau <- tau * (1 - rho)
      NL->>NL: Si lanzar_verificadora -> crear tortuga n+1 en inicio; actualizar vista y tick
    else Ensayo termina (verificada / verificadora_fallo / abortado / limite)
      PY->>CH: Si con_madre y verificadora: vaciar retardos (B4); enviar FIN; entregar FIN a actores
      PY-->>NL: {acciones_binarias, terminado: true, resumen_resultado}
      NL->>NL: Aplicar últimas ACCION + evaporar + tick; marcar terminado? = true; stop
    end
  end
```

### 3. Estados del ensayo en NetLogo (`aco_mundo.nlogox`)

```mermaid
stateDiagram-v2
  [*] --> SinConfigurar: Abrir modelo .nlogox
  SinConfigurar --> ErrorPuente: py:setup o YAML inválido
  SinConfigurar --> Listo: setup OK (tick 0, patches y tortugas creados)
  Listo --> Terminado: limite == 0 (cierre inmediato al primer go o en setup)
  Listo --> Colonia: go / paso (tick 0 -> 1)
  Colonia --> Colonia: tick < limite y exploradoras activas
  Colonia --> Verificacion: todas exploradoras ASENTADA (crear tortuga verificadora n+1)
  Colonia --> Terminado: todas ASENTADA/FALLIDA sin asentarse (abortado) o tick == limite
  Verificacion --> Verificacion: verificadora en curso y tick < limite
  Verificacion --> Terminado: verificadora ASENTADA (verificada) / FALLIDA (verificadora_fallo) / tick == limite
  Terminado --> Terminado: pulsar go (no-op, stop inmediato)
  Terminado --> Listo: nuevo setup (clear-all + reinicio limpio)
  ErrorPuente --> Listo: corregir parámetro y pulsar setup
```

## Componentes y responsabilidades

| Componente | EXISTE / NUEVO / POR DECIDIR | Qué hace | Archivo |
|---|---|---|---|
| `Agente` (exploradora y verificadora) | **EXISTE** | Recibe `PERCEPCION` y mensajes de la madre por `Canal`; devuelve `ACCION` y envía `ESTADO`, `FRAGMENTO`, `DANZA`, `PIDE_RESCATE`, `PIDE_RUTA`. No se modifica. | `gemelo/aco_gemelo/agente/agente.py:130-493` |
| `Madre` (4 modos + memoria en bytes) | **EXISTE** | Consolida informes cada `delta_t` dentro de su presupuesto de bytes; envía `RECLUTA`, `RUTA`, `MAPA`. No ve el mundo; no se modifica. | `gemelo/aco_gemelo/madre/madre.py:70-258` |
| `CanalMemoria` | **EXISTE** | Buzones, retardo, pérdida reproducible por emisor, difusión por radio (usando `posicion(i)`) y contadores de tráfico por familia 0–3. No se modifica. | `gemelo/aco_gemelo/canal/canal.py:79-226` |
| Codificador binario (`a_binario`, `de_binario`, `Contexto`) | **EXISTE** | Empaqueta y valida `PERCEPCION` (18 bytes) y `ACCION` (9 bytes) alineados a bytes. No se modifica. | `gemelo/aco_gemelo/protocolo/codec.py:160-170,394-425` |
| Carga YAML y generación de geometría (`cargar`, `config_ensayo`, `crear_mundo`) | **EXISTE** | Valida YAML y genera el mapa reproducible (`L`, `aleatorio`, `puente_doble`, `personalizado`). En `setup` entrega la geometría estática inicial a NetLogo. | `gemelo/aco_gemelo/config.py:48-154` |
| `Mundo` y `Simulacion` (referencia) | **EXISTE** | Referencia de verificación para P2 (`Simulacion.correr("determinista")`); **no** participan en la simulación de NetLogo después de `setup`. | `gemelo/aco_gemelo/mundo/mundo.py:43-251`, `gemelo/aco_gemelo/motor/simulacion.py:200-444` |
| Modelo NetLogo 7.0.4 (`aco_mundo.nlogox`) | **NUEVO** | Mundo en patches (`pxcor = x`, `pycor = alto - 1 - y`), reglas físicas (depósito saturado en `tau_max`, 8 vecinos sin cortar esquinas, `evaporar` `tau * (1 - rho)`, cuantización `q4` con `redondear-par`), empaquetado/desempaquetado binario `PERCEPCION`/`ACCION`, controles GUI y experimento BehaviorSpace para headless. Escrito desde cero (sin código de Wilensky, R1). | `gemelo/netlogo/aco_mundo.nlogox` |
| Adaptador Python (`PuenteNetLogo`) | **NUEVO** | Un solo proceso sin hilos. En `setup` carga YAML y devuelve geometría inicial + estado tick 0 (sin retener `Mundo` para feromona/movimientos). En cada tick recibe lote binario de `PERCEPCION`, decodifica/valida con `de_binario`, actualiza `pos[dst]` para `CanalMemoria`, entrega en `CanalMemoria`, corre `agente.paso(t)` y `madre.paso(t)`, extrae `ACCION` ordenadas por `src` en binario (`a_binario`), gestiona fases (`salida_cada`, verificadora, `abortado`, `limite`, vaciado B4 y `FIN`). | `gemelo/netlogo/puente.py` |
| Corredor headless y comparador P2 | **NUEVO** | Lanza `NetLogo_Console.exe --headless` sobre `aco_mundo.nlogox` con escenario/semilla/modo, recoge traza tick a tick (posiciones, feromona, bloqueadas y resultado) y compara contra `Simulacion.correr("determinista")`. | `gemelo/netlogo/correr_netlogo.py` |
| Pruebas automáticas de NetLogo y puente | **NUEVO** | Pruebas unitarias de `PuenteNetLogo` (sin requerir NetLogo, inyectando tramas binarias) + pruebas de integración reales con `NetLogo_Console.exe --headless` (se saltan con `pytest.skip` solo si NetLogo no existe en la máquina). | `gemelo/tests/test_netlogo.py` |
| Documentación y guía de reproducción | **NUEVO** | Instrucciones de uso GUI/headless, trampas Windows (`NetLogo_Console.exe` vs `netlogo-headless.bat` con Java 8; `aco-gemelo` por F-005) y nueva sección en `gemelo/REPRODUCIR.md` (artefacto 17). | `gemelo/netlogo/README.md`, `gemelo/REPRODUCIR.md` |
| **D-1:** Codificación de tramas en el cruce `py` (`hex` vs `list[int]`) | **POR DECIDIR** | Ambos llevan los bytes exactos del protocolo (P5 b). Sondeo medido: `hex` tarda **1,71 ms/tick** (~10,3 s / 6 000 ticks) vs `list[int]` **5,99 ms/tick** (~36 s / 6 000 ticks). **Recomendación:** aceptar ambos en `puente.py` y usar `hex` desde NetLogo por el factor 3,5×. | `gemelo/netlogo/puente.py`, `aco_mundo.nlogox` |
| **D-2:** Compartir lógica de fases vs encapsular en `puente.py` | **POR DECIDIR** | Reutilizar `_avanzar_fase`/`_resultado` extrayendo un helper en `motor/simulacion.py` vs mantenerlo aislado en `gemelo/netlogo/puente.py`. **Recomendación:** mantenerlo en `puente.py` para no tocar `aco_gemelo/motor/` (cero riesgo de regresión en las 536 pruebas ni en `comparar_con_cc92c26.py`). | `gemelo/netlogo/puente.py` |
| **D-3:** Subcomando CLI `aco_gemelo netlogo` | **POR DECIDIR** | Agregar subcomando en `aco_gemelo/__main__.py` vs dejar `gemelo/netlogo/correr_netlogo.py` como script independiente. **Recomendación:** script independiente primero (menor acoplamiento con el paquete base; fácil de conectar después si se desea). | `gemelo/netlogo/correr_netlogo.py` |
| **D-4:** Ruta por defecto de `python.exe` en `aco_mundo.nlogox` | **POR DECIDIR** | Input `ruta-python` en GUI con lectura de variable de entorno `ACO_PYTHON` (sin quemar `C:/Users/Usuario/...`, B-015) vs valor por defecto editable en el widget de NetLogo. **Recomendación:** leer `ACO_PYTHON` si `ruta-python` está vacío y documentar el ajuste de una línea en `gemelo/netlogo/README.md` y `REPRODUCIR.md`. | `gemelo/netlogo/aco_mundo.nlogox` |

### Detalle del protocolo binario en NetLogo (alineación exacta a bytes)

Verificado en `gemelo/aco_gemelo/protocolo/codec.py:160-170,225,400-405`: ningún campo de `PERCEPCION` ni `ACCION` cruza fronteras de byte, lo que permite empaquetar y desempaquetar en NetLogo con aritmética entera simple sin librerías externas:

- **`PERCEPCION` (18 bytes):**
  - Bytes 0–6 (cabecera larga): `[0, 254, dst, 0, floor(t/256), t mod 256, 0]` (con `t = tick mod 65536`).
  - Byte 7: `pos = y * 16 + x` (con `x = pxcor`, `y = alto - 1 - pycor`).
  - Byte 8: `128` si `ok?` es verdadero, `0` si falso (`ok << 7`).
  - Bytes 9–17 (9 celdas: propia + 8 vecinas en orden `0:N (0,-1), 1:E (+1,0), 2:S (0,+1), 3:O (-1,0), 4:NE (+1,-1), 5:SE (+1,+1), 6:SO (-1,+1), 7:NO (-1,-1)`): `clase * 64 + ocupada * 32 + nido * 16 + fero`, donde `fero = redondear-par (15 * tau / tau_max)` si `tau_max > 0` si no `0`, y `ocupada = 1` si existe otra tortuga (activa o esperando en el nido, igual que `simulacion.py:175`) en esa celda.
- **`ACCION` (9 bytes):**
  - Bytes 0–6 (cabecera larga): `[2, src, 254, seq, t_hi, t_lo, 0]`.
  - Byte 7: `accion = floor(b7 / 64)` (0 quieto, 1 mover, 2 depositar y mover, 3 depositar sin mover); `dir = floor((b7 mod 64) / 8)` (0–7).
  - Byte 8: `deposito = b8` (0–255; suma `deposito * unidad_deposito` saturado en `tau_max` antes de mover).

## Criterios propuestos (declarados antes del código)

| Id | Criterio | Cómo se mide | Umbral |
|---|---|---|---|
| **N-1** | **Mundo autónomo en los patches (P1 a):** toda regla física (obstáculos, 8 vecinos sin cortar esquinas, depósito saturado en `tau_max`, cuantización `q4` con `redondear-par`, evaporación `tau * (1 - rho)`) se ejecuta en `aco_mundo.nlogox`; `PuenteNetLogo` no usa `Mundo` durante la corrida. | Inspección de código + prueba unitaria que verifica que `PuenteNetLogo` no mantiene referencia a `Mundo` tras `setup` + prueba de choque en esquina diagonal y saturación en NetLogo headless. | 100 % PASA; 0 referencias a `Mundo` en el bucle de ticks |
| **N-2** | **Protocolo binario real fuera de memoria (P5 b):** entre NetLogo y Python solo viajan tramas binarias válidas de `PERCEPCION` (18 B) y `ACCION` (9 B) validadas por `de_binario`/`a_binario`; rechaza tramas corruptas o truncadas con error explícito. | Espía en `PuenteNetLogo` que verifica longitud exacta (18 B / 9 B) y round-trip `a_binario(de_binario(raw)) == raw` en cada mensaje + prueba negativa con trama truncada/alterada. | 100 % tramas válidas; 0 diccionarios en el cruce de tick |
| **N-3** | **Paridad exacta tick a tick contra el gemelo (P2 a, P3 b):** misma secuencia de posiciones por agente/verificadora, misma feromona en todos los patches y mismo `Resultado` (`motivo`, `ticks_asentadas`, `ticks_total`, `largo_verificado`, `ruta_verificada`, `bloqueadas`, `trafico`, `memoria_madre`) frente a `Simulacion.correr("determinista")`. | Corridas headless con `correr_netlogo.py` en `default.yaml`, `aleatorio.yaml`, `puente_doble.yaml` y un escenario `personalizado`, cubriendo los 4 modos de madre (`ausente`, `pista_de_baile`, `rescate`, `difusion`) + 1 caso con `p_perdida = 0.2, retardo = [1, 3]`, con al menos 3 semillas cortas y 1 ensayo completo hasta verificación por escenario. | Posiciones 100 % idénticas en cada tick; `max |tau_nl - tau_py| <= 1e-12` (igualdad exacta en `round(..., 6)`); campos de `Resultado` 100 % iguales |
| **N-4** | **Reloj en NetLogo y `py:setup` con `aco-gemelo` (P4 a):** NetLogo dirige `setup` y `go` usando `aco-gemelo` (Python 3.12.7), soporta `resize-world` por escenario, doble `setup` sin error y ejecución en headless (`NetLogo_Console.exe --headless`) y GUI visible (`NetLogo.exe`). | Prueba headless comprobando `sys.version == 3.12.7`, doble `setup`, y al menos 2 dimensiones distintas (`8×8` y `puente_doble`); verificación manual/captura en GUI visible (sin escritorio ni otras ventanas, acuerdo 4.7). | `EXIT = 0` en headless; GUI visible abre, corre y cierra limpiamente |
| **N-5** | **Casos límite completos:** `limite = 0` (termina sin avanzar tick), `limite = 1`, `salida_cada = 0` y `salida_cada = 1`, cierre por `verificada`, `verificadora_fallo`, `abortado` y `limite`, acción bloqueada (`ok = 0` suma `bloqueadas`), y `tick >= 65536` (`tick % 65536`). | Pruebas unitarias en `test_netlogo.py` (todos los casos) + integración headless para `limite = 0`, `limite = 1`, acción bloqueada y cierre `verificada`/`limite`. | 100 % PASA; `go` tras cierre es no-op |
| **N-6** | **Rendimiento medido del puente (B-018):** latencia por tick con 6 agentes medida con reloj y método declarado (F-035). | Medición en `NetLogo_Console.exe --headless` sobre `default.yaml` (6 agentes, 200+ ticks) con 1 cruce en lote por tick. | ≤ 10 ms/tick (objetivo ≤ 3 ms/tick con hex) |
| **N-7** | **Sin regresiones ni dependencias nuevas (R1):** `gemelo/environment.yml` sin cambios; sin código copiado de Ants de Wilensky; suites y comparadores existentes intactos. | `pytest` en `gemelo/` (536 + nuevas), `oraculo` (7), `.handoff/pruebas_qa` (191), `reproducir/comparar.py --completo` y `docs/informes/comparar_con_cc92c26.py`. | 100 % PASA; 0 cambios en `environment.yml` |

## Riesgos y lo que no se sabe

| Riesgo o incógnita | Cómo se despeja | Costo |
|---|---|---|
| **Redondeo `round` en NetLogo vs Python** (half-up vs half-to-even en `feromona_q4`): ya demostrado en sondeo (`nl=[1 2 3 4]` vs `py=[0 2 2 4]`). | Implementando `redondear-par` en NetLogo (ya verificado en sondeo: `par=[0 2 2 4] == py`). | Bajo (~6 líneas NetLogo; ya probado) |
| **`netlogo-headless.bat` falla en esta máquina** porque `JAVA_HOME` apunta a Java 8 (`AdoptOpenJDK\jdk-8.0.292.10-hotspot`). | Usar `C:\Program Files\NetLogo 7.0.4\NetLogo_Console.exe --headless` (ya verificado en sondeo: `EXIT = 0`), o fijar `JAVA_HOME` al subdirectorio `runtime/` de NetLogo solo en el subproceso. Documentar en `REPRODUCIR.md`. | Bajo (1 constante/detector de binario) |
| **Deriva de 1 ULP cerca de `.5` en `15 * tau / tau_max`** en ensayos largos con `rho > 0` y muchos depósitos heterogéneos. | Ya comprobamos `diff = 0.000e+00` en 6 000 ticks de evaporación con depósitos `1/255`; validar en ensayos reales completos de `default.yaml`, `aleatorio.yaml` y `puente_doble.yaml`. Si un escenario puntual divergiera por 1 ULP, activar plan de respaldo P2 c) (documentado). | Medio (corrida de pruebas completas en D-001) |
| **Latencia en GUI visible de NetLogo** (repintado de patches y tortugas a 30 fps frente a headless): **SIN COMPROBAR**. | Medir un ensayo real en `NetLogo.exe` visible antes de entregar a QA; ajustar `view updates` ("on ticks") para evitar repintados intermedios dentro de `go`. | Bajo (~5 min al implementar) |
| **Métrica `conocimiento` y `largo_optimo` en `Resultado` sin usar `Mundo` dinámico.** | `conocimiento_del_mundo(madre, mundo)` (`simulacion.py:275`) solo consulta `ancho`, `alto` y `obstaculos` estáticos; `PuenteNetLogo` puede guardar solo esos metadatos estáticos de `setup` (o calcular `largo_optimo` una vez en `setup`) sin retener ni consultar `Mundo` en los ticks. | Bajo (~10 líneas) |
| **Ruta de `python.exe` y portabilidad (F-005, B-015):** el `python` del PATH es Python 3.11, no `aco-gemelo`; evitar quemar rutas personales en git. | Leer `ACO_PYTHON` si el input `ruta-python` está vacío; en headless `correr_netlogo.py` pasa `sys.executable`. | Bajo |
| **Licencia R1 (Ants de Wilensky es CC BY-NC-SA, incompatible con GPL).** | Escribir `aco_mundo.nlogox` 100 % desde cero usando solo formas integradas de NetLogo (`default`, `circle`, `square`, `triangle`) y la paleta del gemelo (`visual.COLORES`). | Nulo |
| **Orden de lectura de `PERCEPCION` al inicio del tick 0 cuando `limite = 0` o `salida_cada > 0`.** | En `Simulacion.avanzar()` (`simulacion.py:426-439`), `_avanzar_fase()` corre **antes** de `enviar_percepciones`: con `limite = 0` no se envía ninguna `PERCEPCION`; con `salida_cada > 0`, los agentes inactivos están en `pos` (ocupando el nido para `ocupada`) pero no reciben `PERCEPCION`. Replicar exactamente ese orden en `setup`/`go` y cubrirlo en `N-5`. | Bajo |

## Técnicas y librerías

| Qué | Dónde | Por qué |
|---|---|---|
| Extensión oficial `py` de NetLogo 7.0.4 (`py:setup`, `py:set`, `py:run`, `py:runresult`) | `gemelo/netlogo/aco_mundo.nlogox` | Ya incluida en NetLogo 7.0.4 (`CHECKLIST-ENTORNO.md:49`); evita instalar `pynetlogo` (P4 a) |
| `NetLogo_Console.exe --headless` + BehaviorSpace embebido en `.nlogox` | `gemelo/netlogo/correr_netlogo.py`, `gemelo/tests/test_netlogo.py` | Corre pruebas automatizadas sin abrir GUI y evita el conflicto de `netlogo-headless.bat` con `JAVA_HOME` (Java 8) |
| Codificación binaria nativa en NetLogo + `aco_gemelo.protocolo` (`a_binario`, `de_binario`) | `aco_mundo.nlogox` ↔ `gemelo/netlogo/puente.py` | Cumple P5 b con el protocolo binario real (18 B y 9 B alineados a byte) y valida cada trama en la frontera |
| Lote único por tick (`1 llamada py:runresult / tick`) | `aco_mundo.nlogox` ↔ `gemelo/netlogo/puente.py` | Reduce el costo del puente de 10,19 ms/tick (6 llamadas) a 1,71 ms/tick (hex) o 5,99 ms/tick (listas) |
| Reportero `redondear-par` (half-to-even) en NetLogo | `gemelo/netlogo/aco_mundo.nlogox` | Iguala `round()` de Python 3 (`mundo.py:197`) evitando divergencias de `feromona_q4` en puntos medios `.5` |
| Transformación de ejes `pxcor = x`, `pycor = alto - 1 - y` | `gemelo/netlogo/aco_mundo.nlogox` | Mantiene el norte arriba (`y = 0`) como en `mundo.py:6`, `visual.py` y los visores Tk/pygame |

## Afirmación → fuente

| Afirmación | Tipo (cifra / mecanismo / dato) | Fuente |
|---|---|---|
| Decisiones P1=a, P2=a, P3=b, P4=a, P5=b aprobadas por el operador | dato | `.handoff/diseno/D-001/01-preguntas.md:19-23` |
| Formato de modelos de NetLogo 7.0.4 en esta máquina es `.nlogox` | dato | `referencia/simulaciones/ejemplo5/mundo2.nlogox:1-2` y listado de `referencia/simulaciones/` |
| `netlogo-headless.bat` falla con `EXIT=1` cuando `JAVA_HOME` apunta a Java 8 (`AdoptOpenJDK\jdk-8.0.292.10-hotspot`) | dato | `C:\Program Files\NetLogo 7.0.4\netlogo-headless.bat:7-13` y ejecución directa (2026-12-04 19:57 -0500) |
| `NetLogo_Console.exe --headless` corre `py:setup "C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe"` devolviendo Python `3.12.7` y soporta doble `py:setup` tras `clear-all` y `resize-world 0 9 0 5` (`10x6`) | dato | Sondeos independientes `%TEMP%/aco-qa/D-001/sondeo.nlogox` y `sondeo2.nlogox` (2026-12-04 19:58 y 20:00 -0500, `EXIT=0`) |
| `round` de NetLogo da `[1, 2, 3, 4]` en `(0.5, 1.5, 2.5, 3.5)` frente a `[0, 2, 2, 4]` en Python; `redondear-par` da `[0, 2, 2, 4]` | cifra | Sondeo `%TEMP%/aco-qa/D-001/sondeo.nlogox` (`ROUNDS=nl=[1 2 3 4] par=[0 2 2 4] py=[0 2 2 4]`) y `gemelo/aco_gemelo/mundo/mundo.py:197` |
| Evaporación IEEE-754 en 6 000 ticks (`1/255`, `rho = 0.01`, depósitos cada 17 ticks) es exacta bit a bit entre NetLogo y Python (`diff = 0.000e+00`) | cifra | Sondeo `%TEMP%/aco-qa/D-001/sondeo.nlogox` (`EVAP=exact=True diff=0.000e+00 nl=0.021260142458437607 py=0.021260142458437607`) |
| La extensión `py` convierte `bytes` de Python a lista NetLogo (`OK:[0 254 1 0 0 1 0 17 128]`) | dato | Sondeo `%TEMP%/aco-qa/D-001/sondeo.nlogox` (`BYTES_DIRECT`) |
| Latencia medida (100 ticks × 6 agentes con `de_binario`/`a_binario`): lote hex `1,71 ms/tick`, lote lista `5,99 ms/tick`, 6 llamadas/tick `10,19 ms/tick` | cifra | Sondeo `%TEMP%/aco-qa/D-001/sondeo.nlogox` (`MS_TICK_LOTE_HEX`, `MS_TICK_LOTE_LIST`, `MS_TICK_6CALLS_LIST`) |
| `PERCEPCION` mide 18 bytes y `ACCION` mide 9 bytes, ambos alineados a byte; `celda_a_byte` es `(y << 4) \| x` | mecanismo | `gemelo/aco_gemelo/protocolo/codec.py:34-39,160-170,225` |
| En `Simulacion.avanzar()` el orden por tick es: `_avanzar_fase`, `canal.avanzar`, `enviar_percepciones` (con `ocupada` sobre todos los `pos`, incluidos inactivos en el nido), `agente.paso`, `aplicar_acciones` ordenadas por `src`, `madre.paso`, `evaporar` | mecanismo | `gemelo/aco_gemelo/motor/simulacion.py:165-198,259-270,426-443` |
| Un agente `ASENTADA` o `FALLIDA` sigue recibiendo `PERCEPCION` y responde `_quieto()` | mecanismo | `gemelo/aco_gemelo/agente/agente.py:218-219` |
| La madre no ve el mundo; solo recibe mensajes por el canal; al cerrar con verificadora vacía retardos (B4) | mecanismo | `gemelo/aco_gemelo/madre/madre.py:3-5` y `gemelo/aco_gemelo/motor/simulacion.py:336-345` |
| Latencia en GUI visible de NetLogo (`NetLogo.exe`) | dato | **SIN COMPROBAR** (el sondeo se ejecutó solo en `NetLogo_Console.exe --headless`) |

---

### Siguiente paso (para `ESTADO.md` cuando vuelva el turno)

- **Paso terminado:** D-001, paso 3 (`03-propuesta_gemini.md` escrita a ciegas).
- **Qué le toca al operador:** anotar la huella sha256 de `.handoff/diseno/D-001/03-propuesta_gemini.md` en el campo `HUELLA` de `.handoff/ESTADO.md` (`03=<sha256>`) y avisar a Gemini para continuar con el paso 4 (`04-critica_gemini.md`).
