"""Pruebas de QA (ronda 006): visor en vivo (opción B de la decisión K, criterios B-1 a B-5).

Complementan `gemelo/tests/test_en_vivo.py` cubriendo:
- Equivalencia de datos (`Cuadro` a `Cuadro` y `Resultado`) en escenarios adicionales
  (`personalizado`, `salida_cada`, `abortado`, `verificadora_fallo`, `rescate`, `difusion`).
- Equivalencia visual píxel a píxel del blitting en vivo (con el mismo objeto `mundo`
  compartido como en `abrir_en_vivo`, al retroceder y al achicar a tamaño mínimo) y escala `tau_max` (B-5).
- Controles en vivo en los bordes de lo calculado (`▶|`/`◀`/`⏮` mientras reproduce, `⏭` mientras reproduce,
  deslizador con 0 calculados y más allá de lo calculado, atajos de teclado sin depender del foco del SO,
  y cierre de la ventana mientras reproduce en subproceso real sin errores Tcl).
- Final del ensayo en vivo por temporizador real, `▶|` y `⏭`, incluyendo límites muy cortos (`0`, `1`, `2`),
  `abortado` y `verificada` (aparición y desaparición de la ruta verificada).
- CLI `--en-vivo` (errores de motor/semilla/archivo, override de `--semilla` y ausencia de `statsmodels`).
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

from aco_gemelo.agente import Estado
from aco_gemelo.config import cargar, config_ensayo, crear_mundo
from aco_gemelo.cuadros import cuadros, feromona_maxima, texto_cuadro
from aco_gemelo.madre import ConfigMadre, Modo
from aco_gemelo.motor import ConfigEnsayo, Simulacion
from aco_gemelo.mundo import mundo_l
from aco_gemelo.visual.visual import dibujar, preparar_figura
from aco_gemelo.visor.fuentes import EnsayoEnVivo, FuenteRepeticion

GEMELO = Path(__file__).resolve().parents[2] / "gemelo"
CONFIG_DEFAULT = GEMELO / "configs" / "default.yaml"
CONFIG_ALEATORIO = GEMELO / "configs" / "aleatorio.yaml"


def _dibujo_completo_en_vivo(visor) -> np.ndarray:
    ancho_in, alto_in = visor.figura.get_size_inches()
    fig = Figure(figsize=(ancho_in, alto_in), dpi=visor.figura.dpi)
    lienzo = FigureCanvasAgg(fig)
    ax = preparar_figura(fig, visor.mundo, visor.fuente.modo_madre)
    i = visor.reproductor.indice
    final = i == visor.reproductor.ultimo and visor.fuente.terminado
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


def _tic_a_mano(visor) -> None:
    if visor._temporizador is not None:
        visor.raiz.after_cancel(visor._temporizador)
        visor._temporizador = None
    visor._tic()


def _activar_tecla(raiz: tk.Tk, secuencia: str) -> None:
    """Dispara el atajo registrado en `raiz` de forma determinista aunque otra ventana tenga foco en el SO."""
    cmd = raiz.bind(secuencia)
    assert cmd, f"No hay atajo registrado para {secuencia}"
    # Si la ventana tiene el foco del sistema, se envía un evento de teclado real; si otra ventana del SO lo robó,
    # se invoca el mismo comando Tcl registrado por `raiz.bind` con campos de evento válidos.
    raiz.focus_force()
    raiz.update()
    if raiz.focus_get() is not None:
        raiz.event_generate(secuencia)
        raiz.update()
        return
    funcid = cmd.split("[", 1)[1].split(" ", 1)[0]
    raiz.tk.call(
        funcid,
        "0", "0", "0", "0", "0", "0", "0", "0", "0", "0",
        "", "0", "??", "0", str(raiz), "2", "0", "0", "0",
    )
    raiz.update()


def _inyectar_abortado(sim: Simulacion, tick_fallo: int) -> None:
    agente, original = sim.agentes[0], sim.agentes[0].paso

    def paso(t: int):
        if t >= tick_fallo:
            agente.estado = Estado.FALLIDA
        return original(t)

    agente.paso = paso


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


# ---------------------------------------------------------------- 1. Equivalencia de datos y escala (sin pantalla)


@pytest.mark.parametrize(
    "caso",
    ["personalizado", "salida_cada", "abortado", "verificadora_fallo", "rescate", "difusion"],
)
def test_qa_006_equivalencia_cuadros_escenarios_extra(caso):
    """B-1 y B-2 en escenarios adicionales no parametrizados en `test_en_vivo.py`."""
    if caso == "personalizado":
        datos = {
            "semilla": 1,
            "mundo": {
                "escenario": "personalizado",
                "ancho": 6,
                "alto": 5,
                "inicio": [0, 0],
                "meta": [5, 4],
                "obstaculos": [[2, 0], [2, 1], [2, 2], [3, 3]],
                "tau_max": 10.0,
            },
            "ensayo": {"n_agentes": 3, "limite": 120, "rho": 0.02},
            "agente": {"viajes": 1},
            "madre": {"modo": "pista_de_baile"},
        }
        m_rep, m_vivo = crear_mundo(datos, 1), crear_mundo(datos, 1)
        cfg = replace(config_ensayo(datos, 1), registrar=True)
        sim_rep = Simulacion(m_rep, cfg)
        vivo = EnsayoEnVivo(m_vivo, cfg)
    elif caso == "salida_cada":
        datos = cargar(CONFIG_DEFAULT)
        datos["ensayo"]["salida_cada"] = 4
        datos["ensayo"]["limite"] = 120
        datos["agente"]["viajes"] = 1
        m_rep, m_vivo = crear_mundo(datos, 2), crear_mundo(datos, 2)
        cfg = replace(config_ensayo(datos, 2), registrar=True)
        sim_rep = Simulacion(m_rep, cfg)
        vivo = EnsayoEnVivo(m_vivo, cfg)
    elif caso == "abortado":
        m_rep = mundo_l(random.Random(0), tau0=0.0, tau_max=1.0, unidad_deposito=1 / 255)
        m_vivo = mundo_l(random.Random(0), tau0=0.0, tau_max=1.0, unidad_deposito=1 / 255)
        cfg = ConfigEnsayo(
            semilla=0, n_agentes=1, rho=0.0, registrar=True, madre=ConfigMadre(modo=Modo.PISTA_DE_BAILE)
        )
        sim_rep = Simulacion(m_rep, cfg)
        _inyectar_abortado(sim_rep, tick_fallo=2)
        vivo = EnsayoEnVivo(m_vivo, cfg)
        _inyectar_abortado(vivo.sim, tick_fallo=2)
    elif caso == "verificadora_fallo":
        datos = cargar(CONFIG_ALEATORIO)
        m_rep, m_vivo = crear_mundo(datos, 3), crear_mundo(datos, 3)
        cfg = replace(config_ensayo(datos, 3), registrar=True)
        sim_rep = Simulacion(m_rep, cfg)
        vivo = EnsayoEnVivo(m_vivo, cfg)
    elif caso in ("rescate", "difusion"):
        datos = cargar(CONFIG_DEFAULT)
        datos["madre"]["modo"] = caso
        datos["ensayo"]["limite"] = 150
        m_rep, m_vivo = crear_mundo(datos, 1), crear_mundo(datos, 1)
        cfg = replace(config_ensayo(datos, 1), registrar=True)
        sim_rep = Simulacion(m_rep, cfg)
        vivo = EnsayoEnVivo(m_vivo, cfg)
    else:
        raise AssertionError(caso)

    repeticion = sim_rep.correr("determinista")
    if caso == "abortado":
        assert repeticion.motivo == "abortado"
    elif caso == "verificadora_fallo":
        assert repeticion.motivo == "verificadora_fallo"
    esperados = cuadros(m_rep, repeticion, cfg.n_agentes)

    assert vivo.cuadros[0] == esperados[0]
    while vivo.avanzar():
        i = len(vivo.cuadros) - 1
        assert vivo.cuadros[i] == esperados[i]
    assert vivo.terminado
    assert vivo.resultado == repeticion
    assert vivo.cuadros == esperados


def test_qa_006_escala_feromona_en_vivo_vs_repeticion():
    """B-5: mismos datos cuadro a cuadro; escala fija `tau_max` en vivo vs `feromona_maxima` en repetición."""
    datos = cargar(CONFIG_DEFAULT)
    datos["ensayo"]["limite"] = 40
    m_rep = crear_mundo(datos, 0)
    m_vivo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)

    resultado = Simulacion(m_rep, cfg).correr("determinista")
    fuente_rep = FuenteRepeticion(m_rep, resultado, cfg.n_agentes)
    fuente_vivo = EnsayoEnVivo(m_vivo, cfg)
    fuente_vivo.hasta_el_final()

    assert fuente_vivo.cuadros == fuente_rep.cuadros
    assert fuente_vivo.fero_max == m_vivo.tau_max
    assert fuente_rep.fero_max == feromona_maxima(resultado)
    assert fuente_rep.fero_max < fuente_vivo.fero_max


# ---------------------------------------------------------------- 2. Blitting visual y mundo compartido


def test_qa_006_blitting_en_vivo_exacto_y_mundo_compartido(raiz):
    """En vivo, con el mismo objeto `mundo` compartido (como `abrir_en_vivo`), el blitting es exacto (0 px)
    en inicio, avance, retroceso al cuadro 0 (sin contaminar feromona) y final en ventana mínima."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 3)  # se comparte entre Visor y EnsayoEnVivo, igual que en abrir_en_vivo
    cfg = replace(config_ensayo(datos, 3), registrar=True)

    visor = Visor(raiz, mundo, titulo="qa006-blitting", fuente=EnsayoEnVivo(mundo, cfg))
    raiz.update()

    def _verificar_cero_px():
        raiz.update()
        en_ventana = np.asarray(visor.lienzo.buffer_rgba())
        referencia = _dibujo_completo_en_vivo(visor)
        assert en_ventana.shape == referencia.shape and not (en_ventana != referencia).any()

    # 1) Cuadro 0 en vivo
    _verificar_cero_px()

    # 2) Avanzar 15 ticks (el objeto `mundo` acumula feromona)
    for _ in range(15):
        visor.siguiente()
    assert len(visor.cuadros) == 16 and visor.reproductor.indice == 15
    assert max(visor.cuadros[15].feromona) > 0.0
    _verificar_cero_px()

    # 3) Volver al cuadro 0: no calcula más y la feromona del cuadro 0 sigue en 0.0
    visor.inicio()
    assert len(visor.cuadros) == 16 and visor.reproductor.indice == 0
    assert max(visor.cuadros[0].feromona) == 0.0
    _verificar_cero_px()

    # 4) Achicar a tamaño mínimo y saltar al final (ruta verificada + rótulo final + 9 controles visibles)
    raiz.geometry("380x290+20+20")
    raiz.update()
    time.sleep(0.05)
    visor.fin()
    raiz.update()
    assert visor.fuente.terminado and visor.resultado.motivo == "verificada"
    _verificar_cero_px()

    rx, ry = raiz.winfo_rootx(), raiz.winfo_rooty()
    rw, rh = raiz.winfo_width(), raiz.winfo_height()
    controles = list(visor.boton_reproducir.master.winfo_children()) + [visor.deslizador, visor.estado]
    assert len(controles) == 9
    for w in controles:
        wx, wy, ww, wh = w.winfo_rootx(), w.winfo_rooty(), w.winfo_width(), w.winfo_height()
        assert ww >= 10 and wh >= 10
        assert wx >= rx and wy >= ry
        assert wx + ww <= rx + rw + 1 and wy + wh <= ry + rh + 1


# ---------------------------------------------------------------- 3. Controles en bordes de lo calculado


def test_qa_006_reproducir_retroceder_no_calcula_hasta_volver_al_borde(raiz):
    """Al retroceder con `◀` o `⏮` mientras reproduce en vivo, recorre lo ya calculado sin calcular más
    y retoma el cálculo al alcanzar de nuevo el borde."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)
    visor = Visor(raiz, mundo, titulo="qa006-retroceso", fuente=EnsayoEnVivo(mundo, cfg))
    raiz.update()

    for _ in range(5):
        visor.siguiente()
    assert len(visor.cuadros) == 6 and visor.reproductor.indice == 5

    visor.alternar()
    visor.anterior()
    assert visor.reproductor.indice == 4 and visor.reproductor.reproduciendo and len(visor.cuadros) == 6
    visor.inicio()
    assert visor.reproductor.indice == 0 and visor.reproductor.reproduciendo and len(visor.cuadros) == 6

    # 5 tics recorren cuadros 1..5 sin calcular ticks nuevos
    for esperado in range(1, 6):
        _tic_a_mano(visor)
        assert visor.reproductor.indice == esperado
        assert len(visor.cuadros) == 6

    # En el borde (índice 5 de 5), el siguiente tic sí calcula el cuadro 6
    _tic_a_mano(visor)
    assert visor.reproductor.indice == 6 and len(visor.cuadros) == 7 and visor.reproductor.reproduciendo
    visor.alternar()


def test_qa_006_deslizador_en_borde_y_mas_alla_de_lo_calculado(raiz):
    """El deslizador con 0 cuadros calculados y más allá de lo calculado recorta al rango, pausa y no calcula."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)
    visor = Visor(raiz, mundo, titulo="qa006-deslizador", fuente=EnsayoEnVivo(mundo, cfg))
    raiz.update()

    # Con 0 ticks calculados (from_=0, to=0)
    visor._deslizador_movido("0.0")
    visor._deslizador_movido("50")
    raiz.update()
    assert visor.reproductor.indice == 0 and len(visor.cuadros) == 1 and not visor.fuente.terminado

    # Con 10 ticks calculados, reproduciendo, mover deslizador más allá de lo calculado
    for _ in range(10):
        visor.siguiente()
    assert len(visor.cuadros) == 11 and visor.reproductor.ultimo == 10
    visor.inicio()
    visor.alternar()
    assert visor.reproductor.reproduciendo and visor._temporizador is not None

    visor._deslizador_movido("500")
    raiz.update()
    assert visor.reproductor.indice == 10
    assert len(visor.cuadros) == 11
    assert not visor.reproductor.reproduciendo and visor._temporizador is None

    visor.alternar()
    visor.deslizador.set(500)
    raiz.update()
    assert visor.reproductor.indice == 10 and len(visor.cuadros) == 11
    assert not visor.reproductor.reproduciendo and visor._temporizador is None


def test_qa_006_teclado_en_vivo_en_borde_y_final(raiz):
    """Atajos de teclado en vivo: Right calcula, Left/Home no calculan, +/- ajustan velocidad, End termina, space reinicia."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    datos["ensayo"]["limite"] = 8
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), registrar=True)
    visor = Visor(raiz, mundo, titulo="qa006-teclado", fuente=EnsayoEnVivo(mundo, cfg))
    raiz.update()

    for seq in ("<space>", "<Left>", "<Right>", "<Home>", "<End>", "<plus>", "<KP_Add>", "<minus>", "<KP_Subtract>"):
        assert raiz.bind(seq), f"Falta binding de teclado para {seq}"

    _activar_tecla(raiz, "<Right>")
    _activar_tecla(raiz, "<Right>")
    assert visor.reproductor.indice == 2 and len(visor.cuadros) == 3

    _activar_tecla(raiz, "<Left>")
    assert visor.reproductor.indice == 1 and len(visor.cuadros) == 3

    _activar_tecla(raiz, "<Home>")
    assert visor.reproductor.indice == 0 and len(visor.cuadros) == 3

    _activar_tecla(raiz, "<minus>")
    assert visor.reproductor.velocidad == 4 and visor.selector_velocidad.get() == "4"
    _activar_tecla(raiz, "<plus>")
    assert visor.reproductor.velocidad == 8 and visor.selector_velocidad.get() == "8"

    _activar_tecla(raiz, "<space>")
    assert visor.reproductor.reproduciendo and visor._temporizador is not None

    _activar_tecla(raiz, "<End>")
    assert visor.fuente.terminado and visor.reproductor.indice == 8
    assert not visor.reproductor.reproduciendo and visor._temporizador is None

    # Al final de un ensayo terminado, <space> reinicia desde 0
    _activar_tecla(raiz, "<space>")
    assert visor.reproductor.indice == 0 and visor.reproductor.reproduciendo
    _activar_tecla(raiz, "<space>")
    assert not visor.reproductor.reproduciendo and visor._temporizador is None


def test_qa_006_fin_mientras_reproduce_en_vivo_detiene_y_muestra_ruta(raiz):
    """`⏭` mientras reproduce en un ensayo que verifica: pausa, dibuja la ruta verificada y `◀` la quita."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 3)
    cfg = replace(config_ensayo(datos, 3), registrar=True)
    visor = Visor(raiz, mundo, titulo="qa006-fin-verif", fuente=EnsayoEnVivo(mundo, cfg))
    raiz.update()

    visor.alternar()
    for _ in range(3):
        _tic_a_mano(visor)
    assert visor.reproductor.reproduciendo and not visor.fuente.terminado

    visor.fin()
    raiz.update()
    assert visor.fuente.terminado and visor.resultado.motivo == "verificada"
    assert not visor.reproductor.reproduciendo and visor._temporizador is None
    assert "en vivo" not in visor.estado.cget("text")
    assert visor.ejes.get_title() == texto_cuadro(visor.resultado, visor.cuadros[-1], final=True)
    assert any(getattr(a, "get_linestyle", lambda: None)() == "--" for a in visor.dibujo._partes)

    # Al retroceder 1 cuadro, desaparece la ruta verificada y el rótulo vuelve al tick normal
    total = len(visor.cuadros)
    visor.anterior()
    raiz.update()
    assert len(visor.cuadros) == total
    assert not any(getattr(a, "get_linestyle", lambda: None)() == "--" for a in visor.dibujo._partes)
    assert "camino verificado" not in visor.ejes.get_title()


def test_qa_006_cerrar_ventana_en_vivo_mientras_reproduce_sin_errores_tcl():
    """Cerrar la ventana mientras reproduce en vivo cancela el temporizador y no emite errores Tcl en stderr."""
    codigo = (
        "import sys, time, tkinter as tk\n"
        "from dataclasses import replace\n"
        "from aco_gemelo.config import cargar, config_ensayo, crear_mundo\n"
        "from aco_gemelo.visor.fuentes import EnsayoEnVivo\n"
        "from aco_gemelo.visor.ventana import Visor\n"
        "try:\n"
        "    raiz = tk.Tk()\n"
        "except tk.TclError:\n"
        "    print('SKIP'); sys.exit(0)\n"
        "datos = cargar('configs/default.yaml')\n"
        "mundo = crear_mundo(datos, 0)\n"
        "cfg = replace(config_ensayo(datos, 0), registrar=True)\n"
        "v = Visor(raiz, mundo, titulo='cierre', fuente=EnsayoEnVivo(mundo, cfg))\n"
        "raiz.update()\n"
        "v.alternar()\n"
        "t0 = time.perf_counter()\n"
        "while v.reproductor.indice < 3 and time.perf_counter() - t0 < 3.0:\n"
        "    raiz.update(); time.sleep(0.01)\n"
        "assert v.reproductor.indice >= 3 and v.reproductor.reproduciendo and v._temporizador is not None\n"
        "raiz.destroy()\n"
        "assert v._temporizador is None\n"
        "time.sleep(0.25)\n"
        "print('OK')\n"
    )
    res = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-c", codigo],
        cwd=GEMELO,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    if res.stdout.strip() == "SKIP":
        pytest.skip("Esta máquina no tiene pantalla para abrir una ventana de Tkinter")
    assert res.stdout.strip() == "OK"
    assert res.stderr.strip() == "", f"Stderr inesperado al cerrar ventana en vivo: {res.stderr!r}"


# ---------------------------------------------------------------- 4. Final en vivo y límites muy cortos


@pytest.mark.parametrize("limite", [1, 2])
def test_qa_006_limites_cortos_1_y_2_todos_los_caminos(raiz, limite):
    """Límites 1 y 2 en vivo por `▶|`, por `⏭` y por temporizador real `▶`: rótulo final y reinicio con `▶`."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)

    def _nuevo():
        mundo = crear_mundo(datos, 0)
        cfg = replace(config_ensayo(datos, 0), limite=limite, registrar=True)
        return Visor(raiz, mundo, titulo=f"lim-{limite}", fuente=EnsayoEnVivo(mundo, cfg))

    # Camino A: por ▶| hasta cerrar
    v = _nuevo()
    raiz.update()
    for _ in range(limite + 2):
        v.siguiente()
    raiz.update()
    assert v.fuente.terminado and v.resultado.motivo == "limite"
    assert len(v.cuadros) == limite + 1 and v.reproductor.indice == limite
    assert "en vivo" not in v.estado.cget("text")
    assert "se agotó el límite" in v.ejes.get_title()
    v.alternar()
    assert v.reproductor.indice == 0 and v.reproductor.reproduciendo
    v.alternar()
    for child in raiz.winfo_children():
        child.destroy()

    # Camino B: por ⏭
    v = _nuevo()
    raiz.update()
    v.fin()
    raiz.update()
    assert v.fuente.terminado and v.resultado.motivo == "limite"
    assert len(v.cuadros) == limite + 1 and v.reproductor.indice == limite
    assert "se agotó el límite" in v.ejes.get_title()
    v.alternar()
    assert v.reproductor.indice == 0 and v.reproductor.reproduciendo
    v.alternar()
    for child in raiz.winfo_children():
        child.destroy()

    # Camino C: por temporizador real de Tk
    v = _nuevo()
    raiz.update()
    v.reproductor.fijar_velocidad(8)
    v.alternar()
    t0 = time.perf_counter()
    while (v.reproductor.reproduciendo or not v.fuente.terminado) and time.perf_counter() - t0 < 3.0:
        raiz.update()
        time.sleep(0.01)
    raiz.update()
    assert v.fuente.terminado and not v.reproductor.reproduciendo and v._temporizador is None
    assert len(v.cuadros) == limite + 1 and v.reproductor.indice == limite
    assert v.boton_reproducir.cget("text") == "▶"
    assert "en vivo" not in v.estado.cget("text")
    assert "se agotó el límite" in v.ejes.get_title()
    v.alternar()
    assert v.reproductor.indice == 0 and v.reproductor.reproduciendo
    v.alternar()


def test_qa_006_limite_0_en_vivo_cierre_y_controles(raiz):
    """Límite 0 en vivo: 1 cuadro, cierre limpio con `▶|` y `⏭`, y controles de retroceso sin errores."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    for accion in ("siguiente", "fin"):
        mundo = crear_mundo(datos, 0)
        cfg = replace(config_ensayo(datos, 0), limite=0, registrar=True)
        v = Visor(raiz, mundo, titulo=f"lim0-{accion}", fuente=EnsayoEnVivo(mundo, cfg))
        raiz.update()
        getattr(v, accion)()
        raiz.update()
        assert v.fuente.terminado and v.resultado.motivo == "limite" and v.resultado.ticks_total == 0
        assert len(v.cuadros) == 1 and v.reproductor.indice == 0
        assert "se agotó el límite" in v.ejes.get_title()
        assert "en vivo" not in v.estado.cget("text")
        v.anterior()
        v.inicio()
        v._deslizador_movido("0.0")
        assert v.reproductor.indice == 0 and len(v.cuadros) == 1
        for child in raiz.winfo_children():
            child.destroy()


def test_qa_006_final_en_vivo_abortado(raiz):
    """Ensayo abortado en vivo: cierra con rótulo `abortado` y permite reiniciar desde 0."""
    from aco_gemelo.visor.ventana import Visor

    mundo = mundo_l(random.Random(0), tau0=0.0, tau_max=1.0, unidad_deposito=1 / 255)
    cfg = ConfigEnsayo(
        semilla=0, n_agentes=1, rho=0.0, registrar=True, madre=ConfigMadre(modo=Modo.PISTA_DE_BAILE)
    )
    fuente = EnsayoEnVivo(mundo, cfg)
    _inyectar_abortado(fuente.sim, tick_fallo=2)
    v = Visor(raiz, mundo, titulo="qa006-abortado", fuente=fuente)
    raiz.update()

    v.fin()
    raiz.update()
    assert v.fuente.terminado and v.resultado.motivo == "abortado"
    assert "abortado: ninguna agente puede seguir" in v.ejes.get_title()
    assert "en vivo" not in v.estado.cget("text")
    v.alternar()
    assert v.reproductor.indice == 0 and v.reproductor.reproduciendo
    v.alternar()


# ---------------------------------------------------------------- 5. CLI --en-vivo y ausencia de statsmodels


@pytest.mark.parametrize(
    "args, fragmento",
    [
        (["--config", "configs/default.yaml", "--en-vivo", "--motor", "hilos"], "--en-vivo usa el motor determinista"),
        (
            ["--config", "configs/default.yaml", "--en-vivo", "--motor", "hilos_sincronos"],
            "--en-vivo usa el motor determinista",
        ),
        (["--config", "configs/default.yaml", "--en-vivo", "--semilla", "-1"], "semilla"),
        (["--config", "configs/no_existe.yaml", "--en-vivo"], "no_existe.yaml"),
    ],
)
def test_qa_006_cli_en_vivo_rechaza_errores_con_codigo_2(args, fragmento):
    res = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-m", "aco_gemelo", "visor", *args],
        cwd=GEMELO,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert res.returncode == 2
    assert fragmento in res.stderr


def test_qa_006_cli_en_vivo_override_semilla_y_sin_statsmodels(tmp_path):
    """Con `--en-vivo`, `--semilla` reemplaza una semilla inválida del YAML y no carga statsmodels/pandas/scipy."""
    bad = tmp_path / "bad_seed.yaml"
    bad.write_text("semilla: -5\nensayo:\n  limite: 5\n", encoding="utf-8")

    codigo = (
        "import sys\n"
        "import aco_gemelo.visor as visor\n"
        "from aco_gemelo.__main__ import main\n"
        "abiertos = []\n"
        "def fake(mundo, config, titulo=''):\n"
        "    from aco_gemelo.visor.fuentes import EnsayoEnVivo\n"
        "    f = EnsayoEnVivo(mundo, config)\n"
        "    f.avanzar(); f.avanzar()\n"
        "    abiertos.append((config.semilla, len(f.cuadros), titulo))\n"
        "visor.abrir_en_vivo = fake\n"
        f"rc = main(['visor', '--config', {str(bad)!r}, '--en-vivo', '--semilla', '2'])\n"
        "pesados = sorted(m for m in ('statsmodels', 'pandas', 'scipy') if m in sys.modules)\n"
        "print(rc, abiertos, pesados)\n"
    )
    res = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-c", codigo],
        cwd=GEMELO,
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=True,
    )
    assert "0 [(2, 3," in res.stdout
    assert "en vivo" in res.stdout
    assert res.stdout.strip().endswith("[]")
