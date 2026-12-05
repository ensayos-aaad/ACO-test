"""Cierres y acciones bloqueadas en los casos de la paridad (apoyo de 16.4 y 16.6 de D-001).

Uso, desde ``gemelo/``::

    python -X utf8 docs/informes/cierres_netlogo.py

Corre con el gemelo determinista (no con NetLogo: la paridad de ``medidas_netlogo/paridad_completa.json`` mostró que
los dos dan el mismo ``Resultado``) los 70 casos de ``comparar_paridad.casos()`` y, aparte, los 3 YAML con las
semillas 1–39. Cuenta los motivos de cierre y suma ``bloqueadas``. Escribe ``medidas_netlogo/cierres.json``.
"""

from __future__ import annotations

import collections
import json
import sys
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
GEMELO = AQUI.parents[1]
sys.path.insert(0, str(GEMELO))
sys.path.insert(0, str(GEMELO / "netlogo"))

from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.motor import Simulacion  # noqa: E402
import comparar_paridad as CP  # noqa: E402


def correr(ruta: Path, semilla: int):
    datos = cargar(ruta)
    return Simulacion(crear_mundo(datos, semilla), config_ensayo(datos, semilla)).correr()


def main() -> int:
    salida: dict = {"hora": time.strftime("%Y-%m-%d %H:%M:%S %z")}
    with tempfile.TemporaryDirectory() as tmp:
        casos = []
        for nombre, base, semilla, cambios in CP.casos():
            r = correr(CP.escribir_yaml(base, cambios, Path(tmp), nombre), semilla)
            casos.append((nombre, r.motivo, r.bloqueadas))
    salida["paridad_70"] = {"motivos": dict(collections.Counter(m for _, m, _ in casos)),
                            "bloqueadas_total": sum(b for _, _, b in casos)}
    semillas = []
    for base in ("default.yaml", "aleatorio.yaml", "puente_doble.yaml"):
        for s in range(1, 40):
            r = correr(GEMELO / "configs" / base, s)
            semillas.append((base, s, r.motivo, r.bloqueadas))
    salida["semillas_1_39"] = {"motivos": dict(collections.Counter(m for _, _, m, _ in semillas)),
                               "bloqueadas_total": sum(b for *_, b in semillas),
                               "abortados": [(b, s) for b, s, m, _ in semillas if m == "abortado"]}
    (AQUI / "medidas_netlogo" / "cierres.json").write_text(json.dumps(salida, ensure_ascii=False, indent=1),
                                                           encoding="utf-8")
    print(json.dumps(salida, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
