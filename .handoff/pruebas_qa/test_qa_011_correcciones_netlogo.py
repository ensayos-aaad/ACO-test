"""Pruebas de QA (ronda 011): criterios R11-1 a R11-5 y salvaguarda F-041.

Complementan `gemelo/tests/test_puente.py` (rápidas, sin NetLogo, en la suite normal de QA) cubriendo:
- R11-1 (H1): pausa creciente y tope en `correr_netlogo.correr` (éxito en intento 2 y 3, agotamiento,
  no reintento ante errores distintos de arranque) y conteo exacto en `comparar_paridad.main` + `--json`.
- R11-2 (H2): `correr_netlogo.main` con 0 ticks (código 0 y "sin ticks"), con ticks > 0 y ante error (código 1).
- R11-3 (H3): guarda `not is-string? estado` en `aco_mundo.nlogox` y lector/errores de `correr_netlogo.go_sin_setup`.
- R11-4 (H4): `comparar_paridad.medio_nivel`, `diferencia_de_reglas` y contador `q4_en_medio_nivel` en
  `comparar_caso` para `tau_max` problemáticos (0,3, 0,7, 10, 20, 100, 1e-6, 1e6), tolerancia estricta
  (`1e-8` rechazado), duplicados, fuera de rango y `ZeroDivisionError` documentado con `tau_max = 0` (H-H).
- R11-5 y F-041: etiqueta `"ticks sobre 10 ms"` en `aco_mundo.nlogox`, eliminación de `netlogo_interfaz*.png`
  y de `export-interface`, citas en `REPRODUCIR.md` y pruebas unitarias de `capturar_netlogo.ventana_tapada`
  (foco perdido y cada una de las 5 posiciones tapadas por otra ventana).
"""

from __future__ import annotations

import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from types import SimpleNamespace

import pytest
import yaml

from aco_gemelo.config import cargar, crear_mundo

GEMELO = Path(__file__).resolve().parents[2] / "gemelo"
NETLOGO_DIR = GEMELO / "netlogo"
IMAGENES_NETLOGO = GEMELO / "docs" / "divulgacion" / "imagenes" / "netlogo"
CONFIGS = GEMELO / "configs"

for ruta in (NETLOGO_DIR, IMAGENES_NETLOGO):
    if str(ruta) not in sys.path:
        sys.path.insert(0, str(ruta))

import capturar_netlogo as CAP  # noqa: E402
import comparar_paridad as CP  # noqa: E402
import correr_netlogo as C  # noqa: E402


# ------------------------------------------------------------------ R11-1 (H1)


def _escribir_salida_terminada(carpeta: Path, ticks: int = 0) -> None:
    (carpeta / "resultado.json").write_text(
        json.dumps({"motivo": "limite", "ticks_total": ticks, "verificada": False, "bloqueadas": 0}),
        encoding="utf-8",
    )
    if ticks > 0:
        (carpeta / "tiempos.txt").write_text("\n".join(["5.0"] * ticks) + "\n", encoding="utf-8")


@pytest.mark.parametrize("fallos_previos", [0, 1, 2])
def test_qa_011_r11_1_reintentos_exito_y_pausas_crecientes(monkeypatch, tmp_path, fallos_previos):
    intentos = []
    pausas = []

    def exp_falso(modelo, setup, carpeta, timeout, env=None):
        intentos.append(len(intentos) + 1)
        if len(intentos) > fallos_previos:
            _escribir_salida_terminada(carpeta, ticks=0)
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    def estado_falso(_carpeta):
        if len(intentos) <= fallos_previos:
            return {"estado": "error", "mensaje": "Extension exception: Python is not responding"}
        return {"estado": "terminado", "python": "py", "ticks": "0"}

    monkeypatch.setattr(C, "_correr_experimento", exp_falso)
    monkeypatch.setattr(C, "leer_estado", estado_falso)
    monkeypatch.setattr(C.time, "sleep", pausas.append)

    r = C.correr(CONFIGS / "default.yaml", 1, salida=tmp_path)
    assert "error" not in r
    assert len(intentos) == fallos_previos + 1
    assert r["reintentos_de_arranque"] == fallos_previos
    assert pausas == [C.PAUSA_DE_REINTENTO_S * n for n in range(1, fallos_previos + 1)]


def test_qa_011_r11_1_no_reintenta_error_distinto_de_arranque(monkeypatch, tmp_path):
    intentos = []
    pausas = []

    monkeypatch.setattr(
        C,
        "_correr_experimento",
        lambda *a, **k: (intentos.append(1) or SimpleNamespace(returncode=0, stdout="", stderr="")),
    )
    monkeypatch.setattr(C, "leer_estado", lambda _c: {"estado": "error", "mensaje": "Falta ACO_PYTHON"})
    monkeypatch.setattr(C.time, "sleep", pausas.append)

    r = C.correr(CONFIGS / "default.yaml", 1, salida=tmp_path)
    assert "error" in r
    assert len(intentos) == 1
    assert r["reintentos_de_arranque"] == 0
    assert pausas == []


def test_qa_011_r11_1_comparar_paridad_main_json_y_conteos(monkeypatch, tmp_path, capsys):
    informe = [
        {"caso": "ok-1", "ticks": 10, "motivo": "verificada", "pasa": True, "diferencia": None, "reintentos_de_arranque": 1},
        {"caso": "dif-1", "ticks": 10, "motivo": "limite", "pasa": False, "diferencia": "tick 4: feromona", "reintentos_de_arranque": 0},
        {"caso": "arr-1", "ticks": 10, "motivo": "verificada", "pasa": False, "diferencia": "NetLogo falló: Python is not responding", "reintentos_de_arranque": 2},
    ]
    monkeypatch.setattr(CP, "comparar", lambda lista, procesos, modelo=None: informe)
    destino = tmp_path / "informe.json"

    assert CP.main(["--rapido", "--json", str(destino)]) == 1
    salida = capsys.readouterr().out
    assert "1 de 3 idénticos; reintentos de arranque: 3; casos que NetLogo no pudo correr: 1" in salida
    assert "--procesos 1" in salida
    assert json.loads(destino.read_text(encoding="utf-8")) == informe

    # Si solo falla por diferencia de paridad (sin fallo de arranque), no sugiere --procesos 1
    monkeypatch.setattr(CP, "comparar", lambda lista, procesos, modelo=None: informe[:2])
    assert CP.main(["--rapido"]) == 1
    salida2 = capsys.readouterr().out
    assert "1 de 2 idénticos; reintentos de arranque: 1; casos que NetLogo no pudo correr: 0" in salida2
    assert "--procesos 1" not in salida2


# ------------------------------------------------------------------ R11-2 (H2)


def test_qa_011_r11_2_correr_netlogo_main_cero_ticks_con_ticks_y_error(monkeypatch, capsys):
    base = {
        "rc": 0,
        "estado": {"estado": "terminado", "python": "py"},
        "reintentos_de_arranque": 0,
        "resultado": {"motivo": "limite", "ticks_total": 0, "verificada": False, "bloqueadas": 0},
        "tiempos": C.estadisticas([]),
    }
    monkeypatch.setattr(C, "correr", lambda *a, **k: base)
    assert C.main(["--config", "configs/default.yaml", "--semilla", "1"]) == 0
    out0 = capsys.readouterr().out
    assert "motivo=limite ticks=0" in out0 and "ms por tick: sin ticks (0 ticks)" in out0

    con_ticks = {
        **base,
        "resultado": {"motivo": "verificada", "ticks_total": 3, "verificada": True, "bloqueadas": 0},
        "tiempos": C.estadisticas([4.0, 8.0, 12.0]),
    }
    monkeypatch.setattr(C, "correr", lambda *a, **k: con_ticks)
    assert C.main(["--config", "configs/default.yaml", "--semilla", "1"]) == 0
    out3 = capsys.readouterr().out
    assert "min=4" in out3 and "sobre el tope de 10 ms: 1 de 3" in out3

    monkeypatch.setattr(C, "correr", lambda *a, **k: {"rc": 1, "error": "fallo simulado"})
    assert C.main(["--config", "configs/default.yaml", "--semilla", "1"]) == 1
    assert "falló (rc 1): fallo simulado" in capsys.readouterr().out


# ------------------------------------------------------------------ R11-3 (H3)


def test_qa_011_r11_3_guarda_go_en_modelo_y_go_sin_setup_mock(monkeypatch):
    texto = C.MODELO.read_text(encoding="utf-8")
    assert 'if not is-string? estado or estado = "sin configurar" or estado = "error" [' in texto

    # go_sin_setup lee ambos casos y reporta error si falta el archivo
    def ok_exp(_modelo, setup, carpeta, _timeout):
        (carpeta / "go.txt").write_text(
            "estado=0\nmensaje=Primero setup (y corregir el error, si lo hay).\nerr=sin_error\n",
            encoding="utf-8",
        )
        return SimpleNamespace(returncode=0, stdout="", stderr="")

    monkeypatch.setattr(C, "_correr_experimento", ok_exp)
    res = C.go_sin_setup()
    assert set(res) == {"recien_abierto", "tras_clear_all"}
    assert all(v["err"] == "sin_error" and "Primero setup" in v["mensaje"] for v in res.values())

    monkeypatch.setattr(C, "_correr_experimento", lambda *a, **k: SimpleNamespace(returncode=1, stdout="", stderr="boom"))
    res_err = C.go_sin_setup()
    assert all("error" in v and "boom" in v["error"] for v in res_err.values())


# ------------------------------------------------------------------ R11-4 (H4)


@pytest.mark.parametrize("tau_max", [0.3, 0.7, 1.0, 3.0, 10.0, 20.0, 100.0, 255.0, 300.0, 1e-6, 1e6])
def test_qa_011_r11_4_medio_nivel_acepta_medios_y_rechaza_desvios(tau_max):
    for i in range(31):
        tau = (i / 2) * tau_max / 15
        assert CP.medio_nivel(tau, tau_max) == i
    # Desvío de 1e-8 medios niveles (por encima de abs_tol=1e-9) debe rechazarse
    desviado = ((5 + 1e-8) / 2) * tau_max / 15
    assert CP.medio_nivel(desviado, tau_max) is None


def test_qa_011_r11_4_medio_nivel_tau_max_cero_lanza_zero_division():
    with pytest.raises(ZeroDivisionError):
        CP.medio_nivel(0.0, 0.0)


@pytest.mark.parametrize("tau_max", [0.3, 0.7, 10.0, 20.0, 100.0])
def test_qa_011_r11_4_diferencia_de_reglas_y_comparar_caso_con_otros_tau_max(monkeypatch, tmp_path, tau_max):
    datos = cargar(CONFIGS / "default.yaml")
    datos["mundo"]["tau_max"] = tau_max
    ruta = tmp_path / f"tau_{tau_max}.yaml"
    ruta.write_text(yaml.safe_dump(datos, allow_unicode=True), encoding="utf-8")

    mundo = crear_mundo(datos, 1)
    mover = {(x, y, d): mundo.mover((x, y), d) for y in range(mundo.alto) for x in range(mundo.ancho) for d in range(8)}
    libre = mundo.celdas_libres()[0]
    q4 = []
    for i in range(31):
        tau = (i / 2) * tau_max / 15
        mundo._tau[libre] = tau
        q4.append((tau, mundo.feromona_q4(libre)))

    assert CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": q4}) is None
    # Duplicado (32 filas) -> rechaza
    assert "incompleta" in CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": q4 + [q4[0]]})
    # Fuera de rango (i = 31) -> rechaza
    fuera_rango = q4[:-1] + [((31 / 2) * tau_max / 15, 15)]
    assert "incompleta" in CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": fuera_rango})
    # Desviado 1e-8 -> rechaza
    desviado = list(q4)
    desviado[10] = (((10 + 1e-8) / 2) * tau_max / 15, q4[10][1])
    assert "incompleta" in CP.diferencia_de_reglas(ruta, 1, {"mover": mover, "q4": desviado})

    # Contador q4_en_medio_nivel dentro de comparar_caso
    caso = (f"tau-{tau_max}", "default.yaml", 1, {"mundo": {"tau_max": tau_max}, "ensayo": {"limite": 2}})
    falso_nl = {
        "rc": 0,
        "estado": {"estado": "terminado"},
        "segundos_con_arranque": 1.0,
        "reintentos_de_arranque": 0,
        "resultado": {},
        "tiempos": {"ticks": 0},
        "registro": [],
        "reglas": {"mover": mover, "q4": q4},
    }
    monkeypatch.setattr(CP.C, "correr", lambda *a, **k: falso_nl)
    res = CP.comparar_caso(caso, tmp_path)
    assert res["reglas"]["q4_en_medio_nivel"] == 15


# ------------------------------------------------------------------ R11-5 y F-041


def test_qa_011_r11_5_etiqueta_monitor_sin_export_interface_y_reproducir(tmp_path):
    raiz = ET.fromstring(C.MODELO.read_text(encoding="utf-8"))
    monitores = {m.attrib.get("display"): (m.text or "").strip() for m in raiz.findall(".//widgets/monitor")}
    assert monitores.get("ticks sobre 10 ms") == "length lentos"

    # Imágenes de export-interface eliminadas; las de ventana existen
    assert not (IMAGENES_NETLOGO / "netlogo_interfaz.png").exists()
    assert not (IMAGENES_NETLOGO / "netlogo_interfaz_final.png").exists()
    assert (IMAGENES_NETLOGO / "netlogo_ventana.png").exists()
    assert (IMAGENES_NETLOGO / "netlogo_ventana_final.png").exists()

    # escribir_copia ya no genera export-interface
    copia_tmp = tmp_path / "copia.nlogox"
    marca_tmp = tmp_path / "marca.txt"
    orig_copia = CAP.COPIA
    try:
        CAP.COPIA = copia_tmp
        CAP.escribir_copia(10, marca_tmp)
    finally:
        CAP.COPIA = orig_copia
    contenido = copia_tmp.read_text(encoding="utf-8")
    assert "export-interface" not in contenido
    assert "to startup" in contenido

    # REPRODUCIR.md actualizado (§2.3 y §2.9)
    repro = (GEMELO / "REPRODUCIR.md").read_text(encoding="utf-8")
    assert "578 passed, 21 skipped" in repro
    assert "--procesos 1" in repro


def test_qa_011_f041_ventana_tapada_foco_y_cinco_puntos(monkeypatch):
    marco = (100, 50, 500, 450)
    hwnd_nl = 12345
    hwnd_otro = 99999

    def _mock_user32(fg, punto_tapado=None):
        def win_from_point(pt):
            if punto_tapado is not None and (pt.x, pt.y) == punto_tapado:
                return hwnd_otro
            return hwnd_nl

        return SimpleNamespace(
            GetForegroundWindow=lambda: fg,
            WindowFromPoint=win_from_point,
            GetAncestor=lambda h, _flag: h,
        )

    # Ventana delante y sin obstrucciones -> None
    monkeypatch.setattr(CAP, "user32", _mock_user32(hwnd_nl))
    assert CAP.ventana_tapada(hwnd_nl, marco) is None

    # Otra ventana tiene el foco -> bloquea captura
    monkeypatch.setattr(CAP, "user32", _mock_user32(hwnd_otro))
    assert CAP.ventana_tapada(hwnd_nl, marco) == "otra ventana tiene el foco"

    # Cada uno de los 5 puntos tapado por otra ventana -> bloquea captura indicando cuál
    l, t, r, b = marco
    esperados = {
        "centro": ((l + r) // 2, (t + b) // 2),
        "arriba a la izquierda": (l + 20, t + 20),
        "arriba a la derecha": (r - 20, t + 20),
        "abajo a la izquierda": (l + 20, b - 20),
        "abajo a la derecha": (r - 20, b - 20),
    }
    for nombre, coord in esperados.items():
        monkeypatch.setattr(CAP, "user32", _mock_user32(hwnd_nl, punto_tapado=coord))
        motivo = CAP.ventana_tapada(hwnd_nl, marco)
        assert motivo == f"otra ventana encima, {nombre}"
