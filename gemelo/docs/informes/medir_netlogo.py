"""Costo por tick del mundo en NetLogo sin ventana (criterio 16.5 de D-001).

Uso, desde ``gemelo/``, con el Python del entorno ``aco-gemelo`` y **sin otros NetLogo corriendo**::

    python -X utf8 docs/informes/medir_netlogo.py

Método: ``correr_netlogo.correr`` (NetLogo 7.0.4 sin ventana, ``--threads 1``) corre los ensayos **uno tras
otro**: ``default.yaml`` con las semillas 1–10, ``aleatorio.yaml`` y ``puente_doble.yaml`` con la semilla 1, sin
registro por tick. El modelo mide cada tick con ``timer`` de NetLogo (resolución de 1 ms) desde que arma las
PERCEPCION hasta después de ``tick``: incluye el viaje a Python (``PUENTE.paso``: agentes y madre), aplicar
las ACCION y evaporar, y no incluye el procedimiento ``pintar`` ni el registro. Con ventana la cifra es otra
(``evidencia_netlogo.md``): esta medición es solo sin ventana. Tope de aviso: 10 ms/tick (señala, no reprueba).
Escribe ``medidas_netlogo/costo.json`` con las estadísticas de cada ensayo y las de todos los ticks juntos.
"""

from __future__ import annotations

import json
import platform
import statistics
import sys
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
GEMELO = AQUI.parents[1]
sys.path.insert(0, str(GEMELO / "netlogo"))
import correr_netlogo as C  # noqa: E402

ENSAYOS = [("default.yaml", s) for s in range(1, 11)] + [("aleatorio.yaml", 1), ("puente_doble.yaml", 1)]


def main() -> int:
    salida = {"hora_inicio": time.strftime("%Y-%m-%d %H:%M:%S %z"), "python": sys.version.split()[0],
              "maquina": platform.processor(), "netlogo": str(C.carpeta_netlogo()), "tope_aviso_ms": C.TOPE_MS,
              "ensayos": []}
    todos = []
    for yaml_, semilla in ENSAYOS:
        with tempfile.TemporaryDirectory() as tmp:
            r = C.correr(f"configs/{yaml_}", semilla, salida=tmp)
            if "error" in r:
                salida["ensayos"].append({"config": yaml_, "semilla": semilla, "error": r["error"][-300:]})
                continue
            tiempos = [float(v) for v in (Path(tmp) / "tiempos.txt").read_text(encoding="utf-8").split()]
        todos += tiempos
        e = {k: v for k, v in r["tiempos"].items() if k != "lentos"}
        salida["ensayos"].append({"config": yaml_, "semilla": semilla, "motivo": r["resultado"]["motivo"],
                                  "segundos_con_arranque": r["segundos_con_arranque"], **e})
        print(yaml_, semilla, e, flush=True)
    t = C.estadisticas(todos)
    t.pop("lentos", None)
    salida["todos_los_ticks"] = t
    salida["hora_fin"] = time.strftime("%Y-%m-%d %H:%M:%S %z")
    (AQUI / "medidas_netlogo").mkdir(exist_ok=True)
    (AQUI / "medidas_netlogo" / "costo.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1),
                                                         encoding="utf-8")
    print("todos:", t, "media", round(statistics.fmean(todos), 2) if todos else None)
    return 0 if all("error" not in e for e in salida["ensayos"]) else 1


if __name__ == "__main__":
    sys.exit(main())
