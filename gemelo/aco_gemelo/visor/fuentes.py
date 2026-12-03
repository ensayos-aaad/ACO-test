"""De dónde salen los cuadros del visor, sin ventana: un ensayo ya corrido (repetición, opción A de la decisión K) o un
ensayo que corre mientras se mira (en vivo, opción B).

Las dos fuentes tienen la misma forma (``cuadros``, ``terminado``, ``resultado``, ``fero_max``, ``modo_madre``,
``avanzar``, ``hasta_el_final``), así que la ventana no distingue entre ellas, y las dos arman los cuadros con
``ArmadorDeCuadros`` (criterio B-2 de ``PLAN-MEJORAS.md``).
"""

from __future__ import annotations

from dataclasses import replace

from ..cuadros import ArmadorDeCuadros, cuadros, feromona_maxima
from ..motor import Simulacion


class FuenteRepeticion:
    """Un ensayo ya corrido con ``registrar``: todos los cuadros existen desde el principio."""

    terminado = True

    def __init__(self, mundo, resultado, n_agentes: int) -> None:
        self.cuadros = cuadros(mundo, resultado, n_agentes)
        self.resultado = resultado
        self.fero_max = feromona_maxima(resultado)
        self.modo_madre = resultado.modo_madre

    def avanzar(self) -> bool:
        return False

    def hasta_el_final(self) -> None:
        pass


class EnsayoEnVivo:
    """Un ensayo que se calcula de a un tick (``Simulacion.avanzar``, motor determinista) a medida que se pide.

    La escala de color de la feromona es fija, ``tau_max`` del mundo, porque el máximo del ensayo no se conoce hasta el
    final (criterio B-5): los datos de cada cuadro son los mismos que en la repetición, los colores pueden no serlo.
    """

    def __init__(self, mundo, config) -> None:
        if not config.registrar:
            config = replace(config, registrar=True)
        self.sim = Simulacion(mundo, config)
        self._armador = ArmadorDeCuadros(mundo, config.n_agentes)
        self.cuadros = self._armador.cuadros
        self._leidos = 0  # entradas del historial del mundo ya convertidas en cuadros
        self.fero_max = mundo.tau_max or 1.0
        self.modo_madre = config.madre.modo.name.lower()

    @property
    def terminado(self) -> bool:
        return self.sim.resultado is not None

    @property
    def resultado(self):
        """El resultado del ensayo, o ``None`` mientras sigue corriendo."""
        return self.sim.resultado

    def avanzar(self) -> bool:
        """Calcula un tick más y agrega su cuadro. Devuelve ``False`` si el ensayo ya había terminado o termina ahora
        (al cerrarse no se agrega cuadro: el último es el del último tick calculado)."""
        if self.terminado:
            return False
        t = self.sim.tick
        if self.sim.avanzar():
            return False
        historial = self.sim.actor_mundo.historial
        movimientos = [(i, celda) for _tick, i, celda in historial[self._leidos:]]
        self._leidos = len(historial)
        serie = self.sim.serie
        asentadas = serie[t]["asentadas"] if t < len(serie) else 0
        self._armador.agregar_tick(movimientos, self.sim.feromona[t], asentadas)
        return True

    def hasta_el_final(self) -> None:
        """Calcula todo lo que falta del ensayo."""
        while self.avanzar():
            pass
