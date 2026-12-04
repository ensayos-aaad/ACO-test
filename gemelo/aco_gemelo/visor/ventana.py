"""Ventana del visor (opciones A y B de la decisión K): Tkinter con el lienzo de matplotlib incrustado.

Muestra un ensayo ya corrido (repetición) o uno que se calcula de a un tick mientras se mira (en vivo); la diferencia está
en la fuente de los cuadros (``fuentes.py``). En vivo, ▶|, la reproducción y ⏭ piden al motor los ticks que faltan;
◀, ⏮ y el deslizador recorren los cuadros ya calculados.

Dibuja con las mismas piezas que los PNG y los GIF (``visual.preparar_figura`` y ``visual.DibujoIncremental``, que
reutiliza lo de ``visual.dibujar`` sin rehacer lo fijo en cada cuadro), así que se ve con el mismo estilo. Controles:
⏮ ◀ ▶/⏸ ▶| ⏭, un deslizador para ir a cualquier tick y la velocidad pedida en cuadros por segundo. Teclado: espacio
(reproducir o pausar), flechas izquierda y derecha (tick a tick), Inicio y Fin, + y − (velocidad).

Los controles se empaquetan antes que el lienzo, para que siempre se vean; si la ventana no cabe en la pantalla, se
achica y el dibujo se ve más pequeño (hallazgo H1 de la revisión de la ronda 004: en 1366 × 768 los controles quedaban
fuera de la pantalla).
"""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

from ..cuadros import texto_cuadro
from ..visual.visual import DPI, TAMANO, DibujoIncremental, preparar_figura
from .fuentes import EnsayoEnVivo, FuenteRepeticion
from .reproductor import VELOCIDADES, Reproductor


class Visor:
    """Un ensayo mostrado cuadro a cuadro en una ventana: ya corrido (con ``registrar``) o, si se da ``fuente``, en vivo."""

    def __init__(self, raiz: tk.Misc, mundo, resultado=None, n_agentes: int = 0, titulo: str = "",
                 ajustar_a_pantalla: bool = True, *, fuente=None) -> None:
        self.raiz = raiz
        self.mundo = mundo
        self.fuente = fuente or FuenteRepeticion(mundo, resultado, n_agentes)
        self.cuadros = self.fuente.cuadros  # en vivo, la lista crece
        self.fero_max = self.fuente.fero_max
        self.reproductor = Reproductor(len(self.cuadros), completo=self.fuente.terminado)
        self._temporizador: str | None = None
        self._moviendo_deslizador = False

        if isinstance(raiz, (tk.Tk, tk.Toplevel)):
            raiz.title(titulo or "Visor del gemelo ACO")
        self.figura = Figure(figsize=TAMANO, dpi=DPI)
        self.ejes = preparar_figura(self.figura, mundo, self.fuente.modo_madre)
        self.dibujo = DibujoIncremental(self.ejes, mundo, self.fero_max, animado=True)
        # Todo lo demás de la figura (la caja de la madre con sus líneas y textos, y la leyenda) va, en el dibujo
        # completo, encima de los ejes del mundo y de su rótulo. Se repinta después, en el mismo orden (zorder, y a igual
        # zorder el de la figura), para que coincida también cuando la ventana se achica y se superponen (hallazgo H1 de
        # la ronda 004 de QA: antes faltaban la caja de la madre y la leyenda).
        orden = {id(a): i for i, a in enumerate(self.figura.get_children())}
        self._encima = sorted((a for a in self.figura.get_children() if a is not self.figura.patch and a is not self.ejes),
                              key=lambda a: (a.get_zorder(), orden[id(a)]))
        for artista in self._encima:
            artista.set_animated(True)
        self._fondo = None  # imagen guardada de la figura sin lo que cambia (blitting)
        self.lienzo = FigureCanvasTkAgg(self.figura, master=raiz)
        self._controles()  # primero los controles: el lienzo se queda con el espacio que sobre
        self.lienzo.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.lienzo.mpl_connect("draw_event", self._guardar_fondo)
        self._teclado()
        raiz.bind("<Destroy>", self._al_destruir, add="+")
        if isinstance(raiz, (tk.Tk, tk.Toplevel)):
            # No se puede achicar más que los controles (hallazgo H3 de la ronda 004 de QA).
            raiz.update_idletasks()
            raiz.minsize(self._barra.winfo_reqwidth(), self._barra.winfo_reqheight() + 200)
        if ajustar_a_pantalla and isinstance(raiz, (tk.Tk, tk.Toplevel)):
            self._ajustar_a_pantalla()
        self.mostrar()

    def _ajustar_a_pantalla(self) -> None:
        """Si la ventana pedida es más alta que la pantalla (menos barra de tareas y título), la achica."""
        self.raiz.update_idletasks()
        alto_util = self.raiz.winfo_screenheight() - 120
        if self.raiz.winfo_reqheight() > alto_util:
            self.raiz.geometry(f"{self.raiz.winfo_reqwidth()}x{alto_util}+0+0")

    # ------------------------------------------------------------------ interfaz

    def _controles(self) -> None:
        barra = self._barra = ttk.Frame(self.raiz, padding=6)
        barra.pack(side=tk.BOTTOM, fill=tk.X)
        botones = ttk.Frame(barra)
        botones.pack(side=tk.TOP)
        for texto, accion, ayuda in (("⏮", self.inicio, "inicio"), ("◀", self.anterior, "tick anterior"),
                                     ("▶", self.alternar, "reproducir / pausar"),
                                     ("▶|", self.siguiente, "tick siguiente"), ("⏭", self.fin, "final")):
            # Sin foco de teclado: si un botón lo tuviera, la barra espaciadora lo pulsaría además del atajo de la
            # ventana y reproducir/pausar se anularía.
            boton = ttk.Button(botones, text=texto, width=4, command=accion, takefocus=False)
            boton.pack(side=tk.LEFT, padx=2)
            if ayuda == "reproducir / pausar":
                self.boton_reproducir = boton
        ttk.Label(botones, text="  velocidad (cuadros/s):").pack(side=tk.LEFT)
        self.selector_velocidad = ttk.Combobox(botones, width=4, state="readonly", takefocus=False,
                                               values=[str(v) for v in VELOCIDADES])
        self.selector_velocidad.set(str(self.reproductor.velocidad))
        self.selector_velocidad.bind("<<ComboboxSelected>>", self._velocidad_elegida)
        self.selector_velocidad.pack(side=tk.LEFT, padx=2)
        self.deslizador = ttk.Scale(barra, from_=0, to=self.reproductor.ultimo, orient=tk.HORIZONTAL,
                                    command=self._deslizador_movido, takefocus=False)
        self.deslizador.pack(side=tk.TOP, fill=tk.X, pady=(6, 2))
        self.estado = ttk.Label(barra, anchor=tk.CENTER)
        self.estado.pack(side=tk.TOP, fill=tk.X)

    def _teclado(self) -> None:
        for tecla, accion in (("<space>", self.alternar), ("<Left>", self.anterior), ("<Right>", self.siguiente),
                              ("<Home>", self.inicio), ("<End>", self.fin), ("<plus>", self.mas_rapido),
                              ("<KP_Add>", self.mas_rapido), ("<minus>", self.mas_lento),
                              ("<KP_Subtract>", self.mas_lento)):
            self.raiz.bind(tecla, lambda _evento, a=accion: a())

    # ------------------------------------------------------------------ dibujo (blitting)

    def _guardar_fondo(self, _evento=None) -> None:
        """Tras un dibujo completo (al abrir o cambiar el tamaño de la ventana), guarda el fondo y repinta encima."""
        self._fondo = self.lienzo.copy_from_bbox(self.figura.bbox)
        self._pintar_encima()

    def _pintar_encima(self) -> None:
        for artista in [*self.dibujo.artistas(), *self._encima]:
            self.figura.draw_artist(artista)
        self.lienzo.blit(self.figura.bbox)

    def _repintar(self) -> None:
        """Repinta solo lo que cambia sobre el fondo guardado; si todavía no hay fondo, pide un dibujo completo."""
        if self._fondo is None:
            self.lienzo.draw_idle()
            return
        self.lienzo.restore_region(self._fondo)
        self._pintar_encima()

    # ------------------------------------------------------------------ acciones

    @property
    def resultado(self):
        """El resultado del ensayo (en vivo, ``None`` hasta que termina)."""
        return self.fuente.resultado

    def mostrar(self) -> None:
        """Dibuja el cuadro actual y pone al día los controles."""
        i = self.reproductor.indice
        final = i == self.reproductor.ultimo and self.fuente.terminado
        cuadro = self.cuadros[i]
        self.dibujo.dibujar(cuadro, self.resultado.ruta_verificada if final else None,
                            texto_cuadro(self.resultado, cuadro, final))
        self._repintar()
        self._moviendo_deslizador = True
        # Con un solo cuadro, `ttk.Scale(from_=0, to=0)` pondría el deslizador a la derecha aunque vengan más: el tope
        # es al menos 1 y la posición sale de `fraccion`, la misma regla que el visor pygame (P-7, H1 de QA 008).
        # Moverlo sigue pasando por `ir_a`, que recorta al rango calculado.
        tope = max(1, self.reproductor.ultimo)
        self.deslizador.configure(to=tope)
        self.deslizador.set(i if self.reproductor.ultimo else self.reproductor.fraccion)
        self._moviendo_deslizador = False
        self.boton_reproducir.configure(text="⏸" if self.reproductor.reproduciendo else "▶")
        estado = "reproduciendo" if self.reproductor.reproduciendo else "en pausa"
        vivo = "" if self.fuente.terminado else " calculados (en vivo)"
        self.estado.configure(text=f"cuadro {i} de {self.reproductor.ultimo}{vivo} · {estado} · "
                                   f"{self.reproductor.velocidad} cuadros/s")

    def _calcular(self, n: int = 1) -> None:
        """En vivo: pide al motor hasta ``n`` ticks más y avisa al reproductor de los cuadros nuevos."""
        for _ in range(n):
            if not self.fuente.avanzar():
                break
        self.reproductor.crecer(len(self.cuadros), self.fuente.terminado)

    def _accion(self, metodo) -> None:
        metodo()
        self._programar()
        self.mostrar()

    def inicio(self) -> None:
        self._accion(self.reproductor.inicio)

    def fin(self) -> None:
        if not self.fuente.terminado:  # en vivo: calcula lo que falta del ensayo
            self.fuente.hasta_el_final()
            self._calcular(0)
        self._accion(self.reproductor.fin)

    def anterior(self) -> None:
        self._accion(self.reproductor.anterior)

    def siguiente(self) -> None:
        if self.reproductor.al_final and not self.fuente.terminado:
            self._calcular(1)
        self._accion(self.reproductor.siguiente)

    def alternar(self) -> None:
        self._accion(self.reproductor.alternar)

    def mas_rapido(self) -> None:
        self._accion(self.reproductor.mas_rapido)
        self.selector_velocidad.set(str(self.reproductor.velocidad))

    def mas_lento(self) -> None:
        self._accion(self.reproductor.mas_lento)
        self.selector_velocidad.set(str(self.reproductor.velocidad))

    def _velocidad_elegida(self, _evento=None) -> None:
        self._accion(lambda: self.reproductor.fijar_velocidad(int(self.selector_velocidad.get())))
        # Devuelve el foco a la ventana: si se quedara en el selector, sus teclas taparían los atajos (H4, ronda 004).
        self.raiz.focus_set()

    def _deslizador_movido(self, valor: str) -> None:
        if self._moviendo_deslizador:
            return
        self.reproductor.pausar()
        self._accion(lambda: self.reproductor.ir_a(round(float(valor))))

    # ------------------------------------------------------------------ temporizador

    def _programar(self) -> None:
        """Arranca o detiene el temporizador según el estado del reproductor."""
        if self._temporizador is not None:
            self.raiz.after_cancel(self._temporizador)
            self._temporizador = None
        if self.reproductor.reproduciendo:
            self._temporizador = self.raiz.after(self.reproductor.intervalo_ms, self._tic)

    def _tic(self) -> None:
        self._temporizador = None
        if self.reproductor.reproduciendo and self.reproductor.al_final and not self.fuente.terminado:
            self._calcular(1)  # en vivo: pasa a mostrar el cuadro que ya estaba calculado y calcula el siguiente (un tick por delante)
        cambio = self.reproductor.tic()
        # Se rearma antes de dibujar: así el intervalo no suma el tiempo de dibujo (hallazgo H2 de la ronda 004).
        self._programar()
        if cambio or not self.reproductor.reproduciendo:
            self.mostrar()  # al llegar al final, el botón vuelve a ▶

    def _al_destruir(self, evento) -> None:
        """Al cerrar la ventana, cancela el temporizador pendiente (si no, Tk avisa de un comando inexistente)."""
        if evento.widget is self.raiz and self._temporizador is not None:
            self.raiz.after_cancel(self._temporizador)
            self._temporizador = None


def abrir(mundo, resultado, n_agentes: int, titulo: str = "") -> None:
    """Abre la ventana del visor con un ensayo ya corrido y espera a que el usuario la cierre."""
    raiz = tk.Tk()
    Visor(raiz, mundo, resultado, n_agentes, titulo)
    raiz.mainloop()


def abrir_en_vivo(mundo, config, titulo: str = "") -> None:
    """Abre la ventana del visor con un ensayo que se calcula mientras se mira (motor determinista)."""
    raiz = tk.Tk()
    Visor(raiz, mundo, titulo=titulo, fuente=EnsayoEnVivo(mundo, config))
    raiz.mainloop()
