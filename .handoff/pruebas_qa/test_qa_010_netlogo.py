"""Pruebas de QA (ronda 010): artefacto 16 — mundo en NetLogo y puente Python.

Complementan `gemelo/tests/test_puente.py` (sin requerir NetLogo, rápidas en la suite normal de QA) cubriendo:
- Contrato estático de `aco_mundo.nlogox`: XML válido, R1 (0 rastros de Ants de Wilensky), anclas únicas
  de los 5 mutantes en `mutantes_paridad.MUTANTES` y widgets declarados en D-001.
- Validación estricta de tramas en `puente.leer_trama` y `Puente._recibir_percepciones` (16.3): rechazo de
  `bool`, `NaN`/`Inf`, bytes negativos, `src` distinto de `ID_MUNDO`, `dst` desordenados o duplicados, bits
  reservados alterados (ida y vuelta), `tick` inválido también en `cerrar()` y orden estricto de llamadas.
- Paridad exacta con `NetLogoSimulado` fuera de `test_puente.CASOS`: `formato="json"` en los 4 modos,
  `n_agentes=1`, `salida_cada=3`, `salida_cada=0` con `limite=0`, mundo `PERSONALIZADO` con `rescate` +
  pérdida y retardo, `radio=2` con `difusion`, y guardado JSON con `guardar_resultado()`.
- Viaje de cierre (K1 de D-001): acción bloqueada (`ok=0`) en el **último tick** antes del cierre se refleja
  exactamente en `resultado.bloqueadas` y `resultado.historial`, y los métodos del `Mundo` de Python siguen
  prohibidos durante todo el ciclo de vida.
- Lectores y comparadores (`correr_netlogo.py` y `comparar_paridad.py`): `estadisticas` (incluyendo tope de
  50 en `lentos`), `leer_estado`, `leer_registro`, `leer_reglas`, rechazo CLI de semillas negativas,
  conteo 70/7 de `casos()`, detección en `primera_diferencia` (bytes `PERCEPCION`, 1 ulp, largo) y
  `diferencia_de_reglas` en los 3 YAML.
"""

from __future__ import annotations

import json
import math
import re
import sys
import xml.etree.ElementTree as ET
from dataclasses import replace
from pathlib import Path

import pytest

from aco_gemelo.config import cargar, config_ensayo, crear_mundo
from aco_gemelo.madre import Modo
from aco_gemelo.motor import Simulacion
from aco_gemelo.protocolo import ID_MUNDO, Contexto, a_binario, celda_a_byte, crear, de_binario

GEMELO = Path(__file__).resolve().parents[2] / "gemelo"
NETLOGO_DIR = GEMELO / "netlogo"
CONFIGS = GEMELO / "configs"

if str(NETLOGO_DIR) not in sys.path:
    sys.path.insert(0, str(NETLOGO_DIR))

import comparar_paridad as CP  # noqa: E402
import correr_netlogo as C  # noqa: E402
import mutantes_paridad as M  # noqa: E402
import puente as P  # noqa: E402


class _NetLogoSimuladoQA:
    """Tablero mínimo en Python para ejercitar `Puente` sin depender de NetLogo."""

    def __init__(self, mundo, n_agentes: int, rho: float) -> None:
        self.mundo = mundo
        self.rho = rho
        self.ctx = Contexto(mundo.ancho, mundo.alto, 8)
        self.pos = {i: mundo.inicio for i in range(1, n_agentes + 1)}
        self.ok = {i: True for i in self.pos}
        self.tick = 0

    def percepciones(self, activos: list[int], forzar_ok: dict[int, int] | None = None) -> list[list[int]]:
        forzar_ok = forzar_ok or {}
        salida = []
        for i in activos:
            otras = [c for j, c in self.pos.items() if j != i]
            ok_val = forzar_ok.get(i, int(self.ok[i]))
            msg = crear(
                "PERCEPCION",
                src=ID_MUNDO,
                dst=i,
                tick=self.tick % 65536,
                pos=celda_a_byte(self.pos[i]),
                ok=ok_val,
                vecinas=self.mundo.percibir(self.pos[i], otras),
            )
            salida.append(list(a_binario(msg, self.ctx)))
        return salida

    def aplicar(self, acciones: list[list[int]]) -> None:
        for trama in acciones:
            msg = de_binario(bytes(trama), self.ctx)
            i = msg["src"]
            self.pos[i], self.ok[i] = self.mundo.aplicar_accion(
                self.pos[i], msg["accion"], msg["dir"], msg["deposito"]
            )
        self.mundo.evaporar(self.rho)
        self.tick += 1

    def feromona(self) -> list[float]:
        m = self.mundo
        return [m.feromona((x, y)) for y in range(m.alto) for x in range(m.ancho)]


def _armar(yaml_nombre: str, semilla: int, mundo_override: dict | None = None, **cambios):
    datos = cargar(CONFIGS / yaml_nombre)
    if mundo_override is not None:
        escalas = {k: v for k, v in (datos.get("mundo") or {}).items() if k in ("tau_max", "unidad_deposito")}
        datos["mundo"] = {**mundo_override, **escalas}
    config = config_ensayo(datos, semilla)
    ensayo = {k: v for k, v in cambios.items() if k not in ("agente", "madre")}
    config = replace(config, **ensayo)
    if "madre" in cambios:
        config = replace(config, madre=replace(config.madre, **cambios["madre"]))
    if "agente" in cambios:
        config = replace(config, agente=replace(config.agente, **cambios["agente"]))
    return (lambda: crear_mundo(datos, semilla)), config


def _correr_paridad_simulada(nuevo_mundo, config):
    sim = Simulacion(nuevo_mundo(), config)
    taus_g = []
    while not sim.avanzar():
        m = sim.mundo
        taus_g.append([m.feromona((x, y)) for y in range(m.alto) for x in range(m.ancho)])

    puente = P.Puente(nuevo_mundo(), config)
    nl = _NetLogoSimuladoQA(nuevo_mundo(), config.n_agentes, config.rho)
    termino, activos, nueva = puente.empezar()
    taus_p = []
    while not termino:
        if nueva:
            nl.pos[nueva], nl.ok[nueva] = nl.mundo.inicio, True
        acciones, termino, activos, nueva = puente.paso(nl.percepciones(activos))
        nl.aplicar(acciones)
        taus_p.append(nl.feromona())
    puente.cerrar(nl.percepciones(activos))
    return sim.resultado, taus_g, puente, taus_p


# ------------------------------------------------------------------ 1. Contrato estático del modelo


def test_qa_010_modelo_xml_valido_r1_y_widgets():
    texto = C.MODELO.read_text(encoding="utf-8")
    raiz = ET.fromstring(texto)
    assert raiz.tag == "model"
    assert raiz.attrib.get("version") == "NetLogo 7.0.4"

    # R1: 0 rastros del modelo Ants de Wilensky
    for termino in ("diffuse", "chemical", "nest-scent", "food", "wilensky"):
        assert re.search(termino, texto, re.IGNORECASE) is None, f"R1 violado: aparece {termino!r}"

    # Widgets esenciales (D-001 + nota 1 de 07b)
    inputs = {el.attrib.get("variable") for el in raiz.findall(".//widgets/input")}
    assert {"config", "semilla", "ruta-python"} <= inputs
    botones = list(raiz.findall(".//widgets/button"))
    por_texto = {(b.text or "").strip(): b for b in botones}
    assert "setup" in por_texto and "go" in por_texto
    assert por_texto["go"].attrib.get("disableUntilTicks") == "true"


def test_qa_010_anclas_mutantes_unicas_en_modelo():
    texto = C.MODELO.read_text(encoding="utf-8")
    assert set(M.MUTANTES) == {"redondeo_normal", "evaporar_antes", "cortar_esquinas", "otro_orden", "vecina_sin_bits"}
    for nombre, (original, cambio) in M.MUTANTES.items():
        assert original != cambio
        assert texto.count(original) == 1, f"ancla del mutante {nombre} no aparece exactamente una vez"


# ------------------------------------------------------------------ 2. Validación estricta de tramas (16.3)


def _puente_listo():
    nuevo_mundo, config = _armar("default.yaml", 1, salida_cada=0)
    puente = P.Puente(nuevo_mundo(), config)
    nl = _NetLogoSimuladoQA(nuevo_mundo(), config.n_agentes, config.rho)
    _, activos, _ = puente.empezar()
    return puente, nl, activos


@pytest.mark.parametrize("mal_valor", [True, False, -1, 256, float("nan"), float("inf"), float("-inf"), None, "0"])
def test_qa_010_leer_trama_rechaza_valores_no_byte(mal_valor):
    puente, nl, activos = _puente_listo()
    trama = list(nl.percepciones(activos)[0])
    trama[9] = mal_valor
    with pytest.raises(P.ErrorDeTrama):
        P.leer_trama(trama, "PERCEPCION", puente.ctx)


def test_qa_010_leer_trama_rechaza_bits_reservados_en_ida_y_vuelta():
    puente, nl, activos = _puente_listo()
    trama = list(nl.percepciones(activos)[0])
    # Byte 8: bit 7 es ok; bits 0..6 son reservados y deben ser 0 al recodificar
    trama[8] |= 0x01
    with pytest.raises(P.ErrorDeTrama, match="volver a codificarla"):
        P.leer_trama(trama, "PERCEPCION", puente.ctx)


def test_qa_010_rechaza_src_invalido_orden_y_duplicados():
    puente, nl, activos = _puente_listo()
    ps = nl.percepciones(activos)

    # Orden invertido de destinos
    with pytest.raises(P.ErrorDeTrama, match="activos"):
        puente.paso(list(reversed(ps)))

    # Destino duplicado
    with pytest.raises(P.ErrorDeTrama, match="activos"):
        puente.paso([ps[0]] * len(ps))

    # src distinto de ID_MUNDO
    msg = de_binario(bytes(ps[0]), puente.ctx)
    msg["src"] = 1
    ps_malo = list(ps)
    ps_malo[0] = list(a_binario(msg, puente.ctx))
    with pytest.raises(P.ErrorDeTrama, match="src"):
        puente.paso(ps_malo)

    # Contenedor no lista
    with pytest.raises(P.ErrorDeTrama):
        puente.paso({"percepciones": ps})


def test_qa_010_cerrar_tambien_valida_tramas_y_orden_de_llamadas(tmp_path):
    nuevo_mundo, config = _armar("default.yaml", 1, limite=2, salida_cada=0)
    puente = P.Puente(nuevo_mundo(), config)
    nl = _NetLogoSimuladoQA(nuevo_mundo(), config.n_agentes, config.rho)

    with pytest.raises(RuntimeError, match="viaje de cierre"):
        puente.guardar_resultado(tmp_path / "res.json")

    termino, activos, _ = puente.empezar()
    while not termino:
        acciones, termino, activos, _ = puente.paso(nl.percepciones(activos))
        nl.aplicar(acciones)

    # Llamar paso() una vez terminado falla pidiendo cerrar()
    with pytest.raises(RuntimeError, match="cerrar"):
        puente.paso(nl.percepciones(activos))

    # cerrar() rechaza tick equivocado y contenedor no lista
    ps_final = nl.percepciones(activos)
    msg = de_binario(bytes(ps_final[0]), puente.ctx)
    msg["tick"] = (puente.tick + 1) % 65536
    ps_tick_malo = [list(a_binario(msg, puente.ctx))] + ps_final[1:]
    with pytest.raises(P.ErrorDeTrama, match="tick"):
        puente.cerrar(ps_tick_malo)
    with pytest.raises(P.ErrorDeTrama):
        puente.cerrar("no es lista")

    # Cierre válido y guardado JSON
    resumen = puente.cerrar(ps_final)
    assert resumen[0] == P.CODIGO_MOTIVO["limite"] and resumen[1] == 2
    salida_json = tmp_path / "resultado.json"
    puente.guardar_resultado(salida_json)
    assert json.loads(salida_json.read_text(encoding="utf-8")) == P.resultado_a_dict(puente.resultado)

    # Reglas del Mundo de Python siguen prohibidas incluso tras cerrar()
    for nombre in P.REGLAS_DEL_MUNDO:
        with pytest.raises(RuntimeError, match="16.1"):
            getattr(puente.mundo, nombre)()


# ------------------------------------------------------------------ 3. Paridad ampliada y viaje de cierre (K1)


@pytest.mark.parametrize(
    "yaml_nombre,semilla,mundo_override,cambios",
    [
        ("default.yaml", 1, None, {"formato": "json", "madre": {"modo": Modo.RESCATE}, "limite": 80}),
        ("default.yaml", 2, None, {"formato": "json", "madre": {"modo": Modo.DIFUSION}, "limite": 80}),
        ("default.yaml", 3, None, {"formato": "json", "madre": {"modo": Modo.AUSENTE}, "limite": 80}),
        ("default.yaml", 1, None, {"n_agentes": 1, "limite": 100}),
        ("default.yaml", 4, None, {"salida_cada": 3, "limite": 80}),
        ("default.yaml", 1, None, {"salida_cada": 0, "limite": 0}),
        ("default.yaml", 1, None, {"radio": 2, "madre": {"modo": Modo.DIFUSION}, "limite": 80}),
        (
            "default.yaml",
            2,
            CP.PERSONALIZADO,
            {"madre": {"modo": Modo.RESCATE}, "p_perdida": 0.25, "retardo": (1, 3), "limite": 120},
        ),
    ],
    ids=[
        "json-rescate",
        "json-difusion",
        "json-ausente",
        "1-agente",
        "salida_cada-3",
        "salida_cada0-limite0",
        "radio2-difusion",
        "personalizado-rescate-perdida",
    ],
)
def test_qa_010_paridad_simulada_casos_extendidos(yaml_nombre, semilla, mundo_override, cambios):
    nuevo_mundo, config = _armar(yaml_nombre, semilla, mundo_override=mundo_override, registrar=True, **cambios)
    esperado, taus_g, puente, taus_p = _correr_paridad_simulada(nuevo_mundo, config)
    obt = P.resultado_a_dict(puente.resultado)
    esp = P.resultado_a_dict(esperado)
    obt.pop("feromona")
    esp.pop("feromona")
    assert obt == esp
    assert taus_p == taus_g


def test_qa_010_viaje_de_cierre_registra_bloqueada_e_historial_del_ultimo_tick():
    """K1 de D-001: si la última acción antes del cierre falla (ok=0), el viaje de cierre debe contarla."""
    nuevo_mundo, config = _armar("default.yaml", 1, limite=3, salida_cada=0, registrar=True)
    puente = P.Puente(nuevo_mundo(), config)
    nl = _NetLogoSimuladoQA(nuevo_mundo(), config.n_agentes, config.rho)
    termino, activos, _ = puente.empezar()
    ultimas_acciones = []
    while not termino:
        ultimas_acciones, termino, activos, _ = puente.paso(nl.percepciones(activos))
        nl.aplicar(ultimas_acciones)

    atendidos = [de_binario(bytes(a), puente.ctx)["src"] for a in ultimas_acciones]
    assert len(atendidos) >= 2
    forzados = {atendidos[0]: 0, atendidos[1]: 0}
    antes_enviados = puente.canal.trafico[0].enviados
    resumen = puente.cerrar(nl.percepciones(activos, forzar_ok=forzados))

    assert puente.canal.trafico[0].enviados == antes_enviados  # cierre no mete PERCEPCION al canal
    assert puente.resultado.bloqueadas == 2
    assert resumen[4] == 2
    # El historial debe contener las posiciones del último tick (t = 2) para todos los atendidos
    ultimo_tick_hist = [(i, pos) for t, i, pos in puente.resultado.historial if t == 2]
    assert ultimo_tick_hist == [(i, nl.pos[i]) for i in sorted(atendidos)]


# ------------------------------------------------------------------ 4. Lectores y utilidades de netlogo/


def test_qa_010_correr_netlogo_estadisticas_y_lectores(tmp_path):
    assert C.estadisticas([]) == {"ticks": 0}
    tiempos = [float(i) for i in range(1, 101)]
    st = C.estadisticas(tiempos, tope=10.0)
    assert st["ticks"] == 100
    assert st["min"] == 1.0 and st["max"] == 100.0
    assert st["mediana"] == 50.5 and st["sobre_tope"] == 90
    assert len(st["lentos"]) == 50  # tope de 50 entradas en el resumen

    assert C.leer_estado(tmp_path) == {}
    (tmp_path / "estado.txt").write_text("estado=terminado\npython=C:/a=b/python.exe\nsin_igual\n", encoding="utf-8")
    assert C.leer_estado(tmp_path) == {"estado": "terminado", "python": "C:/a=b/python.exe"}

    reg = tmp_path / "registro.txt"
    reg.write_text("0|1,2,3,1;2,0,1,0|0.0 0.25 1.0|0,254,1;0,254,2\n", encoding="utf-8")
    assert C.leer_registro(reg) == [(0, [(1, 2, 3, 1), (2, 0, 1, 0)], [0.0, 0.25, 1.0], [[0, 254, 1], [0, 254, 2]])]

    reglas = tmp_path / "reglas.txt"
    reglas.write_text("m 0 0 0 -1 -1\nm 0 0 1 1 0\nq 0.0 0\nq 0.03333333333333333 0\n", encoding="utf-8")
    leidas = C.leer_reglas(reglas)
    assert leidas["mover"] == {(0, 0, 0): None, (0, 0, 1): (1, 0)}
    assert leidas["q4"] == [(0.0, 0), (0.03333333333333333, 0)]


@pytest.mark.parametrize("semilla", ["-1", "-5"])
def test_qa_010_correr_netlogo_cli_rechaza_semilla_negativa(semilla):
    with pytest.raises(SystemExit) as exc:
        C.main(["--config", "configs/default.yaml", "--semilla", semilla])
    assert exc.value.code == 2


def test_qa_010_comparar_paridad_casos_y_primera_diferencia():
    completos = CP.casos(rapido=False)
    rapidos = CP.casos(rapido=True)
    assert len(completos) == 70
    assert len(rapidos) == 7
    assert all(c[2] == 1 for c in rapidos)

    base_g = [(0, [(1, 0, 0, 1)], [0.0, 0.5], [[0, 254, 1, 0, 0, 0, 0, 0, 128] + [48] * 9])]
    assert CP.primera_diferencia(base_g, base_g) is None

    # Diferencia solo en los bytes de PERCEPCION (H1): debe detectarse aunque agentes y feromona coincidan
    mal_bytes = [(0, [(1, 0, 0, 1)], [0.0, 0.5], [[0, 254, 1, 0, 0, 0, 0, 0, 128] + [0] * 9])]
    assert "PERCEPCION" in CP.primera_diferencia(base_g, mal_bytes)

    # Diferencia de 1 ulp en feromona (igualdad exacta sin tolerancia)
    mal_ulp = [(0, [(1, 0, 0, 1)], [0.0, math.nextafter(0.5, 1.0)], base_g[0][3])]
    assert "feromona" in CP.primera_diferencia(base_g, mal_ulp)

    # Diferencia en agentes y en largo
    mal_ag = [(0, [(1, 0, 0, 0)], [0.0, 0.5], base_g[0][3])]
    assert "agentes" in CP.primera_diferencia(base_g, mal_ag)
    assert "ticks registrados" in CP.primera_diferencia(base_g, [])


@pytest.mark.parametrize("yaml_nombre", ["default.yaml", "aleatorio.yaml", "puente_doble.yaml"])
def test_qa_010_diferencia_de_reglas_en_los_tres_yaml(yaml_nombre):
    ruta = CONFIGS / yaml_nombre
    mundo = crear_mundo(cargar(ruta), 1)
    mover = {(x, y, d): mundo.mover((x, y), d) for y in range(mundo.alto) for x in range(mundo.ancho) for d in range(8)}
    libre = mundo.celdas_libres()[0]
    q4 = []
    for i in range(31):
        tau = (i / 2) * mundo.tau_max / 15
        mundo._tau[libre] = tau
        q4.append((tau, mundo.feromona_q4(libre)))
    assert CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": q4}) is None

    incompleto = dict(mover)
    incompleto.pop((0, 0, 0))
    assert "incompleta" in CP.diferencia_de_reglas(ruta, 1, {"mover": incompleto, "q4": q4})
