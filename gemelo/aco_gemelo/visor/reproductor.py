"""La lógica del visor de repetición, sin ventana: qué cuadro se muestra, si está en pausa y a qué velocidad.

Está separada de la ventana (``ventana.py``) para poder probarla sin pantalla y para reutilizarla con otra biblioteca
gráfica (decisión K de ``DECISIONES-PRUEBA.md``).
"""

from __future__ import annotations

#: Cuadros por segundo que se pueden pedir. Cada cuadro tarda unos 70–90 ms en dibujarse; como el temporizador se rearma
#: antes de dibujar, la velocidad real se acerca a la pedida: en la máquina de desarrollo, 0,99, 1,99, 3,96 y 7,87.
VELOCIDADES = (1, 2, 4, 8)
VELOCIDAD_INICIAL = 8


class Reproductor:
    """Recorre ``n_cuadros`` cuadros: avanzar, retroceder, saltar, pausar y cambiar la velocidad."""

    def __init__(self, n_cuadros: int) -> None:
        if n_cuadros < 1:
            raise ValueError("No hay cuadros que mostrar")
        self.n_cuadros = n_cuadros
        self.indice = 0
        self.reproduciendo = False
        self.velocidad = VELOCIDAD_INICIAL

    @property
    def ultimo(self) -> int:
        return self.n_cuadros - 1

    @property
    def al_final(self) -> bool:
        return self.indice == self.ultimo

    @property
    def intervalo_ms(self) -> int:
        """Milisegundos entre dos cuadros a la velocidad actual."""
        return round(1000 / self.velocidad)

    def ir_a(self, indice: int) -> None:
        """Salta a un cuadro (se recorta al rango válido). Llegar al último, por cualquier camino, detiene la reproducción
        (hallazgo H2 de la ronda 004 de QA: con ``fin`` o ``siguiente`` seguía "reproduciendo" hasta el tic siguiente)."""
        self.indice = max(0, min(self.ultimo, int(indice)))
        if self.al_final:
            self.reproduciendo = False

    def siguiente(self) -> None:
        self.ir_a(self.indice + 1)

    def anterior(self) -> None:
        self.ir_a(self.indice - 1)

    def inicio(self) -> None:
        self.ir_a(0)

    def fin(self) -> None:
        self.ir_a(self.ultimo)

    def alternar(self) -> None:
        """Reproduce o pausa. Si está en el último cuadro, reproducir vuelve a empezar."""
        if self.reproduciendo:
            self.reproduciendo = False
            return
        if self.al_final:
            self.inicio()
        self.reproduciendo = True

    def pausar(self) -> None:
        self.reproduciendo = False

    def tic(self) -> bool:
        """Lo llama el temporizador: avanza un cuadro si está reproduciendo. Devuelve si cambió el cuadro."""
        if not self.reproduciendo:
            return False
        if self.al_final:
            self.reproduciendo = False
            return False
        self.siguiente()
        if self.al_final:
            self.reproduciendo = False
        return True

    def mas_rapido(self) -> None:
        i = VELOCIDADES.index(self.velocidad)
        self.velocidad = VELOCIDADES[min(i + 1, len(VELOCIDADES) - 1)]

    def mas_lento(self) -> None:
        i = VELOCIDADES.index(self.velocidad)
        self.velocidad = VELOCIDADES[max(i - 1, 0)]

    def fijar_velocidad(self, velocidad: int) -> None:
        if velocidad not in VELOCIDADES:
            raise ValueError(f"Velocidad {velocidad}: debe ser una de {VELOCIDADES}")
        self.velocidad = velocidad
