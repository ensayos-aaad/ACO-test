"""Pruebas de QA (ronda 004): hallazgos bloqueantes reproducibles en el visor de repetición.

Reproducen los hallazgos H1 y H2 reportados en `.handoff/rondas/004-reporte_qa.md`.
Las pruebas que abren ventanas de Tkinter se saltan si no hay pantalla disponible.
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
from aco_gemelo.visor import Reproductor
from aco_gemelo.visual.visual import dibujar, preparar_figura

GEMELO = Path(__file__).resolve().parents[2] / "gemelo"
CONFIG = GEMELO / "configs" / "default.yaml"


def _dibujo_completo_mismas_pulgadas(visor) -> np.ndarray:
    """Dibuja el cuadro actual entero con exactamente el mismo tamaño en pulgadas y DPI que la figura del visor."""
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


@pytest.fixture
def raiz():
    try:
        ventana = tk.Tk()
    except tk.TclError:
        pytest.skip("Esta máquina no tiene pantalla para abrir una ventana de Tkinter")
    yield ventana
    ventana.destroy()


@pytest.mark.parametrize(
    ("modo_madre", "geometria"),
    [
        ("pista_de_baile", "480x420+20+20"),
        ("pista_de_baile", "380x320+20+20"),
        ("pista_de_baile", "572x300+20+20"),
        ("ausente", "380x320+20+20"),
    ],
)
def test_qa_004_h1_blitting_identico_al_dibujo_completo_al_achicar_ventana(raiz, modo_madre, geometria):
    """H1: al achicar la ventana, el blitting debe respetar el orden de leyenda y caja de la madre."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG)
    datos["madre"]["modo"] = modo_madre
    datos["ensayo"]["limite"] = 20
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)
    resultado = Simulacion(mundo, cfg).correr()

    visor = Visor(raiz, mundo, resultado, cfg.n_agentes, "qa-h1")
    raiz.update()
    raiz.geometry(geometria)
    raiz.update()
    time.sleep(0.05)
    raiz.update()
    visor.siguiente()
    raiz.update()

    en_ventana = np.asarray(visor.lienzo.buffer_rgba())
    referencia = _dibujo_completo_mismas_pulgadas(visor)
    assert en_ventana.shape == referencia.shape
    diff_px = int((en_ventana != referencia).any(axis=2).sum())
    assert diff_px == 0, f"Difieren {diff_px} píxeles entre blitting y dibujo completo en {geometria} ({modo_madre})"


def test_qa_004_h2_reproductor_detiene_al_saltar_al_final_mientras_reproduce():
    """H2: en Reproductor, fin()/siguiente()/ir_a(ultimo) mientras reproduce no deben dejar reproduciendo=True."""
    r = Reproductor(5)
    r.alternar()
    assert r.reproduciendo
    r.fin()
    assert r.al_final
    assert not r.reproduciendo, "fin() dejó reproduciendo=True en el último cuadro"

    r2 = Reproductor(3)
    r2.ir_a(1)
    r2.alternar()
    r2.siguiente()
    assert r2.al_final
    assert not r2.reproduciendo, "siguiente() al último cuadro dejó reproduciendo=True"


def test_qa_004_h2_visor_fin_mientras_reproduce_actualiza_boton_y_cancela_temporizador(raiz):
    """H2 (UI): pulsar Fin mientras reproduce debe pausar de inmediato, mostrar ▶ y cancelar el temporizador."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG)
    datos["ensayo"]["limite"] = 20
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)
    resultado = Simulacion(mundo, cfg).correr()

    visor = Visor(raiz, mundo, resultado, cfg.n_agentes, "qa-h2")
    raiz.update()
    visor.reproductor.fijar_velocidad(1)
    visor.alternar()
    raiz.update()
    visor.fin()
    raiz.update()

    assert visor.reproductor.al_final
    assert not visor.reproductor.reproduciendo
    assert visor.boton_reproducir.cget("text") == "▶"
    assert visor._temporizador is None
    assert "en pausa" in visor.estado.cget("text")
