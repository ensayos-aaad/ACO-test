**Veredicto global: NO PASA.** El criterio 16.4 queda en NO PASA porque la paridad detecta 3 de los 4 mutantes, como ya reconoce la evidencia. Además encontré un hallazgo grave (H1): la paridad sigue dando "idéntico" aunque NetLogo envíe mal dos de los cuatro campos de cada vecina. El código del puente reproduce el orden del motor y los demás criterios que dependen de Desarrollo pasan. Los textos tienen hallazgos leves.

# Revisión del artefacto 16 (mundo en NetLogo): revisor, 2026-12-04

Revisé sin commit sobre `e91c77c`. No modifiqué nada del repositorio. Las copias y los scripts propios están en `C:\Users\Usuario\AppData\Local\Temp\claude\0a24049e1eaba372\f4e2820d-2f01-4af5-91b0-7206e96b54d4\scratchpad\`. Una aclaración: `test_netlogo.py`, que es una prueba del propio repositorio, crea y borra `gemelo/netlogo/mutante_*.nlogox` (ignorado por git). Al terminar no quedó ninguno.

## Lo que reproduje

| Comando | Salida |
|---|---|
| `pytest tests/test_puente.py` | 29 passed (35 s) |
| `ACO_NETLOGO=1 pytest tests/test_netlogo.py` | **15 passed** (391 s) |
| `netlogo/comparar_paridad.py --rapido` | **7 de 7 idénticos** (75 s) |
| `netlogo/correr_netlogo.py --config configs/default.yaml --semilla 1` | `motivo=verificada ticks=294 verificada=True bloqueadas=0 python=…\envs\aco-gemelo\python.exe`; ms: min 0, mediana 6, p95 16, máx. 24, 121 de 294 sobre el tope |
| `aco_gemelo run --config configs/default.yaml --semilla 1` / sin semilla | `ticks_total 294` / `ticks_total 760` |
| `pytest --collect-only` (gemelo) | 580 recolectadas (565 + 15) |
| `git diff e91c77c --stat -- gemelo/aco_gemelo gemelo/environment.yml gemelo/configs` | vacío |
| `sha256sum 07-acuerdo.md` | `e89158cd7b8b…75c2` (coincide con la evidencia) |
| Gemelo con `limite` 0 y 1 | `limite 0` y `limite 1` |
| Cifras de `paridad_completa.json`, `mutantes.json`, `costo.json`, `cierres.json` y de las capturas | Todas cuadran con la evidencia: 70/70, 32 445 ticks, 57 + 13 cierres, 11 reintentos, media 8,30 ms, mediana 7, p95 18, máx. 133, 1 810 de 4 555, p95 por ensayo 17–26, máx. 24–133, ventana de 925 × 720 |

## Tabla de criterios

| Criterio | Veredicto | Evidencia |
|---|---|---|
| 16.1 El mundo vive en los patches | **PASA** | `puente.py:126-127` cambia las 4 reglas por funciones que fallan (`test_las_reglas_…prohibidas`). Si se llamara a una, el ensayo de NetLogo abortaría: no hay `carefully` en `go`. Los ensayos con NetLogo terminan (7/7 reproducidos y `test_16_1_ensayo_completo…`). La autoprueba de esquina y saturación pasa (`test_16_1_reglas…`) |
| 16.2 NetLogo arranca el Python del entorno | **PASA**, con H3 | `test_16_2_*` pasan, y el `python=` que informa el modelo es el del entorno. Pero el camino de `ACO_PYTHON` exige que haya un Python en el PATH (lo medí, ver H3) |
| 16.3 Solo cruzan bytes del protocolo | **PASA**, con H4 | `leer_trama` (`puente.py:90-110`) valida tipo, rango, largo, tipo de mensaje y la ida y vuelta en cada `PERCEPCION`, también en el cierre. Las 6 tramas malas dan `ErrorDeTrama`. Los textos dicen más de lo que se cumple (H4) |
| 16.4 Paridad idéntica y 4 mutantes | **NO PASA** | 70/70 idénticos (leído) y 7/7 (reproducido). `cortar_esquinas` sobrevive (H2). Además, la paridad no ve dos campos de la `PERCEPCION` (H1) |
| 16.5 Costo medido y publicado | **PASA** | El método está declarado (`medir_netlogo.py`) y las cifras cuadran con `costo.json`. El tope señala y no reprueba (`aco_mundo.nlogox:333`; `correr_netlogo.estadisticas`). No volví a medir los 12 ensayos, solo uno (la semilla 1, con cifras parecidas) |
| 16.6 Casos límite | **PASA**, con reserva | Con NetLogo real: `limite` 0 y 1, `salida_cada` 0, el tick de 16 bits, doble `setup` y `go` tras el cierre (en los 15 passed). `salida_cada` 1 son los 3 YAML (`configs/*.yaml`). Los cierres `abortado` y la acción bloqueada solo se probaron con el NetLogo simulado. La evidencia lo declara bien (línea 31) |
| 16.7 La demostración se ve | **PASA** | Miré `netlogo_ventana.png` (150 ticks, agentes repartidas, feromona visible) y `netlogo_ventana_final.png` (760 ticks, "Terminado: verificada en 760 ticks."). El marco de 925 × 720 cabe en el área de trabajo de 1366 × 728. Las n tortugas en el nido al hacer `setup` las comprueba `autoprueba-ciclo` |
| 16.8 Sección en `REPRODUCIR.md` | **NO PROBADO** | Lo cierra QA. Los pasos 1, 2, 3 y 5 se reproducen. Hay textos que corregir antes (H3, H4, H6, H7, H10) |
| 16.9 Sin regresiones ni dependencias nuevas | **PASA** (leído y comprobado en parte) | `suites.txt` y `test_netlogo.txt` (leídos). Sin cambios en `aco_gemelo/`, `environment.yml` ni `configs/` (reproducido), y 580 pruebas recolectadas. R1: el modelo no tiene nada de Ants (`diffuse`, `chemical`, `nest-scent`, `food`, `wilensky`: 0 apariciones), pero la evidencia no lo menciona (H9) |

## Respuestas a lo pedido

**¿El puente reproduce el orden del motor?** Sí. Lo comparé línea a línea con `simulacion.py:417-443`:

- El orden es `canal.avanzar(t)` → `PERCEPCION` → `paso` de cada actor → `ACCION` ordenadas por `src` → `madre.paso(t)` → registro.
- `bloqueadas` e `historial` se cuentan con un viaje de retraso, en `t - 1` y con el mismo orden por agente. Es equivalente porque el `ok` de la `PERCEPCION` siguiente es el resultado de la última acción.
- La fase del tick t + 1 se calcula antes de que NetLogo aplique las acciones. No cambia nada, porque solo lee el estado de las agentes.
- `_registrar_tick` corre antes de que NetLogo aplique las acciones y evapore. Tampoco cambia nada: `conocimiento_del_mundo` solo lee obstáculos (`metricas.py:26-41`).
- La madre antes de aplicar es una diferencia declarada, y la paridad la confirma.

Además de los 70 casos, corrí el puente con el NetLogo simulado en 7 casos fuera de la lista: `formato: json`, `json` con `rescate`, `radio 2` con `difusion`, `salida_cada 3`, `n_agentes 1`, `ausente`, y `rescate` con `p_perdida 0,3` y `retardo (0, 4)`. Los 7 dieron IGUAL.

**¿Las pruebas rápidas detectan un defecto real del puente?** Probé tres mutantes del puente con `test_puente.CASOS`:

| Mutante | Resultado |
|---|---|
| Madre antes que las agentes | DETECTADO en 9 de 12 |
| Acciones en orden inverso | DETECTADO en 6 de 12 |
| `canal.avanzar` después de encolar las `PERCEPCION` | SOBREVIVE en 0 de 12 |

El tercero parece un mutante equivalente: la `PERCEPCION` no tiene retardo. No lo cuento como hallazgo.

## Hallazgos

**H1 (grave): la paridad da "idéntico" aunque NetLogo mande mal los bits `ocupada` y `nido` de las 9 vecinas.**

- **Dónde:** `netlogo/comparar_paridad.py:79-125` compara posiciones, `ok`, feromona y `Resultado`, pero no los bytes de la `PERCEPCION`. Afecta a `aco_mundo.nlogox:287-292` (`byte-vecina`).
- **Por qué pasa:** el agente solo lee `clase` y `fero` de las vecinas (`agente.py:226-331`; no hay ningún otro uso de `ocupada` ni de `nido` en `aco_gemelo/`). Un error en esos dos campos no cambia la conducta. La ida y vuelta de `leer_trama` tampoco lo ve, porque los bytes siguen siendo válidos.
- **Escenario:** en una copia del repositorio en `%TEMP%`, puse en 0 los términos `* 32` (ocupada) y `* 16` (nido) de `byte-vecina` y corrí `comparar_paridad.py --rapido` → **7 de 7 idénticos**.
- **Lo que hoy sí está bien:** con un espía comparé byte a byte las `PERCEPCION` de NetLogo con las del gemelo en `default-1`, `rescate-1` y `personalizado-1`: 7 518 tramas, 135 324 bytes y 0 ticks distintos. En esas tramas hay 6 786 vecinas con `ocupada = 1` y 888 con `nido = 1`.
- **Por qué es grave:** "paridad idéntica" es la garantía de que el mundo de NetLogo es el del gemelo. Esos dos campos son parte del protocolo que leerá el hardware, y hoy ninguna prueba con NetLogo los vigila.
- **Si la orquestadora lo pide:** comparar también los bytes de cada `PERCEPCION`. Mi espía muestra que cabe en la misma corrida.

**H2 (leve, de método): sobre el mutante `cortar_esquinas`, y la poca holgura con que se detectan otros dos.**

- **Dónde:** `mutantes_paridad.py:32-42`; `evidencia_netlogo.md:78-86`.
- **El razonamiento de la evidencia es correcto.** Las agentes nunca proponen un corte de esquina, por dos razones:
  - al explorar, `movimientos_validos` descarta esas direcciones (`agente.py:266-274`);
  - al seguir o volver, recorren rutas hechas de movimientos que ya se ejecutaron. El cierre de bucles solo recorta en una celda repetida (`agente.py:333-337`).
- **Medido:** `bloqueadas = 0` en los 70 casos y en 117 ensayos más (`cierres.json`). Si alguna hubiera intentado cortar, el modelo original la habría rechazado y `bloqueadas` sería mayor que 0. En esos ensayos el mutante es equivalente.
- **Cómo podría verlo la paridad sin cambiar el umbral ni los casos:** sumar a `comparar_paridad.py` una tabla de reglas comparada con `==`: `mover` de NetLogo frente a `Mundo.mover` en cada celda × 8 direcciones del mundo de cada caso. El mundo de `default` tiene esquinas, así que lo vería siempre.
  - Lo mismo con `q4` sobre valores de τ que caen en ,5: así `redondeo_normal` dejaría de depender de un solo caso.
  - Eso cambia el "Cómo se mide" de 16.4, no su umbral. Conviene que lo apruebe el operador.
- **Detección con poco margen:**
  - `redondeo_normal` lo detecta 1 caso de 7 (`puente_doble-1`).
  - `otro_orden` lo detectan 2 de 7, y solo por 1 ulp: `0.49111955929196466` frente a `0.4911195592919647` (`mutantes.txt`). Como el mundo no mira la ocupación al mover, el orden solo cambia el orden de la suma en coma flotante. Con depósitos que sumen igual en cualquier orden (por ejemplo, todos iguales) este mutante sobreviviría.
  - Redacción propuesta para la evidencia, tras la línea 81: "`otro_orden` se detecta solo por diferencias de 1 ulp en la feromona (el mundo no revisa la ocupación, así que el orden solo cambia el orden de la suma en coma flotante) y `redondeo_normal` en 1 caso de 7".

**H3 (leve): el camino de `ACO_PYTHON` exige que haya un Python en el PATH, y entonces el mensaje no nombra `ACO_PYTHON`.**

- **Dónde:** `aco_mundo.nlogox:131-143`; `REPRODUCIR.md:206-207` y `:28`.
- **Escenario 1:** PATH = `C:\Windows\System32;C:\Windows`, `ACO_PYTHON` = el Python del entorno y el campo vacío → `estado=error`, con el mensaje "No se pudo arrancar el Python del gemelo: Extension exception: Couldn't find an appropriate version of Python…". Falla aunque `ACO_PYTHON` sea válido.
- **Escenario 2:** sin `ACO_PYTHON`, el mismo mensaje.
- **Lo que ya se sabía:** el diseño lo preveía (nota 1 de `07b`). El campo `ruta-python` lo evita.
- **Redacción propuesta para `REPRODUCIR.md:206-208`:** "Si se deja vacía, el modelo arranca primero el Python que encuentre la extensión `py` (el del PATH) y con él lee `ACO_PYTHON`; si no hay ningún Python en el PATH, se detiene con un mensaje de la extensión que no nombra `ACO_PYTHON`: en ese caso, llene `ruta-python`. Si hay Python pero falta `ACO_PYTHON`, se detiene con un mensaje que la nombra."
- **Para la línea 28, agregar:** "…para usar `ACO_PYTHON` con el campo `ruta-python` vacío hace falta algún Python en el PATH."

**H4 (leve): "solo cruzan los bytes del protocolo" dice más de lo que se cumple, y una aserción de la prueba no prueba nada.**

- **Dónde:** `REPRODUCIR.md:185-186`, `aco_mundo.nlogox:428` (Info), `puente.py:13`, `evidencia_netlogo.md:28`, `tests/test_netlogo.py:58`.
- **Lo que cruza además de las tramas:**
  - el escenario completo (`escenario()`: obstáculos, τ y ρ);
  - el estado de la fase (`[terminó, activos, verificadora]`);
  - el resumen del cierre;
  - `repr(PUENTE.tramas)`;
  - las rutas.

  El diagrama aprobado lo muestra ("lista de ACCION + estado"), así que el diseño está bien y el texto no.
- **La prueba:** `assert set(tramas) == {"PERCEPCION", "ACCION"}` se cumple siempre, porque el diccionario nace con esas dos claves (`puente.py:157`). Lo que sostiene el criterio es que se rechaza todo lo que no sea una trama válida (`leer_trama`), no ese contador.
- **Redacción propuesta para `REPRODUCIR.md:185`:** "Los mensajes entre el mundo y las agentes cruzan solo como bytes del protocolo (`PERCEPCION` y `ACCION`); además cruzan, una vez, el escenario al iniciar y, en cada tick, el estado de la fase (si terminó, quiénes están activos, si salió la verificadora)." Aplicar lo mismo en la Info del modelo y en `puente.py:13`.
- **Para la evidencia (línea 28), cambiar "cuenta lo que cruza: solo `PERCEPCION` y `ACCION`" por:** "el puente rechaza toda trama que no sea una `PERCEPCION` válida y cuenta las `PERCEPCION` y `ACCION` que cruzan, también en el cierre."

**H5 (leve, código): el modelo acepta en silencio semillas negativas y no enteras (la lección de F-026 y F-029).**

- **Dónde:** `aco_mundo.nlogox:114`: `None if semilla < 0 else int(semilla)`.
- **Escenario** (headless, `correr_netlogo.correr`):

  | Semilla | Resultado | Por qué |
  |---|---|---|
  | `2.7` | 455 ticks, `verificadora_fallo` | es la semilla 2 (`costo.json`) |
  | `-3` | 760 ticks, `verificada` | es la semilla del YAML, 2026 |

  El gemelo rechaza las dos (`simulacion.py:97-98`). Solo la línea de comandos de `correr_netlogo.py` rechaza las negativas; en la ventana no hay ninguna validación.

**H6 (leve): la causa de "Python is not responding" se afirma sin medirla.**

- **Dónde:** `REPRODUCIR.md:265`, `correr_netlogo.py:113-114`, `evidencia_netlogo.md:29` ("(3 NetLogo a la vez)").
- **Lo medido:** 11 reintentos con 3 NetLogo en paralelo. La causa ("Python tarda en arrancar y la extensión se rinde") no se midió.
- **Redacción propuesta (columna "Por qué" de la tabla):** "Apareció 11 veces en 70 ensayos con 3 NetLogo a la vez; la causa no se midió (posiblemente el arranque lento de Python con varios procesos)."

**H7 (leve): `REPRODUCIR.md:214-215` dice "las agentes nunca intentan cortar una esquina" sin dar la fuente.**

- **Redacción propuesta:** "…las agentes descartan esas direcciones antes de moverse (`aco_gemelo/agente/agente.py:266-274`) y en los ensayos de la paridad ninguna acción fue rechazada (`bloqueadas` = 0, `docs/informes/medidas_netlogo/cierres.json`), así que esa regla la comprueba la autoprueba…".
- Vale lo mismo para el docstring de `tests/test_netlogo.py:75`.

**H8 (leve): la hora de una captura y el aviso con ventana.**

- **Dónde:** `evidencia_netlogo.md:64`.
- **La hora:** `netlogo_ventana_final.png` dice "21:57–21:58", pero `medidas_netlogo_final.json` dice 21:58:10–21:58:57. Corregir a "21:58".
- **El aviso:** con ventana, el monitor "ticks sobre el tope" marca el 100 % de los ticks (150/150 y 760/760), así que en la ventana no informa nada. La evidencia lo dice, pero no lo saca como consecuencia.
  - Redacción propuesta para agregar en la línea 52: "Con ventana, el aviso de 10 ms marca todos los ticks y no sirve para la depuración; las cifras de 16.5 valen solo sin ventana."
  - En el modo "manualmente (ticks)", el `tick` de NetLogo redibuja la vista y cae dentro de la medición (`aco_mundo.nlogox:56-57`). Es plausible por la documentación de NetLogo, pero no lo medí.

**H9 (leve): la evidencia no rinde cuentas de R1 (nada copiado de Ants de Wilensky), que es parte del umbral de 16.9.**

- **Dónde:** `evidencia_netlogo.md:34` y `:88-105`.
- **Redacción propuesta para agregar en la sección "Suites":** "R1: el modelo es propio; no contiene procedimientos ni variables de Ants (`diffuse`, `chemical`, `nest-scent`, `food`: 0 apariciones en `aco_mundo.nlogox`)."

**H10 (leve): una trampa de la máquina de desarrollo se presenta como general.**

- **Dónde:** `REPRODUCIR.md:263`.
- **Redacción propuesta para la columna "Por qué":** "En la máquina de desarrollo, `JAVA_HOME` apunta a una carpeta que no existe y, con la ruta buena, Java 8 no acepta `--add-exports`."

## Observaciones sin gravedad

- `ARTEFACTOS.md:27` y `:80` siguen en "Por hacer, 0/9", y `ESTADO-PREHARDWARE.md` no recoge la evidencia. Quedan registros pendientes.
- Desde que empecé, `git status` muestra cambios fuera del artefacto: `BAUL.md`, `.handoff/ESTADO.md`, `diagramas/huellas.json`, `B-029_*` y `.handoff/rondas/010-para_qa.md`, que todavía dice "Revisión interna previa: (pendiente)".
- Un error de Python dentro de `go` (fuera de `setup`) no lleva al estado "error" del diagrama de estados: NetLogo muestra su propio error y `estado` sigue en "colonia". Las tramas malas se validan antes de cambiar nada en el puente, así que el riesgo de dejarlo a medias es bajo. Lo vi por lectura, sin demostrarlo.

## Lo que no pude comprobar

- No volví a correr la paridad completa (70 casos), los 4 mutantes con `mutantes_paridad.py` ni las suites completas del gemelo, del oráculo y de QA. Leí sus salidas en `medidas_netlogo/`. Sí reproduje el 7/7, 3 de los 4 mutantes (dentro de los 15 passed de `test_netlogo.py`), la autoprueba de esquina con el mutante y el conteo de 580 pruebas.
- No volví a medir el costo de los 12 ensayos, solo un ensayo, y no medí el costo con ventana.
- No abrí NetLogo con ventana. 16.7 lo juzgo por las capturas y sus JSON. No comprobé cómo se ve la interfaz a otros tamaños.
- 16.8 lo cierra QA desde un clon limpio.
- El cierre `abortado` y la acción bloqueada siguen sin probarse de punta a punta con NetLogo real (como declara la evidencia).
