"""Visor del gemelo con pygame (F3 de ``PLAN-MEJORAS.md``, decisión K; criterios P-1 a P-6).

Mismos datos y misma lógica que el visor de Tkinter (``ventana.py``): los cuadros salen de ``fuentes.py`` (repetición o
en vivo) y qué cuadro se muestra lo decide ``Reproductor``. Cambian el dibujo (pygame pinta la rejilla directamente en
una superficie, sin matplotlib, para poder animar hasta 30 cuadros/s) y el temporizador (horas absolutas).

Diferencias con el visor Tk (revisión ``revision_pygame.md``, H3): no tiene leyenda ni selector de velocidad con el
ratón (la velocidad se cambia con + y −); Esc cierra la ventana; la ventana tiene tamaño fijo y fondo blanco.

Se ve con los colores de ``visual.COLORES`` (los PNG, los GIF y el visor Tk), pero no es el mismo dibujo píxel a píxel:
las formas son las mismas (pastillas, I y F, obstáculos rayados, ruta punteada), dibujadas con las primitivas de pygame.

Teclado: espacio (reproducir o pausar), ← y → (tick a tick), Inicio y Fin, + y − (velocidad), como el visor Tk; Esc
cierra. Ratón: los cinco botones y la barra de avance (clic o arrastre).

Importar este módulo carga pygame; ``visor/__init__.py`` lo importa solo al abrir este visor (criterio P-6).
"""

from __future__ import annotations

import os

os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")  # sin el saludo de pygame en la terminal
os.environ.setdefault("SDL_VIDEO_CENTERED", "1")

import pygame  # noqa: E402

from ..cuadros import Cuadro, texto_cuadro  # noqa: E402
from .fuentes import EnsayoEnVivo, FuenteRepeticion  # noqa: E402
from .reproductor import Reproductor  # noqa: E402

#: Cuadros por segundo que se pueden pedir en este visor (P-3: hasta 30).
VELOCIDADES_PYGAME = (1, 2, 4, 8, 15, 30)

#: Los mismos colores que ``visual.COLORES``; copiados aquí para no cargar matplotlib (una prueba comprueba que
#: coinciden).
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


def _rgb(hexa: str) -> tuple[int, int, int]:
    return int(hexa[1:3], 16), int(hexa[3:5], 16), int(hexa[5:7], 16)


C = {nombre: _rgb(valor) for nombre, valor in COLORES.items()}
BLANCO = (255, 255, 255)
_ESCALA = (BLANCO, _rgb("#bbf7d0"), C["feromona"])  # la misma escala que ``visual._FEROMONA``

#: Reserva de alto de la pantalla para la barra de tareas y el título de la ventana (F-033: en Windows una ventana no
#: puede ser más alta que la pantalla).
RESERVA_ALTO = 110
RESERVA_ANCHO = 40
MARGEN = 12
ALTO_ROTULO = 26
ALTO_MADRE = 60
ALTO_BARRA = 92
ANCHO_MINIMO = 560
CELDA_MAXIMA = 64
CELDA_MINIMA = 8


def color_feromona(v: float) -> tuple[int, int, int]:
    """Color de una celda con feromona relativa ``v`` (0 blanco, 0,5 verde claro, 1 verde intenso)."""
    v = max(0.0, min(1.0, v))
    a, b, t = (_ESCALA[0], _ESCALA[1], v * 2) if v <= 0.5 else (_ESCALA[1], _ESCALA[2], v * 2 - 1)
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b))


def _punteada(superficie, color, a, b, ancho: int, trazo: float, hueco: float) -> None:
    """Línea punteada de ``a`` a ``b`` (pygame no las trae)."""
    (x0, y0), (x1, y1) = a, b
    largo = ((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5
    if largo == 0:
        return
    dx, dy = (x1 - x0) / largo, (y1 - y0) / largo
    d = 0.0
    while d < largo:
        e = min(d + trazo, largo)
        pygame.draw.line(superficie, color, (x0 + dx * d, y0 + dy * d), (x0 + dx * e, y0 + dy * e), ancho)
        d = e + hueco


class VisorPygame:
    """Un ensayo mostrado cuadro a cuadro en una ventana de pygame. ``fuente`` es una ``FuenteRepeticion`` o un
    ``EnsayoEnVivo`` (``fuentes.py``)."""

    def __init__(self, mundo, fuente, titulo: str = "", tamano_pantalla: tuple[int, int] | None = None) -> None:
        pygame.display.init()
        pygame.font.init()
        # Mantener ← o → apretada repite la pulsación, como en el visor Tk (revisión H4). Tk usa la repetición del
        # sistema; aquí van fijos 500 ms de espera y una repetición cada 33 ms.
        pygame.key.set_repeat(500, 33)
        self.mundo = mundo
        self.fuente = fuente
        self.cuadros = fuente.cuadros  # en vivo, la lista crece
        self.reproductor = Reproductor(len(self.cuadros), completo=fuente.terminado, velocidades=VELOCIDADES_PYGAME)
        self.abierta = True
        self._proximo: int | None = None  # cuándo toca el próximo tic (ms de ``pygame.time.get_ticks``)
        self._arrastrando = False
        self.cuadros_dibujados = 0

        if tamano_pantalla is None:
            info = pygame.display.Info()
            tamano_pantalla = (info.current_w, info.current_h) if info.current_w > 0 else (1024, 768)
        self.tamano_pantalla = tamano_pantalla
        self._disponer(*tamano_pantalla)
        self.pantalla = pygame.display.set_mode(self.tamano)
        pygame.display.set_caption(titulo or "Visor del gemelo ACO (pygame)")
        self._fuentes_de_letra()
        self._fijos()
        self.dibujar()

    # ------------------------------------------------------------------ disposición

    def _disponer(self, ancho_pantalla: int, alto_pantalla: int) -> None:
        """Elige el tamaño de celda para que la ventana entera quepa en la pantalla (P-4, F-033)."""
        m = self.mundo
        self.con_madre = self.fuente.modo_madre != "ausente"
        arriba = MARGEN + (ALTO_MADRE if self.con_madre else 0) + ALTO_ROTULO
        alto_util = alto_pantalla - RESERVA_ALTO - arriba - ALTO_BARRA - MARGEN
        ancho_util = ancho_pantalla - RESERVA_ANCHO - 2 * MARGEN
        celda = min(CELDA_MAXIMA, alto_util // m.alto, ancho_util // m.ancho)
        self.celda = max(CELDA_MINIMA, celda)
        ancho_mundo, alto_mundo = self.celda * m.ancho, self.celda * m.alto
        ancho = max(ANCHO_MINIMO, ancho_mundo + 2 * MARGEN)
        self.mundo_rect = pygame.Rect((ancho - ancho_mundo) // 2, arriba, ancho_mundo, alto_mundo)
        self.tamano = (ancho, arriba + alto_mundo + MARGEN + ALTO_BARRA)
        # barra de controles
        y = self.mundo_rect.bottom + MARGEN
        lado, sep = 36, 8
        x0 = (ancho - (5 * lado + 4 * sep)) // 2
        self.botones = {nombre: pygame.Rect(x0 + k * (lado + sep), y, lado, 30)
                        for k, nombre in enumerate(("inicio", "anterior", "alternar", "siguiente", "fin"))}
        self.barra_avance = pygame.Rect(MARGEN + 10, y + 42, ancho - 2 * MARGEN - 20, 10)
        self.linea_estado = (ancho // 2, y + 72)

    def _fuentes_de_letra(self) -> None:
        self.letra = pygame.font.Font(None, 20)
        self.letra_negrita = pygame.font.Font(None, 22)
        self.letra_negrita.set_bold(True)
        tam = max(10, int(self.celda * 0.42))
        self.letra_marca = pygame.font.Font(None, tam)
        self.letra_marca.set_bold(True)
        self.letra_etiqueta = pygame.font.Font(None, max(9, int(self.celda * 0.32)))
        self.letra_etiqueta.set_bold(True)

    def _celda(self, celda) -> pygame.Rect:
        x, y = celda
        return pygame.Rect(self.mundo_rect.x + x * self.celda, self.mundo_rect.y + y * self.celda,
                           self.celda, self.celda)

    def _centro(self, celda, altura: float = 0.5) -> tuple[float, float]:
        r = self._celda(celda)
        return r.x + 0.5 * self.celda, r.y + altura * self.celda

    def _fijos(self) -> None:
        """Lo que no cambia de un tick a otro, en dos capas transparentes: rejilla y obstáculos; inicio y meta."""
        m, c = self.mundo, self.celda
        self._capa_rejilla = pygame.Surface(self.tamano, pygame.SRCALPHA)
        capa = self._capa_rejilla
        for x in range(m.ancho + 1):
            px = self.mundo_rect.x + x * c
            pygame.draw.line(capa, C["rejilla"], (px, self.mundo_rect.y), (px, self.mundo_rect.bottom))
        for y in range(m.alto + 1):
            py = self.mundo_rect.y + y * c
            pygame.draw.line(capa, C["rejilla"], (self.mundo_rect.x, py), (self.mundo_rect.right, py))
        for celda in m.obstaculos:
            r = self._celda(celda)
            pygame.draw.rect(capa, C["obstaculo"], r)
            capa.set_clip(r)
            paso = max(4, c // 4)
            for k in range(-c, c, paso):  # rayado "///"
                pygame.draw.line(capa, C["suave"], (r.x + k, r.bottom), (r.x + k + c, r.y))
            capa.set_clip(None)
        pygame.draw.rect(capa, C["borde"], self.mundo_rect.inflate(2, 2), 2)
        self._capa_marcas = pygame.Surface(self.tamano, pygame.SRCALPHA)
        for celda, color, letra in ((m.inicio, C["inicio"], "I"), (m.meta, C["meta"], "F")):
            centro = self._centro(celda)
            pygame.draw.circle(self._capa_marcas, color, centro, 0.26 * c)
            texto = self.letra_marca.render(letra, True, BLANCO)
            self._capa_marcas.blit(texto, texto.get_rect(center=centro))

    # ------------------------------------------------------------------ dibujo

    @property
    def final(self) -> bool:
        """Se muestra el último cuadro de un ensayo terminado."""
        return self.reproductor.al_final and self.fuente.terminado

    @property
    def mostrado(self) -> Cuadro:
        """El cuadro que se muestra ahora."""
        return self.cuadros[self.reproductor.indice]

    @property
    def texto_estado(self) -> str:
        """La línea de estado, con el mismo formato que el visor Tk."""
        r = self.reproductor
        estado = "reproduciendo" if r.reproduciendo else "en pausa"
        vivo = "" if self.fuente.terminado else " calculados (en vivo)"
        return f"cuadro {r.indice} de {r.ultimo}{vivo} · {estado} · {r.velocidad} cuadros/s"

    def dibujar(self) -> None:
        """Pinta el cuadro actual y los controles, y lo muestra en la ventana."""
        p, c = self.pantalla, self.celda
        p.fill(BLANCO)
        cuadro = self.mostrado
        fero_max = self.fuente.fero_max or 1.0
        for indice, valor in enumerate(cuadro.feromona):
            if valor > 0:
                celda = (indice % self.mundo.ancho, indice // self.mundo.ancho)
                pygame.draw.rect(p, color_feromona(valor / fero_max), self._celda(celda))
        p.blit(self._capa_rejilla, (0, 0))
        final = self.final
        if final and self.fuente.resultado.ruta_verificada:
            puntos = [self._centro(celda) for celda in self.fuente.resultado.ruta_verificada]
            for a, b in zip(puntos, puntos[1:]):
                _punteada(p, C["agente"], a, b, max(2, c // 14), c * 0.18, c * 0.1)
        p.blit(self._capa_marcas, (0, 0))
        self._agentes(cuadro)
        rotulo = self.letra.render(texto_cuadro(self.fuente.resultado, cuadro, final), True, C["texto"])
        p.blit(rotulo, rotulo.get_rect(midbottom=(self.mundo_rect.centerx, self.mundo_rect.y - 6)))
        if self.con_madre:
            self._madre()
        self._controles()
        pygame.display.flip()
        self.cuadros_dibujados += 1

    def _pastilla(self, celda, color, etiqueta: str | None, altura: float) -> None:
        c, p = self.celda, self.pantalla
        r = self._celda(celda)
        cy = r.y + altura * c
        caja = pygame.Rect(0, 0, round(0.68 * c), max(4, round(0.26 * c)))
        caja.midleft = (r.x + 0.16 * c, cy)
        radio = caja.height // 2
        pygame.draw.rect(p, BLANCO, caja, border_radius=radio)
        pygame.draw.rect(p, color, caja, max(1, c // 24), border_radius=radio)
        for dx in (0.33, 0.5, 0.67):
            pygame.draw.circle(p, color, (r.x + dx * c, cy), max(1.0, 0.05 * c))
        if etiqueta:
            texto = self.letra_etiqueta.render(etiqueta, True, color, BLANCO)
            p.blit(texto, texto.get_rect(center=(r.x + 0.9 * c, cy)))

    def _agentes(self, cuadro: Cuadro) -> None:
        """Las mismas reglas de colocación que ``visual._dinamico``."""
        marcas = {self.mundo.inicio, self.mundo.meta}
        por_celda: dict = {}
        for celda in cuadro.agentes.values():
            por_celda[celda] = por_celda.get(celda, 0) + 1
        v = cuadro.verificadora
        for celda, n in sorted(por_celda.items()):
            altura = 0.82 if celda in marcas else (0.3 if celda == v else 0.5)
            self._pastilla(celda, C["agente"], str(n) if n > 1 else None, altura)
        if v is not None:
            altura = 0.18 if v in marcas else (0.72 if v in por_celda else 0.5)
            self._pastilla(v, C["verificadora"], "V", altura)

    def _madre(self) -> None:
        p = self.pantalla
        ancho = self.tamano[0]
        caja = pygame.Rect(0, MARGEN, min(360, ancho - 2 * MARGEN), 40)
        caja.centerx = ancho // 2
        pygame.draw.rect(p, BLANCO, caja, border_radius=8)
        pygame.draw.rect(p, C["madre"], caja, 2, border_radius=8)
        t1 = self.letra_negrita.render("Madre · control central", True, C["madre"])
        t2 = self.letra.render(f"edge (RPi_server) · modo: {self.fuente.modo_madre.replace('_', ' ')}", True,
                               C["texto"])
        p.blit(t1, (caja.x + 12, caja.y + 4))
        p.blit(t2, (caja.x + 12, caja.y + 22))
        for x in (caja.x + caja.width * 0.35, caja.x + caja.width * 0.65):
            _punteada(p, C["madre"], (x, caja.bottom), (x, self.mundo_rect.y - ALTO_ROTULO + 4), 1, 5, 4)

    def _controles(self) -> None:
        p = self.pantalla
        for nombre, r in self.botones.items():
            pygame.draw.rect(p, C["fondo"], r, border_radius=5)
            pygame.draw.rect(p, C["suave"], r, 1, border_radius=5)
            self._icono(nombre, r)
        b = self.barra_avance
        pygame.draw.rect(p, C["rejilla"], b, border_radius=5)
        ultimo = self.reproductor.ultimo
        x = b.x + (b.width * self.reproductor.indice / ultimo if ultimo else b.width)
        pygame.draw.circle(p, C["borde"], (x, b.centery), 8)
        texto = self.letra.render(self.texto_estado, True, C["texto"])
        p.blit(texto, texto.get_rect(center=self.linea_estado))

    def _icono(self, nombre: str, r: pygame.Rect) -> None:
        p, col = self.pantalla, C["borde"]
        cx, cy = r.center

        def triangulo(x, hacia_derecha=True):
            d = 7 if hacia_derecha else -7
            pygame.draw.polygon(p, col, [(x - d, cy - 7), (x - d, cy + 7), (x + d, cy)])

        if nombre == "alternar":
            if self.reproductor.reproduciendo:  # ⏸
                pygame.draw.rect(p, col, (cx - 6, cy - 7, 4, 14))
                pygame.draw.rect(p, col, (cx + 2, cy - 7, 4, 14))
            else:  # ▶
                triangulo(cx)
        elif nombre == "siguiente":  # ▶|
            triangulo(cx - 2)
            pygame.draw.rect(p, col, (cx + 6, cy - 7, 3, 14))
        elif nombre == "anterior":  # ◀
            triangulo(cx, hacia_derecha=False)
        elif nombre == "inicio":  # ⏮
            pygame.draw.rect(p, col, (cx - 9, cy - 7, 3, 14))
            triangulo(cx + 1, hacia_derecha=False)
        else:  # fin ⏭
            triangulo(cx - 1)
            pygame.draw.rect(p, col, (cx + 7, cy - 7, 3, 14))

    # ------------------------------------------------------------------ acciones (las mismas que el visor Tk)

    def _calcular(self, n: int = 1) -> None:
        """En vivo: pide al motor hasta ``n`` ticks más y avisa al reproductor de los cuadros nuevos."""
        for _ in range(n):
            if not self.fuente.avanzar():
                break
        self.reproductor.crecer(len(self.cuadros), self.fuente.terminado)

    def _accion(self, metodo) -> None:
        metodo()
        self._proximo = None  # el temporizador vuelve a contar desde ahora, como ``_programar`` del visor Tk
        self.dibujar()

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

    def mas_lento(self) -> None:
        self._accion(self.reproductor.mas_lento)

    def ir_a(self, indice: int) -> None:
        """Como el deslizador del visor Tk: pausa y salta a un cuadro ya calculado."""
        self.reproductor.pausar()
        self._accion(lambda: self.reproductor.ir_a(indice))

    def _avance_en(self, x: int) -> None:
        b = self.barra_avance
        fraccion = min(1.0, max(0.0, (x - b.x) / b.width))
        self.ir_a(round(fraccion * self.reproductor.ultimo))

    # ------------------------------------------------------------------ eventos y temporizador

    def manejar(self, evento) -> None:
        """Atiende un evento de pygame (teclado, ratón o cerrar la ventana)."""
        if evento.type == pygame.QUIT:
            self.abierta = False
        elif evento.type == pygame.KEYDOWN:
            teclas = {pygame.K_SPACE: self.alternar, pygame.K_LEFT: self.anterior, pygame.K_RIGHT: self.siguiente,
                      pygame.K_HOME: self.inicio, pygame.K_END: self.fin, pygame.K_KP_PLUS: self.mas_rapido,
                      pygame.K_PLUS: self.mas_rapido, pygame.K_KP_MINUS: self.mas_lento,
                      pygame.K_MINUS: self.mas_lento}
            if evento.key == pygame.K_ESCAPE:
                self.abierta = False
            elif evento.key in teclas:
                teclas[evento.key]()
            elif getattr(evento, "unicode", "") == "+":  # el + de los teclados en español
                self.mas_rapido()
            elif getattr(evento, "unicode", "") == "-":
                self.mas_lento()
        elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
            for nombre, r in self.botones.items():
                if r.collidepoint(evento.pos):
                    getattr(self, nombre)()
                    return
            if self.barra_avance.inflate(0, 16).collidepoint(evento.pos):
                self._arrastrando = True
                self._avance_en(evento.pos[0])
        elif evento.type == pygame.MOUSEBUTTONUP and evento.button == 1:
            self._arrastrando = False
        elif evento.type == pygame.MOUSEMOTION and self._arrastrando:
            self._avance_en(evento.pos[0])

    def _tic(self) -> bool:
        """Lo mismo que ``Visor._tic`` del visor Tk. Devuelve si hay que volver a dibujar."""
        if self.reproductor.reproduciendo and self.reproductor.al_final and not self.fuente.terminado:
            self._calcular(1)  # en vivo: muestra el cuadro que ya estaba calculado y calcula el siguiente
        cambio = self.reproductor.tic()
        return cambio or not self.reproductor.reproduciendo

    def actualizar(self, ahora_ms: int) -> bool:
        """Lo llama el bucle: si toca, avanza un cuadro y lo dibuja. Devuelve si dibujó.

        Los tics se programan con horas absolutas (``_proximo`` += intervalo), así que el tiempo de dibujo y de espera no
        se acumula y la velocidad real se acerca a la pedida (P-3). Si el visor se atrasa más de un intervalo (por
        ejemplo, tras ⏭ en vivo), no intenta recuperar los tics perdidos."""
        if not self.reproductor.reproduciendo:
            self._proximo = None
            return False
        intervalo = self.reproductor.intervalo_ms
        if self._proximo is None:
            self._proximo = ahora_ms + intervalo
            return False
        if ahora_ms < self._proximo:
            return False
        self._proximo += intervalo
        if self._proximo <= ahora_ms:
            self._proximo = ahora_ms + intervalo
        if self._tic():
            self.dibujar()
            return True
        return False

    def una_vuelta(self) -> None:
        """Una vuelta del bucle de la ventana: atiende los eventos, avanza si toca y espera un poco (como mucho
        10 ms, para atender los eventos al menos cada 10 ms)."""
        for evento in pygame.event.get():
            self.manejar(evento)
            if not self.abierta:
                return
        self.actualizar(pygame.time.get_ticks())
        espera = 10 if self._proximo is None else self._proximo - pygame.time.get_ticks()
        if espera > 0:
            pygame.time.delay(min(10, espera))

    def correr(self) -> None:
        """El bucle de la ventana, hasta que se cierre."""
        while self.abierta:
            self.una_vuelta()
        self.cerrar()

    def cerrar(self) -> None:
        self.abierta = False
        pygame.display.quit()


def abrir(mundo, resultado, n_agentes: int, titulo: str = "") -> None:
    """Abre el visor pygame con un ensayo ya corrido y espera a que el usuario lo cierre."""
    VisorPygame(mundo, FuenteRepeticion(mundo, resultado, n_agentes), titulo).correr()


def abrir_en_vivo(mundo, config, titulo: str = "") -> None:
    """Abre el visor pygame con un ensayo que se calcula mientras se mira (motor determinista)."""
    VisorPygame(mundo, EnsayoEnVivo(mundo, config), titulo).correr()
