"""Pruebas del visor de repetición (opción A de la decisión K, ronda 004 de QA).

La lógica del reproductor se prueba sin pantalla. La ventana se abre de verdad (Tkinter) y se salta la prueba si la
máquina no tiene pantalla. Las pruebas fuertes, en dos partes que no dependen del tamaño de la pantalla: (1) el dibujo por
partes del visor (``DibujoIncremental``), a tamaño completo, es idéntico píxel a píxel al PNG final; (2) en la ventana, al
tamaño que tenga, lo que repinta el blitting es idéntico a un dibujo completo del mismo tamaño, también por debajo de unos
370 px de alto de figura, donde la leyenda y la caja de la madre se montan sobre el mundo (hallazgo H1 del reporte de QA de
la ronda 004: antes solo se probaba un achique de 120 px, por encima de ese umbral, y la afirmación no se sostenía).
"""
import subprocess
import sys
import tkinter as tk
from dataclasses import replace
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

from aco_gemelo.__main__ import main
from aco_gemelo.config import cargar, config_ensayo, crear_mundo
from aco_gemelo.motor import Simulacion
from aco_gemelo.visor import VELOCIDADES, Reproductor
from aco_gemelo.visual import png_final
from aco_gemelo.visual.visual import DPI, TAMANO, DibujoIncremental, dibujar, nueva_figura, preparar_figura

GEMELO = Path(__file__).resolve().parents[1]
CONFIG = GEMELO / "configs" / "default.yaml"


# ---------------------------------------------------------------- lógica (sin ventana)


def test_el_reproductor_recorre_y_recorta():
    r = Reproductor(5)
    assert (r.indice, r.ultimo, r.reproduciendo) == (0, 4, False)
    r.anterior()
    assert r.indice == 0  # no baja de 0
    r.siguiente(); r.siguiente()
    assert r.indice == 2
    r.ir_a(99)
    assert r.indice == 4 and r.al_final
    r.ir_a(-3)
    assert r.indice == 0
    r.fin(); r.inicio()
    assert r.indice == 0


def test_reproducir_avanza_hasta_el_final_y_se_detiene():
    r = Reproductor(3)
    r.alternar()
    assert r.reproduciendo
    assert r.tic() and r.indice == 1
    assert r.tic() and r.indice == 2
    assert not r.reproduciendo  # llegó al final
    assert not r.tic() and r.indice == 2
    r.alternar()  # en el final, reproducir vuelve a empezar
    assert r.reproduciendo and r.indice == 0
    r.alternar()
    assert not r.reproduciendo and not r.tic()


def test_saltar_al_final_mientras_reproduce_lo_detiene():
    """H2 de la ronda 004 de QA: con fin() o siguiente() seguía "reproduciendo" hasta el tic siguiente."""
    for llegar in ("fin", "siguiente", "ir_a"):
        r = Reproductor(4)
        r.ir_a(2)
        r.alternar()
        {"fin": r.fin, "siguiente": r.siguiente, "ir_a": lambda: r.ir_a(99)}[llegar]()
        assert r.al_final and not r.reproduciendo, llegar
        r.alternar()  # y desde ahí, reproducir vuelve a empezar
        assert r.reproduciendo and r.indice == 0


def test_velocidades():
    r = Reproductor(2)
    assert r.velocidad in VELOCIDADES and r.intervalo_ms == round(1000 / r.velocidad)
    for _ in range(10):
        r.mas_rapido()
    assert r.velocidad == max(VELOCIDADES)
    for _ in range(10):
        r.mas_lento()
    assert r.velocidad == min(VELOCIDADES)
    r.fijar_velocidad(4)
    assert r.intervalo_ms == 250
    with pytest.raises(ValueError):
        r.fijar_velocidad(3)
    with pytest.raises(ValueError):
        Reproductor(0)


def test_importar_no_fija_el_modo_de_dibujo_ni_carga_tkinter():
    """Antes, `aco_gemelo.visual` fijaba el modo "Agg" para todo el proceso (F-027, decisión K)."""
    codigo = ("import matplotlib, sys; matplotlib.use('TkAgg'); import aco_gemelo.visual, aco_gemelo.visor, "
              "aco_gemelo.cuadros; print(matplotlib.get_backend().lower(), 'tkinter' in sys.modules)")
    salida = subprocess.run([sys.executable, "-B", "-X", "utf8", "-c", codigo], cwd=GEMELO,
                            capture_output=True, text=True, check=True).stdout.split()
    assert salida == ["tkagg", "False"]


# ---------------------------------------------------------------- la ventana


@pytest.fixture(scope="module")
def ensayo():
    datos = cargar(CONFIG)
    mundo = crear_mundo(datos)
    config = replace(config_ensayo(datos), registrar=True)
    return mundo, Simulacion(mundo, config).correr(), config.n_agentes


@pytest.fixture
def raiz():
    try:
        ventana = tk.Tk()
    except tk.TclError:
        pytest.skip("Esta máquina no tiene pantalla para abrir una ventana de Tkinter")
    yield ventana
    ventana.destroy()


def test_la_ventana_muestra_y_se_maneja(ensayo, raiz):
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = ensayo
    v = Visor(raiz, mundo, resultado, n, "prueba")
    raiz.update()
    assert v._fondo is not None  # el fondo del blitting se guardó tras el primer dibujo
    assert v.estado.cget("text").startswith("cuadro 0 de ")
    v.siguiente(); v.siguiente()
    assert v.reproductor.indice == 2 and v.estado.cget("text").startswith("cuadro 2 de ")
    v.fin()
    assert v.reproductor.al_final
    v.alternar()  # en el final: vuelve a empezar y reproduce
    assert v.reproductor.reproduciendo and v.reproductor.indice == 0
    assert v.boton_reproducir.cget("text") == "⏸"
    v._tic()
    assert v.reproductor.indice == 1
    v._deslizador_movido("10")  # mover el deslizador pausa y salta
    assert v.reproductor.indice == 10 and not v.reproductor.reproduciendo
    v.mas_lento()
    assert v.selector_velocidad.get() == str(v.reproductor.velocidad)


def test_el_dibujo_por_partes_es_identico_al_png_final(ensayo, tmp_path):
    """(1) A tamaño completo y fuera de la ventana: las mismas piezas, el mismo resultado que los PNG."""
    from aco_gemelo.cuadros import cuadros, feromona_maxima, texto_cuadro

    mundo, resultado, n = ensayo
    lista = cuadros(mundo, resultado, n)
    fig, ax = nueva_figura(mundo, resultado.modo_madre)
    dibujo = DibujoIncremental(ax, mundo, feromona_maxima(resultado))
    for cuadro in (lista[0], lista[len(lista) // 2]):  # pasar por otros cuadros antes del último
        dibujo.dibujar(cuadro, None, texto_cuadro(resultado, cuadro, False))
    dibujo.dibujar(lista[-1], resultado.ruta_verificada, texto_cuadro(resultado, lista[-1], True))
    fig.savefig(tmp_path / "incremental.png", facecolor=fig.get_facecolor())
    png = png_final(mundo, resultado, n, tmp_path / "final.png")
    a = np.asarray(Image.open(tmp_path / "incremental.png").convert("RGBA"))
    b = np.asarray(Image.open(png).convert("RGBA"))
    assert a.shape == b.shape and not (a != b).any()


def _dibujo_completo_del_tamano(v, alto, ancho):
    """El cuadro actual del visor dibujado entero (sin blitting) en una figura del mismo tamaño que la de la ventana.

    Se usan las pulgadas exactas de la figura de la ventana: recalcularlas desde los píxeles (``ancho / DPI``) las redondea
    y puede mover la posición de algún elemento un píxel."""
    from matplotlib.backends.backend_agg import FigureCanvasAgg
    from matplotlib.figure import Figure
    from aco_gemelo.cuadros import texto_cuadro

    fig = Figure(figsize=tuple(v.figura.get_size_inches()), dpi=v.figura.dpi)
    lienzo = FigureCanvasAgg(fig)
    ax = preparar_figura(fig, v.mundo, v.resultado.modo_madre)
    i = v.reproductor.indice
    final = i == v.reproductor.ultimo
    dibujar(fig, ax, v.mundo, v.cuadros[i], v.fero_max, v.resultado.ruta_verificada if final else None,
            texto_cuadro(v.resultado, v.cuadros[i], final))
    lienzo.draw()
    salida = np.asarray(lienzo.buffer_rgba())
    assert salida.shape[:2] == (alto, ancho)
    return salida


def test_el_blitting_de_la_ventana_es_identico_a_un_dibujo_completo(ensayo, raiz):
    """(2) En la ventana, al tamaño que tenga: lo repintado sobre el fondo guardado es igual a dibujar todo."""
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = ensayo
    v = Visor(raiz, mundo, resultado, n, "prueba")
    raiz.update()
    for mover in (v.siguiente, v.fin):
        mover()
        raiz.update()
        en_ventana = np.asarray(v.lienzo.buffer_rgba())
        alto, ancho, _ = en_ventana.shape
        assert not (en_ventana != _dibujo_completo_del_tamano(v, alto, ancho)).any()


def test_los_controles_se_ven_en_la_pantalla(ensayo, raiz):
    """H1: con la figura empaquetada primero, en 1366 × 768 los controles quedaban fuera de la pantalla."""
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = ensayo
    v = Visor(raiz, mundo, resultado, n, "prueba")
    raiz.update()
    abajo = raiz.winfo_rooty() + raiz.winfo_height()
    assert abajo <= raiz.winfo_screenheight()
    for control in (v.boton_reproducir, v.deslizador, v.estado):
        assert control.winfo_height() >= 10
        assert control.winfo_rooty() + control.winfo_height() <= abajo


@pytest.mark.parametrize("ancho, alto", [(452, 528), (480, 420), (380, 320), (572, 300)])
def test_al_achicar_la_ventana_el_blitting_sigue_identico(ensayo, raiz, ancho, alto):
    """M14 de la revisión interna y H1 de QA (ronda 004): el fondo se recaptura al cambiar el tamaño y, también por debajo
    del umbral en que la leyenda y la caja de la madre se montan sobre el mundo, lo repintado es igual al dibujo completo."""
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = ensayo
    v = Visor(raiz, mundo, resultado, n, "prueba")
    raiz.update()
    fondo = v._fondo
    raiz.minsize(1, 1)  # para esta prueba se permite achicar por debajo del mínimo de los controles
    raiz.geometry(f"{ancho}x{alto}")
    raiz.update()
    raiz.update()
    assert v._fondo is not fondo
    for mover in (v.siguiente, v.fin):
        mover()
        raiz.update()
        en_ventana = np.asarray(v.lienzo.buffer_rgba())
        alto_px, ancho_px, _ = en_ventana.shape
        assert not (en_ventana != _dibujo_completo_del_tamano(v, alto_px, ancho_px)).any()


def test_tamano_minimo_y_foco_del_selector(ensayo, raiz):
    """H3 y H4 de la ronda 004 de QA: la ventana no se achica por debajo de los controles, y tras elegir la velocidad el
    foco vuelve a la ventana (si se quedara en el selector, sus teclas taparían los atajos)."""
    from aco_gemelo.visor.ventana import Visor

    mundo, resultado, n = ensayo
    v = Visor(raiz, mundo, resultado, n, "prueba")
    raiz.update()
    ancho_minimo, _ = raiz.minsize()
    assert ancho_minimo >= v._barra.winfo_reqwidth()
    assert str(v.selector_velocidad.cget("takefocus")) in ("0", "False")
    v.selector_velocidad.set("2")
    v._velocidad_elegida()
    raiz.update()
    assert v.reproductor.velocidad == 2 and raiz.focus_get() is not v.selector_velocidad


def test_cerrar_la_ventana_cancela_el_temporizador(ensayo):
    """H7: cerrar con la reproducción en marcha dejaba un temporizador apuntando a una ventana que ya no existe."""
    from aco_gemelo.visor.ventana import Visor

    try:
        raiz = tk.Tk()
    except tk.TclError:
        pytest.skip("Esta máquina no tiene pantalla para abrir una ventana de Tkinter")
    mundo, resultado, n = ensayo
    v = Visor(raiz, mundo, resultado, n, "prueba")
    v.alternar()
    assert v._temporizador is not None
    raiz.destroy()
    assert v._temporizador is None


# ---------------------------------------------------------------- la línea de comandos


def test_la_orden_visor_corre_el_ensayo_pedido_y_abre_la_ventana(monkeypatch, capsys):
    """M10 y M11 de la revisión: que use de verdad la semilla y el motor pedidos, no solo que los nombre en el título."""
    import aco_gemelo.__main__ as cli
    import aco_gemelo.visor as visor

    corridas, abiertos = [], []
    ejecutar = cli.ejecutar
    monkeypatch.setattr(cli, "ejecutar", lambda *a, **k: corridas.append((a, k)) or ejecutar(*a, **k))
    monkeypatch.setattr(visor, "abrir", lambda *a, **k: abiertos.append((a, k)))
    assert main(["visor", "--config", str(CONFIG), "--semilla", "3", "--motor", "hilos_sincronos"]) == 0
    (datos, semilla, motor), argumentos = corridas[0]
    assert (semilla, motor, argumentos["registrar"]) == (3, "hilos_sincronos", True)
    (mundo, resultado, n_agentes), argumentos = abiertos[0]
    esperado = ejecutar(cargar(CONFIG), 3, "determinista", registrar=True)[2]
    assert resultado.ticks_total == esperado.ticks_total and resultado.motivo == esperado.motivo
    assert resultado.feromona and n_agentes == 6 and "semilla 3" in argumentos["titulo"]
    assert "Abriendo el visor" in capsys.readouterr().out
