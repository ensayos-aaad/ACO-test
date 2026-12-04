# Ronda 008 — entrega de Desarrollo a QA

- **Fecha y hora:** 2026-12-03 19:35 -0500
- **Commit base:** `6ea8c5d`. **Los cambios de esta ronda están en el commit `30e92d2`**, aprobado por el operador
  ("Commit y push") antes de pasarte el turno. Esta línea se agregó en un commit posterior que solo toca registros.
- **Quién entrega:** Claude (orquestadora)
- **Revisión interna previa:** el revisor revisó el visor (`gemelo/docs/informes/revision_pygame.md`, 18:45–18:58 -0500).
  - Código: **PASA** en P-1 a P-6.
  - **NO PASA** por la prueba de P-1 (H1): comparaba qué cuadro elegía el reproductor, no lo que se pintaba. Tres
    mutantes suyos sobrevivían.
  - También **NO PASA** por textos (H2 a H8).
  - Todo quedó corregido; las correcciones no tuvieron otra pasada del revisor.

## Objetivo del cambio

Un tercer visor del gemelo, dibujado con pygame en lugar de Tkinter y matplotlib, para animar hasta 30 cuadros/s (paso
"pygame" de la decisión K; bloque F3 de `PLAN-MEJORAS.md`). Usa los mismos datos y la misma lógica que el visor Tk.
Criterios P-1 a P-6, aprobados por el operador antes del código (2026-12-03 15:40 -0500).

## Archivos modificados

| Archivo | Qué cambió |
|---|---|
| `gemelo/environment.yml` | Sección `pip` con `pygame==2.6.1` y `pip=26.2.2` (decisión K6: pygame no está en `defaults`; por conda-forge movía el entorno) |
| `gemelo/tests/test_entorno.py` | Lee también las versiones fijadas con `==` (las de pip) |
| `gemelo/aco_gemelo/visor/pygame_visor.py` | Nuevo: `VisorPygame` y las funciones `abrir` y `abrir_en_vivo` |
| `gemelo/aco_gemelo/visor/reproductor.py` | Parámetro `velocidades`; por defecto, las del visor Tk (1, 2, 4, 8) |
| `gemelo/aco_gemelo/visor/__init__.py` | `abrir_pygame` y `abrir_pygame_en_vivo`, que importan pygame solo al llamarlas |
| `gemelo/aco_gemelo/__main__.py` | Opción `--pygame` de la orden `visor` |
| `gemelo/tests/test_pygame.py` | Nuevo: 88 pruebas, sin pantalla (`SDL_VIDEODRIVER=dummy`) |
| `gemelo/docs/informes/medir_pygame.py`, `medidas_pygame/` | Medición de P-3 y P-4 con ventana real, y sus datos |
| `gemelo/docs/informes/mutantes_pygame.py` | 14 mutantes a mano (en una copia temporal) |
| `gemelo/docs/informes/evidencia_pygame.md`, `revision_pygame.md` | Evidencia de P-1 a P-6 y la revisión interna |
| Registros | `PLAN-MEJORAS.md`, `DECISIONES-PRUEBA.md` (K6), `CHECKLIST-ENTORNO.md`, `ARTEFACTOS.md`, `CHANGELOG.md`, `CLAUDE.md` |

## Lo que cambia frente al visor Tk (para tus pruebas)

Mismas fuentes de cuadros (`FuenteRepeticion`, `EnsayoEnVivo`) y mismo `Reproductor`. Diferencias declaradas (H3 y H4 de
la revisión):

1. **Velocidades:** 1, 2, 4, 8, 15 y 30 cuadros/s (Tk: 1, 2, 4 y 8). Arranca en 8.
2. **Sin leyenda y sin selector de velocidad con el ratón:** la velocidad se cambia con + y − (también el "+" de un teclado
   en español, que llega como carácter).
3. **Esc cierra la ventana** (en Tk no).
4. **Mantener una tecla apretada la repite:** 500 ms de espera y una repetición cada 33 ms (`pygame.key.set_repeat`). Tk
   usa la repetición del sistema; los valores no son necesariamente iguales.
5. **Ventana de tamaño fijo y fondo blanco.** El tamaño de celda se calcula para que la ventana quepa en la pantalla.
6. **Temporizador con horas absolutas** (`_proximo += intervalo`): dibujar y esperar no acumulan atraso. Si se atrasa más
   de un intervalo, no recupera tics: sigue desde ahora.

## Técnicas y librerías usadas (trazabilidad)

| Qué | Dónde | Por qué |
|---|---|---|
| pygame 2.6.1 (SDL 2.28.4), instalado por pip | `pygame_visor.py` | Dibujar con primitivas (rectángulos, círculos, líneas) en una superficie, sin matplotlib |
| Controlador de video `dummy` de SDL | `test_pygame.py` | Probar sin pantalla |
| Importación diferida | `visor/__init__.py` | Que el resto del gemelo no cargue pygame (P-6) |
| Temporizador por horas absolutas | `pygame_visor.py`, `actualizar` | Velocidad real igual a la pedida (P-3) |
| Espía del dibujo (envolver `dibujar`, `_agentes` y `texto_cuadro`; `pygame.mask.from_threshold` para buscar el color de la verificadora) | `test_pygame.py`, `_espiar` | Comprobar lo que se pinta, no solo el índice (H1) |
| `GetWindowRect` y `SPI_GETWORKAREA` (`ctypes`) | `medir_pygame.py` | Medir si la ventana real cabe en la pantalla (P-4) |
| Mutantes a mano en una copia temporal, con tope de tiempo | `mutantes_pygame.py` | Comprobar que cada prueba detecta su defecto |

## Cómo probarlo

Sobre una copia en `%TEMP%/aco-qa/ronda-008/`. `<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`.

```
# desde la raíz de la copia
<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore      # esperado: 157 passed
<python> -B -I -X utf8 -m pytest oraculo -q -p no:cacheprovider -W ignore                  # 7 passed
# desde gemelo/ de la copia
<python> -B -I -X utf8 -m pytest -q -p no:cacheprovider -W ignore                          # 533 passed (~8 min)
<python> -X utf8 reproducir/comparar.py --completo                                           # PASA
<python> -X utf8 docs/informes/comparar_con_cc92c26.py                                       # 84 ensayos, PASA (en un clon)
<python> -X utf8 docs/informes/mutantes_pygame.py                                            # 14 DETECTADO (~7 min)
<python> -X utf8 docs/informes/medir_pygame.py --repeticiones 1                              # ventana real; sin --salida
<python> -X utf8 -m aco_gemelo visor --config configs/default.yaml --pygame
<python> -X utf8 -m aco_gemelo visor --config configs/default.yaml --pygame --en-vivo
```

**Instalación desde cero (nuevo en esta ronda):** `conda env create -f gemelo/environment.yml -n aco-qa-008` (con otro
nombre, para no tocar `aco-gemelo`) debería instalar pygame 2.6.1 por la sección `pip`. Luego, con ese entorno,
`pytest tests/test_entorno.py tests/test_pygame.py`. Al terminar se puede borrar con `conda env remove -n aco-qa-008`.

## Casos borde que QA debería validar

1. **Teclado y ratón físicos en la ventana real:** espacio, ←, → (también mantenidas), Inicio, Fin, + y − (con el "+" del
   teclado en español), Esc, la X de la ventana, los cinco botones y arrastrar la barra de avance. Nadie lo probó a mano.
2. Que se vea lo mismo que en el visor Tk, cuadro a cuadro, en repetición y en vivo (abre los dos con la misma
   configuración y semilla).
3. Casos límite: límite 0 (en vivo abre cerrado; en repetición, el mismo error que el visor Tk), límite 1 y el último
   cuadro; ▶ en el último cuadro vuelve a empezar.
4. ⏭ en vivo con 6000 ticks: la ventana se bloquea mientras calcula, como en el visor Tk (allí, 13,6–15,6 s).
5. A 15 y 30 cuadros/s, que la velocidad real esté cerca de la pedida (el intervalo se redondea a 67 y 33 ms).
6. Que el visor Tk y la repetición no cambiaron.

## Lo que Desarrollo no probó

- Teclado y ratón físicos (ver caso 1); las pruebas usan eventos simulados.
- `conda env create` con la sección `pip`.
- Otras pantallas, escalas de DPI y máquinas: P-3 y P-4 se midieron en una pantalla de 1366 × 768. La ventana queda 7 px
  por encima de la barra de tareas (abajo en 721; el área de trabajo termina en 728).
- P-3 y P-4 se midieron **antes** de las correcciones de la revisión (`set_repeat` y textos; no tocan el temporizador ni
  la disposición) y no se volvieron a medir.
- Una excepción a mitad de un ensayo en vivo.

## Resultados esperados

- Gemelo **533 passed**; oráculo 7; `.handoff/pruebas_qa` **157 passed** (la intermitente de la ronda 004 puede fallar a
  veces; sola pasa).
- `comparar.py --completo` PASA y `comparar_con_cc92c26.py` 84/84 PASA.
- `mutantes_pygame.py`: los 14 en DETECTADO.
- `medir_pygame.py`: proporción real ÷ pedida ≥ 0,95 en las 6 velocidades y "cabe" (en esta máquina: ≥ 0,9945).
- `git status --short` del repositorio real, antes y después: solo los archivos de esta ronda y esta entrega.

## Afirmación → fuente

| Afirmación | Tipo | Fuente |
|---|---|---|
| Código PASA en P-1–P-6; NO PASA por H1 y textos | dato | `revision_pygame.md` |
| Los 14 mutantes, detectados | cifra | `mutantes_pygame.py`, corrida de 19:11–19:18 -0500 (`evidencia_pygame.md`) |
| 533 + 7 + 157 pruebas, comparadores PASA | cifra | corrida de la orquestadora, 19:18–19:35 -0500 |
| Velocidad real mínima 99,45 %; la ventana cabe | cifra | `gemelo/docs/informes/medidas_pygame/*.json` (18:19–18:21 -0500) |
| 30,3 cuadros/s a 30 pedidos | mecanismo | `reproductor.py:46` (`round(1000 / velocidad)` = 33 ms) |
| pygame solo se carga al abrir este visor | mecanismo | `visor/__init__.py:27-38`; `test_p6_importar_...`; mutante m5 |
| Las diferencias 1–6 con el visor Tk | mecanismo | `pygame_visor.py` (docstring, `__init__`, `manejar`, `actualizar`); `revision_pygame.md`, H3 y H4 |
| ⏭ con 6000 ticks en Tk: 13,6–15,6 s | cifra | `.handoff/rondas/007-reporte_qa.md` |
