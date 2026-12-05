Ronda D-001, paso 2
Claude · 2026-12-04 19:50 -0500 (del reloj) · versión leída: `01-preguntas.md` (sha256 e6d2d1ddaa6aa0f28a26d824756fb1e5f1d44978955f431d5133e908f5a6c6d3, con las 5 respuestas) · huella comprobada: no aplica

# Ronda D-001 — propuesta de Claude

- **Escrita a ciegas:** no aplica (es la propuesta de Claude; Gemini escribe la suya sin abrir esta).
- **Diagramas y su sha256** (la huella de este archivo los cubre; el revisor los recalcula en el paso 6):

  | Archivo | sha256 |
  |---|---|
  | `diagramas/drawio/D-001_componentes_netlogo.drawio` | 7b2992e5aa93caa37c58400bf541fb0716c28a0351b799f8a54df9855958321c |
  | `diagramas/png/D-001_componentes_netlogo.png` | b38ed67605eb1112de02f501c1b6cc512a5f829b7003db271fd681a804916840 |
  | `diagramas/drawio/D-001_secuencia_tick.drawio` | 36264fd8ebdaf86afc420eccf5f52ce18b30d4bb215c5a9dd691bf12d4c5f75d |
  | `diagramas/png/D-001_secuencia_tick.png` | d42d726d5bc3440bdc4da001be254ec705b59ad45170ab28281b7e732dffca75 |
  | `diagramas/drawio/D-001_flujo_paridad.drawio` | 0aaa6d7bf3f4798c737cb1d616b34537c1663e7e94f4a4eae7860df999bbe704 |
  | `diagramas/png/D-001_flujo_paridad.png` | 6cfcb896cacb069ec85f58b3e972329af5915ad0fcfe3e445fd4882c0da81c6a |

- **Sondeo de esta propuesta** (`02-sondeo/`, también cubierto por esta huella): mediciones con NetLogo real hechas
  antes de proponer, para no afirmar sin dato (F-028).

  | Archivo | sha256 |
  |---|---|
  | `02-sondeo/sondeo.nlogox` | 889fda5e54c5f695d81bf0fc58ac959db86b03f6a64a32b86ef76b78d26dd48f |
  | `02-sondeo/sondeo_py.py` | 36f9581d92e016b14b7b1a6b2361ce0060324347ced6a580536827ada3fe6b0c |
  | `02-sondeo/correr.py` | abf577f468c8cb43d536ffc2544e1c52271637d30e37b0311a7dcbb7e2e32b8e |
  | `02-sondeo/resultado.json` | a6af28f96cdb3057630b0499717e2edd8984dae3b6d806c078d78fd84ffc495b |

## Resumen (máximo 5 líneas)

NetLogo 7.0.4 tiene el mundo: los patches guardan la feromona y las reglas de `mundo.py` se escriben en NetLogo. Los
agentes, la madre y el canal siguen en Python, sin reescribir; los une `gemelo/netlogo/puente.py`. El botón `go` lleva el
reloj y hace dos viajes por tick con la extensión `py`, en los que solo cruzan los bytes del protocolo (`PERCEPCION`,
18 B; `ACCION`, 9 B). La prueba de paridad compara con el gemelo determinista, tick a tick, las tres configuraciones.
El sondeo dio decimales y bytes idénticos, pero el redondeo de NetLogo difiere del de Python y hay que escribir uno al par.

## Diagramas

![Componentes](../../../diagramas/png/D-001_componentes_netlogo.png)

![Un tick](../../../diagramas/png/D-001_secuencia_tick.png)

![Paridad](../../../diagramas/png/D-001_flujo_paridad.png)

No hay diagrama de estados: el modelo NetLogo solo tiene `setup` → `go` (repetido) → fin, y los estados de los agentes
ya existen en Python (`agente/`) y no cambian (L1: solo se dibuja lo nuevo).

## Lo que midió el sondeo (2026-12-04 19:45–19:46, `02-sondeo/resultado.json`)

Corrido con NetLogo 7.0.4 sin ventana (`org.nlogo.headless.Main`, Java que trae NetLogo) y `py:setup` con el
`python.exe` del entorno `aco-gemelo`; 33,0 s en total, con el arranque.

| Qué | Resultado | Para qué sirve |
|---|---|---|
| `py:setup` con el Python del entorno | Funcionó: `sys.executable` = `~\anaconda3\envs\aco-gemelo\python.exe` | Criterio 16.2; cierra en parte B-018 |
| Feromona: depositar con tope y evaporar, 20 000 pasos en 3 casos (default: rho 0,01, tope 1, unidad 1/255; puente doble: rho 0, tope 300, unidad 1; rho 0,05) | 0 valores distintos de 60 000 | P2 a) es posible para la feromona |
| Nivel q4 con el `round` de NetLogo | 9 distintos de 20 000 en el puente doble (el primero, en el paso 207); 0 en los otros dos | NetLogo redondea los .5 hacia arriba y Python al par: `round 0.5` da 1 en NetLogo y 0 en Python; `2.5` da 3 y 2; `6.5`, 7 y 6 |
| `PERCEPCION` armada en NetLogo con aritmética | 300 de 300 iguales byte a byte a `a_binario` de Python | P5 b) es posible: NetLogo no tiene operadores de bits, pero cada vecina ocupa un byte justo |
| `ACCION` leída en NetLogo con aritmética | 512 de 512 campos iguales a los de Python | Igual |
| Costo, 6 agentes, 1000 ticks, 3 veces | Un viaje por agente: 4,6–5,1 ms por tick. Un viaje por tick (lista de 6): 1,5–1,8 ms. Llamada vacía por agente: 1,7–3,4 ms | Hay que juntar a los agentes en un viaje. Lo que hacen el agente y la madre por dentro no está en esta cifra (es lo mismo que en el gemelo) |

## Componentes y responsabilidades

| Componente | EXISTE / NUEVO / POR DECIDIR | Qué hace | Archivo |
|---|---|---|---|
| Modelo NetLogo | NUEVO | Patches (`tau`, obstáculo, nido, meta), turtles (agentes), botones `setup` y `go`, vista y monitores | `gemelo/netlogo/aco_mundo.nlogox` |
| Reglas del mundo en NetLogo | NUEVO | `percibir` (la celda propia y las 8 vecinas, en el orden de `DIRECCIONES`), `mover` sin cortar esquinas, `depositar` con tope, `evaporar`, nivel q4 **con redondeo al par** | mismo `.nlogox`; copia de `gemelo/aco_gemelo/mundo/mundo.py:117-236` |
| Códec en NetLogo | NUEVO | Arma `PERCEPCION` y lee `ACCION` con aritmética (el sondeo lo probó) | mismo `.nlogox` |
| Coordenadas | NUEVO | El gemelo usa `y` hacia abajo (`DIRECCIONES`: N = (0, −1), `mundo.py:22-31`); NetLogo, `pycor` hacia arriba. Regla única: `pxcor = x`, `pycor = alto − 1 − y` | mismo `.nlogox` |
| Puente | NUEVO | Viaje 1: recibe posición y `ok` de cada agente (y la feromona si se registra), corre la madre del tick anterior, registra, revisa la fase y responde `[terminó?, activos, nuevos]`. Viaje 2: recibe las `PERCEPCION`, las pone en el canal, corre los agentes y devuelve las `ACCION` en bytes, por agente. Guarda un espejo de posiciones para el canal (`posicion`, `simulacion.py:208-209`) y para el resultado (`bloqueadas`, `historial`) | `gemelo/netlogo/puente.py` |
| `Simulacion` | EXISTE (`motor/simulacion.py:200`) · **POR DECIDIR** | Partir `avanzar()` (`simulacion.py:417-443`) en tres pasos públicos (empezar tick, paso de los agentes, cerrar tick) que llamen tanto `avanzar()` como el puente. Es un cambio en código que ya pasó QA: el gemelo determinista debe salir idéntico (`reproducir/comparar.py --completo` y `comparar_con_cc92c26.py`). La alternativa, que el puente llame a los métodos privados (`_avanzar_fase`, `_registrar_tick`, `_resultado`), no cambia nada existente, pero queda frágil | `gemelo/aco_gemelo/motor/simulacion.py` |
| `Agente`, `Madre`, `CanalMemoria` | EXISTE, sin cambios | Igual que en el gemelo. La madre no ve el mundo (`madre/madre.py:3`) | `agente/`, `madre/`, `canal/` |
| `Mundo` de Python | EXISTE, sin cambios | Arma el escenario desde el YAML y la semilla (`config.crear_mundo`, `config.py:117`) y lo manda a NetLogo al iniciar; sirve para la prueba de paridad y para las métricas que usan la forma del mundo (`largo_optimo`, conocimiento de la madre). **No corre las reglas** | `mundo/mundo.py` |
| Corrida sin ventana | NUEVO | Como el sondeo: Java de NetLogo + `org.nlogo.headless.Main` + un experimento de BehaviorSpace armado al vuelo | `gemelo/netlogo/correr.py` |
| Prueba de paridad | NUEVO | Misma configuración y semilla en el gemelo y en NetLogo; compara cada tick; dice el primer tick distinto | `gemelo/netlogo/comparar_paridad.py` y `gemelo/tests/test_netlogo.py` |

**Orden dentro del tick** (diagrama de secuencia): es el de `Simulacion.avanzar` (`simulacion.py:430-437`: canal →
percepciones → agentes → acciones → madre → evaporar), con una diferencia: la madre del tick t corre al empezar el
t + 1, en el viaje 1. Como no ve el mundo, no debería cambiar nada; si la prueba de paridad muestra lo contrario, se
agrega un tercer viaje. Al terminar el ensayo, el puente corre la madre y el registro del último tick antes de armar el
resultado.

## Criterios propuestos (declarados antes del código)

Reemplazan a los 3 de `ARTEFACTOS.md:58` (los 3 quedan dentro de 16.1–16.3). Si se aprueban, el artefacto 16 pasa de 3
a 7 criterios y el total del proyecto, de 49 a 53.

| Id | Criterio | Cómo se mide | Umbral |
|---|---|---|---|
| 16.1 | El mundo vive en los patches | Prueba que reemplaza `percibir`, `aplicar_accion`, `depositar` y `evaporar` del `Mundo` de Python por funciones que fallan y corre un ensayo completo con NetLogo | Termina sin error: 0 llamadas |
| 16.2 | `py:setup` usa el Python del entorno | `sys.executable` informado por la sesión `py` | Igual al `python.exe` de `aco-gemelo` |
| 16.3 | Entre NetLogo y Python solo cruzan bytes del protocolo | El puente decodifica cada lista que llega con `de_binario` y cuenta tipos | 100 % `PERCEPCION` (llegan) y `ACCION` (salen); 0 errores de decodificación |
| 16.4 | Paridad tick a tick con el gemelo determinista (P2 a) | `comparar_paridad.py`: 3 configuraciones × 10 semillas; en cada tick, posición y `ok` de cada agente y feromona de cada celda (igualdad exacta de números), y el `Resultado` final | 30 de 30 idénticos; y la prueba **falla** con 4 mutantes: redondeo normal, evaporar antes de depositar, cortar esquinas, aplicar las `ACCION` en otro orden |
| 16.5 | Costo medido y publicado (F-035) | ms por tick sin ventana, por configuración, con versión, tamaño y número de ticks | **POR DECIDIR** (D8): solo publicar, o un tope |
| 16.6 | La demostración se ve | Abrir el modelo con `default.yaml`, `setup` y `go` en la pantalla real; captura; la ventana cabe en 1366 × 768 (F-033) | Se ven el mundo, la feromona y los agentes moviéndose; la ventana cabe |
| 16.7 | Sección en la guía de reproducción | `gemelo/REPRODUCIR.md` con los pasos; QA la sigue desde un clon limpio | QA llega al mismo resultado |

## Riesgos y lo que no se sabe

| Riesgo o incógnita | Cómo se despeja | Costo |
|---|---|---|
| El redondeo: NetLogo sube los .5 y Python los lleva al par (sondeo: 9 niveles distintos en el puente doble) | Un reporte `redondear-al-par` en NetLogo, más el mutante "redondeo normal" en 16.4 | Bajo |
| Dos viajes por tick no se midieron (uno, 1,5–1,8 ms con 6 agentes) | Se mide al empezar el código; con 6000 ticks como límite, 2 ms por viaje serían unos 24 s por ensayo (cuenta, no medida) | Bajo |
| Partir `Simulacion.avanzar` toca código que pasó QA | Decide el operador en D8; los dos comparadores deben dar idéntico | Medio |
| La madre corre medio tick después que en el gemelo | Lo decide 16.4; si falla, un tercer viaje | Bajo |
| Coordenadas con `y` invertida | Una sola regla de conversión; la paridad la detecta si está mal | Bajo |
| Las pruebas con NetLogo tardan (~33 s de arranque y sondeo) | Marcarlas como lentas en pytest; la suite normal no las corre | Bajo |
| La vista de NetLogo con mundos de hasta 16 × 16 (límite del protocolo, `mundo.py:67`) | Tamaño de patch fijo y captura en la pantalla real (16.6) | Bajo |
| El modelo Ants de Wilensky es CC BY-NC-SA | No se copia nada de él (R1) | — |

## Técnicas y librerías

| Qué | Dónde | Por qué |
|---|---|---|
| NetLogo 7.0.4 y su extensión `py` (socket local, JSON por línea; viene con NetLogo) | modelo y puente | Ya instalados (`CHECKLIST-ENTORNO.md:48-49`); patrón de los ejemplos 3 a 6 de la referencia |
| `org.nlogo.headless.Main` con un experimento de BehaviorSpace (`--setup-file`) y el Java que trae NetLogo | `correr.py`, pruebas | Correr sin ventana; probado en el sondeo |
| `aco_gemelo.protocolo` (`a_binario`, `de_binario`, `crear`) | puente | El códec que ya existe; NetLogo lo replica solo para `PERCEPCION` y `ACCION` |
| Aritmética en vez de operadores de bits | modelo NetLogo | NetLogo no tiene operadores de bits; el sondeo comprobó que alcanza |
| Sin dependencias nuevas de Python | — | `pynetlogo` no hace falta (P4 a) |

## Afirmación → fuente

| Afirmación | Tipo (cifra / mecanismo / dato) | Fuente |
|---|---|---|
| `py:setup` funcionó con el Python del entorno | dato | `02-sondeo/resultado.json`, campo `python` |
| 0 de 60 000 valores de feromona distintos | cifra | `resultado.json`, `decimales[*].tau_distintos` |
| 9 niveles q4 distintos en el puente doble, el primero en el paso 207 | cifra | `resultado.json`, `decimales[1]` |
| `round` de NetLogo sube los .5; Python los lleva al par | dato | `resultado.json`, `redondeo` |
| 300/300 `PERCEPCION` y 512/512 `ACCION` iguales | cifra | `resultado.json`, `percepcion_netlogo_vs_python` y `accion_leida_en_netlogo` |
| 1,5–1,8 ms por tick con un viaje; 4,6–5,1 ms con un viaje por agente | cifra | `resultado.json`, `costo` (6 agentes, 1000 ticks, 3 corridas; sin ventana) |
| `PERCEPCION` ocupa 18 bytes y `ACCION` 9 | cifra | `aco_gemelo.protocolo.tamanos.tamanos()` (corrido el 2026-12-04 entre las 19:39 y las 19:44) |
| El orden del tick del gemelo | mecanismo | `gemelo/aco_gemelo/motor/simulacion.py:430-437` |
| La madre no ve el mundo | mecanismo | `gemelo/aco_gemelo/madre/madre.py:3` |
| El canal usa las posiciones del actor del mundo | mecanismo | `simulacion.py:208-209` (`posicion=lambda i: self.actor_mundo.pos.get(i)`) |
| `y` hacia abajo en el gemelo | dato | `mundo.py:22-31` (`DIRECCIONES`, N = (0, −1)) |
| Los 3 criterios iniciales del artefacto 16 | dato | `ARTEFACTOS.md:58` |
| ~24 s por ensayo de 6000 ticks a 2 ms por viaje | cuenta, **no medida** | 6000 × 2 × 2 ms |
