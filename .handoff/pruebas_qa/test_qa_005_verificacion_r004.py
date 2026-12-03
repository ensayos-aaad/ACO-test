"""Pruebas de QA (ronda 005): regresión sobre las correcciones de H1–H4 de la ronda 004.

Comprueba el tamaño mínimo efectivo de la ventana (H3), el foco del selector de velocidad tras
seleccionar o usar la rueda del ratón y pulsar `<Down>` (H4), el reinicio inmediato con `<space>`
tras `fin()`/`siguiente()` mientras reproduce (H2 + grupo 3), y el blitting exacto al achicar al
tamaño mínimo, al maximizar y al redimensionar durante la reproducción (H1).
Las pruebas con Tkinter se saltan si no hay pantalla disponible.
"""

from __future__ import annotations

import time
import tkinter as tk
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from aco_gemelo.config import cargar, config_ensayo, crear_mundo
from aco_gemelo.cuadros import texto_cuadro
from aco_gemelo.motor import Simulacion
from aco_gemelo.visual.visual import dibujar, preparar_figura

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


def _ensayo_corto(modo: str = "pista_de_baile"):
    datos = cargar(CONFIG_DEFAULT)
    datos["madre"]["modo"] = modo
    datos["ensayo"]["limite"] = 20
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)
    return mundo, Simulacion(mundo, cfg).correr(), cfg.n_agentes


@pytest.fixture
def raiz():
    try:
        ventana = tk.Tk()
    except tk.TclError:
        pytest.skip("Esta máquina no tiene pantalla para abrir una ventana de Tkinter")
    yield ventana
    ventana.destroy()


def test_qa_005_h3_minsize_mantiene_los_9_controles_dentro_de_la_ventana(raiz):
    """H3: intentar achicar la ventana por debajo de los controles queda acotado por minsize."""
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = _ensayo_corto()
    visor = Visor(raiz, mundo, resultado, n, "qa005-h3")
    raiz.update()
    min_w, min_h = raiz.minsize()
    assert min_w >= visor._barra.winfo_reqwidth()
    assert min_h >= visor._barra.winfo_reqheight() + 200

    for geometria in ("300x260+20+20", "220x180+20+20"):
        raiz.geometry(geometria)
        raiz.update()
        time.sleep(0.05)
        raiz.update()
        rx, ry = raiz.winfo_rootx(), raiz.winfo_rooty()
        rw, rh = raiz.winfo_width(), raiz.winfo_height()
        assert rw >= min_w and rh >= min_h
        controles = list(visor.boton_reproducir.master.winfo_children()) + [visor.deslizador, visor.estado]
        assert len(controles) == 9
        for w in controles:
            wx, wy = w.winfo_rootx(), w.winfo_rooty()
            ww, wh = w.winfo_width(), w.winfo_height()
            assert ww >= 10 and wh >= 10
            assert wx >= rx and wy >= ry
            assert wx + ww <= rx + rw + 1 and wy + wh <= ry + rh + 1


def test_qa_005_h4_selector_velocidad_devuelve_foco_y_no_atrapa_down(raiz):
    """H4: tras elegir velocidad (desplegable o rueda), el foco vuelve a la ventana y <Down> no bloquea atajos."""
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = _ensayo_corto()
    visor = Visor(raiz, mundo, resultado, n, "qa005-h4")
    raiz.update()
    assert str(visor.selector_velocidad.cget("takefocus")) in ("0", "False")

    visor.selector_velocidad.focus_force()
    raiz.update()
    visor.selector_velocidad.set("2")
    visor.selector_velocidad.event_generate("<<ComboboxSelected>>")
    raiz.update()
    assert visor.reproductor.velocidad == 2
    assert raiz.focus_get() is not visor.selector_velocidad

    objetivo = raiz.focus_get() or raiz
    objetivo.event_generate("<Down>")
    raiz.update()
    idx0 = visor.reproductor.indice
    objetivo.event_generate("<Right>")
    raiz.update()
    assert visor.reproductor.indice == idx0 + 1
    objetivo.event_generate("<space>")
    raiz.update()
    assert visor.reproductor.reproduciendo
    objetivo.event_generate("<space>")
    raiz.update()
    assert not visor.reproductor.reproduciendo


def test_qa_005_h2_reinicio_inmediato_desde_fin_y_siguiente_mientras_reproduce(raiz):
    """H2 + grupo 3: llegar al final mientras reproduce detiene y permite reiniciar de inmediato con <space>."""
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = _ensayo_corto()
    visor = Visor(raiz, mundo, resultado, n, "qa005-h2")
    raiz.update()
    visor.reproductor.fijar_velocidad(8)

    # 1) fin() mientras reproduce -> pausa y luego <space> reinicia desde 0 y avanza con el temporizador real
    visor.alternar()
    raiz.update()
    visor.fin()
    raiz.update()
    assert visor.reproductor.al_final and not visor.reproductor.reproduciendo
    assert visor.boton_reproducir.cget("text") == "▶" and visor._temporizador is None

    raiz.focus_force()
    raiz.event_generate("<space>")
    raiz.update()
    assert visor.reproductor.indice == 0 and visor.reproductor.reproduciendo
    assert visor.boton_reproducir.cget("text") == "⏸" and visor._temporizador is not None

    t0 = time.perf_counter()
    while visor.reproductor.indice < 2 and time.perf_counter() - t0 < 2.0:
        raiz.update()
        time.sleep(0.01)
    assert visor.reproductor.indice >= 2
    visor.alternar()

    # 2) siguiente() al último cuadro mientras reproduce -> también detiene
    visor.reproductor.ir_a(visor.reproductor.ultimo - 1)
    visor.alternar()
    raiz.update()
    visor.siguiente()
    raiz.update()
    assert visor.reproductor.al_final and not visor.reproductor.reproduciendo
    assert visor._temporizador is None


@pytest.mark.parametrize("geometria", ["380x290+20+20", "700x290+20+20", "zoomed"])
def test_qa_005_h1_blitting_exacto_en_minimo_ancho_y_maximizada(raiz, geometria):
    """H1: blitting exacto (0 px distintos) en tamaño mínimo, ventana ancha y baja, y maximizada."""
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = _ensayo_corto("pista_de_baile")
    visor = Visor(raiz, mundo, resultado, n, "qa005-h1-geom")
    raiz.update()
    if geometria == "zoomed":
        try:
            raiz.state("zoomed")
        except tk.TclError:
            pytest.skip("El gestor de ventanas no soporta state('zoomed')")
    else:
        raiz.geometry(geometria)
    raiz.update()
    time.sleep(0.05)
    raiz.update()
    for mover in (visor.inicio, visor.siguiente, visor.fin):
        mover()
        raiz.update()
        en_ventana = np.asarray(visor.lienzo.buffer_rgba())
        referencia = _dibujo_completo_mismas_pulgadas(visor)
        assert en_ventana.shape == referencia.shape and not (en_ventana != referencia).any()


def test_qa_005_h1_redimensionar_mientras_reproduce_mantiene_blitting_exacto(raiz):
    """H1: achicar la ventana por debajo de 460 px mientras el temporizador reproduce no corrompe el blitting."""
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = _ensayo_corto("pista_de_baile")
    visor = Visor(raiz, mundo, resultado, n, "qa005-h1-live-resize")
    raiz.update()
    visor.reproductor.fijar_velocidad(8)
    visor.alternar()
    raiz.update()
    raiz.geometry("380x320+20+20")
    t0 = time.perf_counter()
    while visor.reproductor.indice < 2 and time.perf_counter() - t0 < 2.0:
        raiz.update()
        time.sleep(0.01)
    visor.reproductor.pausar()
    visor._programar()
    visor.mostrar()
    raiz.update()
    en_ventana = np.asarray(visor.lienzo.buffer_rgba())
    referencia = _dibujo_completo_mismas_pulgadas(visor)
    assert en_ventana.shape == referencia.shape and not (en_ventana != referencia).any()


def test_qa_005_h1_verificadora_fallo_achicada_sin_diferencias(raiz):
    """H1 en ensayo con verificadora_fallo (aleatorio.yaml --semilla 3) achicado a 380x290."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_ALEATORIO)
    mundo = crear_mundo(datos, 3)
    cfg = replace(config_ensayo(datos, 3), registrar=True)
    resultado = Simulacion(mundo, cfg).correr()
    assert resultado.motivo == "verificadora_fallo"

    visor = Visor(raiz, mundo, resultado, cfg.n_agentes, "qa005-verif-fallo")
    raiz.update()
    raiz.geometry("380x290+20+20")
    raiz.update()
    time.sleep(0.05)
    raiz.update()
    visor.fin()
    raiz.update()
    en_ventana = np.asarray(visor.lienzo.buffer_rgba())
    referencia = _dibujo_completo_mismas_pulgadas(visor)
    assert en_ventana.shape == referencia.shape and not (en_ventana != referencia).any()
