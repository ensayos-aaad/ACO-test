"""La lógica del visor, sin ventana: qué cuadro se muestra, si está en pausa y a qué velocidad.

Sirve para la repetición (todos los cuadros existen) y para el visor en vivo (los cuadros se van agregando con
``crecer`` mientras el ensayo corre; hasta que esté ``completo``, llegar al último cuadro no detiene la reproducción).

Está separada de la ventana (``ventana.py``) para poder probarla sin pantalla y para reutilizarla con otra biblioteca
gráfica (decisión K de ``DECISIONES-PRUEBA.md``).
"""

from __future__ import annotations

#: Cuadros por segundo que se pueden pedir. Cada cuadro tarda unos 70–90 ms en dibujarse; como el temporizador se rearma
#: antes de dibujar, la velocidad real se acerca a la pedida: en la máquina de desarrollo, 0,99, 1,99, 3,96 y 7,87.
VELOCIDADES = (1, 2, 4, 8)
VELOCIDAD_INICIAL = 8


class Reproductor:
    """Recorre ``n_cuadros`` cuadros: avanzar, retroceder, saltar, pausar y cambiar la velocidad.

    ``completo`` dice si ya no vendrán más cuadros (en la repetición, siempre; en vivo, cuando el ensayo termina).
    ``velocidades`` son las que se pueden pedir (el visor pygame llega a 30 cuadros/s; criterio P-3 de F3).
    """

    def __init__(self, n_cuadros: int, completo: bool = True, velocidades: tuple[int, ...] = VELOCIDADES) -> None:
        if n_cuadros < 1:
            raise ValueError("No hay cuadros que mostrar")
        self.n_cuadros = n_cuadros
        self.completo = completo
        self.indice = 0
        self.reproduciendo = False
        self.velocidades = tuple(velocidades)
        self.velocidad = VELOCIDAD_INICIAL if VELOCIDAD_INICIAL in self.velocidades else self.velocidades[0]

    @property
    def ultimo(self) -> int:
        return self.n_cuadros - 1

    @property
    def al_final(self) -> bool:
        return self.indice == self.ultimo

    @property
    def fraccion(self) -> float:
        """Dónde va el marcador de avance, de 0 (izquierda) a 1 (derecha): índice ÷ último. Con un solo cuadro, a la
        izquierda mientras vengan más (en vivo, al abrir) y a la derecha si ya no vendrán (en vivo con límite 0).
        La usan los dos visores (criterio P-7; hallazgo H1 de la ronda 008 de QA)."""
        if self.ultimo == 0:
            return 1.0 if self.completo else 0.0
        return self.indice / self.ultimo

    @property
    def intervalo_ms(self) -> int:
        """Milisegundos entre dos cuadros a la velocidad actual."""
        return round(1000 / self.velocidad)

    def crecer(self, n_cuadros: int, completo: bool) -> None:
        """En vivo: ya hay ``n_cuadros`` cuadros calculados, y ``completo`` dice si el ensayo terminó."""
        if n_cuadros < self.n_cuadros:
            raise ValueError("Los cuadros no se pueden quitar")
        self.n_cuadros = n_cuadros
        self.completo = completo
        if self.completo and self.al_final:
            self.reproduciendo = False

    def ir_a(self, indice: int) -> None:
        """Salta a un cuadro (se recorta al rango válido). Llegar al último, por cualquier camino, detiene la reproducción
        (hallazgo H2 de la ronda 004 de QA: con ``fin`` o ``siguiente`` seguía "reproduciendo" hasta el tic siguiente),
        salvo en vivo mientras el ensayo no termina: ahí el último cuadro es solo el último calculado."""
        self.indice = max(0, min(self.ultimo, int(indice)))
        if self.al_final and self.completo:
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
        """Reproduce o pausa. Si está en el último cuadro de un ensayo completo, reproducir vuelve a empezar, salvo que haya
        un solo cuadro: entonces queda en pausa."""
        if self.reproduciendo:
            self.reproduciendo = False
            return
        if self.al_final and self.completo:
            if self.n_cuadros == 1:
                return  # un solo cuadro y nada más por venir: no hay qué reproducir (H1 de la ronda 006 de QA)
            self.inicio()
        self.reproduciendo = True

    def pausar(self) -> None:
        self.reproduciendo = False

    def tic(self) -> bool:
        """Lo llama el temporizador: avanza un cuadro si está reproduciendo. Devuelve si cambió el cuadro.

        En vivo, la ventana calcula el cuadro siguiente antes de llamarlo; si aún no lo hay, espera sin detenerse."""
        if not self.reproduciendo:
            return False
        if self.al_final:
            if self.completo:
                self.reproduciendo = False
            return False
        self.siguiente()
        return True

    def mas_rapido(self) -> None:
        i = self.velocidades.index(self.velocidad)
        self.velocidad = self.velocidades[min(i + 1, len(self.velocidades) - 1)]

    def mas_lento(self) -> None:
        i = self.velocidades.index(self.velocidad)
        self.velocidad = self.velocidades[max(i - 1, 0)]

    def fijar_velocidad(self, velocidad: int) -> None:
        if velocidad not in self.velocidades:
            raise ValueError(f"Velocidad {velocidad}: debe ser una de {self.velocidades}")
        self.velocidad = velocidad
