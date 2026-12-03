"""Opción B de la decisión K: el ensayo avanza de a un tick y el visor lo muestra en vivo.

Criterios B-1 a B-5 de ``PLAN-MEJORAS.md`` (bloque F, F2), declarados antes de escribir el código.
"""

from __future__ import annotations

import subprocess
import sys
import tkinter as tk
from dataclasses import replace
from pathlib import Path

import pytest

from aco_gemelo.__main__ import main
from aco_gemelo.config import cargar, config_ensayo, crear_mundo
from aco_gemelo.cuadros import cuadros, texto_cuadro
from aco_gemelo.madre import Modo
from aco_gemelo.motor import Simulacion
from aco_gemelo.visor import Reproductor
from aco_gemelo.visor.fuentes import EnsayoEnVivo

CONFIGS = Path(__file__).resolve().parent.parent / "configs"


def _ensayo(nombre: str, semilla: int, variante: str = "archivo", **extra):
    datos = cargar(CONFIGS / f"{nombre}.yaml")
    config = replace(config_ensayo(datos, semilla), registrar=True, **extra)
    if variante == "sin_madre":
        config = replace(config, madre=replace(config.madre, modo=Modo.AUSENTE))
    elif variante == "perdida_retardo":
        config = replace(config, p_perdida=0.2, retardo=(1, 3))
    return datos, config


# ---------------------------------------------------------------- B-1: avanzar tick a tick


@pytest.mark.parametrize("variante", ["archivo", "sin_madre", "perdida_retardo"])
@pytest.mark.parametrize("nombre", ["default", "aleatorio", "puente_doble"])
@pytest.mark.parametrize("semilla", [0, 1, 2])
def test_b1_avanzar_tick_a_tick_da_el_mismo_ensayo(nombre, semilla, variante):
    """B-1: pedir los ticks de a uno, mirando el estado entre uno y otro (como hace el visor), da un ``Resultado``
    igual campo por campo al de ``correr("determinista")``."""
    datos, config = _ensayo(nombre, semilla, variante)
    entero = Simulacion(crear_mundo(datos, semilla), config).correr("determinista")

    sim = Simulacion(crear_mundo(datos, semilla), config)
    ticks = 0
    while not sim.avanzar():
        ticks += 1
        assert sim.tick == ticks and sim.resultado is None
        _ = (sim.actor_mundo.historial[-1:], sim.feromona[-1], sim.serie[-1])  # leer no altera nada
    assert sim.resultado == entero
    assert ticks == entero.ticks_total


def test_b1_tambien_cuando_se_agota_el_limite():
    datos, config = _ensayo("default", 0, limite=40)
    entero = Simulacion(crear_mundo(datos, 0), config).correr("determinista")
    assert entero.motivo == "limite"
    sim = Simulacion(crear_mundo(datos, 0), config)
    while not sim.avanzar():
        pass
    assert sim.resultado == entero and sim.tick == 40


def test_b1_avanzar_despues_del_final_no_cambia_nada():
    datos, config = _ensayo("default", 1)
    sim = Simulacion(crear_mundo(datos, 1), config)
    while not sim.avanzar():
        pass
    resultado, tick = sim.resultado, sim.tick
    assert sim.avanzar() and sim.avanzar()
    assert sim.resultado is resultado and sim.tick == tick


def test_b4_el_primer_tick_no_carga_statsmodels():
    """B-4: el primer tick importaba ``metricas`` y con él statsmodels, pandas y scipy (≈ 4,3–4,7 s en frío, medido sin
    ventana): en un proceso que aún no los había cargado, el primer ▶ del visor en vivo esperaba esa carga. Se prueba en
    un proceso nuevo, porque en este ya pueden estar cargados."""
    codigo = (
        "import sys; from dataclasses import replace\n"
        "from aco_gemelo.config import cargar, config_ensayo, crear_mundo\n"
        "from aco_gemelo.motor import Simulacion\n"
        f"datos = cargar({str(CONFIGS / 'default.yaml')!r})\n"
        "sim = Simulacion(crear_mundo(datos, 0), replace(config_ensayo(datos, 0), registrar=True))\n"
        "sim.avanzar(); sim.avanzar()\n"
        "assert 'conocimiento' in sim.serie[0] and 'aco_gemelo.metricas' in sys.modules\n"
        "print(sorted(m for m in ('statsmodels', 'pandas', 'scipy') if m in sys.modules))\n"
    )
    salida = subprocess.run([sys.executable, "-X", "utf8", "-c", codigo], capture_output=True, text=True,
                            cwd=CONFIGS.parent, check=True).stdout
    assert salida.strip() == "[]"


# ---------------------------------------------------------------- B-2: los cuadros en vivo


@pytest.mark.parametrize("variante", ["archivo", "sin_madre", "perdida_retardo"])
@pytest.mark.parametrize("nombre", ["default", "aleatorio", "puente_doble"])
@pytest.mark.parametrize("semilla", [0, 1, 2])
def test_b2_los_cuadros_en_vivo_son_los_de_la_repeticion(nombre, semilla, variante):
    """B-2, en los mismos casos que B-1 (H3 de la revisión interna)."""
    datos, config = _ensayo(nombre, semilla, variante)
    repeticion = Simulacion(crear_mundo(datos, semilla), config).correr()
    esperados = cuadros(crear_mundo(datos, semilla), repeticion, config.n_agentes)

    vivo = EnsayoEnVivo(crear_mundo(datos, semilla), config)
    assert len(vivo.cuadros) == 1 and not vivo.terminado and vivo.resultado is None
    assert vivo.cuadros[0] == esperados[0]
    while vivo.avanzar():
        i = len(vivo.cuadros) - 1
        assert vivo.cuadros[i] == esperados[i]  # cada cuadro, en el momento en que aparece
    assert vivo.terminado and vivo.resultado == repeticion
    assert vivo.cuadros == esperados
    assert not vivo.avanzar() and len(vivo.cuadros) == len(esperados)


def test_b2_la_fuente_en_vivo_registra_aunque_la_config_no_lo_pida():
    datos, config = _ensayo("default", 0)
    vivo = EnsayoEnVivo(crear_mundo(datos, 0), replace(config, registrar=False))
    vivo.hasta_el_final()
    assert vivo.resultado.feromona and len(vivo.cuadros) == vivo.resultado.ticks_total + 1


def test_b5_escala_de_color_en_vivo_es_tau_max():
    datos, config = _ensayo("puente_doble", 0)
    mundo = crear_mundo(datos, 0)
    assert EnsayoEnVivo(mundo, config).fero_max == mundo.tau_max


# ---------------------------------------------------------------- el reproductor que crece


def test_el_reproductor_en_vivo_no_se_detiene_en_el_ultimo_calculado():
    r = Reproductor(1, completo=False)
    r.alternar()
    assert r.reproduciendo and r.indice == 0  # en vivo no "vuelve a empezar"
    assert r.tic() is False and r.reproduciendo  # aún no hay cuadro siguiente: espera sin detenerse
    r.crecer(2, completo=False)
    assert r.tic() is True and r.indice == 1 and r.reproduciendo
    r.fin()
    assert r.reproduciendo  # el último calculado no es el final del ensayo
    r.crecer(2, completo=True)  # el ensayo terminó sin cuadros nuevos: ahora sí es el final
    assert not r.reproduciendo


def test_el_reproductor_no_deja_quitar_cuadros():
    r = Reproductor(5, completo=False)
    with pytest.raises(ValueError):
        r.crecer(4, completo=False)


# ---------------------------------------------------------------- la ventana en vivo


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


def _tic_a_mano(v) -> None:
    """Llama a ``_tic`` como lo haría el temporizador, cancelando antes el pendiente (si no, queda huérfano: H6 de la
    revisión interna)."""
    if v._temporizador is not None:
        v.raiz.after_cancel(v._temporizador)
    v._tic()


def _visor_en_vivo(raiz, semilla=0):
    from aco_gemelo.visor.ventana import Visor

    datos, config = _ensayo("default", semilla)
    return Visor(raiz, crear_mundo(datos, semilla), titulo="prueba",
                 fuente=EnsayoEnVivo(crear_mundo(datos, semilla), config)), datos, config


def test_la_ventana_en_vivo_muestra_el_cuadro_0_sin_correr_el_ensayo(raiz):
    v, _, _ = _visor_en_vivo(raiz)
    raiz.update()
    assert len(v.cuadros) == 1 and v.resultado is None
    assert v.estado.cget("text").startswith("cuadro 0 de 0 calculados (en vivo)")
    v.siguiente(); v.siguiente()
    assert len(v.cuadros) == 3 and v.reproductor.indice == 2
    v.anterior()  # volver atrás muestra lo ya calculado, sin calcular más
    assert len(v.cuadros) == 3 and v.reproductor.indice == 1


def test_fin_en_vivo_calcula_hasta_el_final(raiz):
    v, datos, config = _visor_en_vivo(raiz, semilla=1)
    v.alternar()
    v.fin()
    raiz.update()
    esperado = Simulacion(crear_mundo(datos, 1), config).correr()
    assert v.resultado == esperado and not v.reproductor.reproduciendo
    assert v.reproductor.indice == esperado.ticks_total
    assert "en vivo" not in v.estado.cget("text")
    textos = [a.get_text() for a in v.dibujo.artistas() if hasattr(a, "get_text")]
    assert texto_cuadro(esperado, v.cuadros[-1], final=True) in textos  # el rótulo final dice cómo terminó
    v.alternar()  # en el final de un ensayo terminado, ▶ vuelve a empezar, como en la repetición
    assert v.reproductor.reproduciendo and v.reproductor.indice == 0


def test_reproducir_en_vivo_calcula_un_tick_por_cuadro_y_se_detiene_al_terminar(raiz):
    v, datos, config = _visor_en_vivo(raiz, semilla=2)
    v.alternar()
    for _ in range(5):
        _tic_a_mano(v)
    assert len(v.cuadros) == 6 and v.reproductor.indice == 5 and v.reproductor.reproduciendo
    total = Simulacion(crear_mundo(datos, 2), config).correr().ticks_total
    for _ in range(total + 5):
        _tic_a_mano(v)
    assert v.fuente.terminado and not v.reproductor.reproduciendo
    assert len(v.cuadros) == total + 1 and v.reproductor.indice == total
    assert v.boton_reproducir.cget("text") == "▶"


def test_cerrar_la_ventana_en_vivo_cancela_el_temporizador():
    from aco_gemelo.visor.ventana import Visor

    try:
        raiz = tk.Tk()
    except tk.TclError:
        pytest.skip("Esta máquina no tiene pantalla para abrir una ventana de Tkinter")
    v, _, _ = _visor_en_vivo(raiz)
    v.alternar()
    assert v._temporizador is not None
    raiz.destroy()
    assert v._temporizador is None


# ---------------------------------------------------------------- la línea de comandos (B-5)


def test_la_orden_visor_en_vivo_abre_el_ensayo_pedido(monkeypatch, capsys):
    import aco_gemelo.visor as visor

    abiertos = []
    monkeypatch.setattr(visor, "abrir_en_vivo", lambda *a, **k: abiertos.append((a, k)))
    assert main(["visor", "--config", str(CONFIGS / "default.yaml"), "--semilla", "3", "--en-vivo"]) == 0
    (mundo, config), argumentos = abiertos[0]
    datos = cargar(CONFIGS / "default.yaml")
    assert config == replace(config_ensayo(datos, 3), registrar=True)
    assert mundo.obstaculos == crear_mundo(datos, 3).obstaculos and mundo.meta == crear_mundo(datos, 3).meta
    assert "semilla 3" in argumentos["titulo"] and "en vivo" in argumentos["titulo"]
    assert "en vivo" in capsys.readouterr().out


@pytest.mark.parametrize("motor", ["hilos", "hilos_sincronos"])
def test_en_vivo_solo_con_el_motor_determinista(monkeypatch, capsys, motor):
    import aco_gemelo.visor as visor

    monkeypatch.setattr(visor, "abrir_en_vivo", lambda *a, **k: pytest.fail("no debía abrir la ventana"))
    assert main(["visor", "--config", str(CONFIGS / "default.yaml"), "--en-vivo", "--motor", motor]) == 2
    assert "--en-vivo usa el motor determinista" in capsys.readouterr().err


# ---------------------------------------------------------------- ronda 006 de QA: H1 y H2 (revision_qa006.md)


def _vivo_y_esperado(caso: str):
    """Una fuente en vivo y el resultado de correr el mismo ensayo entero, para cada forma de cerrar."""
    from aco_gemelo.agente import Estado

    if caso.startswith("limite_"):
        datos, config = _ensayo("default", 0, limite=int(caso.split("_")[1]))
        semilla, motivo = 0, "limite"
    elif caso == "verificada":
        datos = cargar(CONFIGS / "default.yaml")
        datos["agente"]["viajes"] = 1
        config, semilla, motivo = replace(config_ensayo(datos, 3), registrar=True), 3, "verificada"
    elif caso == "verificadora_fallo":
        (datos, config), semilla, motivo = _ensayo("aleatorio", 3), 3, "verificadora_fallo"
    else:  # abortado: la única agente falla en el tick 2 (como en test_qa_006)
        datos, config = _ensayo("default", 0, n_agentes=1)
        semilla, motivo = 0, "abortado"
    vivo = EnsayoEnVivo(crear_mundo(datos, semilla), config)
    sim = Simulacion(crear_mundo(datos, semilla), config)
    if caso == "abortado":
        for s in (vivo.sim, sim):
            agente, original = s.agentes[0], s.agentes[0].paso

            def paso(t, agente=agente, original=original):
                if t >= 2:
                    agente.estado = Estado.FALLIDA
                return original(t)

            agente.paso = paso
    return vivo, sim.correr(), motivo


CIERRES = ["limite_0", "limite_1", "limite_2", "verificada", "verificadora_fallo", "abortado"]


@pytest.mark.parametrize("caso", CIERRES)
def test_h2_el_ultimo_cuadro_llega_ya_cerrado(caso):
    """H2: al mostrar el último cuadro, el ensayo ya está cerrado: ningún paso extra sobre el mismo cuadro, en ninguna
    forma de cerrar (la prueba de QA pulsa ▶| de más y no lo distinguía)."""
    vivo, esperado, motivo = _vivo_y_esperado(caso)
    assert esperado.motivo == motivo  # el caso cubre lo que dice
    pasos = 0
    while not vivo.terminado:
        assert vivo.resultado is None
        assert vivo.avanzar()
        pasos += 1
    assert pasos == esperado.ticks_total and len(vivo.cuadros) == esperado.ticks_total + 1
    assert vivo.resultado == esperado
    assert not vivo.avanzar() and len(vivo.cuadros) == esperado.ticks_total + 1


@pytest.mark.parametrize("caso", ["limite_1", "limite_2", "verificada"])
def test_h2_en_la_ventana_sin_paso_extra(raiz, caso):
    """▶| tantas veces como ticks, y el rótulo final ya está; con ▶, la reproducción se detiene al mostrar el último."""
    from aco_gemelo.visor.ventana import Visor

    vivo, esperado, _ = _vivo_y_esperado(caso)
    v = Visor(raiz, vivo.sim.mundo, titulo="h2", fuente=vivo)
    for _ in range(esperado.ticks_total):
        v.siguiente()
    raiz.update()
    assert v.fuente.terminado and v.reproductor.indice == esperado.ticks_total
    assert "en vivo" not in v.estado.cget("text")
    textos = [a.get_text() for a in v.dibujo.artistas() if hasattr(a, "get_text")]
    assert texto_cuadro(esperado, v.cuadros[-1], final=True) in textos

    vivo2, _, _ = _vivo_y_esperado(caso)
    v2 = Visor(raiz, vivo2.sim.mundo, titulo="h2-tic", fuente=vivo2)
    v2.alternar()
    for _ in range(esperado.ticks_total):
        _tic_a_mano(v2)
    assert v2.fuente.terminado and v2.reproductor.indice == esperado.ticks_total
    assert not v2.reproductor.reproduciendo and v2._temporizador is None


def test_h1_un_solo_cuadro_terminado_no_reproduce():
    r = Reproductor(1, completo=True)
    r.alternar()
    assert not r.reproduciendo and r.indice == 0
    r = Reproductor(1, completo=False)  # en vivo, sin terminar: espera el cuadro siguiente
    r.alternar()
    assert r.reproduciendo


def test_h1_en_la_ventana_con_limite_0(raiz):
    from aco_gemelo.visor.ventana import Visor

    vivo, esperado, _ = _vivo_y_esperado("limite_0")
    assert vivo.terminado and esperado.ticks_total == 0  # con el tick por delante, abre ya cerrado
    v = Visor(raiz, vivo.sim.mundo, titulo="h1", fuente=vivo)
    raiz.update()
    v.reproductor.fijar_velocidad(1)
    v.alternar()
    # Se mira antes de update(): el primer dibujo tarda más que un intervalo y el temporizador pausaría solo, que es justo
    # el síntoma de H1 (H-A de revision_r007.md).
    assert not v.reproductor.reproduciendo and v._temporizador is None
    raiz.update()
    assert v.boton_reproducir.cget("text") == "▶" and "en pausa" in v.estado.cget("text")
