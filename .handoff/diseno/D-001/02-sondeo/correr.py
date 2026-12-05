"""Corre el sondeo de la ronda D-001 con NetLogo sin ventana y guarda `resultado.json` aquí.

Uso, desde la raíz del repositorio, con el Python del entorno del gemelo (el mismo que usará NetLogo):
    <python> -I -X utf8 .handoff/diseno/D-001/02-sondeo/correr.py

Variable de entorno opcional: NETLOGO (carpeta de NetLogo 7.0.4).
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[3]
NETLOGO = Path(os.environ.get("NETLOGO", "C:/Program Files/NetLogo 7.0.4"))


def barra(p: Path) -> str:
    return str(p).replace("\\", "/")


def main() -> int:
    salida = AQUI / "resultado.json"
    setup = (f'sondear "{barra(Path(sys.executable))}" "{barra(RAIZ / "gemelo")}" "{barra(AQUI)}" '
             f'"{barra(salida)}"')
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<experiments><experiment name="sondeo" repetitions="1" '
           'sequentialRunOrder="true" runMetricsEveryStep="false" timeLimit="1">'
           f'<setup>{setup}</setup><go>esperar</go><metrics><metric>0</metric></metrics>'
           '</experiment></experiments>\n')
    with tempfile.TemporaryDirectory() as tmp:
        exp = Path(tmp) / "exp.xml"
        exp.write_text(xml, encoding="utf-8")
        java = NETLOGO / "runtime" / "bin" / "java.exe"
        orden = [str(java), "-XX:MaxRAMPercentage=50", "-Dfile.encoding=UTF-8",
                 f"-Dnetlogo.extensions.dir={NETLOGO / 'extensions'}",
                 "--add-exports=java.base/java.lang=ALL-UNNAMED",
                 "--add-exports=java.desktop/sun.awt=ALL-UNNAMED",
                 "--add-exports=java.desktop/sun.java2d=ALL-UNNAMED",
                 "-classpath", str(NETLOGO / "app" / "netlogo-7.0.4.jar"), "org.nlogo.headless.Main",
                 "--model", str(AQUI / "sondeo.nlogox"), "--setup-file", str(exp),
                 "--table", str(Path(tmp) / "tabla.csv"), "--threads", "1"]
        if salida.exists():
            salida.unlink()
        t0 = time.perf_counter()
        r = subprocess.run(orden, capture_output=True, text=True, timeout=1800)
        dt = time.perf_counter() - t0
    if r.returncode != 0 or not salida.exists():
        print(r.stdout[-3000:])
        print(r.stderr[-3000:])
        print(f"falló (rc {r.returncode})")
        return 1
    datos = json.loads(salida.read_text(encoding="utf-8"))
    datos["segundos_totales_con_arranque"] = round(dt, 1)
    salida.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in datos.items() if k != "version_python"}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
