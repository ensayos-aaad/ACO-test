"""Visor de un ensayo en una ventana (decisión K de ``DECISIONES-PRUEBA.md``).

``reproductor`` tiene la lógica (sin ventana); ``ventana`` la interfaz con Tkinter y matplotlib. ``abrir`` se importa
aquí de forma diferida para que importar el paquete no cargue Tkinter.
"""

from .reproductor import VELOCIDADES, Reproductor

__all__ = ["VELOCIDADES", "Reproductor", "abrir"]


def abrir(mundo, resultado, n_agentes: int, titulo: str = "") -> None:
    """Abre la ventana del visor (ver ``ventana.abrir``)."""
    from .ventana import abrir as _abrir

    _abrir(mundo, resultado, n_agentes, titulo)
