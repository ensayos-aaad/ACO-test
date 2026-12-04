"""Visor de un ensayo en una ventana, repetido o en vivo (decisión K de ``DECISIONES-PRUEBA.md``).

``reproductor`` tiene la lógica (sin ventana); ``ventana`` la interfaz con Tkinter y matplotlib, y ``pygame_visor`` la de
pygame (F3). Las funciones ``abrir…`` importan su interfaz de forma diferida: importar el paquete no carga Tkinter ni
pygame (criterio P-6).
"""

from .reproductor import VELOCIDADES, Reproductor

__all__ = ["VELOCIDADES", "Reproductor", "abrir", "abrir_en_vivo", "abrir_pygame", "abrir_pygame_en_vivo"]


def abrir(mundo, resultado, n_agentes: int, titulo: str = "") -> None:
    """Abre la ventana del visor con un ensayo ya corrido (ver ``ventana.abrir``)."""
    from .ventana import abrir as _abrir

    _abrir(mundo, resultado, n_agentes, titulo)


def abrir_en_vivo(mundo, config, titulo: str = "") -> None:
    """Abre la ventana del visor con un ensayo que se calcula mientras se mira (ver ``ventana.abrir_en_vivo``)."""
    from .ventana import abrir_en_vivo as _abrir_en_vivo

    _abrir_en_vivo(mundo, config, titulo)


def abrir_pygame(mundo, resultado, n_agentes: int, titulo: str = "") -> None:
    """Abre el visor pygame con un ensayo ya corrido (ver ``pygame_visor.abrir``)."""
    from .pygame_visor import abrir as _abrir

    _abrir(mundo, resultado, n_agentes, titulo)


def abrir_pygame_en_vivo(mundo, config, titulo: str = "") -> None:
    """Abre el visor pygame con un ensayo que se calcula mientras se mira (ver ``pygame_visor.abrir_en_vivo``)."""
    from .pygame_visor import abrir_en_vivo as _abrir_en_vivo

    _abrir_en_vivo(mundo, config, titulo)
