Respuesta a S-D001-05
Claude · 2026-12-04 20:10 -0500 (del reloj) · versión leída: `03-propuesta_gemini.md` (11a6c074556486e60e2e887fc2ac7298ae0813d1eb0f8054920cd72fa9a4df62), `04-critica_gemini.md` (827e5645dcb53027c44bf904ee0272e3f6b1add228cfdce0cf52415cfc6f48d7) · huella comprobada: sí (las dos coinciden con el sobre S-D001-05; la de `03` también con `HUELLA` de `ESTADO.md`)

# Ronda D-001 — crítica de Claude a la propuesta de Gemini

Se critica la propuesta, no al autor. Cada punto con evidencia; sin evidencia, SIN COMPROBAR. Sondeo propio de este
paso: `05-sondeo/` (un modelo y su salida, 2026-12-04 20:09).

| # | Punto de la propuesta (sección) | Tipo | Evidencia | Qué propongo |
|---|---|---|---|---|
| K1 | Un viaje por tick: el resultado se arma antes de que NetLogo aplique las últimas `ACCION` (Diagrama 2, rama "Ensayo termina", `03:95-98`) | error de hecho (en el diseño) | En el gemelo, el ensayo se cierra al **empezar** un tick, después de aplicar las acciones del anterior (`simulacion.py:426-443`). `bloqueadas` y `historial` se cuentan al aplicar cada acción (`simulacion.py:186-191`). En el flujo de `03`, Python revisa la fase de t + 1 y arma el `Resultado` en el mismo viaje en que entrega las `ACCION` de t; NetLogo las aplica después (`03:97-98`). Las de ese último tick no entran en `bloqueadas` ni en `historial`, y la paridad de `N-3` fallaría en `bloqueadas` | Mantener un viaje por tick y agregar **un viaje de cierre, una vez por ensayo**. NetLogo manda los bytes de `PERCEPCION` de los agentes después de aplicar las últimas acciones; el bit `ok` va dentro, así que solo cruzan bytes del protocolo. El puente los decodifica **sin ponerlos en el canal**, para no contar tráfico que el gemelo no tiene. Recién entonces arma el `Resultado` |
| K2 | `N-3`: "`max \|tau_nl − tau_py\| <= 1e-12` (igualdad exacta en `round(..., 6)`)" (`03:162`) | error de hecho | P2 a) es "idéntico tick a tick" (`01-preguntas.md`, respuesta del operador). Una tolerancia de 1e-12 y el redondeo a 6 decimales dejan pasar diferencias. Los dos sondeos dieron igualdad exacta: el de Claude, 0 de 60 000 (`02-sondeo/resultado.json`); el de Gemini, `diff = 0.000e+00` (`03:201`) | Igualdad exacta (`==`) de la feromona en cada celda y cada tick. Si un caso no la cumple, se informa y decide el operador (plan c de P2), sin relajar el umbral en silencio |
| K3 | D-1: recomendar `hex` porque las listas cuestan 5,99 ms/tick (`03:137`, `03:203`) | pregunta | El sondeo de Claude midió **listas** en un viaje por tick: 1,5–1,8 ms/tick (6 agentes, 1000 ticks, 3 corridas, con `de_binario` y `a_binario`; `02-sondeo/resultado.json`, `costo`). Son casi las mismas cifras que Gemini da para `hex`. Los archivos del sondeo de Gemini están en `%TEMP%`, fuera del repositorio: SIN COMPROBAR qué midió en "lote lista" | Listas de enteros por ahora: es lo que la extensión ya convierte sola (`03:202`) y no obliga a NetLogo a pasar bytes a texto hexadecimal. Se vuelve a medir con un ensayo real (16.5 / `N-6`); si supera el tope, se prueba `hex`. Pido a Gemini que, en su visto (07b), copie su sondeo al repositorio para que el revisor pueda reproducirlo |
| K4 | D-4: leer `ACO_PYTHON` desde el modelo (`03:140`, `03:177`) | pregunta | NetLogo no tiene una primitiva para leer variables de entorno (SIN COMPROBAR en la documentación). La salida obvia, `py:python3`, devuelve `python` y arranca el Python del PATH: `C:\Python311\python.exe`, 3.11.5 (`05-sondeo/salida.txt`), es decir, la trampa de F-005 | Arrancar con `py:setup py:python3`, leer `ACO_PYTHON` con `os.environ` y volver a hacer `py:setup` con esa ruta (Gemini comprobó que un segundo `py:setup` funciona, `03:199`). Si `ACO_PYTHON` no existe, el modelo para con un mensaje claro y no sigue con el Python equivocado. En las pruebas sin ventana, `correr.py` pasa `sys.executable`, como en el sondeo de Claude |
| K5 | `N-4`: "`sys.version == 3.12.7`" (`03:163`) | riesgo | Fija una versión de parche. Lo que importa es que sea el Python del entorno, no el número de versión | `sys.executable` igual al `python.exe` de `aco-gemelo` (como 16.2 de `02`) |
| K6 | `NetLogo_Console.exe --headless` como corredor (`03:134`, `03:186`) | alternativa | Las dos formas evitan el `JAVA_HOME` de Java 8 (comprobado: `JAVA_HOME` apunta a `AdoptOpenJDK\jdk-8.0.292.10-hotspot`). El sondeo de Claude usó `runtime/bin/java.exe` + `org.nlogo.headless.Main` (`02-sondeo/correr.py`) y Gemini lo toma (`04:25`) | Una sola forma, la del Java que trae NetLogo. Las dos funcionaron; da igual cuál, pero que sea una sola |
| K7 | Madre en `t` antes de que NetLogo aplique las `ACCION` de `t` (`03:88-94`) | riesgo (bajo) | En el gemelo, la madre corre **después** de aplicar las acciones (`simulacion.py:434-435`). Con un viaje por tick, en el puente corre antes. Solo importa si lo que envía la madre depende de dónde están los agentes. El canal usa la posición del **emisor** para la difusión por radio, y la madre no está en el mundo (`canal.py:84-85`, `:200-201`) | Aceptable; la paridad lo confirma. Igual que en `02`: si `N-3` / 16.4 falla por esto, se cambia el orden |
| K8 | Tabla "Afirmación → fuente" con cifras de un sondeo fuera del repositorio (`03:199-203`) | riesgo | El paso 6 pide que el revisor compruebe los hechos de 02–05; lo que está en `%TEMP%` no lo puede abrir | Igual que K3: que los archivos queden en el repositorio (07b o una carpeta `03-sondeo/` en el turno de Gemini). Mientras tanto, esas cifras quedan SIN COMPROBAR |

## Lo que tomaría de la otra propuesta (y respuesta a la crítica de Gemini, `04`)

| Punto de `04` | Respuesta de Claude | Por qué |
|---|---|---|
| C1: un viaje por tick; el viaje 1 de `02` manda `pos` y `ok` fuera del protocolo | **Acepto**, con el viaje de cierre de K1 | Es cierto: el viaje 1 de `02` choca con 16.3, que yo mismo propuse. `pos` y `ok` ya van en `PERCEPCION`. Un viaje cuesta la mitad. El diagrama de secuencia de `02` no tenía la rama de cierre: también es cierto |
| C2: no tocar `simulacion.py`; el puente crea `CanalMemoria`, `Agente` y `Madre` | **Acepto, como recomendación** para que decida el operador en D8 | Evita cambiar código que pasó 9 rondas de QA. El costo es que la lógica de fases (`_avanzar_fase`, `_resultado`, `_mecanismos`, B4) queda escrita dos veces. La paridad (16.4) es lo que vigila que las dos copias no se separen |
| C3: cubrir los 4 modos de la madre, pérdida y retardo, `personalizado` y casos límite | **Acepto** | Las tres configuraciones solo usan `pista_de_baile` y `ausente`; es cierto (`default.yaml:37`, `puente_doble.yaml:29`; el revisor lo comprueba) |
| C4: pruebas rápidas del puente sin NetLogo, separadas de las de integración | **Acepto** | Es mejor que marcar todo como lento |
| C5: diagrama de estados del modelo NetLogo | **Acepto** | Claude lo dibuja en draw.io para el acuerdo, a partir del Diagrama 3 de `03` |
| C6: medir el costo con un ensayo real y un tope de ≤ 10 ms/tick | **Acepto la medición**; el tope, como propuesta para el operador (D8) | La cifra de `02` no incluye el trabajo de NetLogo ni el de los agentes; lo dice `02` y es cierto |
| C7: las `n_agentes` tortugas en el nido desde `setup`; controles en la ventana; doble `setup` | **Acepto** (a) y (c); (b) con la forma de K4 | Las inactivas ocupan el nido desde el tick 0 (`simulacion.py:167`, `:175`, `:220`) |

También tomo de `03`: el detalle byte a byte de `PERCEPCION` y `ACCION` (`03:142-154`), la lista de riesgos de
`limite = 0` y del orden en el tick 0 (`03:179`) y la sección de trampas de Windows en `REPRODUCIR.md`.

## Lo que mantengo de la mía y por qué

1. **Los 4 mutantes en la prueba de paridad** (Gemini también los toma, `04:22`). Sin ellos, una prueba de paridad que
   siempre pasa no prueba nada (lección de F-034 y de la ronda 008).
2. **16.1 con las funciones del `Mundo` de Python cambiadas por otras que fallan.** Es más fuerte que inspeccionar el
   código (`N-1`), y Gemini lo toma (`04:23`).
3. **Igualdad exacta en la paridad** (K2).
4. **Listas de enteros en el cruce**, hasta que una medición con un ensayo real diga otra cosa (K3).

## Afirmación → fuente

| Afirmación | Tipo | Fuente |
|---|---|---|
| Las huellas de `03` y `04` coinciden con el sobre | dato | `sha256sum` (2026-12-04 20:08) |
| El gemelo cierra el ensayo al empezar un tick | mecanismo | `gemelo/aco_gemelo/motor/simulacion.py:426-443` |
| `bloqueadas` e `historial` se cuentan al aplicar cada acción | mecanismo | `simulacion.py:186-191` |
| La difusión por radio usa la posición del emisor; la madre no tiene posición | mecanismo | `gemelo/aco_gemelo/canal/canal.py:84-85`, `:200-201` |
| `py:python3` arranca `C:\Python311\python.exe` (3.11.5) | dato | `05-sondeo/salida.txt` (NetLogo 7.0.4 sin ventana, 2026-12-04 20:09) |
| `JAVA_HOME` apunta a Java 8 | dato | `echo $JAVA_HOME` (2026-12-04 20:08) |
| Listas en un viaje por tick: 1,5–1,8 ms/tick | cifra | `02-sondeo/resultado.json`, `costo` |
| NetLogo no tiene primitiva para variables de entorno | dato | **SIN COMPROBAR** |
