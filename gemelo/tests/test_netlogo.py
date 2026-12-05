"""Pruebas de integración con NetLogo real, sin ventana (artefacto 16; criterios 16.1–16.4 y 16.6 de D-001).

Son lentas (arrancan NetLogo) y necesitan NetLogo 7.0.4 instalado, así que se saltan en la suite normal
(C4 de ``04-critica_gemini.md``). Para correrlas, desde ``gemelo/``::

    ACO_NETLOGO=1 python -I -X utf8 -m pytest -q tests/test_netlogo.py

Las pruebas rápidas del puente, sin NetLogo, están en ``test_puente.py`` y corren siempre.
"""

from __future__ import annotations

import ast
import os
import sys
from pathlib import Path

import pytest

pytestmark = pytest.mark.skipif(not os.environ.get("ACO_NETLOGO"),
                                reason="integración con NetLogo: definir ACO_NETLOGO=1 para correrla")

NETLOGO = Path(__file__).resolve().parents[1] / "netlogo"
sys.path.insert(0, str(NETLOGO))
import comparar_paridad as CP  # noqa: E402
import correr_netlogo as C  # noqa: E402
import mutantes_paridad as M  # noqa: E402


def test_16_1_reglas_en_los_patches_choque_en_esquina_y_saturacion():
    r = C.autoprueba()
    assert r.get("esquina") == "ok" and r.get("saturacion") == "ok", r


def test_16_1_ensayo_completo_sin_las_reglas_del_mundo_de_python():
    # El puente cambia percibir, aplicar_accion, depositar y evaporar por funciones que fallan
    # (test_puente.py lo comprueba); si NetLogo las necesitara, el ensayo terminaría en error.
    r = C.correr("configs/default.yaml", 1)
    assert r["estado"].get("estado") == "terminado", r
    assert r["resultado"]["motivo"] == "verificada"


def test_16_2_usa_el_python_del_entorno():
    r = C.correr("configs/default.yaml", 1, python="", env={**os.environ, "ACO_PYTHON": sys.executable})
    assert Path(r["estado"]["python"]) == Path(sys.executable), r["estado"]


def test_16_2_sin_aco_python_para_con_un_mensaje_claro():
    env = {k: v for k, v in os.environ.items() if k != "ACO_PYTHON"}
    r = C.correr("configs/default.yaml", 1, python="", env=env)
    assert r["estado"].get("estado") == "error"
    assert "ACO_PYTHON" in r["estado"].get("mensaje", "")


def test_16_3_cruzan_tramas_percepcion_y_accion():
    """Lo que cuenta el puente cuadra con lo que NetLogo registró: una ACCION por cada PERCEPCION de los ticks,
    más las PERCEPCION del viaje de cierre (sin ACCION). Que solo crucen tramas válidas lo prueba leer_trama
    (test_puente.py, test_rechaza_tramas_malas_con_error_explicito); H4 de revision_netlogo.md."""
    r = C.correr("configs/default.yaml", 1, registro=True)
    tramas = ast.literal_eval(r["estado"]["tramas"])
    en_los_ticks = sum(len(fila[3]) for fila in r["registro"])
    assert en_los_ticks > 0 and tramas["ACCION"] == en_los_ticks
    assert tramas["PERCEPCION"] - en_los_ticks == len(r["registro"][-1][1])  # cierre: una por agente en el mundo


def test_16_4_paridad_un_caso_de_cada_tipo():
    informe = CP.comparar(CP.casos(rapido=True))
    malos = [(r["caso"], r["diferencia"]) for r in informe if not r["pasa"]]
    assert not malos


@pytest.mark.parametrize("mutante", ["redondeo_normal", "evaporar_antes", "cortar_esquinas", "otro_orden",
                                     "vecina_sin_bits"])
def test_16_4_la_paridad_detecta_los_mutantes(mutante):
    r = M.probar(mutante, CP.casos(rapido=True))
    assert r["detectado"], r


def test_16_1_cortar_esquinas_lo_detecta_tambien_la_autoprueba():
    """Las agentes descartan las direcciones que cortan una esquina antes de moverse (agente.py:266-274) y en
    los ensayos de la paridad ninguna acción fue rechazada (bloqueadas = 0, docs/informes/medidas_netlogo/
    cierres.json): la paridad ve este mutante por su tabla de reglas (decisión del operador del 2026-12-05) y la
    autoprueba de 16.1, por el choque en esquina."""
    ruta = M.escribir_mutante("cortar_esquinas")
    try:
        r = C.autoprueba(modelo=ruta)
    finally:
        ruta.unlink(missing_ok=True)
    assert r.get("esquina") == "falla", r


@pytest.mark.parametrize("cambios", [{"ensayo": {"limite": 0}}, {"ensayo": {"limite": 1}},
                                     {"ensayo": {"salida_cada": 0}}],
                         ids=["limite0", "limite1", "salida_cada0"])
def test_16_6_casos_limite_con_paridad(cambios, tmp_path):
    r = CP.comparar_caso(("limite", "default.yaml", 1, cambios), tmp_path)
    assert r["pasa"], r


def test_16_6_tick_de_16_bits_en_netlogo():
    assert C.autoprueba().get("tick16") == "ok"


def test_16_6_doble_setup_y_go_despues_del_cierre():
    r = C.ciclo("configs/default.yaml")
    estado, n_tortugas, ticks = r["doble_setup"].split()
    assert estado == "listo" and int(n_tortugas) == int(r["n_agentes"]) and ticks == "0", r
    assert r["estado"] == "terminado" and r["ticks_tras_go"] == r["ticks_al_cerrar"], r


def test_r11_3_go_antes_de_setup_da_el_mensaje_sin_error():
    """R11-3 (H3 del reporte de QA 010): como dice D-001_estados_netlogo.png, "go antes de setup: mensaje, no hace
    nada", también con el modelo recién abierto (estado = 0) y tras clear-all."""
    casos = C.go_sin_setup()
    assert set(casos) == {"recien_abierto", "tras_clear_all"}
    for nombre, r in casos.items():
        assert r.get("err") == "sin_error", (nombre, r)
        assert r.get("mensaje", "").startswith("Primero setup"), (nombre, r)
        assert r.get("estado") == "0", (nombre, r)  # no hizo nada: el estado sigue sin asignar


@pytest.mark.parametrize("semilla", [2.7, -3])
def test_16_6_semilla_invalida_para_con_un_mensaje(semilla):
    """H5 de revision_netlogo.md: como el gemelo, solo enteros >= 0 (o -1 = la del YAML)."""
    r = C.correr("configs/default.yaml", semilla)
    assert r["estado"].get("estado") == "error", r
    assert "Semilla inválida" in r["estado"].get("mensaje", "")


def test_16_6_semilla_menos_uno_es_la_del_yaml():
    """Observación de revision_netlogo2.md: tras validar la semilla (H5), −1 sigue siendo la del YAML (2026)."""
    r = C.correr("configs/default.yaml", -1)
    assert r["estado"].get("estado") == "terminado", r
    assert (r["resultado"]["motivo"], r["resultado"]["ticks_total"]) == ("verificada", 760)
