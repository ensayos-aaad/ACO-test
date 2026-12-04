"""Visor pygame (F3 de la decisión K): criterios P-1 a P-6 de ``PLAN-MEJORAS.md``, declarados y aprobados antes del
código (2026-12-03 15:40 -0500).

Corre sin pantalla, con el controlador de video "dummy" de SDL. La velocidad real (P-3) y el tamaño en la pantalla real
(P-4) se miden aparte, con ventana (``docs/informes/medir_pygame.py``).
"""

from __future__ import annotations

import subprocess
import sys
import tkinter as tk
from dataclasses import replace
from pathlib import Path

import pytest

pygame = pytest.importorskip("pygame")

from aco_gemelo.__main__ import main  # noqa: E402
from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.cuadros import cuadros, texto_cuadro  # noqa: E402
from aco_gemelo.motor import Simulacion  # noqa: E402
from aco_gemelo.visor import VELOCIDADES, Reproductor  # noqa: E402
from aco_gemelo.visor.fuentes import EnsayoEnVivo, FuenteRepeticion  # noqa: E402
from test_en_vivo import CIERRES, _ensayo, _vivo_y_esperado  # noqa: E402

CONFIGS = Path(__file__).resolve().parent.parent / "configs"
GEMELO = Path(__file__).resolve().parent.parent


@pytest.fixture(autouse=True)
def sin_pantalla(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    yield
    pygame.display.quit()


def _visor(fuente, mundo, **k):
    from aco_gemelo.visor.pygame_visor import VisorPygame

    return VisorPygame(mundo, fuente, "prueba", **k)


def _repeticion(nombre, semilla, variante="archivo", **extra):
    datos, config = _ensayo(nombre, semilla, variante, **extra)
    resultado = Simulacion(crear_mundo(datos, semilla), config).correr()
    mundo = crear_mundo(datos, semilla)
    return mundo, FuenteRepeticion(mundo, resultado, config.n_agentes), resultado, config


def _tecla(v, key, unicode=""):
    v.manejar(pygame.event.Event(pygame.KEYDOWN, key=key, unicode=unicode, mod=0, scancode=0))


def _clic(v, pos):
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1))
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1))


def _reproducir_con_reloj(v, limite_tics=100_000):
    """Pulsa ▶ y llama a ``actualizar`` con un reloj simulado, un intervalo cada vez, hasta que se detiene. Devuelve los
    cuadros mostrados (el de partida incluido) y cuántos tics hicieron falta."""
    vistos = [v.mostrado]
    v.alternar()
    ahora, tics = 0, 0
    v.actualizar(ahora)  # arma el temporizador
    while v.reproductor.reproduciendo and tics < limite_tics:
        ahora += v.reproductor.intervalo_ms
        indice = v.reproductor.indice
        v.actualizar(ahora)
        tics += 1
        if v.reproductor.indice != indice:
            vistos.append(v.mostrado)
    return vistos, tics


def _espiar(v, monkeypatch):
    """Anota, en cada llamada a ``dibujar()``, lo que de verdad se pintó (revisión H1): el cuadro que recibe
    ``_agentes``, el texto del rótulo y si hay píxeles del color de la verificadora dentro del mundo. Devuelve la lista
    de lo pintado, que crece con cada dibujo."""
    from aco_gemelo.visor import pygame_visor as pv

    pintado, actual = [], {}
    texto_original = pv.texto_cuadro

    def texto(*args):
        actual["texto"] = texto_original(*args)
        return actual["texto"]

    monkeypatch.setattr(pv, "texto_cuadro", texto)
    agentes, dibujar = v._agentes, v.dibujar

    def espia_agentes(cuadro):
        actual["cuadro"] = cuadro
        agentes(cuadro)

    def espia_dibujar():
        actual.clear()
        dibujar()
        mundo = v.pantalla.subsurface(v.mundo_rect)
        ambar = pygame.mask.from_threshold(mundo, pv.C["verificadora"], (1, 1, 1, 255)).count()
        pintado.append((actual.get("cuadro"), actual.get("texto"), ambar > 0))

    v._agentes, v.dibujar = espia_agentes, espia_dibujar
    v.dibujar()  # el cuadro de partida, ya con el espía puesto
    return pintado


def _lo_que_debe_pintarse(resultado, esperados):
    ultimo = len(esperados) - 1
    return [(c, texto_cuadro(resultado, c, i == ultimo), c.verificadora is not None) for i, c in enumerate(esperados)]


# ---------------------------------------------------------------- P-1: los mismos cuadros que el visor Tk


@pytest.mark.parametrize("variante", ["archivo", "sin_madre", "perdida_retardo"])
@pytest.mark.parametrize("nombre", ["default", "aleatorio", "puente_doble"])
@pytest.mark.parametrize("semilla", [0, 1, 2])
def test_p1_los_mismos_cuadros_en_repeticion_y_en_vivo(nombre, semilla, variante, monkeypatch):
    """En los 27 casos de B-1: con ▶| en la repetición y con ▶ en vivo, el visor pygame muestra, índice por índice, los
    cuadros de ``cuadros()``, que son los del visor Tk (B-2). Se compara lo que se pinta (cuadro dibujado, rótulo y
    verificadora en pantalla), no solo el índice que eligió el reproductor (revisión H1)."""
    mundo, fuente, resultado, config = _repeticion(nombre, semilla, variante)
    esperados = cuadros(crear_mundo(*_args(nombre, semilla)), resultado, config.n_agentes)
    debe = _lo_que_debe_pintarse(resultado, esperados)

    v = _visor(fuente, mundo)
    pintado = _espiar(v, monkeypatch)
    vistos, dibujados = [v.mostrado], [pintado[-1]]
    while not v.reproductor.al_final and len(vistos) <= len(esperados):  # con tope: un defecto falla, no cuelga
        v.siguiente()
        vistos.append(v.mostrado)
        dibujados.append(pintado[-1])
    assert vistos == esperados
    assert dibujados == debe

    datos, _ = _ensayo(nombre, semilla, variante)
    vivo = EnsayoEnVivo(crear_mundo(datos, semilla), config)
    v = _visor(vivo, crear_mundo(datos, semilla))
    pintado = _espiar(v, monkeypatch)
    dibujados = [pintado[-1]]
    v.alternar()
    ahora, tics = 0, 0
    v.actualizar(ahora)
    # con tope de tics y de cuadros: un defecto falla, no cuelga (sin calcular, el reproductor espera en el borde)
    while v.reproductor.reproduciendo and len(dibujados) <= len(esperados) and tics < 4 * len(esperados):
        tics += 1
        ahora += v.reproductor.intervalo_ms
        indice = v.reproductor.indice
        v.actualizar(ahora)
        if v.reproductor.indice != indice:
            dibujados.append(pintado[-1])
    assert v.final
    assert dibujados == debe


def _args(nombre, semilla):
    return cargar(CONFIGS / f"{nombre}.yaml"), semilla


@pytest.fixture
def raiz():
    try:
        ventana = tk.Tk()
    except tk.TclError:
        pytest.skip("Esta máquina no tiene pantalla para abrir una ventana de Tkinter")
    yield ventana
    try:
        ventana.destroy()
    except tk.TclError:
        pass


@pytest.mark.parametrize("en_vivo", [False, True])
def test_p1_igual_que_el_visor_tk_con_las_mismas_acciones(raiz, en_vivo):
    """Las mismas acciones en el visor Tk y en el pygame dejan el mismo cuadro, el mismo estado y la misma línea de
    estado (salvo las velocidades, que en pygame llegan a 30)."""
    from aco_gemelo.visor.ventana import Visor

    def armar():
        datos, config = _ensayo("default", 1)
        mundo = crear_mundo(datos, 1)
        if en_vivo:
            return mundo, EnsayoEnVivo(mundo, config)
        resultado = Simulacion(crear_mundo(datos, 1), config).correr()
        return mundo, FuenteRepeticion(mundo, resultado, config.n_agentes)

    mundo_tk, fuente_tk = armar()
    tk_v = Visor(raiz, mundo_tk, titulo="prueba", fuente=fuente_tk, ajustar_a_pantalla=False)
    mundo_pg, fuente_pg = armar()
    pg_v = _visor(fuente_pg, mundo_pg)
    acciones = ["siguiente"] * 5 + ["anterior"] * 2 + ["siguiente"] * 4 + ["inicio"] + ["siguiente"] * 3 + ["fin"] \
        + ["anterior"] * 3 + ["siguiente"] * 3 + ["alternar"] + ["alternar"]
    for accion in acciones:
        getattr(tk_v, accion)()
        getattr(pg_v, accion)()
        assert pg_v.reproductor.indice == tk_v.reproductor.indice
        assert pg_v.mostrado == tk_v.cuadros[tk_v.reproductor.indice]
        assert pg_v.reproductor.reproduciendo == tk_v.reproductor.reproduciendo
        assert pg_v.texto_estado == tk_v.estado.cget("text")
    if tk_v._temporizador is not None:
        raiz.after_cancel(tk_v._temporizador)


# ---------------------------------------------------------------- P-2: el mismo ensayo en vivo, sin paso extra


@pytest.mark.parametrize("caso", CIERRES)
def test_p2_en_vivo_sin_paso_extra_con_siguiente(caso):
    vivo, esperado, motivo = _vivo_y_esperado(caso)
    assert esperado.motivo == motivo
    v = _visor(vivo, vivo.sim.mundo)
    pulsaciones = 0
    while not vivo.terminado and pulsaciones <= esperado.ticks_total:  # con tope: un defecto falla, no cuelga
        v.siguiente()
        pulsaciones += 1
    assert pulsaciones == esperado.ticks_total
    assert v.final and v.reproductor.indice == esperado.ticks_total
    assert vivo.resultado == esperado


@pytest.mark.parametrize("caso", CIERRES)
def test_p2_en_vivo_sin_paso_extra_reproduciendo(caso):
    vivo, esperado, _ = _vivo_y_esperado(caso)
    v = _visor(vivo, vivo.sim.mundo)
    vistos, tics = _reproducir_con_reloj(v)
    assert vivo.resultado == esperado
    assert len(vistos) == esperado.ticks_total + 1
    # un tic por cuadro y, con el ensayo cerrado al mostrar el último, ningún tic de más (con límite 0, ▶ no reproduce)
    assert tics == esperado.ticks_total
    assert not v.reproductor.reproduciendo


def test_p2_fin_en_vivo_calcula_todo_el_ensayo():
    datos, config = _ensayo("aleatorio", 2)
    vivo = EnsayoEnVivo(crear_mundo(datos, 2), config)
    v = _visor(vivo, vivo.sim.mundo)
    _tecla(v, pygame.K_END)
    esperado = Simulacion(crear_mundo(datos, 2), config).correr()
    assert vivo.resultado == esperado and v.final
    assert v.texto_estado == f"cuadro {esperado.ticks_total} de {esperado.ticks_total} · en pausa · 8 cuadros/s"


# ---------------------------------------------------------------- P-3: el temporizador no acumula atrasos


@pytest.mark.parametrize("velocidad", [1, 2, 4, 8, 15, 30])
@pytest.mark.parametrize("atraso_ms", [0, 3, 9])
def test_p3_la_cadencia_no_acumula_atrasos(velocidad, atraso_ms):
    """Con un reloj simulado que llama a ``actualizar`` siempre ``atraso_ms`` tarde, en 10 s de reloj se muestran los
    cuadros que pide la velocidad (± 1). La velocidad real con ventana se mide en ``medir_pygame.py``."""
    mundo, fuente, _, _ = _repeticion("default", 0, limite=6000)
    v = _visor(fuente, mundo)
    v.reproductor.fijar_velocidad(velocidad)
    v.alternar()
    v.actualizar(0)
    ahora, mostrados = 0, 0
    while ahora < 10_000 and v.reproductor.reproduciendo:
        # el bucle real atiende eventos cada ≤ 10 ms; aquí despierta en el próximo tic, con atraso
        ahora = max(ahora + 1, (v._proximo or ahora) + atraso_ms)
        if v.actualizar(ahora):
            mostrados += 1
    esperado = 10_000 // v.reproductor.intervalo_ms
    assert abs(mostrados - esperado) <= 1


def test_p3_tras_un_atraso_grande_no_recupera_tics():
    mundo, fuente, _, _ = _repeticion("default", 0)
    v = _visor(fuente, mundo)
    v.reproductor.fijar_velocidad(30)
    v.alternar()
    v.actualizar(0)
    assert v.actualizar(5_000)  # como tras ⏭ en vivo: un tic, no 150 de golpe
    indice = v.reproductor.indice
    assert not v.actualizar(5_001)
    assert v.reproductor.indice == indice == 1


def test_p3_velocidades_hasta_30_sin_cambiar_las_del_visor_tk():
    from aco_gemelo.visor.pygame_visor import VELOCIDADES_PYGAME

    assert VELOCIDADES == (1, 2, 4, 8)
    assert Reproductor(3).velocidades == VELOCIDADES
    r = Reproductor(3, velocidades=VELOCIDADES_PYGAME)
    assert max(VELOCIDADES_PYGAME) == 30 and r.velocidad == 8
    r.mas_rapido(), r.mas_rapido(), r.mas_rapido()
    assert r.velocidad == 30
    with pytest.raises(ValueError):
        Reproductor(3).fijar_velocidad(30)


# ---------------------------------------------------------------- P-4: controles y pantalla


def test_p4_teclado_como_el_visor_tk():
    mundo, fuente, resultado, _ = _repeticion("default", 0)
    v = _visor(fuente, mundo)
    _tecla(v, pygame.K_RIGHT)
    _tecla(v, pygame.K_RIGHT)
    assert v.reproductor.indice == 2
    _tecla(v, pygame.K_LEFT)
    assert v.reproductor.indice == 1
    _tecla(v, pygame.K_END)
    assert v.reproductor.indice == resultado.ticks_total and v.final
    _tecla(v, pygame.K_HOME)
    assert v.reproductor.indice == 0
    _tecla(v, pygame.K_SPACE)
    assert v.reproductor.reproduciendo
    _tecla(v, pygame.K_SPACE)
    assert not v.reproductor.reproduciendo
    _tecla(v, pygame.K_KP_PLUS)
    assert v.reproductor.velocidad == 15
    _tecla(v, pygame.K_UNKNOWN, unicode="+")  # el + de un teclado en español
    assert v.reproductor.velocidad == 30
    _tecla(v, pygame.K_KP_MINUS)
    _tecla(v, pygame.K_MINUS)
    _tecla(v, pygame.K_UNKNOWN, unicode="-")
    assert v.reproductor.velocidad == 4
    _tecla(v, pygame.K_ESCAPE)
    assert not v.abierta


def test_p4_mantener_una_tecla_la_repite():
    """Revisión H4: con la tecla mantenida, pygame repite la pulsación (sin ``set_repeat`` no la repite)."""
    mundo, fuente, _, _ = _repeticion("default", 0)
    _visor(fuente, mundo)
    assert pygame.key.get_repeat() == (500, 33)


def test_p4_cerrar_la_ventana():
    mundo, fuente, _, _ = _repeticion("default", 0)
    v = _visor(fuente, mundo)
    v.manejar(pygame.event.Event(pygame.QUIT))
    assert not v.abierta
    v.correr()  # sale enseguida y cierra la pantalla
    assert not pygame.display.get_init()


def test_p4_raton_botones_y_barra_de_avance():
    mundo, fuente, resultado, _ = _repeticion("default", 0)
    v = _visor(fuente, mundo)
    _clic(v, v.botones["siguiente"].center)
    _clic(v, v.botones["siguiente"].center)
    assert v.reproductor.indice == 2
    _clic(v, v.botones["anterior"].center)
    assert v.reproductor.indice == 1
    _clic(v, v.botones["fin"].center)
    assert v.final
    _clic(v, v.botones["inicio"].center)
    assert v.reproductor.indice == 0
    _clic(v, v.botones["alternar"].center)
    assert v.reproductor.reproduciendo
    b = v.barra_avance
    _clic(v, b.center)  # pausa y va a la mitad
    assert not v.reproductor.reproduciendo
    assert abs(v.reproductor.indice - resultado.ticks_total / 2) <= 1
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=b.midleft, button=1))
    v.manejar(pygame.event.Event(pygame.MOUSEMOTION, pos=(b.right + 50, b.centery), rel=(0, 0), buttons=(1, 0, 0)))
    assert v.reproductor.indice == resultado.ticks_total  # arrastrar más allá del final se recorta
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=b.midright, button=1))
    v.manejar(pygame.event.Event(pygame.MOUSEMOTION, pos=b.midleft, rel=(0, 0), buttons=(0, 0, 0)))
    assert v.reproductor.indice == resultado.ticks_total  # sin botón apretado, mover no hace nada


@pytest.mark.parametrize("pantalla", [(800, 600), (1024, 768), (1366, 768), (1920, 1080)])
@pytest.mark.parametrize("nombre", ["default", "aleatorio", "puente_doble"])
def test_p4_la_ventana_cabe_en_la_pantalla(pantalla, nombre):
    from aco_gemelo.visor.pygame_visor import RESERVA_ALTO, RESERVA_ANCHO

    mundo, fuente, _, _ = _repeticion(nombre, 0)
    v = _visor(fuente, mundo, tamano_pantalla=pantalla)
    ancho, alto = v.tamano
    assert alto <= pantalla[1] - RESERVA_ALTO and ancho <= pantalla[0] - RESERVA_ANCHO
    assert v.pantalla.get_size() == v.tamano
    # los controles quedan dentro de la ventana, debajo del mundo
    for r in [*v.botones.values(), v.barra_avance]:
        assert r.top >= v.mundo_rect.bottom and r.bottom <= alto and r.left >= 0 and r.right <= ancho


def test_p4_colores_iguales_a_los_del_dibujo_de_matplotlib():
    from aco_gemelo.visor.pygame_visor import COLORES, color_feromona
    from aco_gemelo.visual import visual

    assert COLORES == visual.COLORES
    for v in (0.0, 0.1, 0.25, 0.5, 0.6, 0.75, 1.0):
        esperado = [round(255 * x) for x in visual._FEROMONA(v)[:3]]
        assert all(abs(a - b) <= 1 for a, b in zip(color_feromona(v), esperado)), v
    assert color_feromona(-1) == color_feromona(0) and color_feromona(2) == color_feromona(1)


def test_p4_el_dibujo_muestra_agentes_feromona_y_ruta():
    """Lo que se pinta sale del cuadro: hay feromona donde el cuadro la tiene, y al final la ruta verificada."""
    from aco_gemelo.visor.pygame_visor import BLANCO

    mundo, fuente, resultado, _ = _repeticion("default", 0)
    v = _visor(fuente, mundo)
    v.fin()
    cuadro = v.mostrado
    fero_max = fuente.fero_max
    celdas_con = [(i % mundo.ancho, i // mundo.ancho) for i, f in enumerate(cuadro.feromona) if f / fero_max > 0.3]
    assert celdas_con
    for celda in celdas_con:
        r = v._celda(celda)
        if celda in mundo.obstaculos or celda in (mundo.inicio, mundo.meta) or celda in cuadro.agentes.values():
            continue
        assert v.pantalla.get_at((r.x + 3, r.y + 3))[:3] != BLANCO  # no blanco: tiene verde
    assert v.final and resultado.verificada
    # la ruta verificada se pinta: en el centro de una celda intermedia de la ruta hay verde de agente
    from aco_gemelo.visor.pygame_visor import C

    medio = resultado.ruta_verificada[len(resultado.ruta_verificada) // 2]
    centro = v._centro(medio)
    alrededor = [v.pantalla.get_at((round(centro[0]) + dx, round(centro[1]) + dy))[:3]
                 for dx in range(-4, 5) for dy in range(-4, 5)]
    assert C["agente"] in alrededor or C["verificadora"] in alrededor


# ---------------------------------------------------------------- P-5: casos límite


@pytest.mark.parametrize("en_vivo", [False, True])
def test_p5_limite_1_y_el_ultimo_cuadro(en_vivo):
    datos, config = _ensayo("default", 0, limite=1)
    mundo = crear_mundo(datos, 0)
    if en_vivo:
        fuente = EnsayoEnVivo(mundo, config)
    else:
        fuente = FuenteRepeticion(mundo, Simulacion(crear_mundo(datos, 0), config).correr(), config.n_agentes)
    v = _visor(fuente, mundo)
    assert not v.final
    v.siguiente()
    assert v.final and v.reproductor.indice == 1 and fuente.resultado.motivo == "limite"
    v.siguiente()  # en el último cuadro, ▶| no hace nada
    assert v.reproductor.indice == 1 and len(v.cuadros) == 2
    v.alternar()  # en el último, ▶ vuelve a empezar
    assert v.reproductor.indice == 0 and v.reproductor.reproduciendo
    vistos, tics = [v.mostrado], 0
    ahora = 0
    v.actualizar(ahora)
    while v.reproductor.reproduciendo and tics < 10:  # con tope: un defecto falla, no cuelga
        ahora += v.reproductor.intervalo_ms
        v.actualizar(ahora)
        tics += 1
    assert v.reproductor.indice == 1 and tics == 1


def test_p5_limite_0_en_vivo_abre_cerrado_y_no_reproduce():
    datos, config = _ensayo("default", 0, limite=0)
    vivo = EnsayoEnVivo(crear_mundo(datos, 0), config)
    v = _visor(vivo, vivo.sim.mundo)
    assert v.final and vivo.resultado.motivo == "limite"
    assert v.texto_estado == "cuadro 0 de 0 · en pausa · 8 cuadros/s"
    _tecla(v, pygame.K_SPACE)
    assert not v.reproductor.reproduciendo and not v.actualizar(10_000)
    for tecla in (pygame.K_RIGHT, pygame.K_LEFT, pygame.K_END, pygame.K_HOME):
        _tecla(v, tecla)
        assert v.reproductor.indice == 0
    _clic(v, v.barra_avance.center)
    assert v.reproductor.indice == 0


def test_p5_limite_0_en_repeticion_da_el_error_del_visor_tk(capsys):
    """Como el visor Tk: la repetición necesita al menos un tick (O1 de la ronda 006)."""
    datos, config = _ensayo("default", 0, limite=0)
    resultado = Simulacion(crear_mundo(datos, 0), config).correr()
    with pytest.raises(ValueError, match="su límite es 0"):
        FuenteRepeticion(crear_mundo(datos, 0), resultado, config.n_agentes)


# ---------------------------------------------------------------- P-6: sin efectos sobre lo demás


def test_p6_importar_el_gemelo_y_el_visor_tk_no_carga_pygame():
    codigo = ("import sys; import aco_gemelo, aco_gemelo.__main__, aco_gemelo.visor, aco_gemelo.visor.ventana; "
              "print('pygame' in sys.modules)")
    salida = subprocess.run([sys.executable, "-X", "utf8", "-c", codigo], cwd=GEMELO, capture_output=True,
                            text=True, check=True).stdout.strip()
    assert salida == "False"


@pytest.mark.parametrize("en_vivo", [False, True])
def test_p6_la_orden_visor_pygame_abre_el_visor_pygame(monkeypatch, capsys, en_vivo):
    import aco_gemelo.visor as visor

    abiertos = []
    for nombre in ("abrir", "abrir_en_vivo"):
        monkeypatch.setattr(visor, nombre, lambda *a, **k: pytest.fail("abrió el visor Tk"))
    nombre = "abrir_pygame_en_vivo" if en_vivo else "abrir_pygame"
    monkeypatch.setattr(visor, nombre, lambda *a, **k: abiertos.append((a, k)))
    orden = ["visor", "--config", str(CONFIGS / "default.yaml"), "--semilla", "3", "--pygame"]
    assert main(orden + (["--en-vivo"] if en_vivo else [])) == 0
    argumentos, k = abiertos[0]
    assert "semilla 3" in k["titulo"] and k["titulo"].endswith("· pygame")
    assert ("en vivo" in k["titulo"]) == en_vivo
    datos = cargar(CONFIGS / "default.yaml")
    if en_vivo:
        assert argumentos[1] == replace(config_ensayo(datos, 3), registrar=True)
    else:
        assert argumentos[1] == Simulacion(crear_mundo(datos, 3), replace(config_ensayo(datos, 3),
                                                                          registrar=True)).correr()


def test_p6_en_vivo_con_pygame_tambien_solo_con_el_motor_determinista(monkeypatch, capsys):
    import aco_gemelo.visor as visor

    monkeypatch.setattr(visor, "abrir_pygame_en_vivo", lambda *a, **k: pytest.fail("no debía abrir la ventana"))
    orden = ["visor", "--config", str(CONFIGS / "default.yaml"), "--en-vivo", "--pygame", "--motor", "hilos"]
    assert main(orden) == 2
    assert "--en-vivo usa el motor determinista" in capsys.readouterr().err


# ---------------------------------------------------------------- P-7: el marcador de avance con 0 cuadros (H1 de QA 008)


def test_p7_fraccion_del_reproductor():
    """Índice ÷ último; con un solo cuadro, a la izquierda si vendrán más y a la derecha si no."""
    assert Reproductor(1, completo=False).fraccion == 0.0
    assert Reproductor(1, completo=True).fraccion == 1.0
    r = Reproductor(5)
    assert r.fraccion == 0.0
    r.ir_a(2)
    assert r.fraccion == 0.5
    r.fin()
    assert r.fraccion == 1.0


def _posicion_tk(v):
    """Fracción del deslizador del visor Tk medida en la pantalla, con ``coords()`` (revisión de P-7, H2): la x del
    deslizador entre la de su extremo izquierdo y la del derecho. Los extremos se toman con el tope en 1 y se deja el
    tope como estaba (cambiarlo no llama al comando del deslizador)."""
    d = v.deslizador
    tope = d.cget("to")
    d.configure(to=1)
    izquierda, derecha = d.coords(0)[0], d.coords(1)[0]
    d.configure(to=tope)
    assert derecha > izquierda, "el deslizador no tiene ancho: falta dibujar la ventana"
    return (d.coords()[0] - izquierda) / (derecha - izquierda)


def _posicion_pygame(v):
    """Fracción del marcador del visor pygame, leída de los píxeles: el centro del círculo de color ``borde`` en la fila
    central de la barra de avance."""
    from aco_gemelo.visor.pygame_visor import C

    b = v.barra_avance
    xs = [x for x in range(max(0, b.x - 12), b.right + 12) if v.pantalla.get_at((x, b.centery))[:3] == C["borde"]]
    assert xs, "no se ve el marcador"
    return ((min(xs) + max(xs)) / 2 - b.x) / b.width


IZQUIERDA, DERECHA, PROPORCIONAL = 0.0, 1.0, None


@pytest.mark.parametrize("limite, pasos", [
    # ▶ con 0 cuadros, antes del primer tic, sigue a la izquierda (revisión de P-7, H1); el segundo "alternar" pausa
    (30, [("abrir", IZQUIERDA), ("alternar", IZQUIERDA), ("alternar", IZQUIERDA), ("siguiente", PROPORCIONAL),
          ("anterior", PROPORCIONAL), ("siguiente", PROPORCIONAL), ("siguiente", PROPORCIONAL),
          ("inicio", PROPORCIONAL)]),
    (0, [("abrir", DERECHA), ("alternar", DERECHA), ("siguiente", DERECHA)]),
])
def test_p7_el_marcador_en_vivo_igual_en_los_dos_visores(raiz, limite, pasos):
    """En vivo, con 0 de 0 cuadros y el ensayo sin terminar, el marcador va a la izquierda en los dos visores (también
    con ▶ pulsado antes del primer tic); con límite 0 (el ensayo abre terminado), a la derecha. En los demás estados,
    índice ÷ último (P-7). Tk se mide con ``coords()`` y pygame con píxeles."""
    from aco_gemelo.visor.ventana import Visor

    datos, config = _ensayo("default", 0, limite=limite)
    mundo_tk = crear_mundo(datos, 0)
    tk_v = Visor(raiz, mundo_tk, titulo="prueba", fuente=EnsayoEnVivo(mundo_tk, config), ajustar_a_pantalla=False)
    raiz.attributes("-alpha", 0.0)
    raiz.update()  # una sola vez, en pausa: dispone el deslizador; después ``coords()`` no necesita otro update
    mundo_pg = crear_mundo(datos, 0)
    pg_v = _visor(EnsayoEnVivo(mundo_pg, config), mundo_pg)
    tolerancia = 2 / pg_v.barra_avance.width
    for accion, esperada in pasos:
        if accion != "abrir":
            getattr(tk_v, accion)()
            getattr(pg_v, accion)()
        r = pg_v.reproductor
        assert (r.indice, r.ultimo, r.reproduciendo) == (tk_v.reproductor.indice, tk_v.reproductor.ultimo,
                                                          tk_v.reproductor.reproduciendo), accion
        if esperada is PROPORCIONAL:
            assert r.ultimo > 0, accion
            esperada = r.indice / r.ultimo
        else:
            assert r.ultimo == 0, accion
        assert _posicion_tk(tk_v) == pytest.approx(esperada, abs=tolerancia), accion
        assert _posicion_pygame(pg_v) == pytest.approx(esperada, abs=tolerancia), accion
    if tk_v._temporizador is not None:
        raiz.after_cancel(tk_v._temporizador)
