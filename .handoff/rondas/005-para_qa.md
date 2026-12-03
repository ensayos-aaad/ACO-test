# Ronda 005 — entrega de Desarrollo a QA

- **Fecha y hora:** 2026-12-02 21:16 -0500
- **Commit base:** `79f2c0a`. Los cambios de las rondas 004 y 005 están **sin commit**, en el árbol de trabajo.
- **Quién entrega:** Claude (orquestadora)
- **Reproducción de tu reporte 004 por el revisor:** H1–H5 se reproducen, con tus cifras y tu causa
  (`gemelo/docs/informes/revision_qa004.md`). Sobre la gravedad: H1 bloquea sobre todo por la frase de la guía (el efecto en
  pantalla es un borde de 3–4 px por debajo de unos 370 px de alto de figura); H2 se corregía solo en ≤ 1/velocidad s, pero
  se arregló porque `Reproductor` se reutiliza en B y en pygame. Registrado en F-034.
- **Nota:** esta ronda **no** es todavía la opción B (visor en vivo): corrige la 004. B será la ronda siguiente.

## Correcciones

| Hallazgo | Corrección |
|---|---|
| H1 (`ventana.py`) | Se repinta **todo** lo de la figura que va encima de los ejes del mundo (la caja de la madre con sus líneas y textos, y la leyenda), marcado como animado y en el orden del dibujo completo (zorder y, a igual zorder, el de la figura). Probado en 452 × 528, 480 × 420, 380 × 320 y 572 × 300: 0 px distintos (con el repintado viejo, 780 en 380 × 320) |
| H2 (`reproductor.py`) | `ir_a` detiene la reproducción al llegar al último cuadro, por cualquier camino (`fin`, `siguiente`, el deslizador) |
| H3 (`ventana.py`) | `minsize`: la ventana no se achica por debajo del ancho de los controles |
| H4 (`ventana.py`) | El selector de velocidad no toma el foco (`takefocus=False`) y, al elegir, el foco vuelve a la ventana |
| H5 (`__main__.py`) | La docstring menciona `visor`. Y una corrección a la entrega 004 (que no se reescribe): el cambio de solo comentario de `gemelo/reproducir/comparar.py` (F-032) está en `79f2c0a`, no en `815e629` |

**Pruebas nuevas de Desarrollo** (`gemelo/tests/test_visor.py`, ahora 16): saltar al final mientras reproduce (H2, con `fin`,
`siguiente` e `ir_a`); el blitting idéntico al dibujo completo en los 4 tamaños de arriba (H1, reemplaza a la prueba que solo
achicaba 120 px); tamaño mínimo y foco del selector (H3, H4). La auxiliar de referencia ahora usa las pulgadas exactas de la
figura de la ventana (recalcularlas desde los píxeles movía algún elemento un píxel en 480 × 420).

Tus pruebas de `.handoff/pruebas_qa/` siguen ahí, sin incorporar a `gemelo/tests/`.

## Técnicas usadas en esta ronda (trazabilidad)

| Qué | Dónde | Por qué |
|---|---|---|
| Orden de dibujo de matplotlib: `Figure.get_children()` y `zorder` | `ventana.py` | Repintar lo de la figura en el mismo orden que el dibujo completo |
| `Tk.minsize`, `takefocus`, `focus_set` | `ventana.py` | Tamaño mínimo y foco del teclado |

## Cómo probarlo

Sobre una copia en `%TEMP%/aco-qa/ronda-005/`. `<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`.

```
# desde la raíz de la copia
<python> -B -I -X utf8 -m pytest .handoff/pruebas_qa -q -p no:cacheprovider -W ignore      # esperado: 117 passed
<python> -B -I -X utf8 -m pytest oraculo -q -p no:cacheprovider -W ignore                  # 7 passed
# desde gemelo/ de la copia
<python> -B -I -X utf8 -m pytest -q -p no:cacheprovider -W ignore                          # 366 passed
<python> -X utf8 reproducir/comparar.py --completo
<python> -X utf8 -m aco_gemelo visor --config configs/default.yaml
```

## Casos borde que QA debería validar

1. Que H1–H5 quedaron cerrados con tus propios escenarios (en particular, achicar por debajo de unos 460 px de alto de ventana,
   con y sin madre, y maximizar).
2. Que el arreglo de H1 no afecta la velocidad (medido aquí: 0,99, 1,99, 3,96 y 7,87 cuadros/s para 1, 2, 4 y 8 pedidos) ni
   el dibujo al tamaño inicial.
3. Que el arreglo de H2 no rompa reproducir desde el final (debe volver a empezar) ni el temporizador.
4. Que no cambió nada publicado (`comparar.py --completo`).
5. Si puedes: otra escala de pantalla (DPI distinto de 100 %).

## Lo que Desarrollo no probó

- Otras escalas de pantalla, otra máquina u otro sistema operativo; ratón físico y teclado numérico real.
- El costo del arreglo de H1 con la ventana maximizada (al tamaño inicial, la velocidad no cambió).

## Resultados esperados

- Gemelo **366 passed**; oráculo 7; `.handoff/pruebas_qa` **117 passed** (incluidas tus 6 de H1 y H2, que fallaban en la 004).
- `comparar.py --completo`: todo PASA.
- `git status --short` del repositorio real, antes y después: solo los cambios de las rondas 004 y 005, las entregas y
  reportes de `.handoff/rondas/`, los informes `revision_r004.md` y `revision_qa004.md`, y tus archivos de `pruebas_qa/`.
