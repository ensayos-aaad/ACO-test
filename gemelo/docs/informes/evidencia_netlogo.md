# Evidencia del artefacto 16: el mundo en NetLogo (criterios 16.1–16.9)

Fecha: 2026-12-04 y 2026-12-05 (corridas entre las 21:49 del 4 y la madrugada del 5, -0500; revisión del revisor y
correcciones en `revision_netlogo.md`). NetLogo 7.0.4, Python 3.12 del entorno `aco-gemelo`,
Windows 10, pantalla 1366 × 768 (área de trabajo 1366 × 728). Diseño aprobado: `.handoff/diseno/D-001/07-acuerdo.md`
(sha256 `e89158cd7b8b…75c2`). Criterios declarados en `ARTEFACTOS.md` el 2026-12-04 21:24, antes del código.

## Qué se hizo

| Archivo | Qué es |
|---|---|
| `netlogo/aco_mundo.nlogox` | El modelo: cuadrícula, obstáculos, feromona, movimientos y evaporación en los patches; reloj; viaje a Python por tick y viaje de cierre; botones `setup`, `go` y `un tick`; campo `ruta-python`; autopruebas sin Python |
| `netlogo/puente.py` | El adaptador: recibe y devuelve solo tramas `PERCEPCION`/`ACCION` como listas de enteros; corre `Agente` y `Madre` sin cambios; copia propia de las fases y el cierre (decisión 1 B: `motor/simulacion.py` no se tocó) |
| `netlogo/correr_netlogo.py` | Script aparte (decisión 4 B) para correr un ensayo sin ventana |
| `netlogo/comparar_paridad.py` | Paridad tick a tick con el gemelo determinista |
| `netlogo/mutantes_paridad.py` | Los 4 mutantes de 16.4 y `vecina_sin_bits` (H1) |
| `tests/test_puente.py` | 30 pruebas rápidas, sin NetLogo (puente + un NetLogo simulado en Python); corren en la suite normal (40 desde la ronda 011, `evidencia_r011.md`) |
| `tests/test_netlogo.py` | 20 pruebas con NetLogo real; se saltan salvo con `ACO_NETLOGO=1` (21 desde la ronda 011) |
| `docs/informes/medir_netlogo.py` | Medición del costo (16.5) |
| `docs/divulgacion/imagenes/netlogo/capturar_netlogo.py` | Captura con ventana real (16.7) |
| `REPRODUCIR.md` §2.9 | Guía (16.8) |

## Criterio por criterio

| Criterio | Resultado | Cómo se midió |
|---|---|---|
| 16.1 El mundo vive en los patches | PASA | `puente.py` cambia `percibir`, `aplicar_accion`, `depositar` y `evaporar` del `Mundo` por funciones que fallan (`test_las_reglas_del_mundo_de_python_quedan_prohibidas`); con eso, 70 ensayos completos en NetLogo terminan (abajo, 16.4). Choque en esquina y saturación: `autoprueba` en NetLogo, sin Python (`test_16_1_reglas_en_los_patches_choque_en_esquina_y_saturacion`) |
| 16.2 NetLogo arranca el Python del entorno | PASA | Con `ACO_PYTHON`, el campo vacío y un Python en el PATH (sin ningún Python en el PATH, el camino de `ACO_PYTHON` falla con un mensaje de la extensión que no la nombra: H3 del revisor; el campo `ruta-python` lo evita), el `python` que informa el modelo es el del entorno (`test_16_2_usa_el_python_del_entorno`); sin `ACO_PYTHON` para con un mensaje que la nombra (`test_16_2_sin_aco_python_para_con_un_mensaje_claro`). La captura con ventana también usó `ACO_PYTHON` con el campo vacío |
| 16.3 Solo cruzan bytes del protocolo | PASA | El puente solo acepta listas de enteros 0–255 del largo exacto que decodifican y vuelven a codificar igual (6 tramas malas dan `ErrorDeTrama`, `test_rechaza_tramas_malas_con_error_explicito`); el puente rechaza toda trama que no sea una `PERCEPCION` válida y cuenta las `PERCEPCION` y `ACCION` que cruzan, también en el cierre: con `default.yaml` semilla 1, 1 754 `ACCION` = las 1 754 `PERCEPCION` de los ticks, más 7 del cierre (`test_16_3_cruzan_tramas_percepcion_y_accion`, `test_cuenta_las_tramas_que_cruzan`). Además de las tramas cruzan, una vez, el escenario y, en cada tick, el estado de la fase (lo muestra el diagrama aprobado; H4) |
| 16.4 Paridad idéntica tick a tick | PASA | `comparar_paridad.py` sin `--rapido` (2026-12-05 01:50–02:01): 3 YAML × semillas 1–10, `rescate` y `difusion` × 10, pérdida 0,2 y retardo [1, 3] × 10, `personalizado` × 10 → **70 de 70 idénticos**. Se comparó con `==`: en 32 445 ticks, la posición y el `ok` de cada agente, la feromona de cada celda sin redondear y los bytes de las 194 240 `PERCEPCION` (H1). Las `PERCEPCION` del viaje de cierre no se comparan byte a byte, porque el gemelo no tiene viaje de cierre; de ellas solo cuentan `pos` y `ok`, que entran en `bloqueadas` e `historial` del `Resultado`, que sí se compara. Un error en las vecinas de esas tramas no lo vería la paridad (mutante `cierre_vecinas_cero` del revisor: 0 de 7; N1 de `revision_netlogo2.md`). Además: todos los campos del `Resultado`; y la tabla de reglas (decisión del operador, 2026-12-05): 30 640 entradas de `mover` en total (512, 120 o 384 por caso, según el mundo) y 31 valores de `q4` por caso, 15 de ellos justo en medio nivel (1 050 en total); desde N2 la tabla de `q4` debe traer los 31 medios niveles o la paridad falla (`test_tabla_de_reglas_de_la_paridad`). Cierres: 57 `verificada`, 13 `verificadora_fallo`. 5 arranques reintentados por "Python is not responding". **Mutantes: 5 de 5 detectados** (01:44–01:50, abajo). Datos: `medidas_netlogo/paridad_completa.json` y `.txt`, `mutantes.json` y `.txt` |
| 16.5 Costo medido y publicado | PASA | Ver "Costo". Tope de aviso de 10 ms/tick: el modelo lo señala (monitor "ticks sobre el tope", lista `lentos`, línea del script) y no reprueba |
| 16.6 Casos límite | PASA | Con NetLogo real y paridad: `limite` 0 y 1, `salida_cada` 0 (`test_16_6_casos_limite_con_paridad`); `salida_cada` 1 es la de los 3 YAML (16.4); tick ≥ 65536 en la `PERCEPCION` (`autoprueba`, bytes 4 y 5 = 0 y 4 en el tick 65540); doble `setup` y `go` tras el cierre (`test_16_6_doble_setup_y_go_despues_del_cierre`); semilla no entera o negativa distinta de −1 → error con mensaje, como en el gemelo (`test_16_6_semilla_invalida_para_con_un_mensaje`, H5). Cierres `verificada` y `verificadora_fallo` (16.4) y `limite` (con `limite` 0 y 1) con NetLogo real; **`abortado` y la acción bloqueada solo con el NetLogo simulado de `test_puente.py`** (`test_cierres_por_los_cuatro_motivos`, `test_accion_bloqueada_suma_en_bloqueadas`): con el gemelo, en los 3 YAML × semillas 1–39 no hubo ningún `abortado` y `bloqueadas` sumó 0 (`medidas_netlogo/cierres.json`). Del lado de NetLogo, el rechazo del movimiento en esquina lo prueba la `autoprueba` |
| 16.7 La demostración se ve | PASA | Ver "Con ventana" |
| 16.8 Sección en `REPRODUCIR.md` | NO PROBADO | §2.9 escrita; el criterio lo cierra QA siguiéndola desde un clon limpio |
| 16.9 Sin regresiones ni dependencias nuevas | PASA | Ver "Suites" |

## Costo (16.5)

Método: `docs/informes/medir_netlogo.py` (22:18–22:20), NetLogo sin ventana con `--threads 1`, **un ensayo tras otro**:
`default.yaml` semillas 1–10, `aleatorio.yaml` y `puente_doble.yaml` semilla 1, sin registro. El modelo mide cada tick
con `timer` (resolución 1 ms) desde que arma las `PERCEPCION` hasta después de `tick`: incluye el viaje a Python
(agentes y madre), aplicar las `ACCION` y evaporar; no incluye pintar ni registrar. Datos: `medidas_netlogo/costo.json`.

| | Ticks | Media (ms) | Mediana | p95 | Máximo | Sobre el tope de 10 ms |
|---|---|---|---|---|---|---|
| Los 12 ensayos juntos | 4 555 | 8,30 | 7 | 18 | 133 | 1 810 (40 %) |

El máximo de 133 ms es el de un solo ensayo (`default.yaml`, semilla 2); el p95 de cada ensayo está entre 17 y 26 ms
y el máximo entre 24 y 133 ms (`costo.json`). No se separó qué parte
es Python y qué parte NetLogo. **Con ventana** la cifra es otra: en las dos capturas de 16.7 el último tick midió 35 y
34 ms y el monitor "ticks sobre el tope" marcaba todos los ticks (150 de 150 y 760 de 760; capturas del 2026-12-04, reemplazadas en la ronda 011 por otras con 33 y 35 ms y el monitor ya llamado "ticks sobre 10 ms", `evidencia_r011.md`). No
se midió por qué; con la vista en "actualizar en cada tick", el redibujo podría entrar en la medición, pero eso no se
comprobó. Con ventana, el aviso de 10 ms marca todos los ticks y no sirve para la depuración; las cifras de 16.5 valen
solo sin ventana. El costo se midió antes de las correcciones de la revisión. Dos tocan el camino medido: guardar en una
variable la lista de `PERCEPCION` del tick (H1) y que `q4` llame a `cuantizar` (tabla de reglas). No se volvió a medir (N3).

## Con ventana (16.7)

Método: `docs/divulgacion/imagenes/netlogo/capturar_netlogo.py` abre `NetLogo.exe` (ventana real) con una copia del
modelo que solo agrega `startup` (= pulsar `setup` y luego `un tick` N veces), con `ACO_PYTHON` y el campo
`ruta-python` vacío; mide la ventana con `GetWindowRect` y el marco visible con `DwmGetWindowAttribute`, y recorta la
captura de pantalla a ese marco (no se guarda el escritorio).

| Captura | Estado | Ventana (marco visible) | ¿Cabe en el área de trabajo 1366 × 728? |
|---|---|---|---|
| `netlogo_ventana.png` (150 ticks, 21:56) | `colonia` | 925 × 720 | sí |
| `netlogo_ventana_final.png` (21:58) | `terminado`, "Terminado: verificada en 760 ticks." | 925 × 720 | sí |

Los 760 ticks con semilla 2026 coinciden con `python -m aco_gemelo run --config configs/default.yaml` (`ticks_total
760`). La primera captura (21:55) mostró que la nota de abajo quedaba oculta y que `mensaje` seguía en "Listo" mientras
corría: se compactó la interfaz y `go` pone "Corriendo el ensayo."; las capturas de la tabla son posteriores. Son
anteriores a las correcciones de la revisión (H1 y H5), que no cambian la interfaz.

## Correcciones hechas durante la evidencia

- Con `limite 0` no corre ningún tick y NetLogo no crea `tiempos.txt` ni `registro.txt` (abrir y cerrar sin escribir
  no deja archivo): `correr_netlogo.correr` falló con `FileNotFoundError` (`test_16_6_casos_limite_con_paridad[limite0]`,
  21:54). Ahora, solo si el resultado tiene 0 ticks, el archivo ausente se lee como vacío.
- Sin `ACO_PYTHON`, `estado.txt` quedaba vacío: leer `ticks` antes de `reset-ticks` fallaba en silencio dentro de
  BehaviorSpace. Ahora se lee con `carefully`.

## Correcciones tras la revisión (`revision_netlogo.md`)

- **H1 (grave):** la paridad no comparaba los bytes de la `PERCEPCION`; los bits `ocupada` y `nido` de las vecinas
  no cambian la conducta de las agentes, así que un error en ellos pasaba (el revisor lo demostró con un mutante).
  Ahora el modelo registra los bytes de cada `PERCEPCION` del tick y `comparar_paridad.py` los compara con los que
  manda el gemelo (un espía en `canal.enviar`). El mutante del revisor quedó en `mutantes_paridad.py` como
  `vecina_sin_bits` y se detecta (abajo).
- **H5:** el modelo aceptaba semillas negativas y no enteras; ahora para con un mensaje, como el gemelo.
- **H4:** la prueba de 16.3 tenía una aserción que se cumplía siempre; ahora comprueba que las cuentas del puente
  cuadran con lo que NetLogo registró. Textos de "solo cruzan" corregidos en la guía, el puente y la Info del modelo.
- **H2, H3, H6–H10:** textos, con la redacción del revisor.

## Mutantes (16.4) y la decisión del operador

Primera corrida (2026-12-04 22:12–22:18, sin tabla de reglas ni bytes): la paridad detectaba 3 de 4:
`redondeo_normal` (1 de 7 casos), `evaporar_antes` (6 de 7) y `otro_orden` (2 de 7). `cortar_esquinas` **sobrevivía**
(0 de 7): al explorar, el agente descarta las direcciones que cortan una esquina (`movimientos_validos`,
`aco_gemelo/agente/agente.py:266-274`) y en los 70 casos `bloqueadas` fue 0 (ver la tabla de fuentes), así que en
esos ensayos la regla de NetLogo nunca tuvo que rechazar nada y la paridad no puede ver el mutante. Ese mutante sí lo detecta
la `autoprueba` de 16.1 (`test_16_1_cortar_esquinas_lo_detecta_tambien_la_autoprueba`).

**Decisión del operador (2026-12-05, opción A, recomendada por el revisor en H2):** la paridad compara además una tabla
de reglas (`mover` en cada celda × 8 direcciones y `q4` en múltiplos de 1/2 nivel). Cambia cómo se mide 16.4, no su
umbral (`ARTEFACTOS.md`). Corrida final (01:44–01:50, paridad rápida de 7 casos, `mutantes.json`):

| Mutante | Casos que fallan | Primera diferencia |
|---|---|---|
| `redondeo_normal` | 7 de 7 | regla `q4` con tau 0,0333…: 0 en Python, 1 en NetLogo |
| `evaporar_antes` | 6 de 7 | feromona en el tick 7 |
| `cortar_esquinas` | 7 de 7 | regla `mover` desde (0, 1) en la dirección 4: `None` en Python, (1, 0) en NetLogo |
| `otro_orden` | 2 de 7 | feromona en el tick 10, por 1 ulp |
| `vecina_sin_bits` (H1, fuera de los 4) | 7 de 7 | bytes de la primera `PERCEPCION` |

`otro_orden` se detecta solo por diferencias de 1 ulp en la feromona (el mundo no revisa la ocupación, así que el orden
solo cambia el orden de la suma en coma flotante); con depósitos que sumen igual en cualquier orden sobreviviría (H2).

## Suites (16.9)

Corridas en secuencia el 2026-12-04, 22:20–22:38 (`medidas_netlogo/suites.txt`). Después solo cambiaron
`gemelo/netlogo/`, `tests/test_netlogo.py` y textos; las pruebas con NetLogo real se repitieron al final
(2026-12-05, 02:29–02:39, `medidas_netlogo/test_netlogo.txt` y `final_pruebas.txt`), y la suite del gemelo completa
(`medidas_netlogo/suite_gemelo_final.txt`):

| Suite | Resultado |
|---|---|
| Gemelo (`pytest` desde `gemelo/`) | 2026-12-04: 565 passed, 15 skipped. Final (2026-12-05 02:39–02:47): **566 passed, 20 skipped** (536 de antes + 30 de `test_puente.py`; las saltadas son las 20 de `test_netlogo.py`) |
| Oráculo | 7 passed |
| QA (`.handoff/pruebas_qa`) | 191 passed |
| `reproducir/comparar.py --completo` | PASA |
| `docs/informes/comparar_con_cc92c26.py` | PASA, distintos: ninguno |
| `test_netlogo.py` con `ACO_NETLOGO=1` | 20 passed (9 min 53 s) |
| `environment.yml` | sin cambios (`git diff` vacío) |

`puente.py` y los scripts de `netlogo/` usan solo la biblioteca estándar, el gemelo y `pyyaml` (la captura de 16.7, además, `pillow`), que ya estaban en el
entorno. NetLogo 7.0.4 es un programa externo (con la extensión `py` que trae), no una dependencia del entorno conda.
`motor/simulacion.py` no cambió (decisión 1 B). R1: el modelo es propio; no contiene procedimientos ni variables de Ants
(`diffuse`, `chemical`, `nest-scent`, `food`, `wilensky`: 0 apariciones en `aco_mundo.nlogox`, contadas con `grep`, H9).

## Afirmación → fuente

| Afirmación | Tipo | Fuente |
|---|---|---|
| 70 de 70 idénticos, 32 445 ticks, 194 240 `PERCEPCION`, 30 640 entradas de `mover`, 1 050 `q4` en medio nivel, 57 + 13 cierres, 5 reintentos | cifra | `medidas_netlogo/paridad_completa.json` (2026-12-05 01:50–02:01) |
| 5 de 5 mutantes detectados | cifra | `medidas_netlogo/mutantes.json` y `.txt` (01:44–01:50) |
| Antes de la tabla: 3 de 4, `cortar_esquinas` sobrevivía; 11 reintentos en los 70 casos | cifra | corrida del 2026-12-04 22:12–22:18 y 21:59–22:11 (los archivos se sobrescribieron; cifras en `revision_netlogo.md`) |
| El agente descarta las direcciones que cortan una esquina | mecanismo | `aco_gemelo/agente/agente.py:266-274` |
| `bloqueadas` = 0 en los 70 casos y en 3 YAML × semillas 1–39; ningún `abortado` | cifra | `medidas_netlogo/cierres.json` (`docs/informes/cierres_netlogo.py`, 22:38, con el gemelo) |
| `limite` 0 y 1 cierran por `limite` | cifra | gemelo, 22:47; la paridad de `test_16_6_casos_limite_con_paridad` compara el `Resultado` completo |
| Suites | cifra | `medidas_netlogo/suites.txt`, `medidas_netlogo/test_netlogo.txt`; `final_pruebas.txt` (586 recolectadas, 02:39), `suite_gemelo_final.txt` |
| 1 754 `ACCION` y 1 754 + 7 `PERCEPCION` con `default.yaml`, semilla 1 | cifra | línea `tramas=` de `estado.txt`, en `correr_netlogo.correr("configs/default.yaml", 1, registro=True)` (medido por Claude y por el revisor el 2026-12-05, `revision_netlogo2.md`); `percepciones` de `default-1` en `paridad_completa.json` |
| Costo sin ventana: 4 555 ticks, media 8,30 ms, mediana 7, p95 18, máx. 133, 1 810 sobre el tope | cifra | `medidas_netlogo/costo.json` |
| Con ventana, 34–35 ms el último tick y todos sobre el tope (2026-12-04; 33–35 ms en la ronda 011) | cifra | `imagenes/netlogo/medidas_netlogo*.json` (`ms_ultimo_tick`), capturas |
| Ventana 925 × 720 dentro de 1366 × 728 | cifra | `imagenes/netlogo/medidas_netlogo*.json` |
| 760 ticks con semilla 2026 en los dos | cifra | `medidas_netlogo_final.json`; `aco_gemelo run`, 21:58 |
