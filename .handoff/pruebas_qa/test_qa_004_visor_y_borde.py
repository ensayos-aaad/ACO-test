"""Pruebas de QA (ronda 004): cobertura de casos borde del visor, CLI, ensayos diversos e imports.

Complementan `gemelo/tests/test_visor.py` sin duplicar hallazgos bloqueantes (los hallazgos H1 y H2
están en `test_qa_004_hallazgos_visor.py`). Las pruebas con ventana Tkinter se saltan si no hay pantalla.
"""

from __future__ import annotations

import random
import subprocess
import sys
import time
import tkinter as tk
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure
from PIL import Image

from aco_gemelo.__main__ import main as cli_main
from aco_gemelo.agente import Estado
from aco_gemelo.config import cargar, config_ensayo, crear_mundo
from aco_gemelo.cuadros import cuadros, feromona_maxima, texto_cuadro
from aco_gemelo.madre import ConfigMadre, Modo
from aco_gemelo.motor import ConfigEnsayo, Simulacion
from aco_gemelo.mundo import mundo_l
from aco_gemelo.visual import png_final
from aco_gemelo.visual.visual import DibujoIncremental, dibujar, nueva_figura, preparar_figura

GEMELO = Path(__file__).resolve().parents[2] / "gemelo"
CONFIG_DEFAULT = GEMELO / "configs" / "default.yaml"
CONFIG_ALEATORIO = GEMELO / "configs" / "aleatorio.yaml"


def _dibujo_completo_mismas_pulgadas(visor) -> np.ndarray:
    ancho_in, alto_in = visor.figura.get_size_inches()
    fig = Figure(figsize=(ancho_in, alto_in), dpi=visor.figura.dpi)
    lienzo = FigureCanvasAgg(fig)
    ax = preparar_figura(fig, visor.mundo, visor.resultado.modo_madre)
    i = visor.reproductor.indice
    final = i == visor.reproductor.ultimo
    dibujar(
        fig,
        ax,
        visor.mundo,
        visor.cuadros[i],
        visor.fero_max,
        visor.resultado.ruta_verificada if final else None,
        texto_cuadro(visor.resultado, visor.cuadros[i], final),
    )
    lienzo.draw()
    return np.asarray(lienzo.buffer_rgba())


def _ensayo_abortado(modo: Modo, tick_fallo: int):
    rng = random.Random(0)
    mundo = mundo_l(rng, tau0=0.0, tau_max=1.0, unidad_deposito=1 / 255)
    cfg = ConfigEnsayo(semilla=0, n_agentes=1, rho=0.0, registrar=True, madre=ConfigMadre(modo=modo))
    sim = Simulacion(mundo, cfg)
    agente, original = sim.agentes[0], sim.agentes[0].paso

    def paso(t: int):
        if t >= tick_fallo:
            agente.estado = Estado.FALLIDA
        return original(t)

    agente.paso = paso
    return mundo, sim.correr(), 1


@pytest.fixture
def raiz():
    try:
        ventana = tk.Tk()
    except tk.TclError:
        pytest.skip("Esta máquina no tiene pantalla para abrir una ventana de Tkinter")
    yield ventana
    ventana.destroy()


# ---------------------------------------------------------------- Grupo 6: imports y backend (sin pantalla)


def test_qa_004_cuadros_no_importa_matplotlib_ni_tkinter():
    codigo = "import sys, aco_gemelo.cuadros; print('matplotlib' in sys.modules, 'tkinter' in sys.modules)"
    res = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", codigo], cwd=GEMELO,
                         capture_output=True, text=True, check=True)
    assert res.stdout.split() == ["False", "False"]


def test_qa_004_png_y_gif_no_cambian_backend_ni_cargan_tkinter_ni_pyplot(tmp_path):
    codigo = (
        "import matplotlib, sys; from dataclasses import replace; from pathlib import Path; "
        "matplotlib.use('TkAgg'); "
        "import aco_gemelo, aco_gemelo.visual, aco_gemelo.visor, aco_gemelo.__main__; "
        "from aco_gemelo.config import cargar, config_ensayo, crear_mundo; "
        "from aco_gemelo.motor import Simulacion; "
        "from aco_gemelo.visual import png_final, animar; "
        "d = cargar('configs/default.yaml'); d['ensayo']['limite'] = 15; d['agente']['viajes'] = 1; "
        "m = crear_mundo(d, 0); cfg = replace(config_ensayo(d, 0), registrar=True); "
        "r = Simulacion(m, cfg).correr(); "
        f"out = Path({str(tmp_path)!r}); "
        "png_final(m, r, cfg.n_agentes, out / 'a.png'); "
        "animar(m, r, cfg.n_agentes, out / 'a.gif', cada=5); "
        "print(matplotlib.get_backend().lower(), 'tkinter' in sys.modules, "
        "'matplotlib.pyplot' in sys.modules, 'matplotlib.backends.backend_tkagg' in sys.modules)"
    )
    res = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", codigo], cwd=GEMELO,
                         capture_output=True, text=True, check=True)
    assert res.stdout.split() == ["tkagg", "False", "False", "False"]
    assert (tmp_path / "a.png").exists() and (tmp_path / "a.gif").exists()


# ---------------------------------------------------------------- Grupo 4 (CLI): errores y override de semilla


def test_qa_004_cli_visor_rechaza_semilla_invalida_y_permite_override(tmp_path, monkeypatch):
    import aco_gemelo.visor as visor_mod

    bad = tmp_path / "bad_seed.yaml"
    bad.write_text("semilla: -3\nensayo:\n  limite: 5\n", encoding="utf-8")

    abiertos = []
    monkeypatch.setattr(visor_mod, "abrir", lambda *a, **k: abiertos.append((a, k)))

    # Sin --semilla debe fallar limpio con código 2 sin abrir el visor
    assert cli_main(["visor", "--config", str(bad)]) == 2
    assert not abiertos

    # Archivo inexistente debe dar código 2
    assert cli_main(["visor", "--config", str(tmp_path / "no_existe.yaml")]) == 2
    assert not abiertos

    # Con --semilla válida reemplaza la semilla inválida del YAML
    assert cli_main(["visor", "--config", str(bad), "--semilla", "3"]) == 0
    assert len(abiertos) == 1
    assert "semilla 3" in abiertos[0][1]["titulo"]


# ---------------------------------------------------------------- Grupo 2 y 3: controles, foco, teclado y fin real


def test_qa_004_controles_visibles_inicial_maximizada_y_achicada_razonable(raiz):
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    datos["ensayo"]["limite"] = 20
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)
    resultado = Simulacion(mundo, cfg).correr()

    visor = Visor(raiz, mundo, resultado, cfg.n_agentes, "qa-controles")

    def _comprobar_todos_visibles(etiqueta: str) -> None:
        raiz.update_idletasks()
        raiz.update()
        sw, sh = raiz.winfo_screenwidth(), raiz.winfo_screenheight()
        rx, ry = raiz.winfo_rootx(), raiz.winfo_rooty()
        rw, rh = raiz.winfo_width(), raiz.winfo_height()
        controles = list(visor.boton_reproducir.master.winfo_children()) + [visor.deslizador, visor.estado]
        assert len(controles) == 9
        for w in controles:
            wx, wy = w.winfo_rootx(), w.winfo_rooty()
            ww, wh = w.winfo_width(), w.winfo_height()
            assert ww >= 10 and wh >= 10, f"{etiqueta}: {w} demasiado pequeño ({ww}x{wh})"
            assert wx >= rx and wy >= ry, f"{etiqueta}: {w} fuera por arriba/izq"
            assert wx + ww <= rx + rw + 1 and wy + wh <= ry + rh + 1, f"{etiqueta}: {w} fuera de la ventana"
            assert wx + ww <= sw and wy + wh <= sh, f"{etiqueta}: {w} fuera de la pantalla"

    _comprobar_todos_visibles("inicial")

    try:
        raiz.state("zoomed")
    except tk.TclError:
        pass
    else:
        raiz.update()
        time.sleep(0.05)
        _comprobar_todos_visibles("maximizada")
        raiz.state("normal")

    for geom in ("480x420+20+20", "380x320+20+20"):
        raiz.geometry(geom)
        raiz.update()
        time.sleep(0.05)
        _comprobar_todos_visibles(geom)


def test_qa_004_teclado_y_espacio_tras_clic_en_botones_y_deslizador(raiz):
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    datos["ensayo"]["limite"] = 20
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)
    resultado = Simulacion(mundo, cfg).correr()

    visor = Visor(raiz, mundo, resultado, cfg.n_agentes, "qa-foco")
    raiz.update()
    raiz.focus_force()
    raiz.update()

    # Clic en el botón ▶ y luego barra espaciadora: no debe anularse
    visor.boton_reproducir.event_generate("<ButtonPress-1>", x=5, y=5)
    visor.boton_reproducir.event_generate("<ButtonRelease-1>", x=5, y=5)
    raiz.update()
    assert visor.reproductor.reproduciendo
    objetivo = raiz.focus_get() or raiz
    objetivo.event_generate("<space>")
    raiz.update()
    assert not visor.reproductor.reproduciendo

    # Atajos de navegación y velocidad
    objetivo.event_generate("<Right>")
    raiz.update()
    assert visor.reproductor.indice == 1
    objetivo.event_generate("<Left>")
    raiz.update()
    assert visor.reproductor.indice == 0
    objetivo.event_generate("<End>")
    raiz.update()
    assert visor.reproductor.al_final
    objetivo.event_generate("<Home>")
    raiz.update()
    assert visor.reproductor.indice == 0
    objetivo.event_generate("<minus>")
    raiz.update()
    assert visor.reproductor.velocidad == 4 and visor.selector_velocidad.get() == "4"
    objetivo.event_generate("<plus>")
    raiz.update()
    assert visor.reproductor.velocidad == 8 and visor.selector_velocidad.get() == "8"

    # Mover el deslizador mientras reproduce pausa y salta
    visor.alternar()
    raiz.update()
    assert visor.reproductor.reproduciendo
    visor.deslizador.set(10)
    raiz.update()
    assert visor.reproductor.indice == 10 and not visor.reproductor.reproduciendo
    assert visor._temporizador is None


def test_qa_004_reproduce_hasta_el_final_con_temporizador_real_y_reinicia(raiz):
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    datos["ensayo"]["limite"] = 10
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)
    resultado = Simulacion(mundo, cfg).correr()

    visor = Visor(raiz, mundo, resultado, cfg.n_agentes, "qa-fin-real")
    raiz.update()
    visor.reproductor.fijar_velocidad(8)
    visor.reproductor.ir_a(visor.reproductor.ultimo - 3)
    visor.mostrar()
    visor.alternar()
    t0 = time.perf_counter()
    while visor.reproductor.reproduciendo and time.perf_counter() - t0 < 3.0:
        raiz.update()
        time.sleep(0.01)
    raiz.update()

    assert visor.reproductor.al_final and not visor.reproductor.reproduciendo
    assert visor.boton_reproducir.cget("text") == "▶"
    assert visor._temporizador is None

    # En el final, espacio vuelve a empezar desde 0
    raiz.focus_force()
    raiz.event_generate("<space>")
    raiz.update()
    assert visor.reproductor.indice == 0 and visor.reproductor.reproduciendo
    visor.alternar()


# ---------------------------------------------------------------- Grupo 4: ensayos distintos


@pytest.mark.parametrize(
    "caso",
    [
        "ausente",
        "verificadora_fallo",
        "abortado_sin_madre_1tick",
        "abortado_con_madre_3ticks",
        "limite",
        "puente_doble",
        "hilos_sincronos",
    ],
)
def test_qa_004_ensayos_distintos_png_y_blitting(raiz, tmp_path, caso):
    from aco_gemelo.visor.ventana import Visor

    if caso == "ausente":
        d = cargar(CONFIG_DEFAULT)
        d["madre"]["modo"] = "ausente"
        d["agente"]["viajes"] = 1
        mundo = crear_mundo(d, 3)
        cfg = replace(config_ensayo(d, 3), registrar=True)
        resultado, n_agentes = Simulacion(mundo, cfg).correr(), cfg.n_agentes
    elif caso == "verificadora_fallo":
        d = cargar(CONFIG_ALEATORIO)
        mundo = crear_mundo(d, 3)
        cfg = replace(config_ensayo(d, 3), registrar=True)
        resultado, n_agentes = Simulacion(mundo, cfg).correr(), cfg.n_agentes
        assert resultado.motivo == "verificadora_fallo"
    elif caso == "abortado_sin_madre_1tick":
        mundo, resultado, n_agentes = _ensayo_abortado(Modo.AUSENTE, 0)
        assert resultado.motivo == "abortado" and resultado.ticks_total == 1
    elif caso == "abortado_con_madre_3ticks":
        mundo, resultado, n_agentes = _ensayo_abortado(Modo.PISTA_DE_BAILE, 2)
        assert resultado.motivo == "abortado" and resultado.ticks_total == 3
    elif caso == "limite":
        d = cargar(CONFIG_DEFAULT)
        d["ensayo"]["limite"] = 5
        mundo = crear_mundo(d, 2026)
        cfg = replace(config_ensayo(d, 2026), registrar=True)
        resultado, n_agentes = Simulacion(mundo, cfg).correr(), cfg.n_agentes
        assert resultado.motivo == "limite"
    elif caso == "puente_doble":
        d = cargar(CONFIG_DEFAULT)
        d["mundo"] = {"escenario": "puente_doble", "tau_max": 15.0, "unidad_deposito": 1.0}
        d["agente"]["viajes"] = 2
        d["ensayo"]["limite"] = 300
        mundo = crear_mundo(d, 7)
        cfg = replace(config_ensayo(d, 7), registrar=True)
        resultado, n_agentes = Simulacion(mundo, cfg).correr(), cfg.n_agentes
    elif caso == "hilos_sincronos":
        d = cargar(CONFIG_DEFAULT)
        d["agente"]["viajes"] = 1
        mundo = crear_mundo(d, 3)
        cfg = replace(config_ensayo(d, 3), registrar=True)
        resultado, n_agentes = Simulacion(mundo, cfg).correr("hilos_sincronos"), cfg.n_agentes
    else:
        raise AssertionError(caso)

    # 1) DibujoIncremental a tamaño completo == png_final píxel a píxel
    lista = cuadros(mundo, resultado, n_agentes)
    fig, ax = nueva_figura(mundo, resultado.modo_madre)
    di = DibujoIncremental(ax, mundo, feromona_maxima(resultado))
    di.dibujar(lista[0], None, texto_cuadro(resultado, lista[0], False))
    di.dibujar(lista[-1], resultado.ruta_verificada, texto_cuadro(resultado, lista[-1], True))
    p_inc = tmp_path / f"{caso}_inc.png"
    p_fin = tmp_path / f"{caso}_fin.png"
    fig.savefig(p_inc, facecolor=fig.get_facecolor())
    png_final(mundo, resultado, n_agentes, p_fin)
    a = np.asarray(Image.open(p_inc).convert("RGBA"))
    b = np.asarray(Image.open(p_fin).convert("RGBA"))
    assert a.shape == b.shape and not (a != b).any()

    # 2) En la ventana, blitting en inicio y final == dibujo completo del mismo tamaño
    visor = Visor(raiz, mundo, resultado, n_agentes, f"qa-{caso}")
    raiz.update()
    for mover in (visor.inicio, visor.fin):
        mover()
        raiz.update()
        en_ventana = np.asarray(visor.lienzo.buffer_rgba())
        referencia = _dibujo_completo_mismas_pulgadas(visor)
        assert en_ventana.shape == referencia.shape and not (en_ventana != referencia).any()
