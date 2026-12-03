"""Visor de un ensayo en una ventana, repetido o en vivo (decisión K de ``DECISIONES-PRUEBA.md``).

``reproductor`` tiene la lógica (sin ventana); ``ventana`` la interfaz con Tkinter y matplotlib. ``abrir`` se importa
aquí de forma diferida para que importar el paquete no cargue Tkinter.
"""

from .reproductor import VELOCIDADES, Reproductor

__all__ = ["VELOCIDADES", "Reproductor", "abrir", "abrir_en_vivo"]


def abrir(mundo, resultado, n_agentes: int, titulo: str = "") -> None:
    """Abre la ventana del visor con un ensayo ya corrido (ver ``ventana.abrir``)."""
    from .ventana import abrir as _abrir

    _abrir(mundo, resultado, n_agentes, titulo)


def abrir_en_vivo(mundo, config, titulo: str = "") -> None:
    """Abre la ventana del visor con un ensayo que se calcula mientras se mira (ver ``ventana.abrir_en_vivo``)."""
    from .ventana import abrir_en_vivo as _abrir_en_vivo

    _abrir_en_vivo(mundo, config, titulo)
