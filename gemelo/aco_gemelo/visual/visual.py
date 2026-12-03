"""Imágenes y animaciones de un ensayo, con el mismo lenguaje visual del plano de ensayo
(``bosquejo/Plano de ensayo · ACO en edge.png``):

- obstáculos sombreados oscuros; celdas libres blancas;
- inicio: círculo rojo con "I"; meta: círculo morado con "F";
- agentes: pastillas verdes con tres puntos (un número si hay varias en la celda);
- verificadora: pastilla ámbar;
- feromona: verde, más intenso cuanto más feromona;
- madre: recuadro azul arriba, con el ojo, unido al mundo por un enlace punteado
  (solo si el modo no es "ausente").

Las imágenes se arman a partir del ``Resultado`` de un ensayo corrido con ``registrar: true``.

Se usa la API orientada a objetos de matplotlib (``Figure`` con su propio lienzo), **sin fijar el modo de dibujo de
todo el proceso**: antes este módulo hacía ``matplotlib.use("Agg")`` al importarse: eso dejaba sin ventanas a ``pyplot`` y obligaba al notebook a volver a ``%matplotlib inline`` (F-027). Un lienzo de Tkinter incrustado sí funcionaba, pero un módulo de dibujo no debe fijar el modo de todo el proceso (decisión K de ``DECISIONES-PRUEBA.md``). Los archivos se guardan con un lienzo ``Agg`` propio de
cada figura; el visor dibuja con las mismas funciones (``preparar_figura`` y ``dibujar``) sobre un lienzo de Tkinter.
Los datos de cada tick están en ``aco_gemelo/cuadros.py``, sin dependencias gráficas.
"""

from __future__ import annotations

from pathlib import Path

from matplotlib import animation
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Circle, FancyBboxPatch, Polygon, Rectangle

from ..cuadros import Cuadro, cuadros, feromona_maxima, texto_cuadro
from ..mundo import Mundo
from ..mundo.mundo import Celda

__all__ = ["COLORES", "Cuadro", "DibujoIncremental", "animar", "cuadros", "dibujar", "nueva_figura", "png_final",
           "preparar_figura"]

COLORES = {
    "fondo": "#f7f8fa",
    "rejilla": "#d5dbe3",
    "borde": "#2f3b4c",
    "obstaculo": "#334155",
    "inicio": "#dc2626",
    "meta": "#6d28d9",
    "agente": "#15803d",
    "verificadora": "#d97706",
    "feromona": "#16a34a",
    "madre": "#2563eb",
    "texto": "#1f2937",
    "suave": "#64748b",
}
_FEROMONA = LinearSegmentedColormap.from_list("feromona", ["#ffffff", "#bbf7d0", COLORES["feromona"]])


# ----------------------------------------------------------------------------- dibujo


def _pastilla(ax, celda: Celda, color: str, etiqueta: str | None, altura: float = 0.5) -> list:
    """Pastilla de agente centrada a ``altura`` dentro de la celda (0 arriba, 1 abajo). Devuelve sus partes.

    Usa ``add_artist`` y no ``add_patch``: los límites de los ejes ya están fijos (el tamaño del mundo), y ``add_patch``
    los recalculaba con curvas de Bézier en cada pastilla, que era casi todo el tiempo de un cuadro del visor.
    """
    x, y = celda
    centro = y + altura
    partes = [ax.add_artist(FancyBboxPatch((x + 0.16, centro - 0.13), 0.68, 0.26,
                                          boxstyle="round,pad=0,rounding_size=0.13",
                                          facecolor="white", edgecolor=color, linewidth=1.6, zorder=6))]
    for dx in (0.33, 0.5, 0.67):
        partes.append(ax.add_artist(Circle((x + dx, centro), 0.05, color=color, zorder=7)))
    if etiqueta:
        partes.append(ax.text(x + 0.9, centro, etiqueta, fontsize=7, fontweight="bold", color=color,
                              ha="center", va="center", zorder=8,
                              bbox=dict(boxstyle="round,pad=0.12", facecolor="white", edgecolor="none")))
    return partes


def _marca(ax, celda: Celda, color: str, letra: str) -> None:
    x, y = celda
    ax.add_patch(Circle((x + 0.5, y + 0.5), 0.26, color=color, zorder=4))
    ax.text(x + 0.5, y + 0.5, letra, color="white", fontsize=9, fontweight="bold",
            ha="center", va="center", zorder=5)


def _madre(fig, ax_mundo, modo: str) -> None:
    """Recuadro azul de la madre sobre el mundo, con el enlace punteado."""
    caja = fig.add_axes([0.28, 0.865, 0.44, 0.09])
    caja.set_axis_off()
    caja.set_xlim(0, 1)
    caja.set_ylim(0, 1)
    caja.add_patch(FancyBboxPatch((0.01, 0.05), 0.98, 0.9, boxstyle="round,pad=0,rounding_size=0.12",
                                  facecolor="white", edgecolor=COLORES["madre"], linewidth=1.5))
    caja.add_patch(Polygon([(0.06, 0.2), (0.18, 0.2), (0.12, 0.82)], closed=True, fill=False,
                           edgecolor=COLORES["madre"], linewidth=1.5))
    caja.add_patch(Circle((0.12, 0.38), 0.035, color=COLORES["madre"]))
    caja.text(0.24, 0.62, "Madre · control central", color=COLORES["madre"], fontsize=9,
              fontweight="bold", va="center")
    caja.text(0.24, 0.3, f"edge (RPi_server) · modo: {modo.replace('_', ' ')}",
              color=COLORES["texto"], fontsize=7.5, va="center")
    for x, texto in ((0.42, "actualiza cada Δt"), (0.58, "observa la colonia")):
        fig.add_artist(Line2D([x, x], [0.865, 0.81], transform=fig.transFigure,
                                  color=COLORES["madre"], linestyle="--", linewidth=1.1))
    fig.text(0.41, 0.835, "actualiza cada Δt", color=COLORES["madre"], fontsize=6.5, ha="right")
    fig.text(0.59, 0.835, "observa la colonia", color=COLORES["madre"], fontsize=6.5, ha="left")


def _ejes(ax, mundo: Mundo) -> None:
    """Límites, proporción y borde de los ejes del mundo (la fila 0 arriba, como en el plano)."""
    ax.set_xlim(0, mundo.ancho)
    ax.set_ylim(mundo.alto, 0)
    ax.set_aspect("equal")
    ax.set_xticks([])
    ax.set_yticks([])
    for borde in ax.spines.values():
        borde.set_color(COLORES["borde"])
        borde.set_linewidth(1.8)


def _valores(mundo: Mundo, cuadro: Cuadro, fero_max: float) -> list[list[float]]:
    return [[cuadro.feromona[y * mundo.ancho + x] / fero_max if fero_max else 0.0
             for x in range(mundo.ancho)] for y in range(mundo.alto)]


def _estatico(ax, mundo: Mundo) -> None:
    """Lo que no cambia de un tick a otro: rejilla, obstáculos, inicio y meta."""
    for x in range(mundo.ancho + 1):
        ax.axvline(x, color=COLORES["rejilla"], linewidth=0.8, zorder=2)
    for y in range(mundo.alto + 1):
        ax.axhline(y, color=COLORES["rejilla"], linewidth=0.8, zorder=2)
    for x, y in mundo.obstaculos:
        ax.add_patch(Rectangle((x, y), 1, 1, facecolor=COLORES["obstaculo"], hatch="///",
                               edgecolor="#64748b", linewidth=0, zorder=3))
    _marca(ax, mundo.inicio, COLORES["inicio"], "I")
    _marca(ax, mundo.meta, COLORES["meta"], "F")


def _dinamico(ax, mundo: Mundo, cuadro: Cuadro, ruta: list[Celda] | None, texto: str) -> list:
    """Lo que cambia en cada tick: la ruta verificada (si se da), las agentes y el rótulo. Devuelve lo dibujado."""
    partes = []
    if ruta:
        xs = [c[0] + 0.5 for c in ruta]
        ys = [c[1] + 0.5 for c in ruta]
        partes += ax.plot(xs, ys, color=COLORES["agente"], linestyle="--", linewidth=2.6, zorder=3.5)
    marcas = {mundo.inicio, mundo.meta}
    por_celda: dict[Celda, int] = {}
    for celda in cuadro.agentes.values():
        por_celda[celda] = por_celda.get(celda, 0) + 1
    v = cuadro.verificadora
    for celda, n in sorted(por_celda.items()):
        # En la celda del inicio o la meta, la pastilla baja para no tapar la letra;
        # si la verificadora comparte celda, cada una ocupa una mitad.
        altura = 0.82 if celda in marcas else (0.3 if celda == v else 0.5)
        partes += _pastilla(ax, celda, COLORES["agente"], str(n) if n > 1 else None, altura)
    if v is not None:
        altura = 0.18 if v in marcas else (0.72 if v in por_celda else 0.5)
        partes += _pastilla(ax, v, COLORES["verificadora"], "V", altura)
    ax.set_title(texto, fontsize=8.5, color=COLORES["texto"], pad=6)
    return partes


def dibujar(fig, ax, mundo: Mundo, cuadro: Cuadro, fero_max: float, ruta: list[Celda] | None,
            texto: str) -> None:
    """Dibuja un cuadro completo en ``ax`` (borra lo anterior). Es lo que usan los PNG y los GIF."""
    ax.clear()
    _ejes(ax, mundo)
    ax.imshow(_valores(mundo, cuadro, fero_max), cmap=_FEROMONA, vmin=0, vmax=1,
              extent=(0, mundo.ancho, mundo.alto, 0), interpolation="nearest", zorder=1)
    _estatico(ax, mundo)
    _dinamico(ax, mundo, cuadro, ruta, texto)


class DibujoIncremental:
    """Dibuja los cuadros de un ensayo uno tras otro sin rehacer lo fijo (para el visor).

    Lo fijo (rejilla, obstáculos, inicio y meta) se dibuja una vez; en cada cuadro solo se cambian la feromona, la
    ruta, las agentes y el rótulo. Usa las mismas piezas que ``dibujar``, así que se ve igual; ``dibujar`` rehace todo
    en cada llamada, que en una ventana resulta lento.

    Con ``animado=True`` todo lo que está dentro de los ejes del mundo (y su rótulo) queda marcado como "animado": el
    dibujo normal de la figura lo omite y la ventana lo repinta encima de un fondo guardado (blitting, ver
    ``artistas``). Así cada cuadro no vuelve a crear las piezas del dibujo; la ventana repinta además la caja de la
    madre y la leyenda, que van encima de los ejes (``ventana.py``, F-034).
    """

    def __init__(self, ax, mundo: Mundo, fero_max: float, animado: bool = False) -> None:
        self.ax = ax
        self.mundo = mundo
        self.fero_max = fero_max
        self.animado = animado
        ax.clear()
        _ejes(ax, mundo)
        self.imagen = ax.imshow([[0.0] * mundo.ancho for _ in range(mundo.alto)], cmap=_FEROMONA, vmin=0, vmax=1,
                                extent=(0, mundo.ancho, mundo.alto, 0), interpolation="nearest", zorder=1)
        antes = set(map(id, ax.get_children()))
        _estatico(ax, mundo)
        self.fijos = [a for a in ax.get_children() if id(a) not in antes]
        self._partes: list = []
        for artista in [self.imagen, *self.fijos, ax.title, *ax.spines.values()]:
            artista.set_animated(animado)

    def dibujar(self, cuadro: Cuadro, ruta: list[Celda] | None, texto: str) -> None:
        self.imagen.set_data(_valores(self.mundo, cuadro, self.fero_max))
        for parte in self._partes:
            parte.remove()
        self._partes = _dinamico(self.ax, self.mundo, cuadro, ruta, texto)
        for parte in self._partes:
            parte.set_animated(self.animado)

    def artistas(self) -> list:
        """Todo lo que hay que repintar en cada cuadro, en el orden de dibujo (de abajo hacia arriba)."""
        todos = [self.imagen, *self.fijos, *self._partes, *self.ax.spines.values(), self.ax.title]
        return sorted(todos, key=lambda a: a.get_zorder())


def _leyenda(fig) -> None:
    elementos = [
        (Rectangle((0, 0), 1, 1, facecolor=COLORES["obstaculo"], hatch="///", edgecolor="#64748b"), "obstáculo"),
        (Circle((0, 0), 1, color=COLORES["inicio"]), "inicio (I)"),
        (Circle((0, 0), 1, color=COLORES["meta"]), "meta (F)"),
        (Rectangle((0, 0), 1, 1, facecolor="white", edgecolor=COLORES["agente"], linewidth=1.6), "agente"),
        (Rectangle((0, 0), 1, 1, facecolor="white", edgecolor=COLORES["verificadora"], linewidth=1.6), "verificadora"),
        (Rectangle((0, 0), 1, 1, facecolor=COLORES["feromona"]), "feromona"),
    ]
    fig.legend([e[0] for e in elementos], [e[1] for e in elementos], loc="lower center", ncol=3,
               fontsize=7.5, frameon=False, bbox_to_anchor=(0.5, 0.0))


TAMANO = (5.2, 6.4)  #: pulgadas de la figura de un ensayo
DPI = 110


def preparar_figura(fig, mundo: Mundo, modo: str):
    """Arma el marco (madre, leyenda y ejes del mundo) sobre una figura vacía y devuelve los ejes del mundo."""
    fig.set_facecolor(COLORES["fondo"])
    con_madre = modo != "ausente"
    alto = 0.66 if con_madre else 0.74
    ax = fig.add_axes([0.1, 0.12, 0.8, alto])
    if con_madre:
        _madre(fig, ax, modo)
    _leyenda(fig)
    return ax


def nueva_figura(mundo: Mundo, modo: str):
    """Una figura para guardar en archivo, con su propio lienzo ``Agg`` (no toca el modo de dibujo del proceso)."""
    fig = Figure(figsize=TAMANO, dpi=DPI, facecolor=COLORES["fondo"])
    FigureCanvasAgg(fig)
    return fig, preparar_figura(fig, mundo, modo)


def png_final(mundo: Mundo, resultado, n_agentes: int, ruta_png: str | Path) -> Path:
    """Guarda un PNG con el estado final y, si la hubo, la ruta de la verificadora."""
    lista = cuadros(mundo, resultado, n_agentes)
    fig, ax = nueva_figura(mundo, resultado.modo_madre)
    dibujar(fig, ax, mundo, lista[-1], feromona_maxima(resultado), resultado.ruta_verificada,
            texto_cuadro(resultado, lista[-1], final=True))
    ruta_png = Path(ruta_png)
    ruta_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(ruta_png, facecolor=fig.get_facecolor())
    return ruta_png


def animar(mundo: Mundo, resultado, n_agentes: int, ruta_salida: str | Path, fps: int = 8,
           cada: int = 1) -> Path:
    """Guarda la animación del ensayo como GIF o MP4 (según la extensión).

    ``cada`` toma un cuadro de cada tantos ticks (el último siempre se incluye). El MP4
    necesita ffmpeg instalado; el GIF no necesita nada más.
    """
    ruta_salida = Path(ruta_salida)
    sufijo = ruta_salida.suffix.lower()
    if sufijo not in (".gif", ".mp4"):
        raise ValueError("La animación se guarda como .gif o .mp4")
    if sufijo == ".mp4" and not animation.writers.is_available("ffmpeg"):
        raise ValueError("Para MP4 hace falta ffmpeg; use .gif")
    lista = cuadros(mundo, resultado, n_agentes)
    elegidos = lista[::cada]
    if elegidos[-1] is not lista[-1]:
        elegidos.append(lista[-1])
    fero_max = feromona_maxima(resultado)
    fig, ax = nueva_figura(mundo, resultado.modo_madre)

    def cuadro_n(n: int):
        final = n == len(elegidos) - 1
        dibujar(fig, ax, mundo, elegidos[n], fero_max,
                resultado.ruta_verificada if final else None,
                texto_cuadro(resultado, elegidos[n], final))
        return []

    anim = animation.FuncAnimation(fig, cuadro_n, frames=len(elegidos), blit=False)
    ruta_salida.parent.mkdir(parents=True, exist_ok=True)
    escritor = animation.PillowWriter(fps=fps) if sufijo == ".gif" else animation.FFMpegWriter(fps=fps)
    anim.save(ruta_salida, writer=escritor, savefig_kwargs={"facecolor": fig.get_facecolor()})
    return ruta_salida
