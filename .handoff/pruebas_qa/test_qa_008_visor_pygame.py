"""Pruebas de QA (ronda 008): visor pygame (F3 de la decisión K, criterios P-1 a P-6).

Complementan `gemelo/tests/test_pygame.py` cubriendo:
- Paridad cuadro a cuadro entre el visor Tk (`Visor`) y `VisorPygame` en repetición y en vivo
  (`default` verificada, `aleatorio` verificadora_fallo, `puente_doble` y `abortado`), comparando
  el `Cuadro` mostrado, `texto_estado`, el rótulo del cuadro, la ruta verificada y el `Resultado`.
- Navegación en vivo con lookahead (`◀`, `⏮`, clic/arrastre de barra de avance más allá del borde
  y vuelta adelante): no calcula ticks de más ni de menos (`len(cuadros)` y `sim.tick`).
- Teclado en vivo (incluidos `"+"` y `"-"` por carácter como teclado en español, `set_repeat`,
  `Esc` y reinicio con espacio en el último cuadro) y ratón (5 botones, arrastre en vivo e
  ignorancia de clic derecho/rueda).
- Casos límite (`limite=0`, `limite=1`, desaparición de la ruta verificada al retroceder desde el
  último cuadro).
- CLI `--pygame` (errores con código 2, incluido `limite=0` en repetición igual que Tk) y
  aislamiento de dependencias (abrir `VisorPygame` en vivo no carga `matplotlib`, `tkinter`,
  `statsmodels`, `pandas` ni `scipy`).
"""

from __future__ import annotations

import random
import subprocess
import sys
import tkinter as tk
from dataclasses import replace
from pathlib import Path

import pytest

pygame = pytest.importorskip("pygame")

from aco_gemelo.agente import Estado  # noqa: E402
from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.cuadros import texto_cuadro  # noqa: E402
from aco_gemelo.madre import ConfigMadre, Modo  # noqa: E402
from aco_gemelo.motor import ConfigEnsayo, Simulacion  # noqa: E402
from aco_gemelo.mundo import mundo_l  # noqa: E402
from aco_gemelo.visor.fuentes import EnsayoEnVivo, FuenteRepeticion  # noqa: E402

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


def _tecla(v, key, unicode=""):
    v.manejar(pygame.event.Event(pygame.KEYDOWN, key=key, unicode=unicode, mod=0, scancode=0))


def _clic(v, pos, button=1):
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=button))
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=button))


def _inyectar_abortado(sim: Simulacion, tick_fallo: int) -> None:
    agente, original = sim.agentes[0], sim.agentes[0].paso

    def paso(t: int):
        if t >= tick_fallo:
            agente.estado = Estado.FALLIDA
        return original(t)

    agente.paso = paso


def _armar_caso(caso: str, en_vivo: bool):
    if caso == "default_verificada":
        datos = cargar(CONFIG_DEFAULT)
        datos["agente"]["viajes"] = 1
        mundo = crear_mundo(datos, 3)
        cfg = replace(config_ensayo(datos, 3), registrar=True)
        if en_vivo:
            return mundo, EnsayoEnVivo(mundo, cfg)
        res = Simulacion(crear_mundo(datos, 3), cfg).correr("determinista")
        return mundo, FuenteRepeticion(mundo, res, cfg.n_agentes)
    if caso == "aleatorio_verificadora_fallo":
        datos = cargar(CONFIG_ALEATORIO)
        mundo = crear_mundo(datos, 3)
        cfg = replace(config_ensayo(datos, 3), registrar=True)
        if en_vivo:
            return mundo, EnsayoEnVivo(mundo, cfg)
        res = Simulacion(crear_mundo(datos, 3), cfg).correr("determinista")
        return mundo, FuenteRepeticion(mundo, res, cfg.n_agentes)
    if caso == "puente_doble":
        datos = cargar(CONFIG_PUENTE)
        datos["ensayo"]["limite"] = 25
        mundo = crear_mundo(datos, 1)
        cfg = replace(config_ensayo(datos, 1), registrar=True)
        if en_vivo:
            return mundo, EnsayoEnVivo(mundo, cfg)
        res = Simulacion(crear_mundo(datos, 1), cfg).correr("determinista")
        return mundo, FuenteRepeticion(mundo, res, cfg.n_agentes)
    if caso == "abortado":
        mundo = mundo_l(random.Random(0), tau0=0.0, tau_max=1.0, unidad_deposito=1 / 255)
        cfg = ConfigEnsayo(
            semilla=0, n_agentes=1, rho=0.0, registrar=True, madre=ConfigMadre(modo=Modo.PISTA_DE_BAILE)
        )
        if en_vivo:
            fuente = EnsayoEnVivo(mundo, cfg)
            _inyectar_abortado(fuente.sim, tick_fallo=2)
            return mundo, fuente
        sim = Simulacion(mundo_l(random.Random(0), tau0=0.0, tau_max=1.0, unidad_deposito=1 / 255), cfg)
        _inyectar_abortado(sim, tick_fallo=2)
        res = sim.correr("determinista")
        return mundo, FuenteRepeticion(mundo, res, cfg.n_agentes)
    raise AssertionError(caso)


# ---------------------------------------------------------------- 1. Paridad Tk vs pygame


@pytest.mark.parametrize("en_vivo", [False, True])
@pytest.mark.parametrize("caso", ["default_verificada", "aleatorio_verificadora_fallo", "puente_doble", "abortado"])
def test_qa_008_tk_vs_pygame_cuadro_a_cuadro_repeticion_y_en_vivo(raiz, caso, en_vivo):
    """P-1 y P-2: Tk y pygame con la misma configuración y semilla coinciden cuadro a cuadro en repetición y en vivo."""
    from aco_gemelo.visor.pygame_visor import VisorPygame
    from aco_gemelo.visor.ventana import Visor

    mundo_tk, fuente_tk = _armar_caso(caso, en_vivo)
    mundo_pg, fuente_pg = _armar_caso(caso, en_vivo)

    tk_v = Visor(raiz, mundo_tk, titulo="tk", fuente=fuente_tk, ajustar_a_pantalla=False)
    pg_v = VisorPygame(mundo_pg, fuente_pg, titulo="pg")

    def _comparar_estado():
        assert pg_v.reproductor.indice == tk_v.reproductor.indice
        assert pg_v.mostrado == tk_v.cuadros[tk_v.reproductor.indice]
        assert pg_v.reproductor.reproduciendo == tk_v.reproductor.reproduciendo
        assert pg_v.texto_estado == tk_v.estado.cget("text")
        rotulo_pg = texto_cuadro(pg_v.fuente.resultado, pg_v.mostrado, pg_v.final)
        assert rotulo_pg == tk_v.ejes.get_title()

    _comparar_estado()

    # Avanzar varios pasos, retroceder, saltar al final, retroceder 1 y volver al final
    secuencia = ["siguiente", "siguiente", "siguiente", "anterior", "inicio", "siguiente", "fin", "anterior", "siguiente"]
    for accion in secuencia:
        getattr(tk_v, accion)()
        getattr(pg_v, accion)()
        _comparar_estado()

    # Al final, todos los cuadros acumulados y el resultado coinciden exactamente
    assert pg_v.final and tk_v.fuente.terminado
    assert pg_v.cuadros == tk_v.cuadros
    assert pg_v.fuente.resultado == tk_v.resultado
    if tk_v._temporizador is not None:
        raiz.after_cancel(tk_v._temporizador)


# ---------------------------------------------------------------- 2. Navegación en vivo sin calcular de más ni de menos


def test_qa_008_en_vivo_navegacion_y_barra_no_calculan_de_mas_ni_de_menos():
    """En vivo con lookahead (`limite=5`), retroceder y arrastrar la barra no calculan ticks de más ni de menos."""
    from aco_gemelo.visor.pygame_visor import VisorPygame

    datos = cargar(CONFIG_DEFAULT)
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), limite=5, registrar=True)
    fuente = EnsayoEnVivo(mundo, cfg)
    v = VisorPygame(mundo, fuente, "qa008-nav")

    assert len(v.cuadros) == 1 and fuente.sim.tick == 1 and not v.final

    _clic(v, v.botones["siguiente"].center)
    _clic(v, v.botones["siguiente"].center)
    assert v.reproductor.indice == 2 and len(v.cuadros) == 3 and fuente.sim.tick == 3

    # Retroceder por botones y barra de avance (incluyendo más allá del borde derecho)
    _clic(v, v.botones["anterior"].center)
    assert v.reproductor.indice == 1 and len(v.cuadros) == 3 and fuente.sim.tick == 3
    _clic(v, v.botones["inicio"].center)
    assert v.reproductor.indice == 0 and len(v.cuadros) == 3 and fuente.sim.tick == 3

    b = v.barra_avance
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=b.midleft, button=1))
    v.manejar(pygame.event.Event(pygame.MOUSEMOTION, pos=(b.right + 80, b.centery), rel=(0, 0), buttons=(1, 0, 0)))
    assert v.reproductor.indice == 2 and len(v.cuadros) == 3 and fuente.sim.tick == 3
    v.manejar(pygame.event.Event(pygame.MOUSEMOTION, pos=b.midleft, rel=(0, 0), buttons=(1, 0, 0)))
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=b.midleft, button=1))
    assert v.reproductor.indice == 0 and len(v.cuadros) == 3 and fuente.sim.tick == 3 and not v._arrastrando

    # Volver adelante por lo ya calculado: tampoco calcula
    _clic(v, v.botones["siguiente"].center)
    _clic(v, v.botones["siguiente"].center)
    assert v.reproductor.indice == 2 and len(v.cuadros) == 3 and fuente.sim.tick == 3

    # Exactamente 3 pulsaciones más cierran en cuadro 5 sin paso extra
    for paso in (3, 4):
        _clic(v, v.botones["siguiente"].center)
        assert v.reproductor.indice == paso and not v.final
    _clic(v, v.botones["siguiente"].center)
    assert v.reproductor.indice == 5 and len(v.cuadros) == 6 and fuente.sim.tick == 5 and v.final
    assert fuente.resultado.motivo == "limite"


# ---------------------------------------------------------------- 3. Teclado y ratón en vivo


def test_qa_008_teclado_espanol_y_todos_los_atajos_en_vivo():
    """P-4: todos los atajos en vivo, incluido `+` y `-` por carácter (teclado español), `set_repeat` y `Esc`."""
    from aco_gemelo.visor.pygame_visor import VisorPygame

    datos = cargar(CONFIG_DEFAULT)
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), limite=8, registrar=True)
    v = VisorPygame(mundo, EnsayoEnVivo(mundo, cfg), "qa008-teclado")

    assert pygame.key.get_repeat() == (500, 33)

    _tecla(v, pygame.K_RIGHT)
    _tecla(v, pygame.K_RIGHT)
    assert v.reproductor.indice == 2 and len(v.cuadros) == 3
    _tecla(v, pygame.K_LEFT)
    assert v.reproductor.indice == 1 and len(v.cuadros) == 3
    _tecla(v, pygame.K_HOME)
    assert v.reproductor.indice == 0 and len(v.cuadros) == 3

    # Velocidad: +, KP_PLUS, carácter '+' con tecla distinta (teclado español/US), -, KP_MINUS, carácter '-'
    assert v.reproductor.velocidad == 8
    _tecla(v, pygame.K_RIGHTBRACKET, unicode="+")
    assert v.reproductor.velocidad == 15
    _tecla(v, pygame.K_PLUS, unicode="+")
    assert v.reproductor.velocidad == 30
    _tecla(v, pygame.K_SLASH, unicode="-")
    assert v.reproductor.velocidad == 15
    _tecla(v, pygame.K_KP_MINUS)
    assert v.reproductor.velocidad == 8
    _tecla(v, pygame.K_KP_PLUS)
    assert v.reproductor.velocidad == 15

    # Reproducir y saltar al final con Fin (pausa y cierra)
    _tecla(v, pygame.K_SPACE)
    assert v.reproductor.reproduciendo
    _tecla(v, pygame.K_END)
    assert v.final and v.reproductor.indice == 8 and not v.reproductor.reproduciendo

    # Espacio en el final vuelve a empezar desde 0
    _tecla(v, pygame.K_SPACE)
    assert v.reproductor.indice == 0 and v.reproductor.reproduciendo
    _tecla(v, pygame.K_SPACE)
    assert not v.reproductor.reproduciendo

    # Esc cierra
    _tecla(v, pygame.K_ESCAPE)
    assert not v.abierta


def test_qa_008_raton_botones_arrastre_en_vivo_y_botones_ignorados():
    """Clic derecho/rueda se ignoran; arrastrar la barra mientras reproduce en vivo pausa y salta sin calcular."""
    from aco_gemelo.visor.pygame_visor import VisorPygame

    datos = cargar(CONFIG_DEFAULT)
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), limite=12, registrar=True)
    v = VisorPygame(mundo, EnsayoEnVivo(mundo, cfg), "qa008-raton")

    # Botón derecho (3) y rueda (4) sobre botón siguiente y barra no hacen nada
    _clic(v, v.botones["siguiente"].center, button=3)
    _clic(v, v.botones["siguiente"].center, button=4)
    _clic(v, v.barra_avance.center, button=3)
    assert v.reproductor.indice == 0 and len(v.cuadros) == 1

    # Avanzar 6 ticks, empezar a reproducir y arrastrar la barra a la mitad
    for _ in range(6):
        _clic(v, v.botones["siguiente"].center)
    _clic(v, v.botones["inicio"].center)
    _clic(v, v.botones["alternar"].center)
    assert v.reproductor.reproduciendo

    b = v.barra_avance
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=b.center, button=1))
    assert not v.reproductor.reproduciendo and v._arrastrando and v.reproductor.indice == 3
    v.manejar(pygame.event.Event(pygame.MOUSEMOTION, pos=b.midright, rel=(0, 0), buttons=(1, 0, 0)))
    assert v.reproductor.indice == 6 and len(v.cuadros) == 7
    v.manejar(pygame.event.Event(pygame.MOUSEBUTTONUP, pos=b.midright, button=1))
    assert not v._arrastrando
    v.manejar(pygame.event.Event(pygame.MOUSEMOTION, pos=b.midleft, rel=(0, 0), buttons=(0, 0, 0)))
    assert v.reproductor.indice == 6


# ---------------------------------------------------------------- 4. Casos límite y ruta verificada


def test_qa_008_ruta_verificada_aparece_al_final_y_desaparece_al_retroceder():
    """En un ensayo verificado en vivo, la ruta verificada se dibuja en el último cuadro y desaparece al retroceder."""
    from aco_gemelo.visor.pygame_visor import C, VisorPygame

    datos = cargar(CONFIG_DEFAULT)
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 3)
    cfg = replace(config_ensayo(datos, 3), registrar=True)
    v = VisorPygame(mundo, EnsayoEnVivo(mundo, cfg), "qa008-ruta")

    v.fin()
    assert v.final and v.fuente.resultado.verificada
    ruta = v.fuente.resultado.ruta_verificada
    # Elegir una celda intermedia de la ruta que no tenga agente ni verificadora en el cuadro final
    ocupadas = set(v.mostrado.agentes.values()) | ({v.mostrado.verificadora} if v.mostrado.verificadora else set())
    celda = next(c for c in ruta[1:-1] if c not in ocupadas)
    cx, cy = v._centro(celda)

    def _hay_linea_agente():
        return any(
            v.pantalla.get_at((round(cx) + dx, round(cy) + dy))[:3] == C["agente"]
            for dx in range(-4, 5)
            for dy in range(-4, 5)
        )

    assert _hay_linea_agente()
    v.anterior()
    assert not v.final and not _hay_linea_agente()
    v.siguiente()
    assert v.final and _hay_linea_agente()


# ---------------------------------------------------------------- 5. CLI y aislamiento (P-6)


@pytest.mark.parametrize(
    "extra_args, fragmento",
    [
        (["--config", "configs/default.yaml", "--pygame", "--en-vivo", "--motor", "hilos"], "--en-vivo usa el motor determinista"),
        (
            ["--config", "configs/default.yaml", "--pygame", "--en-vivo", "--motor", "hilos_sincronos"],
            "--en-vivo usa el motor determinista",
        ),
        (["--config", "configs/default.yaml", "--pygame", "--semilla", "-1"], "semilla"),
        (["--config", "configs/no_existe.yaml", "--pygame"], "no_existe.yaml"),
    ],
)
def test_qa_008_cli_pygame_errores_con_codigo_2(extra_args, fragmento):
    res = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-m", "aco_gemelo", "visor", *extra_args],
        cwd=GEMELO,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert res.returncode == 2
    assert fragmento in res.stderr


def test_qa_008_cli_pygame_repeticion_limite_0_da_error_o1(tmp_path):
    lim0 = tmp_path / "lim0.yaml"
    lim0.write_text("semilla: 0\nensayo:\n  limite: 0\n", encoding="utf-8")
    res = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-m", "aco_gemelo", "visor", "--config", str(lim0), "--pygame"],
        cwd=GEMELO,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert res.returncode == 2
    assert "no se corrió con 'registrar' o su límite es 0" in res.stderr


def test_qa_008_visor_pygame_en_vivo_no_carga_matplotlib_tkinter_ni_statsmodels():
    """P-6 y eficiencia: abrir `VisorPygame` en vivo y avanzar ticks no arrastra matplotlib, tkinter ni statsmodels."""
    codigo = (
        "import os, sys; os.environ['SDL_VIDEODRIVER'] = 'dummy'\n"
        "from dataclasses import replace\n"
        "from aco_gemelo.config import cargar, config_ensayo, crear_mundo\n"
        "from aco_gemelo.visor.fuentes import EnsayoEnVivo\n"
        "from aco_gemelo.visor.pygame_visor import VisorPygame\n"
        "d = cargar('configs/default.yaml')\n"
        "m = crear_mundo(d, 0)\n"
        "cfg = replace(config_ensayo(d, 0), limite=10, registrar=True)\n"
        "v = VisorPygame(m, EnsayoEnVivo(m, cfg), 'aislamiento')\n"
        "v.siguiente(); v.siguiente(); v.siguiente()\n"
        "v.cerrar()\n"
        "prohibidos = ('matplotlib', 'tkinter', 'statsmodels', 'pandas', 'scipy')\n"
        "print(sorted(p for p in prohibidos if p in sys.modules))\n"
    )
    res = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-c", codigo],
        cwd=GEMELO,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    assert res.stdout.strip() == "[]"
