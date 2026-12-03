"""El estado de un ensayo tick a tick, listo para dibujar con cualquier biblioteca gráfica.

No importa ninguna biblioteca gráfica: lo usan los dibujos de `visual/` (matplotlib), el visor (Tkinter) y cualquier otro
dibujante (decisión K de `DECISIONES-PRUEBA.md`). Se arma a partir del ``Resultado`` de un ensayo corrido con
``registrar: true``.
"""

from __future__ import annotations

from dataclasses import dataclass

from .mundo import Mundo
from .mundo.mundo import Celda


@dataclass
class Cuadro:
    """Estado del ensayo al empezar un tick."""

    tick: int
    agentes: dict[int, Celda]  #: posición de cada agente (sin la verificadora)
    verificadora: Celda | None
    feromona: list[float]  #: por filas
    asentadas: int


def cuadros(mundo: Mundo, resultado, n_agentes: int) -> list[Cuadro]:
    """Reconstruye el estado tick a tick a partir del historial y la feromona registrados.

    El cuadro ``t`` muestra el mundo al empezar el tick ``t``: el cuadro 0 es el inicio y el
    último es el estado final.
    """
    if not resultado.feromona:
        raise ValueError("El ensayo no se corrió con 'registrar': no hay nada que dibujar")
    id_verificadora = n_agentes + 1
    pos: dict[int, Celda] = {i: mundo.inicio for i in range(1, n_agentes + 1)}
    por_tick: dict[int, list[tuple[int, Celda]]] = {}
    for tick, i, celda in resultado.historial:
        por_tick.setdefault(tick, []).append((i, celda))
    vacia = [0.0] * (mundo.ancho * mundo.alto)
    salida = [Cuadro(0, dict(pos), None, vacia, 0)]
    for t in range(resultado.ticks_total):
        for i, celda in por_tick.get(t, []):
            pos[i] = celda
        asentadas = resultado.serie[t]["asentadas"] if t < len(resultado.serie) else 0
        salida.append(Cuadro(
            t + 1,
            {i: c for i, c in pos.items() if i != id_verificadora},
            pos.get(id_verificadora),
            resultado.feromona[t],
            asentadas,
        ))
    return salida


def feromona_maxima(resultado) -> float:
    """La feromona más alta del ensayo: fija la escala de color de todos los cuadros (1 si no hubo)."""
    return max(max(f) for f in resultado.feromona) or 1.0


def texto_cuadro(resultado, cuadro: Cuadro, final: bool) -> str:
    """El rótulo de un cuadro: el tick y, en el último, cómo terminó el ensayo."""
    if final:
        estado = {"verificada": "camino verificado", "verificadora_fallo": "la verificadora falló",
                  "limite": "se agotó el límite",
                  "abortado": "abortado: ninguna agente puede seguir"}[resultado.motivo]
        extra = f" · ruta {resultado.largo_verificado} / óptima {resultado.largo_optimo}" \
            if resultado.verificada else f" · óptima {resultado.largo_optimo}"
        return f"tick {cuadro.tick} · {estado}{extra}"
    return f"tick {cuadro.tick} · asentadas {cuadro.asentadas}"
