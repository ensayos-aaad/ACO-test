# KAIZEN — retrospectivas de sesión

`PROMPT-ZERO.md` §4 define el Kaizen del proyecto como una **retrospectiva de 3 puntos al cerrar cada sesión**, y el paso de
cierre (§6.5) la incluye. **No se hizo al cierre de las sesiones 0 a 5** (F-036): se detectó el 2026-12-02 cuando el operador
preguntó si la mejora continua era demostrable. Las retrospectivas de las sesiones 0 a 5 se **reconstruyeron** ese día desde
`CHANGELOG.md`, `FAILURES.md` y el historial de `CLAUDE.md`; no recogen lo que se habría dicho en su momento. La de la
sesión 6 es la primera hecha al cierre. La primera versión de este archivo dio **NO PASA** ante el revisor
(`gemelo/docs/informes/revision_kaizen.md`); esta es la corregida con su redacción.

**Formato de cada retrospectiva:**
1. **Qué funcionó** (con su evidencia).
2. **Qué falló** (con su F-xxx).
3. **Qué cambiar** (una acción concreta y comprobable en la sesión siguiente).
4. **¿Se sostuvo lo que se decidió cambiar antes?** Sí / No / En parte / Sin dato, con la evidencia. La ausencia de una
   falla no cuenta como "Sí" si la lección no se puso a prueba.

El punto 4 **agrega un punto a los 3 de `PROMPT-ZERO.md` §4**: es un cambio de método propuesto por Claude y
**aprobado por el operador** el 2026-12-02 a las 23:18 -0500.

**Corte entre sesiones** (por la fecha y hora de cada registro): S0 = 2026-11-16 hasta las 20:31; S1 = 2026-11-16 desde las
20:50; S2 = 2026-11-17; S3 = 2026-11-18; S4 = 2026-11-19 y 2026-11-20; S5 = 2026-11-25; S6 = 2026-12-02. Por eso F-010 y
F-011 (21:27) van en la S1, aunque `CHANGELOG.md` pone el artefacto 7 en la S2, la del commit.

La clasificación de las fallas por tipo (sección final) es de la orquestadora (Claude) y es discutible; cada F-xxx está en
`FAILURES.md` con su detalle.

---

## Sesión 6 — 2026-12-02 (hecha al cierre)

1. **Qué funcionó**
   - La decisión K se tomó comparando opciones con datos comprobados en el entorno (Tk 8.6 y TkAgg), no de memoria
     (`DECISIONES-PRUEBA.md` K).
   - La revisión interna previa atrapó antes de QA los controles fuera de la pantalla y la velocidad no cumplida (F-033);
     QA atrapó después lo que esa corrección no cubrió (F-034). Ronda 005: PASA.
   - El manual del visor se escribió desde evidencia medida y con capturas reales, y el revisor lo siguió paso a paso
     (`gemelo/docs/informes/revision_div06.md`). Las 31 capturas se recortaron para no mostrar el escritorio y se comprobó
     por programa que no quedan píxeles ajenos (`gemelo/docs/informes/evidencia_manual_visor.md:16-24`).
2. **Qué falló**
   - Una corrección introdujo un defecto nuevo (F-034, sobre F-033).
   - Afirmaciones de más: una docstring (F-033), la frase "idéntico a cualquier tamaño" de la guía (F-034), y en los textos
     06 y 07 un paso equivocado, C3 mal descrito, dos "no se ha medido" falsos y el mecanismo del *blitting* (F-035).
   - Una cifra de Claude sin método ("de ≈ 430 a ≈ 70–90 ms") que otros citaron y que no se reproduce (F-035).
   - Horas del historial de `CLAUDE.md` escritas sin consultar el reloj, tres veces en la misma noche (entradas de las
     23:05, 23:10 y una que se escribió como 23:25 y era 23:17); recaída de F-006, anotada en `CLAUDE.md`.
   - El Kaizen no se había hecho en las 6 sesiones anteriores (F-036). Y la primera versión de este archivo dio NO PASA: la
     lectura contradecía su propia tabla, un registro se contaba y se excluía a la vez, la lista de exclusiones escondía
     fallas y varios "Sí" no tenían dato (`revision_kaizen.md`). Otra vez el patrón de F-028.
3. **Qué cambiar**
   - Cada cifra de rendimiento se anota con su método (qué, versión, tamaño, cuántas repeticiones) (F-035).
   - Antes de escribir "no se ha medido", buscar en los datos publicados (F-035).
   - **Acción nueva para la sesión 7:** los textos de Claude que explican un mecanismo o dan cifras (entregas a QA,
     `CLAUDE.md`, `ESTADO-PREHARDWARE.md`, este archivo) llevan al final una tabla "afirmación → fuente (archivo:línea o
     comando)", como ya hace el divulgador. Se comprueba contando las afirmaciones de más que encuentren el revisor o QA en
     la sesión 7.
   - Retrospectiva al cerrar cada sesión, en este archivo.
4. **¿Se sostuvo lo anterior?**
   - F-028 (citar el código o la cifra): **No.** Se repitió en F-033, F-034, F-035 y en la primera versión de este archivo.
   - F-029 (al endurecer una validación, buscar las llamadas): **Sin dato.** No consta que en la S6 se endureciera una
     validación; el patrón más amplio, "una corrección introduce un defecto", se repitió (F-034).
   - Revisión interna antes de entregar a QA (S5): **Sí** (F-033, `revision_r004.md`).
   - Horas con `date` (S0): **No** (tres entradas del historial de esta noche).

## Sesión 5 — 2026-11-25 (reconstruida)

1. **Qué funcionó:** el QA externo (ADR-004) atrapó en su primera ronda real una regresión que la revisión interna dio por
   buena (F-029); la guía de reproducción se siguió desde un clon limpio y dio PASA (ronda 003).
2. **Qué falló:** regresión al endurecer una validación (F-029); una afirmación falsa sobre un mecanismo en una entrega
   (F-030); el comparador de la guía, ciego al color, y una cifra mal (F-031); 8 frases de más en `ESTADO-PREHARDWARE.md`
   (F-032).
3. **Qué cambiar:** al endurecer una validación, buscar todas las llamadas que reconstruyen el objeto (F-029); revisión
   interna antes de cada entrega a QA.
4. **¿Se sostuvo lo anterior?**
   - F-028: **No** (F-030, F-031, F-032). Usar la redacción del revisor: sí, en las tres.
   - Pruebas con mutante (S4): **No** una vez (F-031: el comparador se probó sin atacar el canal que no miraba).

## Sesión 4 — 2026-11-19 y 2026-11-20 (reconstruida)

1. **Qué funcionó:** el revisor reprodujo los 8 defectos de F-023 antes de corregir; pruebas con mutante (3 pruebas no
   detectaban su defecto y se reforzó una cuarta; F-023 punto 5 y F-024); los experimentos publicados salieron idénticos
   byte a byte; la autorización nocturna del operador tenía reglas claras de parada y se cumplieron.
2. **Qué falló:** la corrección del canal introdujo un defecto nuevo (N1 y N2, F-025); horas estimadas otra vez (F-026 y
   F-028 punto 6); `Random(-3)` = `Random(3)` (F-026, observación 2; corregido en la ronda 001); el comando del notebook
   usaba otro Python (F-027); textos que afirmaban más de lo que el dato sostiene, en tres pasadas del revisor, entre ellos
   un mecanismo no medido en el notebook (F-028).
3. **Qué cambiar:** toda frase que explique un mecanismo cita el código o la cifra; ante un NO PASA de texto, usar la
   redacción del revisor (F-028); pruebas con mutante para cada mejora (`USO-DEL-PROTOCOLO.md` §7).
4. **¿Se sostuvo lo anterior?**
   - Medir mecanismos (S3): **En parte.** En el código sí (contadores C4 en cada ensayo); en el texto no: el notebook
     explicó un resultado con un mecanismo no medido (F-028, punto 2).
   - Horas con `date` (S0): **No**, dos veces (F-026 y F-028 punto 6).

## Sesión 3 — 2026-11-18 (reconstruida)

1. **Qué funcionó:** analizar el trabajo de otro modelo (Gemini) destapó un defecto real (F-020); se creó el equipo de
   agentes con un revisor que no conoce el razonamiento; F-020 se corrigió y verificó (F-022).
2. **Qué falló:** la madre rescataba a la verificadora desde la S1 (F-020) porque Claude dedujo "el rescate no se dispara"
   sin contar los envíos (F-021); en la corrección, contadores leídos con los hilos detenidos y rescates en camino sin
   clasificar (observaciones del revisor en F-022); el bloque B + C se subió "pendiente de revisión" y dio NO PASA (F-023);
   el informe completo del revisor se perdió al cerrar la sesión (`USO-DEL-PROTOCOLO.md` §3).
3. **Qué cambiar:** medir los mecanismos, no inferirlos del resultado (F-021, C4); guardar todo informe de un agente en el
   repositorio antes de actuar sobre él.
4. **¿Se sostuvo lo anterior?** Separar exploratorio de confirmatorio (S2): **Sí:** el experimentador declaró las pruebas
   antes de repetir los 480 ensayos (`rescate_tras_F020.md:3`; F-022).

## Sesión 2 — 2026-11-17 (reconstruida)

1. **Qué funcionó:** tolerancias del oráculo declaradas antes de escribir el código (F-014); parámetros J1–J6 declarados
   antes de implementar (F-015); la investigación de C3 escribió sus hipótesis antes de correr
   (`oraculo/INVESTIGACION-C3.md:8`).
2. **Qué falló:** atasco en callejones al repetir viajes, con un primer arreglo que empeoró el resultado (F-016); el `FIN` se
   contaba como tráfico de la colonia (F-013, punto 4); la variante logarítmica convertía la percepción dos veces (F-017);
   las pruebas del notebook se fijaron después de la mirada exploratoria (F-019); "el rescate no se dispara" se repitió sin
   contarlo (F-013, F-018; ya en F-010, en la S1; causa registrada después como F-021).
3. **Qué cambiar:** separar lo exploratorio de lo confirmatorio y declararlo (F-019).
4. **¿Se sostuvo lo anterior?** Fijar versiones del entorno (S1): **Sí**, sin falla de entorno registrada en la S2.

## Sesión 1 — 2026-11-16 desde las 20:50 (reconstruida)

1. **Qué funcionó:** artefactos 1 y 3 a 7 con sus pruebas (170 al terminar el 7, `CLAUDE.md`, 2026-11-16 21:27); la línea
   base sin madre se midió antes de ajustar nada (F-009); C1 en PASA a nivel del agente.
2. **Qué falló:** el entorno conda no se creaba con las versiones de `base` (F-008); la memoria de la madre guardaba pedidos
   sin límite (F-011); se afirmó que el rescate "no cambia nada" sin contar los envíos (F-010; causa en F-021, S3); la
   madre ya rescataba a la verificadora (F-020, detectado en la S3).
3. **Qué cambiar:** fijar el entorno desde el canal conda (`gemelo/environment.yml`).
4. **¿Se sostuvo lo anterior?** Apertura con resumen de 5 líneas (S0): **Sin dato:** no hay falla registrada, pero tampoco
   registro de la apertura en la S1; la primera apertura anotada con el resumen de 5 líneas es la de la S3 (`CLAUDE.md`,
   2026-11-18 22:46).

## Sesión 0 — 2026-11-16 hasta las 20:31 (reconstruida)

1. **Qué funcionó:** copia de la referencia con su procedencia (ADR-001); inventario con los vacíos I1–I10 sin corregirlos;
   decisiones registradas con todas las opciones.
2. **Qué falló:** se omitió la apertura de sesión (F-004, lo señaló el operador); el intérprete equivocado (F-005); una hora
   estimada (F-006); un PDF no inventariado (F-007, lo señaló el operador). El operador declaró que aprueba "con
   bendición" por sobrecarga de información (`ASSUMPTIONS.md`).
3. **Qué cambiar:** resumen de 5 líneas al abrir; horas con `date`; el Python de Anaconda por su ruta completa; respuestas
   ejecutivas y el detalle en los archivos.
4. **¿Se sostuvo lo anterior?** No aplica (primera sesión).

---

## Recurrencia de fallas por tipo

Conteo de **registros** de `FAILURES.md` por tipo y por **sesión en que se registraron** (no en la que se originó la falla:
por eso F-021 aparece en la S3 aunque sus afirmaciones son de la S1 y la S2). Un registro puede contar en dos tipos. No
incluye los registros que son solo resultados de experimentos (F-009, F-010, F-012, F-014, F-015, F-018, F-024). F-013,
F-017, F-019, F-022 y F-026 son resultados que además registran una falla; cuentan solo por esa falla.

| Tipo | S0 | S1 | S2 | S3 | S4 | S5 | S6 | Registros |
|---|---|---|---|---|---|---|---|---|
| Afirmar más de lo que el dato sostiene (en texto o deducido sin medir) | | | | 1 | 1 | 3 | 4 | F-021, F-028, F-030, F-031, F-032, F-033, F-034, F-035, F-036 (primera versión de este archivo) |
| Una corrección introduce un defecto nuevo | | | 1 | | 1 | 1 | 1 | F-016, F-025, F-029, F-034 |
| Defecto de código (no regresión) | | 1 | 3 | 3 | 1 | 1 | 1 | F-011, F-013, F-016, F-017, F-020, F-022, F-023, F-026, F-031, F-033 |
| Paso del método omitido o hecho a ojo | 3 | | 1 | | 2 | | 1 | F-004, F-006, F-007, F-019, F-026 (hora estimada), F-028 (punto 6), F-036. Las horas estimadas de la S6 están anotadas en `CLAUDE.md`, sin registro propio, y no se cuentan |
| Entorno o intérprete | 3 | 1 | | | 1 | | | F-002, F-003, F-005, F-008, F-027 (F-003 y F-005 son el mismo hecho) |
| Referencia incompleta | 1 | | | | | | | F-001 |

**Lectura:**
- **Los registros con afirmaciones de más no bajan** (3 y 4 en las dos últimas sesiones). El conteo es por registro y por
  fecha de detección, y depende de cuántos verificadores hubo (revisor desde la S3, QA desde la S5): muestra que se siguen
  encontrando, no si Claude produce menos. La contramedida las **detecta** antes del commit en 5 de los 8 registros
  anteriores a este archivo, pero no las **previene**. Al menos tres escaparon a un commit: F-021 ("el rescate no se
  dispara", en F-010, F-013 y F-018), F-030 (en la entrega 001) y F-035 (la cifra de la entrega 004 y del historial).
- **Las regresiones por corrección aparecen en la S2 y en cada sesión desde la S4.** La contramedida de F-029 cubrió su
  caso concreto, no el patrón.
- **Las fallas de entorno bajan tras la S0** (3 en la S0, 1 en la S1, 1 en la S4 y ninguna después); **las de método
  omitido no desaparecen:** reaparecen en la S2 (F-019), la S4 (F-026 y F-028 punto 6) y la S6 (F-036, el propio Kaizen).
- **Desde la S3, 8 de los 9 registros de defectos de código y regresiones (F-022, F-023, F-025, F-026, F-029, F-031,
  F-033, F-034) los detectó alguien distinto de quien los hizo antes de cerrar el bloque;** F-020 apareció dos sesiones
  después.

## Indicadores para las próximas sesiones

Se anotan en cada retrospectiva:
1. Afirmaciones de más detectadas (por el revisor, QA o el operador).
2. Regresiones introducidas por una corrección.
3. Fallas que escaparon a un commit.
4. Recurrencias de una lección ya escrita en `CLAUDE.md` ("Lecciones vigentes").
