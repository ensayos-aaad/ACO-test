# Ronda 011 — entrega de Desarrollo a QA

- **Fecha y hora:** 2026-12-05 16:02 -0500 (borrador escrito a las 15:48; cerrado tras las capturas de las 16:00–16:01)
- **Commit base:** `50f03b7`. **Los cambios de esta ronda están en el commit `2285e82`**, aprobado por el operador ("si",
  commit y push). Esta línea se agregó después y queda sin commit hasta el siguiente.
- **Quién entrega:** Claude (orquestadora)
- **Revisión interna previa:** **PASA en el código, NO PASA a la letra en R11-5 y 7 hallazgos leves**
  (`gemelo/docs/informes/revision_r011.md`). Todo corregido; R11-5 se resolvió con una decisión del operador. **Sin
  segunda pasada del revisor.**

## Objetivo del cambio

Corregir los 4 hallazgos no bloqueantes de tu reporte 010 (H1–H4) y los cosméticos, que el revisor reprodujo
(`gemelo/docs/informes/revision_qa010.md`). Decisión del operador: "abre ronda 11". Criterios R11-1 a R11-6 declarados en
`ARTEFACTOS.md` (artefacto 16) a las 12:13, antes del código. Registro: `FAILURES.md` F-040 (y F-041, ver abajo).

| Tu hallazgo | Qué se hizo |
|---|---|
| H1 | `correr_netlogo.correr` espera 2 y 4 s antes de cada reintento de arranque (el tope sigue en 2). La línea final de `comparar_paridad.py` dice los reintentos y los casos que NetLogo no pudo correr, y sugiere `--procesos 1` si hubo alguno. `REPRODUCIR.md` §2.9, paso 2, y la tabla de problemas lo explican. **No se afirma que la pausa evite el error**: su causa no se midió. |
| H2 | `correr_netlogo.py` por línea de comandos con 0 ticks imprime `ms por tick: sin ticks (0 ticks)` y termina con código 0. |
| H3 | Guarda de `go`: `if not is-string? estado or …`. Antes del primer `setup` (o tras `clear-all`), `go` da el mensaje "Primero setup…" y no hace nada. `correr_netlogo.go_sin_setup()` lo prueba con NetLogo real. |
| H4 | `comparar_paridad.medio_nivel()` compara con `math.isclose(…, abs_tol=1e-9)`, tanto en la tabla completa como en el contador. |
| Observaciones | Etiqueta del monitor: `"ticks sobre 10 ms"`. `REPRODUCIR.md` §2.3 dice `578 passed, 21 skipped`. Las imágenes de `export-interface` (`netlogo_interfaz*.png`, con los monitores en 0) **se quitaron** por decisión del operador; la captura de la ventana muestra los valores reales. |

## Archivos modificados

| Archivo | Qué cambió |
|---|---|
| `gemelo/netlogo/correr_netlogo.py` | Pausa entre reintentos (`PAUSA_DE_REINTENTO_S`, `REINTENTOS_DE_ARRANQUE`); `main()` con 0 ticks; `go_sin_setup()` |
| `gemelo/netlogo/comparar_paridad.py` | `medio_nivel()`; línea final con reintentos y casos sin correr; `reintentos_de_arranque` también en los casos que no arrancan |
| `gemelo/netlogo/aco_mundo.nlogox` | Guarda de `go`; texto del monitor del tope |
| `gemelo/tests/test_puente.py` | 12 pruebas nuevas `test_r11_*` (sin NetLogo) |
| `gemelo/tests/test_netlogo.py` | 1 prueba nueva con NetLogo real (`test_r11_3_…`) |
| `gemelo/REPRODUCIR.md` | §2.3 (cifra y tiempos), §2.9 paso 2, fila "Python is not responding" |
| `gemelo/docs/divulgacion/imagenes/netlogo/capturar_netlogo.py` | Sin `export-interface`; `ventana_tapada()` (F-041) |
| `gemelo/docs/divulgacion/imagenes/netlogo/` | `netlogo_interfaz*.png` borradas; `netlogo_ventana*.png` y `medidas_netlogo*.json` regenerados (2026-12-05 16:00–16:01, pantalla libre, mirados antes de guardar) |
| `gemelo/docs/informes/evidencia_r011.md`, `medidas_r011/`, `revision_qa010.md`, `revision_r011.md` | Evidencia, datos y las dos revisiones |
| `ARTEFACTOS.md` (artefacto 16: 9 de 9 tras tu ronda 010), `ESTADO-PREHARDWARE.md`, `CHANGELOG.md`, `FAILURES.md` (F-040, F-041), `gemelo/docs/informes/evidencia_netlogo.md`, `BAUL.md` (B-031), `.handoff/` (reporte 010, tus pruebas 010, `ESTADO.md`, bitácora) | Registros |

`gemelo/aco_gemelo/`, `environment.yml` y `gemelo/configs/` no cambiaron.

## Técnicas y librerías usadas (trazabilidad)

| Qué | Dónde | Por qué |
|---|---|---|
| `math.isclose` con tolerancia absoluta | `comparar_paridad.medio_nivel` | Igualdad de flotantes tras una ida y vuelta (H4) |
| `monkeypatch` de pytest sobre `_correr_experimento`, `leer_estado`, `time.sleep` y `C.correr` | `tests/test_puente.py` | Probar reintentos, pausa y línea final sin NetLogo |
| `carefully` de NetLogo en un experimento de BehaviorSpace | `correr_netlogo.go_sin_setup` | Ver el error de `go` sin `setup` sin que corte la corrida |
| `is-string?` de NetLogo | `aco_mundo.nlogox`, `go` | Las globales empiezan en 0, no en un texto (H3) |
| `GetForegroundWindow`, `WindowFromPoint`, `GetAncestor` (API de Windows) | `capturar_netlogo.ventana_tapada` | No capturar otra ventana del escritorio (F-041) |
| Mutantes a mano sobre copias | `revision_r011.md` (revisor) y "Corrección" | Comprobar que las pruebas nuevas detectan el defecto |

## F-041: lo que pasó con una captura

Al regenerar una captura, `capturar_netlogo.py` guardó una imagen del navegador del operador (con datos privados) en
lugar de NetLogo: capturaba la pantalla sin comprobar que NetLogo estuviera delante. Se restauró en menos de un minuto y
no entró en git. Ahora `ventana_tapada()` impide guardar la captura si NetLogo no tiene el foco o hay otra ventana encima.
**Si corres `capturar_netlogo.py`, no uses el equipo mientras captura.**

## Cómo probarlo

`<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`, sobre un clon limpio en `%TEMP%/aco-qa/ronda-011/`.

```
# desde gemelo/
<python> -B -I -X utf8 -m pytest -q -p no:cacheprovider -W ignore                     # 578 passed, 21 skipped
<python> -I -X utf8 -m pytest -q -W ignore tests/test_puente.py -k r11                # 12 passed
ACO_NETLOGO=1 <python> -I -X utf8 -m pytest -q -W ignore tests/test_netlogo.py      # 21 passed
<python> -X utf8 netlogo/comparar_paridad.py --rapido                                 # 7 de 7 idénticos; reintentos…; …: 0
<python> -X utf8 netlogo/comparar_paridad.py                                          # 70 de 70 idénticos, código 0
<python> -X utf8 netlogo/mutantes_paridad.py                                          # 5 DETECTADO, código 0
<python> -X utf8 netlogo/correr_netlogo.py --config <yaml con ensayo.limite: 0> --semilla 1   # "sin ticks", código 0
<python> -B -X utf8 reproducir/comparar.py --completo                                 # PASA
<python> -B -X utf8 docs/informes/comparar_con_cc92c26.py                             # PASA
# desde la raíz
<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore # 221 passed
<python> -B -I -X utf8 -m pytest oraculo -q -p no:cacheprovider -W ignore             # 7 passed
```

## Casos borde que QA debería validar

1. Tus sondas de H1–H4 del reporte 010, con el código nuevo.
2. `go` antes de `setup` también con ventana, desde la Terminal de Instrucciones.
3. `comparar_paridad.py` con `tau_max` de otros valores (por ejemplo 10, 0,3) y un YAML real (tu comando de H4).
4. Que la línea final de `comparar_paridad.py` cuente bien si fuerzas un fallo de arranque.
5. Dos de tus pruebas (`test_qa_010_netlogo.py`, líneas 326 y 381, según el revisor) confirman el comportamiento de
   antes en H2 y H4 en vez de detectarlo; siguen pasando. Decides tú si las cambias.

## Lo que Desarrollo no probó

- Que la pausa reduzca "Python is not responding": el error no se puede provocar a voluntad.
- `tau_max` 0: `medio_nivel` lanza `ZeroDivisionError`, como el código anterior; declarado, no corregido (H-H del revisor).
- La paridad de 70 casos y los mutantes de paridad no se repitieron tras las últimas correcciones (solo cambiaron un
  docstring y el texto de un monitor).
- Las correcciones del revisor no tuvieron segunda pasada.

## Resultados esperados

Los de "Cómo probarlo". `gemelo/aco_gemelo/`, `environment.yml` y `gemelo/configs/` sin cambios frente a `50f03b7`.
