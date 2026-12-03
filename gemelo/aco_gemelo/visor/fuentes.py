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

    El motor va **un tick por delante** de lo que se muestra: al mostrar un cuadro ya está calculado el siguiente (o el
    ensayo ya cerró). Así, ``terminado`` es verdadero en cuanto se muestra el último cuadro, sin un paso extra sobre el
    mismo cuadro (hallazgo H2 de la ronda 006 de QA; ``gemelo/docs/informes/revision_qa006.md``, opción b). El motor no
    cambia: ``Simulacion.avanzar`` decide el cierre al empezar la llamada siguiente, y esa llamada se hace por adelantado.

    La escala de color de la feromona es fija, ``tau_max`` del mundo, porque el máximo del ensayo no se conoce hasta el
    final (criterio B-5): los datos de cada cuadro son los mismos que en la repetición, los colores pueden no serlo.
    """

    def __init__(self, mundo, config) -> None:
        if not config.registrar:
            config = replace(config, registrar=True)
        self.sim = Simulacion(mundo, config)
        self._armador = ArmadorDeCuadros(mundo, config.n_agentes)
        self.cuadros = [self._armador.cuadros[0]]  # los que se muestran; el armador puede tener uno más, pendiente
        self._leidos = 0  # entradas del historial del mundo ya convertidas en cuadros
        self.fero_max = mundo.tau_max or 1.0
        self.modo_madre = config.madre.modo.name.lower()
        self._calcular_uno()  # un tick por delante desde el principio (con límite 0, el ensayo ya queda cerrado)

    def _calcular_uno(self) -> None:
        """Pide al motor un tick más y arma su cuadro, sin mostrarlo todavía. Si el motor cierra, no hay cuadro nuevo."""
        if self.sim.resultado is not None:
            return
        t = self.sim.tick
        if self.sim.avanzar():
            return
        historial = self.sim.actor_mundo.historial
        movimientos = [(i, celda) for _tick, i, celda in historial[self._leidos:]]
        self._leidos = len(historial)
        serie = self.sim.serie
        asentadas = serie[t]["asentadas"] if t < len(serie) else 0
        self._armador.agregar_tick(movimientos, self.sim.feromona[t], asentadas)

    @property
    def terminado(self) -> bool:
        """El motor cerró el ensayo y no queda ningún cuadro por mostrar."""
        return self.sim.resultado is not None and len(self.cuadros) == len(self._armador.cuadros)

    @property
    def resultado(self):
        """El resultado del ensayo, o ``None`` mientras quede algo por mostrar."""
        return self.sim.resultado if self.terminado else None

    def avanzar(self) -> bool:
        """Muestra el cuadro siguiente (agregándolo a ``cuadros``) y calcula el que viene. Devuelve ``False`` si ya no
        quedaba ninguno."""
        if len(self.cuadros) == len(self._armador.cuadros):
            return False
        self.cuadros.append(self._armador.cuadros[len(self.cuadros)])
        self._calcular_uno()
        return True

    def hasta_el_final(self) -> None:
        """Calcula y agrega todo lo que falta del ensayo."""
        while self.avanzar():
            pass
