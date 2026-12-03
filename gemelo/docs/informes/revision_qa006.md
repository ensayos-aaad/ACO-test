# Revisión del reporte de QA de la ronda 006 (visor en vivo, HEAD `8ca2eb5`)

Informe del revisor (sesión 7, 2026-12-03), guardado por la orquestadora. No modificó nada del repositorio. Sus scripts
quedaron en el scratchpad de la sesión (`h2.py`, `tic.py`, `opciones2.py`, `opciones3.py`, `lim0.yaml`).

## Veredictos

| Punto | Veredicto |
|---|---|
| H1 | **Se reproduce** |
| H2, cierre por límite | **Se reproduce** |
| H2, cierre por fase (verificada, verificadora falló, abortado) | **Se reproduce** |
| 147 pruebas de QA en PASA | **PASA** (`147 passed in 103.14s`) |
| `test_qa_006_visor_en_vivo.py` tiene 22 pruebas | **PASA** (`22 tests collected`) |
| Ninguna prueba nueva depende del foco | **PASA en parte** |
| ⏭ con 6000 ticks (una corrida, `ausente`) | **PASA** (bloqueo de 10,933 s; QA: 12,218 s) |
| Las 22 pruebas prueban lo que dicen sus nombres | **PASA, con dos matices** |

## H1

Con un solo cuadro y el ensayo cerrado (`limite=0`), ▶ deja el visor "reproduciendo" un intervalo
(`reproductor.py:75-82`):

```
tras siguiente: 1 True limite cuadro 0 de 0 · en pausa · 8 cuadros/s
repro= True boton= ⏸ temp= True estado= cuadro 0 de 0 · reproduciendo · 1 cuadros/s
tras 1.03 s: repro= False boton= ▶ temp= False
```

No lo introdujo B: ya estaba en `cc92c26`. Pero en la repetición no se alcanza, porque no puede abrir un ensayo de un
cuadro (O1). **Recomendación: corregir ahora**, en dos líneas, con una prueba (en vivo, `limite=0`, ▶| y luego ▶ deben dejar
`reproduciendo=False` y `_temporizador is None`):

```python
if self.al_final and self.completo:
    if self.n_cuadros == 1:
        return  # nada que reproducir: queda en pausa
    self.inicio()
self.reproduciendo = True
```

## H2

| Caso | Motivo | Ticks | Cuadros | Pulsaciones de ▶\| | Pasos extra |
|---|---|---|---|---|---|
| `limite=1` | límite | 1 | 2 | 2 | 1 |
| `limite=2` | límite | 2 | 3 | 3 | 1 |
| `default`, viajes=1, semilla 3 | verificada | 49 | 50 | 50 | 1 |
| `aleatorio`, semilla 3 | verificadora falló | 440 | 441 | 441 | 1 |
| abortado inyectado | abortado | 3 | 4 | 4 | 1 |

- Con ▶ (temporizador) también hace falta 1 intervalo extra.
- **El cuadro del paso extra es igual al estado final**: mismo `Cuadro`, mismo índice, misma cantidad de cuadros. Solo cambia
  la decoración: el rótulo final, la ruta discontinua si se verificó, y desaparece "(en vivo)". B-2 no se ve afectado.
- **Causa:** `Simulacion.avanzar` (`simulacion.py:424-443`) decide el cierre al empezar la llamada siguiente.

**Opciones**, probadas con subclases de `EnsayoEnVivo` en un script, sin tocar el repositorio. Se usaron los 27 casos de
B-1/B-2 más 9 bordes: límites 0, 1, 2 y 40, verificada, verificadora asentada justo en el límite (`limite=49`),
`limite=48`, verificadora falló y abortado.

| Opción | B-1 y B-2 en los 36 casos | Pasos extra |
|---|---|---|
| Código actual | 36/36 bien | siempre 1 |
| (a) cerrar si `sim.tick == limite` | 36/36 bien | 0 por límite; **1 por fase** y con `limite=0` |
| (a) ampliada, con un predicado sin efectos que repite la lógica de `_avanzar_fase` y del límite | 36/36 bien | 0 salvo `limite=0`; toca el motor (repetir B-1 y `comparar.py --completo`) |
| (b) un tick por delante | 36/36 bien | **0 en todos**, también `limite=0` |

Sobre (b):
- **No toca el motor.**
- **Costos:** el motor va un tick por delante de lo que se ve (≈ 2 ms); `terminado` y `resultado` pasan a significar "cerró
  y no queda cuadro pendiente"; quien inyecte algo en `fuente.sim` en el tick 0 lo hace después de calcularlo (las
  inyecciones de QA son en el tick 2 y siguen bien).
- Con `limite=0` el ensayo se abre ya cerrado, así que H1 debe corregirse junto con (b).

**Recomendación:** H2 con (b) antes de la ronda 007, porque pygame usará la misma fuente. Debe ir con una prueba en
`gemelo/tests/` que exija 0 pasos extra en límite, verificada, verificadora falló, abortado y límites 0 a 2. Si no se hace
ahora, dejarlo documentado.

## Foco y las 22 pruebas de QA

- `_activar_tecla` (l. 72-90) usa `event_generate` y, si `focus_get()` es `None`, llama directamente al comando Tcl. El
  respaldo funciona.
- **Matices:**
  - hay una carrera pequeña entre `focus_get()` y `event_generate`;
  - por el respaldo, la prueba no detecta un control que se trague la tecla (tipo H4 de la ronda 004);
  - de los "9 atajos verificados", **7 se disparan**; `<KP_Add>` y `<KP_Subtract>` solo se comprueban como registrados.
    Es una afirmación de más, leve.
- **Blitting a 0 px, sensible:**
  - código actual: [0, 0, 0, 0] px distintos;
  - mutante sin `_encima`: [16067, 16067, 16067, 7623];
  - mutante sin el dibujo de cada cuadro: [34179, 41743, 34179, 9601].
- **Límites 1 y 2:** pulsan ▶| `limite + 2` veces, así que toleran el paso extra de H2. No lo detectan y tampoco detectarían
  su corrección. **Límite 0:** no llama a ▶ después de cerrar, así que no cubre H1.
- **Incorporarlas:** dejarlas en `.handoff/pruebas_qa/`. Desarrollo debe escribir en `gemelo/tests/` su propia prueba del
  número exacto de pasos. Si se incorpora algo, lo que más aporta es el blitting a 0 px con el mundo compartido y la
  equivalencia en el caso abortado.

## O1 (nueva, leve)

Con `limite: 0`, la repetición no se puede abrir y el error engaña: `cuadros()` dice "El ensayo no se corrió con
'registrar'" (`cuadros.py:57-58`) aunque sí se corrió con `registrar=True`. En vivo, el mismo ensayo muestra 1 cuadro.

## Lo que no pudo comprobar

- Las 434 + 7 pruebas, `comparar.py --completo` y `comparar_con_cc92c26.py`.
- ⏭ en `pista_de_baile` y `rescate`.
- `medir_en_vivo.py` y `medir_apertura.py`.
- (b) implementada en el repositorio.
- La carrera de foco (deducida leyendo el código).
