"""Pruebas rápidas del puente de NetLogo, sin NetLogo (artefacto 16; C4 de ``04-critica_gemini.md``).

Un "NetLogo simulado" hace de tablero con un ``Mundo`` propio de Python: arma las ``PERCEPCION`` en
bytes, aplica las ``ACCION`` que devuelve el puente y evapora, en el orden del diagrama
``D-001_secuencia_acordada.png``. Con eso se prueba la lógica del puente (fases, viaje de cierre,
cuentas, validación de tramas) contra el gemelo determinista. La paridad con el NetLogo real es otra
prueba (``test_netlogo.py``, lenta).
"""

from __future__ import annotations

import sys
from dataclasses import replace
from pathlib import Path

import pytest

from aco_gemelo.config import cargar, config_ensayo, crear_mundo
from aco_gemelo.madre import Modo
from aco_gemelo.motor import Simulacion
from aco_gemelo.protocolo import ID_MUNDO, Contexto, a_binario, celda_a_byte, crear, de_binario

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "netlogo"))
import puente as P  # noqa: E402

CONFIGS = Path(__file__).resolve().parents[1] / "configs"


class NetLogoSimulado:
    """El lado de NetLogo, escrito en Python con un ``Mundo`` aparte, solo para estas pruebas."""

    def __init__(self, mundo, n_agentes: int, rho: float) -> None:
        self.mundo = mundo
        self.rho = rho
        self.ctx = Contexto(mundo.ancho, mundo.alto, 8)
        self.pos = {i: mundo.inicio for i in range(1, n_agentes + 1)}
        self.ok = {i: True for i in self.pos}
        self.tick = 0

    def percepciones(self, activos: list[int]) -> list[list[int]]:
        salida = []
        for i in activos:
            otras = [c for j, c in self.pos.items() if j != i]
            msg = crear("PERCEPCION", src=ID_MUNDO, dst=i, tick=self.tick % 65536,
                        pos=celda_a_byte(self.pos[i]), ok=int(self.ok[i]),
                        vecinas=self.mundo.percibir(self.pos[i], otras))
            salida.append(list(a_binario(msg, self.ctx)))
        return salida

    def aplicar(self, acciones: list[list[int]]) -> None:
        for trama in acciones:
            msg = de_binario(bytes(trama), self.ctx)
            i = msg["src"]
            self.pos[i], self.ok[i] = self.mundo.aplicar_accion(
                self.pos[i], msg["accion"], msg["dir"], msg["deposito"])
        self.mundo.evaporar(self.rho)
        self.tick += 1

    def feromona(self) -> list[float]:
        m = self.mundo
        return [m.feromona((x, y)) for y in range(m.alto) for x in range(m.ancho)]


def correr_con_puente(mundo_py, mundo_nl, config):
    """Un ensayo completo: puente + NetLogo simulado. Devuelve (resultado, feromona por tick)."""
    puente = P.Puente(mundo_py, config)
    nl = NetLogoSimulado(mundo_nl, config.n_agentes, config.rho)
    termino, activos, nueva = puente.empezar()
    taus = []
    while not termino:
        if nueva:
            nl.pos[nueva], nl.ok[nueva] = mundo_nl.inicio, True
        acciones, termino, activos, nueva = puente.paso(nl.percepciones(activos))
        nl.aplicar(acciones)
        taus.append(nl.feromona())
    puente.cerrar(nl.percepciones(activos))
    return puente, taus


def correr_gemelo(mundo, config):
    sim = Simulacion(mundo, config)
    taus = []
    while not sim.avanzar():
        m = sim.mundo
        taus.append([m.feromona((x, y)) for y in range(m.alto) for x in range(m.ancho)])
    return sim.resultado, taus


def armar(yaml: str, semilla: int, **cambios):
    datos = cargar(CONFIGS / yaml)
    config = config_ensayo(datos, semilla)
    ensayo = {k: v for k, v in cambios.items() if k not in ("agente", "madre")}
    config = replace(config, **ensayo)
    if "madre" in cambios:
        config = replace(config, madre=replace(config.madre, **cambios["madre"]))
    if "agente" in cambios:
        config = replace(config, agente=replace(config.agente, **cambios["agente"]))
    return (lambda: crear_mundo(datos, semilla)), config


def comparar(yaml: str, semilla: int, **cambios) -> None:
    nuevo_mundo, config = armar(yaml, semilla, registrar=True, **cambios)
    esperado, taus_g = correr_gemelo(nuevo_mundo(), config)
    puente, taus_p = correr_con_puente(nuevo_mundo(), nuevo_mundo(), config)
    obtenido = P.resultado_a_dict(puente.resultado)
    esperado = P.resultado_a_dict(esperado)
    esperado.pop("feromona")
    obtenido.pop("feromona")
    assert obtenido == esperado
    assert taus_p == taus_g  # igualdad exacta, sin redondear (K2)


CASOS = [
    ("default.yaml", 1, {}),
    ("default.yaml", 7, {}),
    ("aleatorio.yaml", 3, {}),
    ("puente_doble.yaml", 2, {"limite": 1500}),
    ("default.yaml", 4, {"madre": {"modo": Modo.RESCATE}}),
    ("default.yaml", 5, {"madre": {"modo": Modo.DIFUSION}}),
    ("default.yaml", 6, {"p_perdida": 0.2, "retardo": (1, 3)}),
    ("default.yaml", 8, {"salida_cada": 0}),
    ("default.yaml", 9, {"limite": 0}),
    ("default.yaml", 10, {"limite": 1}),
    ("default.yaml", 11, {"limite": 40}),
    ("default.yaml", 2, {}),  # cierre por verificadora_fallo (16.6)
]


@pytest.mark.parametrize("yaml,semilla,cambios", CASOS, ids=[f"{y}-{s}-{c}" for y, s, c in CASOS])
def test_puente_mas_netlogo_simulado_da_lo_mismo_que_el_gemelo(yaml, semilla, cambios):
    comparar(yaml, semilla, **cambios)


def test_las_reglas_del_mundo_de_python_quedan_prohibidas():
    nuevo_mundo, config = armar("default.yaml", 1)
    puente = P.Puente(nuevo_mundo(), config)
    for nombre in P.REGLAS_DEL_MUNDO:
        with pytest.raises(RuntimeError, match="16.1"):
            getattr(puente.mundo, nombre)()


def test_cuenta_las_tramas_que_cruzan():
    nuevo_mundo, config = armar("default.yaml", 1, limite=30)
    puente, _ = correr_con_puente(nuevo_mundo(), nuevo_mundo(), config)
    assert puente.tramas["PERCEPCION"] > 0 and puente.tramas["ACCION"] > 0


def _puente_y_percepciones():
    nuevo_mundo, config = armar("default.yaml", 1, salida_cada=0)
    puente = P.Puente(nuevo_mundo(), config)
    nl = NetLogoSimulado(nuevo_mundo(), config.n_agentes, config.rho)
    _, activos, _ = puente.empezar()
    return puente, nl.percepciones(activos)


@pytest.mark.parametrize("dano", ["corta", "larga", "byte_malo", "no_entero", "otro_tipo", "texto"])
def test_rechaza_tramas_malas_con_error_explicito(dano):
    puente, percepciones = _puente_y_percepciones()
    p = list(percepciones[0])
    if dano == "corta":
        p = p[:-1]
    elif dano == "larga":
        p = p + [0]
    elif dano == "byte_malo":
        p[9] = 256
    elif dano == "no_entero":
        p[9] = 1.5
    elif dano == "otro_tipo":
        p = list(a_binario(crear("ACCION", src=ID_MUNDO, dst=1, accion=0, dir=0, deposito=0)))
    elif dano == "texto":
        p = "".join(f"{b:02x}" for b in p)
    percepciones[0] = p
    with pytest.raises(P.ErrorDeTrama):
        puente.paso(percepciones)


def test_rechaza_percepciones_que_no_son_de_los_activos_o_del_tick():
    puente, percepciones = _puente_y_percepciones()
    with pytest.raises(P.ErrorDeTrama, match="activos"):
        puente.paso(percepciones[1:])
    puente, percepciones = _puente_y_percepciones()
    msg = de_binario(bytes(percepciones[0]), puente.ctx)
    msg["tick"] = 5
    percepciones[0] = list(a_binario(msg, puente.ctx))
    with pytest.raises(P.ErrorDeTrama, match="tick"):
        puente.paso(percepciones)


def test_los_enteros_que_llegan_como_float_se_aceptan():
    puente, percepciones = _puente_y_percepciones()
    acciones, *_ = puente.paso([[float(b) for b in p] for p in percepciones])
    assert all(len(a) == 9 for a in acciones)


def test_el_tick_viaja_modulo_65536():
    puente, percepciones = _puente_y_percepciones()
    puente.tick = 65537
    msgs = [de_binario(bytes(p), puente.ctx) for p in percepciones]
    for m in msgs:
        m["tick"] = 1
    puente.paso([list(a_binario(m, puente.ctx)) for m in msgs])
    assert puente.tick == 65538


def test_orden_de_las_llamadas():
    nuevo_mundo, config = armar("default.yaml", 1)
    puente = P.Puente(nuevo_mundo(), config)
    with pytest.raises(RuntimeError, match="empezar"):
        puente.paso([])
    with pytest.raises(RuntimeError, match="no ha terminado"):
        puente.cerrar([])
    puente.empezar()
    with pytest.raises(RuntimeError, match="ya se llamó"):
        puente.empezar()


def test_el_viaje_de_cierre_no_pone_nada_en_el_canal():
    nuevo_mundo, config = armar("default.yaml", 1, limite=5)
    puente = P.Puente(nuevo_mundo(), config)
    nl = NetLogoSimulado(nuevo_mundo(), config.n_agentes, config.rho)
    termino, activos, _ = puente.empezar()
    while not termino:
        acciones, termino, activos, _ = puente.paso(nl.percepciones(activos))
        nl.aplicar(acciones)
    antes = puente.canal.trafico[0].enviados
    puente.cerrar(nl.percepciones(activos))
    assert puente.canal.trafico[0].enviados == antes
    with pytest.raises(RuntimeError, match="ya se hizo"):
        puente.cerrar(nl.percepciones(activos))


def test_escenario_trae_lo_que_necesita_netlogo():
    nuevo_mundo, config = armar("default.yaml", 1)
    mundo = nuevo_mundo()
    esc = P.Puente(mundo, config).escenario()
    assert esc[:4] == [mundo.ancho, mundo.alto, list(mundo.inicio), list(mundo.meta)]
    assert esc[4:9] == [mundo.tau_max, mundo.unidad_deposito, config.rho, config.n_agentes, config.limite]
    assert sorted(map(tuple, esc[9])) == sorted(mundo.obstaculos)
    assert esc[10] == mundo.tau0


def test_la_ruta_del_yaml_es_relativa_a_gemelo():
    assert P.ruta_config("configs/default.yaml") == CONFIGS / "default.yaml"
    assert P.ruta_config(str(CONFIGS / "default.yaml")) == CONFIGS / "default.yaml"


def test_cierres_por_los_cuatro_motivos():
    """16.6: verificada, limite y verificadora_fallo salen de CASOS; abortado se fuerza como en test_motor.py:172."""
    from aco_gemelo.agente import Estado
    from aco_gemelo.madre import ConfigMadre
    from aco_gemelo.motor.simulacion import ConfigEnsayo
    from aco_gemelo.mundo import Mundo

    def mundo():
        return Mundo(2, 1, [], inicio=(0, 0), meta=(1, 0), tau0=0.0, tau_max=1.0)

    config = ConfigEnsayo(n_agentes=1, rho=0.0, madre=ConfigMadre(modo=Modo.AUSENTE), registrar=True)
    sim = Simulacion(mundo(), config)
    sim.agentes[0].estado = Estado.FALLIDA
    esperado = sim.correr()
    puente = P.Puente(mundo(), config)
    puente.agentes[0].estado = Estado.FALLIDA
    nl = NetLogoSimulado(mundo(), 1, 0.0)
    termino, activos, _ = puente.empezar()
    assert termino == 1
    puente.cerrar(nl.percepciones(activos))
    assert puente.resultado.motivo == esperado.motivo == "abortado"
    assert P.resultado_a_dict(puente.resultado) == P.resultado_a_dict(esperado)
    motivos = set()
    for yaml, semilla, cambios in CASOS:
        nuevo_mundo, config = armar(yaml, semilla, **cambios)
        puente, _ = correr_con_puente(nuevo_mundo(), nuevo_mundo(), config)
        motivos.add(puente.resultado.motivo)
    assert {"verificada", "limite", "verificadora_fallo"} <= motivos


def test_accion_bloqueada_suma_en_bloqueadas():
    """16.6: si NetLogo rechaza un movimiento (ok = 0 en la PERCEPCION siguiente), cuenta en bloqueadas.
    Las agentes nunca intentan un movimiento inválido (agente.py:267), así que se simula el rechazo."""
    nuevo_mundo, config = armar("default.yaml", 1, salida_cada=0, registrar=True)
    puente = P.Puente(nuevo_mundo(), config)
    nl = NetLogoSimulado(nuevo_mundo(), config.n_agentes, config.rho)
    _, activos, _ = puente.empezar()
    acciones, _, activos, _ = puente.paso(nl.percepciones(activos))
    nl.aplicar(acciones)
    atendido = de_binario(bytes(acciones[0]), puente.ctx)["src"]
    percepciones = nl.percepciones(activos)
    k = activos.index(atendido)
    msg = de_binario(bytes(percepciones[k]), puente.ctx)
    msg["ok"] = 0
    percepciones[k] = list(a_binario(msg, puente.ctx))
    puente.paso(percepciones)
    assert puente.bloqueadas == 1
    assert (0, atendido, nl.pos[atendido]) in puente.historial


def test_tabla_de_reglas_de_la_paridad():
    """La tabla de reglas de comparar_paridad.py (decisión del operador del 2026-12-05) ve una regla mal y una
    tabla incompleta (N2 de revision_netlogo2.md), sin NetLogo: la tabla «de NetLogo» se arma aquí."""
    import comparar_paridad as CP  # netlogo/ ya está en sys.path (arriba)

    ruta = CONFIGS / "default.yaml"
    mundo = crear_mundo(cargar(ruta), 1)
    mover = {(x, y, d): mundo.mover((x, y), d) for y in range(mundo.alto) for x in range(mundo.ancho) for d in range(8)}
    q4 = []
    libre = mundo.celdas_libres()[0]
    for i in range(31):
        tau = (i / 2) * mundo.tau_max / 15
        mundo._tau[libre] = tau
        q4.append((tau, mundo.feromona_q4(libre)))
    assert CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": q4}) is None
    assert "incompleta" in CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": []})
    assert "incompleta" in CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": q4[::2]})  # solo niveles enteros
    malo = dict(mover)
    clave = next(k for k, v in mover.items() if v is None)
    malo[clave] = (0, 0)
    assert "regla mover" in CP.diferencia_de_reglas(ruta, 1, {"mover": malo, "q4": q4})
    con_redondeo_normal = [(tau, int(15 * tau / mundo.tau_max + 0.5)) for tau, _ in q4]
    assert "regla q4" in CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": con_redondeo_normal})


@pytest.mark.parametrize("tau_max", [10.0, 20.0, 100.0, 0.3, 0.7, 1.0, 300.0])
def test_r11_4_tabla_de_q4_con_otros_tau_max(tau_max, tmp_path):
    """R11-4 (H4 del reporte de QA 010): con tau_max 10, 20, 100, 0,3 o 0,7 la tabla correcta de q4 se rechazaba
    por igualdad exacta de flotantes. Los tau se arman con el mismo orden de operaciones que ``escribir-reglas``
    del modelo, (i / 2) * tau-max / 15, que el revisor comprobó igual bit a bit a lo que escribe NetLogo."""
    import comparar_paridad as CP

    ruta = CP.escribir_yaml("default.yaml", {"mundo": {"tau_max": tau_max}}, tmp_path, f"tau{tau_max}")
    mundo = crear_mundo(cargar(ruta), 1)
    assert mundo.tau_max == tau_max
    mover = {(x, y, d): mundo.mover((x, y), d) for y in range(mundo.alto) for x in range(mundo.ancho) for d in range(8)}
    libre = mundo.celdas_libres()[0]
    q4 = []
    for i in range(31):
        tau = (i / 2) * tau_max / 15
        mundo._tau[libre] = tau
        q4.append((tau, mundo.feromona_q4(libre)))
    assert CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": q4}) is None
    # Sigue viendo una tabla incompleta, un valor que no cae en medio nivel y un nivel equivocado.
    assert "incompleta" in CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": q4[1:]})
    # A 1e-6 relativo de un medio nivel (3e-5 de medio nivel en el último): con una tolerancia floja pasaría (H-B).
    fuera = q4[:-1] + [(q4[-1][0] * (1 + 1e-6), q4[-1][1])]
    assert "incompleta" in CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": fuera})
    mal = q4[:3] + [(q4[3][0], q4[3][1] + 1)] + q4[4:]
    assert "regla q4" in CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": mal})
    # El contador del informe usa la misma regla: 15 de los 31 son medios niveles impares.
    assert sum(1 for tau, _ in q4 if CP.medio_nivel(tau, tau_max) in range(1, 31, 2)) == 15


class _Completado:
    returncode = 0
    stdout = stderr = ""


def test_r11_1_reintento_de_arranque_con_pausa_y_tope(monkeypatch, tmp_path):
    """R11-1 (H1 del reporte de QA 010): el error "Python is not responding" se reintenta con una pausa creciente
    y sin pasar el tope; los demás estados no se reintentan. Sin NetLogo: el experimento y el estado son falsos."""
    import correr_netlogo as C

    llamadas, pausas = [], []
    monkeypatch.setattr(C, "_correr_experimento", lambda *a, **k: llamadas.append(1) or _Completado())
    monkeypatch.setattr(C, "leer_estado", lambda carpeta: {"estado": "error", "mensaje": "Python is not responding"})
    monkeypatch.setattr(C.time, "sleep", pausas.append)
    r = C.correr(CONFIGS / "default.yaml", 1, salida=tmp_path)
    assert len(llamadas) == C.REINTENTOS_DE_ARRANQUE + 1
    assert r["reintentos_de_arranque"] == C.REINTENTOS_DE_ARRANQUE
    assert pausas == [C.PAUSA_DE_REINTENTO_S * n for n in range(1, C.REINTENTOS_DE_ARRANQUE + 1)]
    assert all(p > 0 for p in pausas)
    llamadas.clear(), pausas.clear()
    monkeypatch.setattr(C, "leer_estado", lambda carpeta: {"estado": "error", "mensaje": "Semilla inválida"})
    C.correr(CONFIGS / "default.yaml", 1, salida=tmp_path)
    assert len(llamadas) == 1 and pausas == []


def test_r11_1_la_linea_final_cuenta_reintentos_y_fallos_de_arranque(monkeypatch, capsys):
    """R11-1: la salida de comparar_paridad.py dice cuántos reintentos hubo y cuántos casos no corrieron."""
    import comparar_paridad as CP

    informe = [{"caso": "a", "ticks": 3, "motivo": "limite", "pasa": True, "diferencia": None, "reintentos_de_arranque": 1},
               {"caso": "b", "ticks": 3, "motivo": "limite", "pasa": False, "reintentos_de_arranque": 2,
                "diferencia": "NetLogo falló: Python is not responding"}]
    monkeypatch.setattr(CP, "comparar", lambda lista, procesos, modelo=None: informe)
    assert CP.main(["--rapido"]) == 1
    salida = capsys.readouterr().out
    assert "1 de 2 idénticos; reintentos de arranque: 3; casos que NetLogo no pudo correr: 1" in salida
    assert "--procesos 1" in salida
    monkeypatch.setattr(CP, "comparar", lambda lista, procesos, modelo=None: informe[:1])
    assert CP.main(["--rapido"]) == 0
    salida = capsys.readouterr().out
    assert "casos que NetLogo no pudo correr: 0" in salida and "--procesos 1" not in salida


def test_r11_2_linea_de_comandos_con_cero_ticks(monkeypatch, capsys):
    """R11-2 (H2 del reporte de QA 010): con limite 0, correr_netlogo.py termina con código 0 y dice "sin ticks"."""
    import correr_netlogo as C

    falso = {"rc": 0, "estado": {"estado": "terminado", "python": "py"}, "reintentos_de_arranque": 0,
             "resultado": {"motivo": "limite", "ticks_total": 0, "verificada": False, "bloqueadas": 0},
             "tiempos": C.estadisticas([])}
    monkeypatch.setattr(C, "correr", lambda *a, **k: falso)
    assert C.main(["--config", "configs/default.yaml", "--semilla", "1"]) == 0
    assert "sin ticks (0 ticks)" in capsys.readouterr().out


def _nl_falso(reglas=None, error=None, reintentos=0):
    """Lo que devolvería ``correr_netlogo.correr`` sin correr NetLogo: un error de arranque o un ensayo sin ticks."""
    if error:
        return {"rc": 0, "estado": {"estado": "error"}, "segundos_con_arranque": 1.0,
                "reintentos_de_arranque": reintentos, "error": error}
    return {"rc": 0, "estado": {"estado": "terminado"}, "segundos_con_arranque": 1.0, "reintentos_de_arranque": reintentos,
            "resultado": {}, "tiempos": {"ticks": 0}, "registro": [], "reglas": reglas}


def test_r11_4_contador_de_medios_niveles_en_comparar_caso(monkeypatch, tmp_path):
    """H-A de revision_r011.md: el contador ``q4_en_medio_nivel`` de ``comparar_caso`` (no una cuenta aparte) da 15
    con tau_max 10, donde el contador de 50f03b7 daba 14."""
    import comparar_paridad as CP

    caso = ("tau10", "default.yaml", 1, {"mundo": {"tau_max": 10.0}, "ensayo": {"limite": 3}})
    mundo = crear_mundo(cargar(CP.escribir_yaml(*caso[1:2], caso[3], tmp_path, "previo")), 1)
    q4 = [((i / 2) * 10.0 / 15, 0) for i in range(31)]
    monkeypatch.setattr(CP.C, "correr", lambda *a, **k: _nl_falso({"mover": {}, "q4": q4}))
    r = CP.comparar_caso(caso, tmp_path)
    assert mundo.tau_max == 10.0
    assert r["reglas"]["q4_en_medio_nivel"] == 15


def test_r11_1_comparar_caso_cuenta_reintentos_de_un_arranque_fallido(monkeypatch, tmp_path, capsys):
    """H-C de revision_r011.md: un caso que no arranca lleva sus reintentos al informe, y en la línea final una
    diferencia de paridad no se cuenta como "NetLogo no pudo correr"."""
    import comparar_paridad as CP

    caso = ("arranque", "default.yaml", 1, {"ensayo": {"limite": 3}})
    monkeypatch.setattr(CP.C, "correr", lambda *a, **k: _nl_falso(error="Python is not responding", reintentos=2))
    r = CP.comparar_caso(caso, tmp_path)
    assert r["pasa"] is False and r["reintentos_de_arranque"] == 2
    assert r["diferencia"].startswith("NetLogo falló")
    distinto = {"caso": "d", "ticks": 3, "motivo": "limite", "pasa": False, "reintentos_de_arranque": 0,
                "diferencia": "tick 2: feromona de la celda 5"}
    monkeypatch.setattr(CP, "comparar", lambda lista, procesos, modelo=None: [r, distinto])
    assert CP.main(["--rapido"]) == 1
    salida = capsys.readouterr().out
    assert "0 de 2 idénticos; reintentos de arranque: 2; casos que NetLogo no pudo correr: 1" in salida

