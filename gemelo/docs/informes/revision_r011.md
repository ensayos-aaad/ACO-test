# Revisión de la ronda 011 (corrección de H1–H4 y cosméticos del reporte de QA 010)

Informe del revisor, tal cual lo entregó (recibido el 2026-12-05 a las 15:17 -0500; revisó de 15:01:26 a 15:16:44).
Sus copias de trabajo quedaron en la carpeta temporal de la sesión, fuera del repositorio. La corrección de cada
hallazgo está al final, en "Corrección".

---

**Veredicto global: PASA en el código. NO PASA a la letra en R11-5 (falta medir la causa) y hay 7 hallazgos leves.**

- Las cuatro correcciones hacen lo que piden H1–H4. Lo comprobé con NetLogo real donde aplica.
- Las pruebas nuevas fallan con el código de `50f03b7`.
- Lo que falla:
  - R11-5 pide "causa medida" y la causa no se midió.
  - Cuatro de mis mutantes sobreviven: el contador de medios niveles, la tolerancia, y dos de la línea final.
  - Hay textos con cifras de más.

Revisé del 2026-12-05 15:01:26 al 15:16:44 -0500 (horas tomadas con `date`). Trabajé sobre copias en la carpeta temporal de la sesión (`revisor_r011/`):
- `viejo/` es `git archive 50f03b7`;
- `nuevo/` y `repo/` son copias del árbol de trabajo;
- `mv/` es la copia nueva con el modelo viejo.

`git status --short` y `git diff --stat 50f03b7` dieron lo mismo antes y después: 21 archivos, +206/−28, y los mismos 5 sin seguimiento. No toqué el repositorio.

## 1. Criterios

| Criterio | Veredicto | Evidencia |
|---|---|---|
| R11-1 (H1) | **PASA** | Las pausas son de 2 y 4 s y el tope sigue en 2. Con el experimento simulado: `pausas == [2.0, 4.0]`, 3 llamadas y `reintentos_de_arranque=2`. La línea final lo dice: `--rapido` real a las 15:08–15:10 dio `7 de 7 idénticos; reintentos de arranque: 0; casos que NetLogo no pudo correr: 0`, RC 0. En un fallo de arranque simulado, `comparar_caso` da `pasa=False, reintentos_de_arranque=2`, así que los reintentos sí salen en los casos que fallan. `REPRODUCIR.md` §2.9 y la fila de problemas dicen `--procesos 1` y "que la pausa lo evite no está medido". Efecto en el tiempo: como mucho 6 s por caso. En la corrida de la ronda 011 hubo 8 reintentos de 1 cada uno, unos 16 s en total frente a 13 min 31 s. |
| R11-2 (H2) | **PASA** | Con NetLogo real y `limite: 0`, el código nuevo da `ms por tick: sin ticks (0 ticks)` con RC 0. El código viejo da `KeyError: 'min'` con RC 1. |
| R11-3 (H3) | **PASA** | `go_sin_setup()` con el modelo viejo da `err=MAP expected input to be a list but got the number 0 instead.` en los dos casos; con el nuevo, `err=sin_error`, `mensaje=Primero setup (y corregir el error, si lo hay).` y `estado=0`. `ACO_NETLOGO=1 pytest -k r11_3`: el modelo nuevo da `1 passed`; el viejo (copia `mv/`) da `1 failed`. |
| R11-4 (H4) | **PASA en el código, con huecos en la prueba** (H-A, H-B) | Se aceptan `tau_max` 10, 20, 100, 0,3, 0,7, 1, 3, 255, 300, 1e-6 y 1e6. Se rechazan una tabla incompleta, un valor fuera de medio nivel y los duplicados (32 filas → rechazo). En los 70 casos del repositorio el contador sigue en 15 (`paridad_completa.json`: `{15}`). |
| R11-5 | **NO PASA a la letra** (H-D) | La etiqueta se lee completa en `netlogo_ventana.png` y en `netlogo_ventana_final.png` (las miré). §2.3 trae la cifra vigente. Pero el criterio pide "causa medida, y corregida o declarada", y la evidencia dice "la causa no se midió". |
| R11-6 | **PASA** | En mi copia, la suite del gemelo dio **576 passed, 21 skipped en 11 min 19 s**, con carga de NetLogo al mismo tiempo durante una parte. Las 21 saltadas son todas de `test_netlogo.py` (salida `-rs`). `test_puente.py` completo: 40 passed. `test_qa_010_netlogo.py`: 30 passed. Paridad `--rapido`: 7/7. No repetí ni la paridad de 70 ni los mutantes de paridad. `suites.txt` cuadra, y la suspensión de 12:56:14 a 14:39:28 está en el registro de Windows (Kernel-Power 42, Power-Troubleshooter 1). |

## 2. ¿Las pruebas detectan el defecto?

- **Las 10 `test_r11_*` contra el código de `50f03b7`:** `10 failed, 30 deselected`. Los motivos:
  - las de `tau_max` 10, 20, 100, 0,3 y 0,7 fallan por el defecto real (`tabla de q4 incompleta`);
  - las de 1 y 300 fallan porque no existe `medio_nivel`;
  - **`test_r11_1_reintento...` falla porque no existe `REINTENTOS_DE_ARRANQUE`, no porque falte la pausa** (H-F);
  - la de la línea final falla porque el texto no está;
  - la de la línea de comandos falla con `KeyError`.
- **Mis 12 mutantes**, con `scripts/mutantes.py` sobre la copia `nuevo/` (corrí `-k "r11 or reglas"`):

| Mutante | Resultado |
|---|---|
| m1 sin `time.sleep` | DETECTADO |
| m2 pausa fija | DETECTADO |
| m3 `abs_tol=0` | DETECTADO (5 fallan) |
| m4 `medio_nivel` devuelve `round(k)` sin comprobar cercanía | DETECTADO (7 fallan) |
| **m5 `abs_tol=0.02`** | **SOBREVIVE** |
| **m6 contador de `comparar_caso` vuelto al de `50f03b7` (el defecto H4)** | **SOBREVIVE** |
| **m7 "no pudo correr" cuenta todo caso que no pasa** | **SOBREVIVE** |
| **m8 `reintentos_de_arranque` solo en los casos que corren (como en `50f03b7`)** | **SOBREVIVE** |
| m9 sin el aviso de `--procesos 1` | DETECTADO |
| m10 0 ticks devuelve 1 | DETECTADO |
| m11 `>` en lugar de `==` en el tope | DETECTADO |
| m12 `set` en lugar de `sorted` (deja pasar duplicados) | SOBREVIVE (el código es más estricto que la prueba; inocuo) |

- **El mutante de la guarda de `go`** (quitar `not is-string?`) es el modelo viejo: DETECTADO.

## Hallazgos

**H-D (media, criterio). R11-5 se declara PASA sin cumplir "causa medida".**
- Dónde: `evidencia_r011.md:18` y F-040.
- Escenario: el criterio (`ARTEFACTOS.md`) pide "causa medida, y corregida o declarada"; la evidencia escribe "la causa no se midió" y lo marca PASA.
- La única prueba ("esperar 1 s") no se guardó (`--nombre prueba`, borrada), así que no se puede comprobar.
- Una hipótesis mía, sin medir: `export-interface` corre dentro del mismo `startup` (`capturar_netlogo.py:55-56`), así que una espera dentro de ese procedimiento quizá no deja que los monitores se refresquen. Si es así, esperar 1 s no pone a prueba la causa.
- Corrección: marcar R11-5 como NO PASA en esa parte y que el operador decida si mide la causa o cambia el criterio. Redacción propuesta: "R11-5: NO PASA en los monitores de `netlogo_interfaz*.png`: la causa no se midió (solo se probó esperar 1 s, sin registro); el límite queda declarado en `capturar_netlogo.py`. Etiqueta y §2.3: PASA."

**H-A (leve, prueba). Ninguna prueba toca el contador `q4_en_medio_nivel` de `comparar_caso`.**
- Dónde: `test_puente.py`, último `assert` de `test_r11_4`. Recalcula la cuenta con `CP.medio_nivel` en lugar de ejercer `comparar_paridad.py:171-173`.
- Escenario: m6 devuelve el contador al del defecto H4 y las 12 pruebas pasan.
- Además, el contador ya no cuenta empates exactos, que es lo que mostraba como evidencia de N2:

  | `tau_max` | Contados | Empates exactos |
  |---|---|---|
  | 10, 20, 100 | 15 | 14 |
  | 0,3 | 15 | 13 |
  | 0,7 | 15 | 12 |

  Con 1 y 300 da 15 en las dos cuentas.
- Corrección: una prueba que llame a `comparar_caso` con `C.correr` simulado y `tau_max` 10. Y declarar en `medio_nivel` o en la evidencia: "Con tolerancia, el contador incluye medios niveles que en coma flotante no son empates exactos (con `tau_max` 10: 15 contados, 14 exactos); en esos puntos no se prueba el redondeo al par."

**H-B (leve, prueba). Se puede aflojar la tolerancia mucho sin que nada lo note.**
- Dónde: `test_puente.py`, caso `fuera = q4[-1][0] * 0.999`, que se desvía 0,03 medio nivel.
- Escenario: m5 sube `abs_tol` de 1e-9 a 0,02 y sobrevive.
- Corrección: usar un factor más fino, por ejemplo `* (1 + 1e-6)` (desvío 3e-5), o probar `medio_nivel` directamente con un valor a 1e-6 de un medio nivel.

**H-C (leve, prueba). La línea final de `comparar_paridad.py` solo se prueba con un informe armado a mano.**
- Dónde: `test_r11_1_la_linea_final...`.
- Escenario:
  - m8 vuelve a poner `reintentos_de_arranque` solo en los casos que corren. Con eso, en el escenario de H1 los reintentos de los casos fallidos no se cuentan, y sobrevive.
  - m7 cuenta como "NetLogo no pudo correr" cualquier diferencia de paridad, y sobrevive.
- Comprobé a mano que el código actual sí da `reintentos_de_arranque=2` en un fallo de arranque.
- Corrección: una prueba de `comparar_caso` con `C.correr` simulado que devuelva `error` y `reintentos_de_arranque=2`, más un caso del informe con una diferencia de paridad que no sea de arranque.

**H-E (leve, texto). Tiempos de `REPRODUCIR.md` sin respaldo suficiente.**
- §2.3 (línea 68) dice "≈ 7–9 min", pero sale de una sola corrida (508 s). QA midió la misma suite en 847 s (`010-reporte_qa.md:45`) y yo en 679 s, con carga.
  - Propuesta: "(≈ 8–14 min: 8 min 28 s y 11 min 19 s en la máquina de desarrollo, 14 min en la corrida de QA de la ronda 010)".
- §2.9, paso 2, dice "≈ 14–22 min", pero la corrida de la ronda 011 tardó 13 min 31 s (`suites.txt`, de 12:40:20 a 12:53:51).
  - Propuesta: "(≈ 13–22 min)".
- `--procesos 1` "tarda más" sin decir cuánto. La suma de las corridas de NetLogo en los 70 casos fue de 31,6 min (`paridad_completa.json`), con el arranque dentro.
  - Propuesta: "(unos 32 min o más; no medido de punta a punta)".

**H-F (cosmético, texto). "Fallan sin la corrección" está incompleto en la evidencia y en F-040.**
- Dónde: `evidencia_r011.md:23` y F-040.
- Escenario: `test_r11_1_reintento_de_arranque_con_pausa_y_tope` también falla con `50f03b7` solo porque falta un nombre (`REINTENTOS_DE_ARRANQUE`), no por la pausa.
- Redacción propuesta: "Las de `tau_max` 1 y 300 y `test_r11_1_reintento…` fallan con el código de `50f03b7` porque faltan `medio_nivel` y `REINTENTOS_DE_ARRANQUE`; que la del reintento detecta que falta la pausa lo mostró el revisor con un mutante sin `time.sleep` (DETECTADO)."

**H-G (cosmético). La ventana ya no dice cuál es el tope.**
- Dónde: `aco_mundo.nlogox:454`.
- Escenario: al quitar "(10 ms)", el valor de 10 ms no aparece en ningún lugar de la ventana ni en la pestaña de información (`grep "10 ms"` no da nada en el modelo).
- Corrección: `display="ticks sobre 10 ms"`, que es más corta que la actual y cabe en el ancho de 150.

**H-H (leve, anterior a la ronda, no es regresión). `tau_max` 0.**
- `crear_mundo` acepta `tau_max: 0.0`.
- `medio_nivel(t, 0)` lanza `ZeroDivisionError`, y el contador de `comparar_caso` (línea 173) también. El código de `50f03b7` hacía lo mismo.
- `diferencia_de_reglas` con `tau_max` 0 se salta la comprobación de tabla completa y acepta `q4=[]` (devuelve `None`).
- No afecta a los YAML del repositorio. Corrección: declararlo o rechazar `tau_max` 0 en la paridad.

## Textos revisados sin hallazgo
- La fila de problemas de §2.9: 6 reintentos del revisor, 6 de 70 casos de QA, y "6 de 6 sin reintentos" en las dos corridas. Cierto.
- La docstring de `capturar_netlogo.py`: coincide con `netlogo_interfaz_final.png` (0 y N/A) y con `netlogo_ventana_final.png` (terminado, 760).
- "Las 21 saltadas son las de `test_netlogo.py`": cierto.
- 576 = 566 + 10: cierto.
- 8 reintentos, 1 en cada uno de 8 casos: cierto.
- La suspensión: confirmada en el registro de Windows.
- Las horas de modificación son coherentes con "criterios antes del código": `ARTEFACTOS.md` a las 12:13:21; pruebas y código entre 12:14:49 y 12:17:32; la suite empezó a las 12:20:29.
- `REPRODUCIR.md` se modificó a las 14:51:39, después de la suite, pero mi suite pasa con la versión actual.

## Lo que no pude comprobar
- Que la pausa reduzca "Python is not responding": no se puede provocar ese error a voluntad. Solo probé la pausa con el experimento simulado.
- La prueba de "esperar 1 s" de R11-5: la captura se borró.
- La paridad de 70 casos y los mutantes de paridad: no los repetí, como pediste. Me baso en `medidas_r011/`.
- La regeneración de las capturas: no la repetí. Comparé las imágenes con `medidas_netlogo*.json`.

---

## Corrección

Hecha por la orquestadora el 2026-12-05, desde las 15:17 -0500 (escrita a las 15:24), sin segunda pasada del revisor.

| Hallazgo | Corrección |
|---|---|
| H-D | R11-5 se marcó NO PASA en los monitores, con la redacción del revisor. **Decisión del operador** (2026-12-05, "Quitar las exportadas"): `capturar_netlogo.py` ya no usa `export-interface` y `netlogo_interfaz*.png` se borraron; `evidencia_r011.md`, F-040 y `ARTEFACTOS.md` al día. |
| H-A | Prueba nueva `test_r11_4_contador_de_medios_niveles_en_comparar_caso` (`comparar_caso` con `C.correr` simulado y `tau_max` 10: 15). Detecta m6. Lo de los empates exactos se declara en el docstring de `medio_nivel` y en la evidencia, con la redacción del revisor. |
| H-B | El valor fuera de medio nivel se desvía `× (1 + 1e-6)`. Detecta m5 (`abs_tol=0.02`). |
| H-C | Prueba nueva `test_r11_1_comparar_caso_cuenta_reintentos_de_un_arranque_fallido` (fallo de arranque simulado con 2 reintentos, más una diferencia de paridad que no es de arranque). Detecta m7 y m8. |
| H-E | `REPRODUCIR.md` con los tiempos del revisor: §2.3 "≈ 8–14 min…", §2.9 "≈ 13–22 min" y `--procesos 1` "unos 32 min o más; no medido de punta a punta". |
| H-F | Evidencia y F-040 con la redacción del revisor. |
| H-G | Etiqueta `"ticks sobre 10 ms"`. `netlogo_ventana_final.png` regenerada y mirada: se lee completa. Al regenerar `netlogo_ventana.png`, la captura recogió otra ventana del escritorio con datos privados del operador; se restauró al instante a la del commit y no entró en git (**F-041**). `capturar_netlogo.py` ahora no guarda la captura si NetLogo no está delante (`ventana_tapada`), probado: se negó con el navegador delante. `netlogo_ventana.png` queda con la etiqueta vieja hasta capturarla con la pantalla libre. |
| H-H | Declarado en el docstring de `medio_nivel` y en "Lo que no se cubre" de la evidencia; no se cambia el comportamiento (anterior a esta ronda). |

Los 4 mutantes que sobrevivían (m5–m8) se comprobaron aplicándolos uno por uno a `comparar_paridad.py` y restaurándolo (`git diff --stat` igual antes y después): m5 7 fallan, m6 1, m7 1, m8 1. Un primer intento de m7 rompía la sintaxis y no se contó.
