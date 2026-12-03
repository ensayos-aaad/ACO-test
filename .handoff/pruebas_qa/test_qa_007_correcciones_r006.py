"""Pruebas de QA (ronda 007): verificación de correcciones H1, H2 y O1 (commit 596ce0f).

Comprueba:
- H1: con `limite=0` (1 cuadro, ya cerrado al abrir), `▶` queda en pausa sin armar temporizador
  (comprobado antes y después de `update()`).
- H2: 0 pasos extra al llegar al final en vivo en la ventana con conteo exacto de pulsaciones `▶|`
  y con temporizador real / `_tic` (límites 1 y 2, `verificada`, `verificadora_fallo` y `abortado`).
- Lookahead (un tick por delante): `◀`, `⏮` y el deslizador (hacia atrás y vuelta adelante) no
  calculan ticks de más ni de menos, y el blitting es exacto (0 px) con el mismo objeto `mundo`
  compartido desde el cuadro 0 (cuando tick 0 ya se ejecutó sobre `mundo`) hasta el final.
- O1: la repetición con `limite=0` (API y CLI) muestra el mensaje corregido sin culpar solo a `registrar`.
- Atajos del teclado numérico (`<KP_Subtract>` y `<KP_Add>`) disparados además de `<minus>` y `<plus>`.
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
from aco_gemelo.cuadros import cuadros, texto_cuadro
from aco_gemelo.madre import ConfigMadre, Modo
from aco_gemelo.motor import ConfigEnsayo, Simulacion
from aco_gemelo.mundo import mundo_l
from aco_gemelo.visual.visual import dibujar, preparar_figura
from aco_gemelo.visor.fuentes import EnsayoEnVivo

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
    cmd = raiz.bind(secuencia)
    assert cmd, f"No hay atajo registrado para {secuencia}"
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


# ---------------------------------------------------------------- 1. H1: limite=0 abre cerrado y ▶ queda en pausa


def test_qa_007_h1_limite_0_abre_cerrado_y_alternar_no_reproduce(raiz):
    """H1: con límite 0, en vivo abre ya cerrado; pulsar ▶ (o `<space>`) a vel=1 deja pausa sin temporizador."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), limite=0, registrar=True)
    visor = Visor(raiz, mundo, titulo="qa007-h1", fuente=EnsayoEnVivo(mundo, cfg))
    raiz.update()

    assert visor.fuente.terminado and visor.resultado.motivo == "limite" and visor.resultado.ticks_total == 0
    assert len(visor.cuadros) == 1 and visor.reproductor.indice == 0
    assert "en vivo" not in visor.estado.cget("text")
    assert "se agotó el límite" in visor.ejes.get_title()

    visor.reproductor.fijar_velocidad(1)
    visor.alternar()
    # Verificar ANTES de update() para no ocultar un temporizador vencido (H-A de revision_r007.md)
    assert not visor.reproductor.reproduciendo
    assert visor._temporizador is None
    assert visor.boton_reproducir.cget("text") == "▶"
    assert "en pausa" in visor.estado.cget("text")

    raiz.update()
    assert not visor.reproductor.reproduciendo and visor._temporizador is None

    # También vía atajo <space>
    _activar_tecla(raiz, "<space>")
    assert not visor.reproductor.reproduciendo and visor._temporizador is None


# ---------------------------------------------------------------- 2. H2: 0 pasos extra en todos los cierres


@pytest.mark.parametrize("limite", [1, 2])
def test_qa_007_h2_limites_1_y_2_exactos_por_siguiente_y_temporizador_real(raiz, limite):
    """H2: exactamente `limite` pulsaciones de ▶| cierran el ensayo; con temporizador real no hay intervalo extra."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)

    # Camino A: conteo exacto de ▶|
    m1 = crear_mundo(datos, 0)
    cfg1 = replace(config_ensayo(datos, 0), limite=limite, registrar=True)
    v1 = Visor(raiz, m1, titulo=f"qa007-h2-sig-{limite}", fuente=EnsayoEnVivo(m1, cfg1))
    raiz.update()
    assert not v1.fuente.terminado and "en vivo" in v1.estado.cget("text")

    for paso in range(1, limite):
        v1.siguiente()
        raiz.update()
        assert v1.reproductor.indice == paso
        assert not v1.fuente.terminado and v1.resultado is None
        assert "en vivo" in v1.estado.cget("text")

    v1.siguiente()  # pulsación número `limite`: debe cerrar ya, sin paso extra
    raiz.update()
    assert v1.reproductor.indice == limite and len(v1.cuadros) == limite + 1
    assert v1.fuente.terminado and v1.resultado.motivo == "limite"
    assert "en vivo" not in v1.estado.cget("text")
    assert "se agotó el límite" in v1.ejes.get_title()
    v1.alternar()
    assert v1.reproductor.indice == 0 and v1.reproductor.reproduciendo
    v1.alternar()

    for child in raiz.winfo_children():
        child.destroy()

    # Camino B: temporizador real de Tk (en cuanto llega a indice == limite ya debe estar cerrado y en pausa)
    m2 = crear_mundo(datos, 0)
    cfg2 = replace(config_ensayo(datos, 0), limite=limite, registrar=True)
    v2 = Visor(raiz, m2, titulo=f"qa007-h2-real-{limite}", fuente=EnsayoEnVivo(m2, cfg2))
    raiz.update()
    v2.reproductor.fijar_velocidad(4)
    v2.alternar()
    t0 = time.perf_counter()
    while v2.reproductor.indice < limite and time.perf_counter() - t0 < 3.0:
        raiz.update()
        time.sleep(0.005)
    # Justo al alcanzar `indice == limite`, sin esperar ningún intervalo adicional:
    assert v2.reproductor.indice == limite
    assert v2.fuente.terminado and v2.resultado.motivo == "limite"
    assert not v2.reproductor.reproduciendo and v2._temporizador is None
    assert v2.boton_reproducir.cget("text") == "▶"
    assert "en vivo" not in v2.estado.cget("text")
    assert "se agotó el límite" in v2.ejes.get_title()


@pytest.mark.parametrize("caso", ["verificada", "verificadora_fallo", "abortado"])
def test_qa_007_h2_cierres_por_fase_exactos_en_ventana(raiz, caso):
    """H2 en cierres por fase: tras `ticks_total - 1` sigue en vivo; en el paso `ticks_total` exacto cierra."""
    from aco_gemelo.visor.ventana import Visor

    if caso == "verificada":
        datos = cargar(CONFIG_DEFAULT)
        datos["agente"]["viajes"] = 1
        m_ref, m_vivo = crear_mundo(datos, 3), crear_mundo(datos, 3)
        cfg = replace(config_ensayo(datos, 3), registrar=True)
        esperado = Simulacion(m_ref, cfg).correr("determinista")
        fuente = EnsayoEnVivo(m_vivo, cfg)
    elif caso == "verificadora_fallo":
        datos = cargar(CONFIG_ALEATORIO)
        m_ref, m_vivo = crear_mundo(datos, 3), crear_mundo(datos, 3)
        cfg = replace(config_ensayo(datos, 3), registrar=True)
        esperado = Simulacion(m_ref, cfg).correr("determinista")
        fuente = EnsayoEnVivo(m_vivo, cfg)
    else:
        m_ref = mundo_l(random.Random(0), tau0=0.0, tau_max=1.0, unidad_deposito=1 / 255)
        m_vivo = mundo_l(random.Random(0), tau0=0.0, tau_max=1.0, unidad_deposito=1 / 255)
        cfg = ConfigEnsayo(
            semilla=0, n_agentes=1, rho=0.0, registrar=True, madre=ConfigMadre(modo=Modo.PISTA_DE_BAILE)
        )
        sim_ref = Simulacion(m_ref, cfg)
        _inyectar_abortado(sim_ref, tick_fallo=2)
        esperado = sim_ref.correr("determinista")
        fuente = EnsayoEnVivo(m_vivo, cfg)
        _inyectar_abortado(fuente.sim, tick_fallo=2)

    assert esperado.motivo == caso
    v = Visor(raiz, m_vivo, titulo=f"qa007-{caso}", fuente=fuente)
    raiz.update()

    # Hasta ticks_total - 1 sigue en vivo, sin resultado y sin ruta verificada
    # Para ensayos largos (verificadora_fallo: 440 ticks) adelantamos hasta ticks_total - 3 en la fuente
    # para no redibujar 440 cuadros, y comprobamos las últimas pulsaciones exactas de ▶| en la ventana.
    salto = max(0, esperado.ticks_total - 3) if caso == "verificadora_fallo" else 0
    for _ in range(salto):
        assert fuente.avanzar()
    if salto:
        v.reproductor.crecer(len(v.cuadros), fuente.terminado)
        v.reproductor.ir_a(v.reproductor.ultimo)
        v.mostrar()
    for _ in range(esperado.ticks_total - 1 - salto):
        v.siguiente()
    raiz.update()
    assert v.reproductor.indice == esperado.ticks_total - 1
    assert not v.fuente.terminado and v.resultado is None
    assert "en vivo" in v.estado.cget("text")
    assert not any(getattr(a, "get_linestyle", lambda: None)() == "--" for a in v.dibujo._partes)

    # En la pulsación número ticks_total (sin paso extra) ya cierra con decoración completa
    v.siguiente()
    raiz.update()
    assert v.reproductor.indice == esperado.ticks_total and len(v.cuadros) == esperado.ticks_total + 1
    assert v.fuente.terminado and v.resultado == esperado
    assert "en vivo" not in v.estado.cget("text")
    assert v.ejes.get_title() == texto_cuadro(esperado, v.cuadros[-1], final=True)
    tiene_ruta = any(getattr(a, "get_linestyle", lambda: None)() == "--" for a in v.dibujo._partes)
    assert tiene_ruta is (caso == "verificada")

    # Además, en `verificada`, comprobar reproducción exacta por `_tic` en ticks_total pasos sin tic extra
    if caso == "verificada":
        for child in raiz.winfo_children():
            child.destroy()
        m_tic = crear_mundo(datos, 3)
        v_tic = Visor(raiz, m_tic, titulo="qa007-verif-tic", fuente=EnsayoEnVivo(m_tic, cfg))
        raiz.update()
        v_tic.alternar()
        for _ in range(esperado.ticks_total):
            _tic_a_mano(v_tic)
        assert v_tic.reproductor.indice == esperado.ticks_total
        assert v_tic.fuente.terminado and v_tic.resultado == esperado
        assert not v_tic.reproductor.reproduciendo and v_tic._temporizador is None
        assert "en vivo" not in v_tic.estado.cget("text")
        assert any(getattr(a, "get_linestyle", lambda: None)() == "--" for a in v_tic.dibujo._partes)


# ---------------------------------------------------------------- 3. Retroceso, deslizador y blitting 0 px


def test_qa_007_retroceso_y_deslizador_no_calculan_de_mas_ni_de_menos(raiz):
    """Con el tick por delante, `◀`, `⏮`, deslizador atrás/adelante y vuelta al borde no calculan de más ni de menos."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), limite=5, registrar=True)
    fuente = EnsayoEnVivo(mundo, cfg)
    v = Visor(raiz, mundo, titulo="qa007-retroceso", fuente=fuente)
    raiz.update()

    # Al abrir: 1 cuadro mostrado (tick 0) y el motor va 1 tick por delante (sim.tick == 1)
    assert len(v.cuadros) == 1 and fuente.sim.tick == 1 and not fuente.terminado

    # Avanzar 2 cuadros
    v.siguiente()
    v.siguiente()
    assert v.reproductor.indice == 2 and len(v.cuadros) == 3 and fuente.sim.tick == 3

    # Retroceder con ◀, ⏮ y mover deslizador (incluyendo más allá de lo calculado): no calcula nada
    v.anterior()
    assert v.reproductor.indice == 1 and len(v.cuadros) == 3 and fuente.sim.tick == 3
    v.inicio()
    assert v.reproductor.indice == 0 and len(v.cuadros) == 3 and fuente.sim.tick == 3
    v._deslizador_movido("1.0")
    assert v.reproductor.indice == 1 and len(v.cuadros) == 3 and fuente.sim.tick == 3
    v._deslizador_movido("500")
    assert v.reproductor.indice == 2 and len(v.cuadros) == 3 and fuente.sim.tick == 3
    v._deslizador_movido("0.0")
    assert v.reproductor.indice == 0 and len(v.cuadros) == 3 and fuente.sim.tick == 3

    # Volver hacia adelante sobre los 2 cuadros ya mostrados: tampoco calcula
    v.siguiente()
    assert v.reproductor.indice == 1 and len(v.cuadros) == 3 and fuente.sim.tick == 3
    v.siguiente()
    assert v.reproductor.indice == 2 and len(v.cuadros) == 3 and fuente.sim.tick == 3

    # Faltan exactamente 3 pulsaciones de ▶| (cuadros 3, 4 y 5) para cerrar
    v.siguiente()
    assert v.reproductor.indice == 3 and len(v.cuadros) == 4 and fuente.sim.tick == 4 and not fuente.terminado
    v.siguiente()
    assert v.reproductor.indice == 4 and len(v.cuadros) == 5 and fuente.sim.tick == 5 and not fuente.terminado
    v.siguiente()
    assert v.reproductor.indice == 5 and len(v.cuadros) == 6 and fuente.sim.tick == 5 and fuente.terminado
    assert v.resultado.motivo == "limite" and v.resultado.ticks_total == 5


def test_qa_007_blitting_0px_con_lookahead_y_mundo_compartido(raiz):
    """El tick por delante ejecutado sobre `mundo` compartido no altera el cuadro 0 ni ningún cuadro al ir y volver."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    datos["agente"]["viajes"] = 1
    mundo = crear_mundo(datos, 3)  # compartido entre Visor y EnsayoEnVivo, como abrir_en_vivo
    cfg = replace(config_ensayo(datos, 3), registrar=True)
    esperado = Simulacion(crear_mundo(datos, 3), cfg).correr("determinista")
    fuente = EnsayoEnVivo(mundo, cfg)
    assert fuente.sim.tick == 1  # tick 0 ya corrió sobre `mundo` antes de abrir la ventana

    v = Visor(raiz, mundo, titulo="qa007-blitting", fuente=fuente)
    raiz.update()

    def _cero_px():
        raiz.update()
        actual = np.asarray(v.lienzo.buffer_rgba())
        ref = _dibujo_completo_en_vivo(v)
        assert actual.shape == ref.shape and not (actual != ref).any()

    # 1) Cuadro 0 con feromona 0.0 y 0 px distintos pese a que tick 0 ya mutó `mundo`
    assert max(v.cuadros[0].feromona) == 0.0
    _cero_px()

    # 2) Avanzar hasta ticks_total - 1
    for _ in range(esperado.ticks_total - 1):
        v.siguiente()
    assert not v.fuente.terminado
    _cero_px()

    # 3) Retroceder a 0 y volver al penúltimo sin calcular nada
    v.inicio()
    assert max(v.cuadros[0].feromona) == 0.0
    _cero_px()
    v._deslizador_movido(str(esperado.ticks_total - 1))
    assert not v.fuente.terminado

    # 4) Un último ▶| cierra exactamente y dibuja ruta verificada con 0 px distintos
    v.siguiente()
    assert v.fuente.terminado and v.resultado == esperado
    _cero_px()


# ---------------------------------------------------------------- 4. O1 y teclado numérico


def test_qa_007_o1_mensaje_repeticion_limite_0_y_sin_registrar(tmp_path):
    """O1: `cuadros()` y la CLI de repetición con límite 0 no culpan solo a `registrar`."""
    datos = cargar(CONFIG_DEFAULT)
    m0 = crear_mundo(datos, 0)
    r_lim0 = Simulacion(m0, replace(config_ensayo(datos, 0), limite=0, registrar=True)).correr()
    with pytest.raises(ValueError, match="no se corrió con 'registrar' o su límite es 0"):
        cuadros(m0, r_lim0, 6)

    m1 = crear_mundo(datos, 0)
    r_sin_reg = Simulacion(m1, replace(config_ensayo(datos, 0), limite=5, registrar=False)).correr()
    with pytest.raises(ValueError, match="no se corrió con 'registrar' o su límite es 0"):
        cuadros(m1, r_sin_reg, 6)

    lim0_yaml = tmp_path / "lim0.yaml"
    lim0_yaml.write_text("semilla: 0\nensayo:\n  limite: 0\n", encoding="utf-8")
    res = subprocess.run(
        [sys.executable, "-B", "-X", "utf8", "-m", "aco_gemelo", "visor", "--config", str(lim0_yaml)],
        cwd=GEMELO,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    assert res.returncode == 2
    assert "no se corrió con 'registrar' o su límite es 0" in res.stderr


def test_qa_007_teclado_numerico_kp_add_y_kp_subtract(raiz):
    """Dispara `<KP_Subtract>` y `<KP_Add>` en vivo (matiz señalado en `revision_qa006.md`)."""
    from aco_gemelo.visor.ventana import Visor

    datos = cargar(CONFIG_DEFAULT)
    mundo = crear_mundo(datos, 0)
    cfg = replace(config_ensayo(datos, 0), limite=10, registrar=True)
    v = Visor(raiz, mundo, titulo="qa007-kp", fuente=EnsayoEnVivo(mundo, cfg))
    raiz.update()

    assert v.reproductor.velocidad == 8
    _activar_tecla(raiz, "<KP_Subtract>")
    assert v.reproductor.velocidad == 4 and v.selector_velocidad.get() == "4"
    _activar_tecla(raiz, "<KP_Subtract>")
    assert v.reproductor.velocidad == 2 and v.selector_velocidad.get() == "2"
    _activar_tecla(raiz, "<KP_Add>")
    assert v.reproductor.velocidad == 4 and v.selector_velocidad.get() == "4"
    _activar_tecla(raiz, "<KP_Add>")
    assert v.reproductor.velocidad == 8 and v.selector_velocidad.get() == "8"
