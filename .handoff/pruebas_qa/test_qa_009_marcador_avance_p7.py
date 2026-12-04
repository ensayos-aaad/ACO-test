"""Pruebas de QA (ronda 009): criterio P-7 — marcador de avance con 0 cuadros en Tk y pygame.

Complementan `gemelo/tests/test_pygame.py` (que prueba `default.yaml` con semilla 0 y límites 30 y 0) cubriendo:
- Regla `Reproductor.fraccion` en transiciones (reproduciendo antes del primer tic, `crecer(1, completo=True)`,
  recortes con `ir_a`, y crecimiento progresivo 1 -> 2 -> 3 -> 5 cuadros).
- Paridad Tk (`coords()`) vs pygame (píxeles en `Surface`) en otras configuraciones y semillas
  (`aleatorio.yaml`, `puente_doble.yaml`, `default.yaml` sin madre, y escenario `abortado`).
- Límite 0 en vivo tras todos los controles (`▶`, `▶|`, `⏭`, `◀`, `⏮`), en ambos visores.
- Límite 1 en vivo: transición completa 0/0 (izquierda) -> ▶ (izquierda) -> ▶| 1/1 terminado (derecha) -> ◀ 0/1
  (izquierda) -> ⏭ -> ▶ reinicia a 0/1 (izquierda).
- Tk con un solo cuadro (`to == 1`): clic en canal y arrastre real del pulgar (`event_generate`) en pausa, durante ▶
  y con límite 0: dispara `_deslizador_movido`, no calcula ticks, pausa si reproducía y vuelve a su extremo.
- pygame con un solo cuadro: clic y arrastre sobre `barra_avance` en pausa, durante ▶ y con límite 0.
- Crecimiento de 1 a 2 y 3 cuadros vía `_tic()` (temporizador) y modo repetición (`default`, `aleatorio`, `limite=1`).
"""

from __future__ import annotations

import random
import tkinter as tk
from dataclasses import replace
from pathlib import Path

import pytest

pygame = pytest.importorskip("pygame")

from aco_gemelo.agente import Estado  # noqa: E402
from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.madre import ConfigMadre, Modo  # noqa: E402
from aco_gemelo.motor import ConfigEnsayo, Simulacion  # noqa: E402
from aco_gemelo.mundo import mundo_l  # noqa: E402
from aco_gemelo.visor.fuentes import EnsayoEnVivo, FuenteRepeticion  # noqa: E402
from aco_gemelo.visor.reproductor import Reproductor  # noqa: E402

GEMELO = Path(__file__).resolve().parents[2] / "gemelo"
CONFIG_DEFAULT = GEMELO / "configs" / "default.yaml"
CONFIG_ALEATORIO = GEMELO / "configs" / "aleatorio.yaml"
CONFIG_PUENTE = GEMELO / "configs" / "puente_doble.yaml"


@pytest.fixture(autouse=True)
def sdl_dummy(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    yield
    pygame.display.quit()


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


def _posicion_tk(v) -> float:
    d = v.deslizador
    tope = d.cget("to")
    d.configure(to=1)
    izquierda, derecha = d.coords(0)[0], d.coords(1)[0]
    d.configure(to=tope)
    assert derecha > izquierda, "el deslizador no se dispuso en pantalla"
    return (d.coords()[0] - izquierda) / (derecha - izquierda)


def _posicion_pygame(v) -> float:
    from aco_gemelo.visor.pygame_visor import C

    b = v.barra_avance
    xs = [x for x in range(max(0, b.x - 12), b.right + 12) if v.pantalla.get_at((x, b.centery))[:3] == C["borde"]]
    assert xs, "no se ve el marcador de avance en pygame"
    return ((min(xs) + max(xs)) / 2 - b.x) / b.width


def _preparar_tk(raiz, mundo, fuente):
    from aco_gemelo.visor.ventana import Visor

    v = Visor(raiz, mundo, titulo="qa009", fuente=fuente, ajustar_a_pantalla=False)
    raiz.attributes("-alpha", 0.0)
    raiz.update()
    return v


def _cancelar_temp(raiz, v) -> None:
    if v._temporizador is not None:
        raiz.after_cancel(v._temporizador)
        v._temporizador = None


def _inyectar_abortado(sim: Simulacion, tick_fallo: int) -> None:
    agente, original = sim.agentes[0], sim.agentes[0].paso

    def paso(t: int):
        if t >= tick_fallo:
            agente.estado = Estado.FALLIDA
        return original(t)

    agente.paso = paso


def _armar_en_vivo(caso: str):
    if caso == "aleatorio_s2":
        datos = cargar(CONFIG_ALEATORIO)
        cfg = replace(config_ensayo(datos, 2), limite=20, registrar=True)
        mundo = crear_mundo(datos, 2)
        return mundo, EnsayoEnVivo(mundo, cfg)
    if caso == "puente_s1":
        datos = cargar(CONFIG_PUENTE)
        cfg = replace(config_ensayo(datos, 1), limite=20, registrar=True)
        mundo = crear_mundo(datos, 1)
        return mundo, EnsayoEnVivo(mundo, cfg)
    if caso == "default_sin_madre_s7":
        datos = cargar(CONFIG_DEFAULT)
        cfg = config_ensayo(datos, 7)
        cfg = replace(cfg, limite=20, registrar=True, madre=replace(cfg.madre, modo=Modo.AUSENTE))
        mundo = crear_mundo(datos, 7)
        return mundo, EnsayoEnVivo(mundo, cfg)
    if caso == "abortado":
        mundo = mundo_l(random.Random(0), tau0=0.0, tau_max=1.0, unidad_deposito=1 / 255)
        cfg = ConfigEnsayo(semilla=0, n_agentes=1, rho=0.0, registrar=True, madre=ConfigMadre(modo=Modo.PISTA_DE_BAILE))
        fuente = EnsayoEnVivo(mundo, cfg)
        _inyectar_abortado(fuente.sim, tick_fallo=2)
        return mundo, fuente
    raise AssertionError(caso)


# ---------------------------------------------------------------- 1. Regla Reproductor.fraccion


def test_qa_009_reproductor_fraccion_transiciones_y_crecer():
    r = Reproductor(1, completo=False)
    assert r.fraccion == 0.0
    r.alternar()
    assert r.reproduciendo and r.fraccion == 0.0
    for op in (r.siguiente, r.anterior, r.inicio, r.fin, lambda: r.ir_a(9), lambda: r.ir_a(-3)):
        op()
        assert r.indice == 0 and r.fraccion == 0.0
    # Cerrar sin agregar cuadros pasa fraccion a 1.0 y detiene reproducción
    r.crecer(1, completo=True)
    assert r.completo and not r.reproduciendo and r.fraccion == 1.0
    r.alternar()
    assert not r.reproduciendo and r.fraccion == 1.0

    # Crecimiento progresivo 1 -> 2 -> 3 -> 5 cuadros
    r2 = Reproductor(1, completo=False)
    assert r2.fraccion == 0.0
    r2.crecer(2, completo=False)
    assert r2.fraccion == 0.0  # indice 0 / ultimo 1
    r2.siguiente()
    assert r2.fraccion == 1.0  # indice 1 / ultimo 1
    r2.crecer(3, completo=False)
    assert r2.fraccion == pytest.approx(0.5)  # indice 1 / ultimo 2
    r2.crecer(5, completo=True)
    assert r2.fraccion == pytest.approx(0.25)  # indice 1 / ultimo 4
    r2.ir_a(3)
    assert r2.fraccion == pytest.approx(0.75)
    r2.fin()
    assert r2.fraccion == 1.0


# ---------------------------------------------------------------- 2. Paridad en otras configs y semillas


@pytest.mark.parametrize("caso", ["aleatorio_s2", "puente_s1", "default_sin_madre_s7", "abortado"])
def test_qa_009_tk_y_pygame_paridad_marcador_varias_configs_y_semillas(raiz, caso):
    from aco_gemelo.visor.pygame_visor import VisorPygame

    mundo_tk, fuente_tk = _armar_en_vivo(caso)
    mundo_pg, fuente_pg = _armar_en_vivo(caso)
    tk_v = _preparar_tk(raiz, mundo_tk, fuente_tk)
    pg_v = VisorPygame(mundo_pg, fuente_pg, titulo="qa009")
    tol = 2 / pg_v.barra_avance.width

    try:
        # Al abrir 0/0 sin terminar -> izquierda
        assert tk_v.reproductor.ultimo == 0 and not fuente_tk.terminado
        assert _posicion_tk(tk_v) == pytest.approx(0.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(0.0, abs=tol)

        # ▶ antes del primer tic -> sigue a la izquierda
        tk_v.alternar()
        pg_v.alternar()
        assert tk_v.reproductor.reproduciendo and pg_v.reproductor.reproduciendo
        assert _posicion_tk(tk_v) == pytest.approx(0.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(0.0, abs=tol)

        # Pausar y recorrer crecimiento 1 -> 2 -> 3 cuadros y navegación
        tk_v.alternar()
        pg_v.alternar()
        for accion in ("siguiente", "anterior", "siguiente", "siguiente", "anterior", "inicio", "fin"):
            getattr(tk_v, accion)()
            getattr(pg_v, accion)()
            r = pg_v.reproductor
            assert (r.indice, r.ultimo, r.reproduciendo) == (
                tk_v.reproductor.indice,
                tk_v.reproductor.ultimo,
                tk_v.reproductor.reproduciendo,
            ), f"{caso}:{accion}"
            assert r.ultimo > 0
            esperada = r.indice / r.ultimo
            assert _posicion_tk(tk_v) == pytest.approx(esperada, abs=tol), f"{caso}:{accion}"
            assert _posicion_pygame(pg_v) == pytest.approx(esperada, abs=tol), f"{caso}:{accion}"
    finally:
        _cancelar_temp(raiz, tk_v)
        pg_v.cerrar()


# ---------------------------------------------------------------- 3. Límite 0 en vivo con todos los controles


@pytest.mark.parametrize("cfg_path, semilla", [(CONFIG_DEFAULT, 0), (CONFIG_ALEATORIO, 2)])
def test_qa_009_limite_0_en_vivo_todos_los_controles_en_ambos_visores(raiz, cfg_path, semilla):
    from aco_gemelo.visor.pygame_visor import VisorPygame

    datos = cargar(cfg_path)
    cfg = replace(config_ensayo(datos, semilla), limite=0, registrar=True)
    m_tk, m_pg = crear_mundo(datos, semilla), crear_mundo(datos, semilla)
    f_tk, f_pg = EnsayoEnVivo(m_tk, cfg), EnsayoEnVivo(m_pg, cfg)
    tk_v = _preparar_tk(raiz, m_tk, f_tk)
    pg_v = VisorPygame(m_pg, f_pg, titulo="qa009-lim0")
    tol = 2 / pg_v.barra_avance.width

    try:
        for accion in ("abrir", "alternar", "siguiente", "fin", "anterior", "inicio"):
            if accion != "abrir":
                getattr(tk_v, accion)()
                getattr(pg_v, accion)()
            assert tk_v.reproductor.ultimo == 0 and pg_v.reproductor.ultimo == 0
            assert not tk_v.reproductor.reproduciendo and not pg_v.reproductor.reproduciendo
            assert f_tk.sim.tick == 0 and f_pg.sim.tick == 0
            assert len(tk_v.cuadros) == 1 and len(pg_v.cuadros) == 1
            assert _posicion_tk(tk_v) == pytest.approx(1.0, abs=tol), accion
            assert _posicion_pygame(pg_v) == pytest.approx(1.0, abs=tol), accion
    finally:
        _cancelar_temp(raiz, tk_v)
        pg_v.cerrar()


# ---------------------------------------------------------------- 4. Límite 1 en vivo


def test_qa_009_limite_1_en_vivo_transicion_completa_en_ambos_visores(raiz):
    from aco_gemelo.visor.pygame_visor import VisorPygame

    datos = cargar(CONFIG_DEFAULT)
    cfg = replace(config_ensayo(datos, 0), limite=1, registrar=True)
    m_tk, m_pg = crear_mundo(datos, 0), crear_mundo(datos, 0)
    f_tk, f_pg = EnsayoEnVivo(m_tk, cfg), EnsayoEnVivo(m_pg, cfg)
    tk_v = _preparar_tk(raiz, m_tk, f_tk)
    pg_v = VisorPygame(m_pg, f_pg, titulo="qa009-lim1")
    tol = 2 / pg_v.barra_avance.width

    try:
        # 0/0 sin terminar -> izquierda
        assert not f_tk.terminado and not f_pg.terminado
        assert _posicion_tk(tk_v) == pytest.approx(0.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(0.0, abs=tol)

        # ▶ antes del tic -> izquierda
        tk_v.alternar()
        pg_v.alternar()
        assert tk_v.reproductor.reproduciendo and pg_v.reproductor.reproduciendo
        assert _posicion_tk(tk_v) == pytest.approx(0.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(0.0, abs=tol)

        # Pausar y ▶| -> llega a 1/1 terminado -> derecha
        tk_v.alternar()
        pg_v.alternar()
        tk_v.siguiente()
        pg_v.siguiente()
        assert f_tk.terminado and f_pg.terminado
        assert (tk_v.reproductor.indice, tk_v.reproductor.ultimo) == (1, 1)
        assert (pg_v.reproductor.indice, pg_v.reproductor.ultimo) == (1, 1)
        assert _posicion_tk(tk_v) == pytest.approx(1.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(1.0, abs=tol)

        # ◀ -> 0/1 terminado -> izquierda
        tk_v.anterior()
        pg_v.anterior()
        assert _posicion_tk(tk_v) == pytest.approx(0.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(0.0, abs=tol)

        # ⏭ -> 1/1 -> derecha; luego ▶ reinicia a 0/1 y reproduce -> izquierda
        tk_v.fin()
        pg_v.fin()
        assert _posicion_tk(tk_v) == pytest.approx(1.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(1.0, abs=tol)
        tk_v.alternar()
        pg_v.alternar()
        assert tk_v.reproductor.reproduciendo and pg_v.reproductor.reproduciendo
        assert tk_v.reproductor.indice == 0 and pg_v.reproductor.indice == 0
        assert _posicion_tk(tk_v) == pytest.approx(0.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(0.0, abs=tol)
    finally:
        _cancelar_temp(raiz, tk_v)
        pg_v.cerrar()


# ---------------------------------------------------------------- 5. Tk con un solo cuadro: clic y arrastre


@pytest.mark.parametrize("limite, esperada", [(30, 0.0), (0, 1.0)])
def test_qa_009_tk_un_solo_cuadro_clic_y_arrastre_no_calcula_ni_salta(raiz, limite, esperada):
    datos = cargar(CONFIG_DEFAULT)
    cfg = replace(config_ensayo(datos, 0), limite=limite, registrar=True)
    mundo = crear_mundo(datos, 0)
    fuente = EnsayoEnVivo(mundo, cfg)
    v = _preparar_tk(raiz, mundo, fuente)
    tol = 0.02

    llamadas: list[str] = []
    orig = v._deslizador_movido

    def espiar(valor: str) -> None:
        if not v._moviendo_deslizador:
            llamadas.append(valor)
        orig(valor)

    v.deslizador.configure(command=espiar)
    d = v.deslizador
    w, h = d.winfo_width(), d.winfo_height()
    tick_inicial = fuente.sim.tick

    try:
        assert d.cget("to") == 1
        assert _posicion_tk(v) == pytest.approx(esperada, abs=tol)

        # Clic en el lado opuesto del canal y en el centro
        x_opuesto = int(w * (0.9 if esperada == 0.0 else 0.1))
        for x in (x_opuesto, int(w * 0.5)):
            llamadas.clear()
            d.event_generate("<ButtonPress-1>", x=x, y=h // 2)
            d.event_generate("<ButtonRelease-1>", x=x, y=h // 2)
            raiz.update()
            assert len(llamadas) >= 1, "el clic debía llegar a _deslizador_movido"
            assert fuente.sim.tick == tick_inicial and len(v.cuadros) == 1
            assert v.reproductor.indice == 0
            assert float(d.get()) == pytest.approx(esperada, abs=1e-6)
            assert _posicion_tk(v) == pytest.approx(esperada, abs=tol)

        # Arrastre del pulgar hacia el extremo opuesto
        x_ini, y_ini = d.coords()
        x_fin = int(w * (0.95 if esperada == 0.0 else 0.05))
        llamadas.clear()
        d.event_generate("<ButtonPress-1>", x=x_ini, y=y_ini)
        for k in range(1, 9):
            xk = round(x_ini + (x_fin - x_ini) * k / 8)
            d.event_generate("<B1-Motion>", x=xk, y=y_ini, state=0x0100)
        d.event_generate("<ButtonRelease-1>", x=x_fin, y=y_ini)
        raiz.update()
        assert len(llamadas) >= 1, "el arrastre debía llegar a _deslizador_movido"
        assert fuente.sim.tick == tick_inicial and len(v.cuadros) == 1
        assert v.reproductor.indice == 0
        assert float(d.get()) == pytest.approx(esperada, abs=1e-6)
        assert _posicion_tk(v) == pytest.approx(esperada, abs=tol)

        # Si el ensayo no terminó: con ▶ activo, clic/arrastre pausa, cancela temporizador, no calcula y vuelve
        if limite > 0:
            v.reproductor.fijar_velocidad(1)
            v.alternar()
            assert v.reproductor.reproduciendo and v._temporizador is not None
            llamadas.clear()
            d.event_generate("<ButtonPress-1>", x=x_opuesto, y=h // 2)
            d.event_generate("<ButtonRelease-1>", x=x_opuesto, y=h // 2)
            raiz.update()
            assert len(llamadas) >= 1
            assert not v.reproductor.reproduciendo and v._temporizador is None
            assert fuente.sim.tick == tick_inicial and len(v.cuadros) == 1
            assert _posicion_tk(v) == pytest.approx(0.0, abs=tol)
    finally:
        _cancelar_temp(raiz, v)


# ---------------------------------------------------------------- 6. pygame con un solo cuadro: clic y arrastre


@pytest.mark.parametrize("limite, esperada", [(30, 0.0), (0, 1.0)])
def test_qa_009_pygame_un_solo_cuadro_clic_y_arrastre_no_calcula_ni_salta(limite, esperada):
    from aco_gemelo.visor.pygame_visor import VisorPygame

    datos = cargar(CONFIG_DEFAULT)
    cfg = replace(config_ensayo(datos, 0), limite=limite, registrar=True)
    mundo = crear_mundo(datos, 0)
    fuente = EnsayoEnVivo(mundo, cfg)
    v = VisorPygame(mundo, fuente, titulo="qa009-pg-drag")
    tol = 2 / v.barra_avance.width
    b = v.barra_avance
    tick_inicial = fuente.sim.tick

    try:
        if limite > 0:
            v.alternar()
            assert v.reproductor.reproduciendo
        x0 = b.x + int(b.width * (0.1 if esperada == 0.0 else 0.9))
        x1 = b.x + int(b.width * (0.9 if esperada == 0.0 else 0.1))
        v.manejar(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(x0, b.centery), button=1))
        for k in range(1, 6):
            xk = round(x0 + (x1 - x0) * k / 5)
            v.manejar(pygame.event.Event(pygame.MOUSEMOTION, pos=(xk, b.centery)))
        v.manejar(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(x1, b.centery), button=1))

        assert not v.reproductor.reproduciendo and not v._arrastrando
        assert fuente.sim.tick == tick_inicial and len(v.cuadros) == 1
        assert v.reproductor.indice == 0
        assert _posicion_pygame(v) == pytest.approx(esperada, abs=tol)
    finally:
        v.cerrar()


# ---------------------------------------------------------------- 7. Crecimiento 1 -> 2 -> 3 por tic y repetición


def test_qa_009_crecer_de_1_a_2_cuadros_por_tic_y_repeticion_en_ambos_visores(raiz):
    from aco_gemelo.visor.pygame_visor import VisorPygame

    datos = cargar(CONFIG_DEFAULT)
    cfg = replace(config_ensayo(datos, 0), limite=15, registrar=True)
    m_tk, m_pg = crear_mundo(datos, 0), crear_mundo(datos, 0)
    tk_v = _preparar_tk(raiz, m_tk, EnsayoEnVivo(m_tk, cfg))
    pg_v = VisorPygame(m_pg, EnsayoEnVivo(m_pg, cfg), titulo="qa009-tic")
    tol = 2 / pg_v.barra_avance.width

    try:
        # En vivo: ▶ y avance cuadro a cuadro por _tic()
        tk_v.alternar()
        pg_v.alternar()
        _cancelar_temp(raiz, tk_v)  # controlamos los tics manualmente
        assert _posicion_tk(tk_v) == pytest.approx(0.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(0.0, abs=tol)

        # Tic 1: crece de 1 a 2 cuadros (ultimo=1, indice=1) -> 1.0
        tk_v._tic()
        _cancelar_temp(raiz, tk_v)
        assert pg_v._tic()
        pg_v.dibujar()
        assert (tk_v.reproductor.indice, tk_v.reproductor.ultimo) == (1, 1)
        assert (pg_v.reproductor.indice, pg_v.reproductor.ultimo) == (1, 1)
        assert _posicion_tk(tk_v) == pytest.approx(1.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(1.0, abs=tol)

        # Tic 2: crece de 2 a 3 cuadros (ultimo=2, indice=2) -> 1.0; volver a 1/2 -> 0.5
        tk_v._tic()
        _cancelar_temp(raiz, tk_v)
        assert pg_v._tic()
        pg_v.dibujar()
        assert (tk_v.reproductor.indice, tk_v.reproductor.ultimo) == (2, 2)
        assert _posicion_tk(tk_v) == pytest.approx(1.0, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(1.0, abs=tol)

        tk_v.anterior()
        pg_v.anterior()
        assert _posicion_tk(tk_v) == pytest.approx(0.5, abs=tol)
        assert _posicion_pygame(pg_v) == pytest.approx(0.5, abs=tol)
    finally:
        _cancelar_temp(raiz, tk_v)
        pg_v.cerrar()


@pytest.mark.parametrize(
    "cfg_path, semilla, limite",
    [(CONFIG_DEFAULT, 0, None), (CONFIG_ALEATORIO, 2, 20), (CONFIG_DEFAULT, 0, 1)],
)
def test_qa_009_repeticion_posicion_indice_entre_ultimo_en_ambos_visores(raiz, cfg_path, semilla, limite):
    from aco_gemelo.visor.pygame_visor import VisorPygame

    datos = cargar(cfg_path)
    cfg = replace(config_ensayo(datos, semilla), registrar=True)
    if limite is not None:
        cfg = replace(cfg, limite=limite)
    res = Simulacion(crear_mundo(datos, semilla), cfg).correr("determinista")

    m_tk, m_pg = crear_mundo(datos, semilla), crear_mundo(datos, semilla)
    tk_v = _preparar_tk(raiz, m_tk, FuenteRepeticion(m_tk, res, cfg.n_agentes))
    pg_v = VisorPygame(m_pg, FuenteRepeticion(m_pg, res, cfg.n_agentes), titulo="qa009-rep")
    tol = 2 / pg_v.barra_avance.width

    try:
        ultimo = pg_v.reproductor.ultimo
        assert ultimo >= 1
        indices = sorted({0, ultimo // 4, ultimo // 2, (3 * ultimo) // 4, max(0, ultimo - 1), ultimo})
        for idx in indices:
            tk_v.reproductor.ir_a(idx)
            tk_v.mostrar()
            pg_v.ir_a(idx)
            esperada = idx / ultimo
            assert _posicion_tk(tk_v) == pytest.approx(esperada, abs=tol), f"idx={idx}/{ultimo}"
            assert _posicion_pygame(pg_v) == pytest.approx(esperada, abs=tol), f"idx={idx}/{ultimo}"
    finally:
        _cancelar_temp(raiz, tk_v)
        pg_v.cerrar()
