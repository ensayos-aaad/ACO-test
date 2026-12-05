# Ronda 010 — entrega de Desarrollo a QA

- **Fecha y hora:** 2026-12-05 08:46 -0500
- **Commit base:** `e91c77c` (ronda de diseño D-001 aprobada). **Los cambios de esta ronda están en el commit `50f03b7`**, aprobado por el
  operador ("Commit y push"). Esta línea se agregó después y queda sin commit hasta el siguiente.
- **Quién entrega:** Claude (orquestadora)
- **Revisión interna previa:** primera pasada del revisor, NO PASA (`gemelo/docs/informes/revision_netlogo.md`: H1 grave,
  la paridad no veía los bits `ocupada` y `nido` de la `PERCEPCION`; H2–H10 leves). Todo corregido; segunda pasada:
  **PASA** (`revision_netlogo2.md`; N1–N7 leves, corregidos sin otra pasada).

## Objetivo del cambio

El **artefacto 16**: el mundo del gemelo vive en NetLogo, y las agentes y la madre siguen en Python sin cambios. Es el
diseño de la ronda D-001 (`.handoff/diseno/D-001/07-acuerdo.md`, aprobado por el operador en D8, del que tú diste el
visto en `07b-visto_gemini.md`). Entre los dos procesos solo cruzan tramas `PERCEPCION` y `ACCION` del protocolo, como
listas de enteros: un viaje por tick y uno de cierre. Criterios 16.1–16.9, declarados en `ARTEFACTOS.md` antes del
código (2026-12-04 21:24). El operador amplió el 2026-12-05 cómo se mide 16.4 (opción A): la paridad compara también
los bytes de cada `PERCEPCION` y una tabla de reglas del mundo (`mover` en cada celda × 8 direcciones y la feromona
cuantizada en medios niveles); el umbral no cambió.

**Lo que te toca a ti en particular es 16.8:** seguir `gemelo/REPRODUCIR.md` §2.9 desde un clon limpio.

## Archivos nuevos o modificados

| Archivo | Qué es |
|---|---|
| `gemelo/netlogo/aco_mundo.nlogox` | Modelo NetLogo 7.0.4: cuadrícula, obstáculos, feromona, movimientos, evaporación y reloj; autopruebas sin Python |
| `gemelo/netlogo/puente.py` | Adaptador: solo tramas del protocolo; `Agente` y `Madre` sin cambios; las reglas del `Mundo` de Python quedan prohibidas |
| `gemelo/netlogo/correr_netlogo.py` | Un ensayo sin ventana (decisión 4 B) |
| `gemelo/netlogo/comparar_paridad.py` | Paridad tick a tick con el gemelo (`==`) |
| `gemelo/netlogo/mutantes_paridad.py` | Los 4 mutantes de 16.4 y `vecina_sin_bits` (H1) |
| `gemelo/tests/test_puente.py` | 30 pruebas rápidas sin NetLogo (en la suite normal) |
| `gemelo/tests/test_netlogo.py` | 20 pruebas con NetLogo real (se saltan sin `ACO_NETLOGO=1`) |
| `gemelo/docs/informes/evidencia_netlogo.md` y `medidas_netlogo/` | Evidencia criterio por criterio, con sus datos |
| `gemelo/docs/informes/medir_netlogo.py`, `cierres_netlogo.py` | Costo por tick (16.5); cierres y `bloqueadas` |
| `gemelo/docs/divulgacion/imagenes/netlogo/` | Captura con ventana real (16.7) |
| `gemelo/REPRODUCIR.md` §2.9 | Guía |
| `.gitignore` | Copias temporales del modelo (mutantes y captura) |

`gemelo/aco_gemelo/motor/simulacion.py` no cambió (decisión 1 B); `environment.yml` tampoco.

## Técnicas y librerías usadas (trazabilidad)

| Qué | Dónde | Por qué |
|---|---|---|
| Extensión `py` de NetLogo (`py:setup`, `py:set`, `py:runresult`) | `aco_mundo.nlogox` | Llamar al puente desde NetLogo (sondeos de D-001) |
| `org.nlogo.headless.Main` con el Java de NetLogo y BehaviorSpace en XML | `correr_netlogo.py` | Correr sin ventana; `JAVA_HOME` no sirve en esta máquina |
| Reglas del `Mundo` cambiadas por funciones que fallan | `puente.py`, `REGLAS_DEL_MUNDO` | Probar que el mundo vive en NetLogo (16.1) |
| Ida y vuelta binario → mensaje → binario | `puente.py`, `leer_trama` | Rechazar tramas mal formadas (16.3) |
| Redondeo al par en NetLogo (`redondear-par`) | `aco_mundo.nlogox` | Igualar `round` de Python en q4 (paridad exacta) |
| Mutantes por reemplazo de texto en copias del modelo | `mutantes_paridad.py` | Que la paridad detecte errores en las reglas |
| Tabla de reglas escrita por NetLogo y comparada con el `Mundo` de Python | `escribir-reglas`, `diferencia_de_reglas` | Ver reglas que los ensayos no ejercitan (cortar esquinas, redondeo en ,5) |
| Espía en `canal.enviar` del gemelo | `comparar_paridad.correr_gemelo` | Comparar los bytes de cada `PERCEPCION` (H1) |
| `GetWindowRect`, `DwmGetWindowAttribute`, `PIL.ImageGrab` | `capturar_netlogo.py` | Medir la ventana y capturarla sin el escritorio (16.7) |

## Cómo probarlo

`<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`; NetLogo 7.0.4 en `C:/Program Files/NetLogo 7.0.4`
(si está en otra carpeta, variable `NETLOGO`).

```
# desde gemelo/ del clon limpio
<python> -X utf8 netlogo/correr_netlogo.py --config configs/default.yaml --semilla 1   # motivo=verificada ticks=294
<python> -X utf8 netlogo/comparar_paridad.py --rapido                                 # 7 de 7 idénticos
<python> -X utf8 netlogo/comparar_paridad.py                                          # 70 de 70 (~13 min)
<python> -X utf8 netlogo/mutantes_paridad.py                                          # 5 DETECTADO, código 0 (~6 min)
ACO_NETLOGO=1 <python> -I -X utf8 -m pytest -q -W ignore tests/test_netlogo.py      # 20 passed (~10 min)
<python> -B -I -X utf8 -m pytest -q -p no:cacheprovider -W ignore                     # 566 passed, 20 skipped
<python> -B -X utf8 reproducir/comparar.py --completo                                 # PASA
<python> -B -X utf8 docs/informes/comparar_con_cc92c26.py                             # PASA
# desde la raíz
<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore # 191 passed
<python> -B -I -X utf8 -m pytest oraculo -q -p no:cacheprovider -W ignore             # 7 passed
```

Con ventana: §2.9, paso 4.

## Lo que se sabe que no está cubierto

- `abortado` y la acción bloqueada solo se prueban con un NetLogo simulado en Python (`test_puente.py`). Con el gemelo,
  en los 3 YAML × semillas 1–39, ningún ensayo terminó en `abortado` y `bloqueadas` sumó 0 (`cierres.json`).
- Con ventana, cada tick cuesta más que sin ventana (34–35 ms el último tick medido). No se midió por qué.
- Arrancar 3 NetLogo a la vez hace que la extensión `py` a veces diga "Python is not responding"; `correr_netlogo.py`
  reintenta ese error de arranque hasta 2 veces (11 y 5 reintentos en dos corridas de los 70 casos).
- `otro_orden` se detecta solo por diferencias de 1 ulp en la feromona (H2 del revisor).
