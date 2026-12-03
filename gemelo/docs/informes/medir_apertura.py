"""Tiempo de apertura del visor de extremo a extremo, con la orden real (H1 de revision_B.md; manual 07).

Mismo método que la sección 4 de evidencia_manual_visor.md (sesión 6): desde que se lanza el proceso hasta que aparece el
mensaje "Ensayo listo…" (o "Abriendo el visor en vivo…") y hasta que la ventana está dibujada; la ventana se cierra sola
tras ``update()``. Para cerrarla, el proceso hijo reemplaza ``Tk.mainloop`` por: ``update()``, avisar y ``destroy()``.

Uso, desde gemelo/:  python -X utf8 docs/informes/medir_apertura.py [--repeticiones 3]
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from pathlib import Path

GEMELO = Path(__file__).resolve().parents[2]
CASOS = {
    "A default (2026)": ["--config", "configs/default.yaml"],
    "B semilla 7": ["--config", "configs/default.yaml", "--semilla", "7"],
    "C aleatorio": ["--config", "configs/aleatorio.yaml"],
    "D puente doble": ["--config", "configs/puente_doble.yaml"],
    "E sin madre": ["--config", "docs/divulgacion/imagenes/visor/default_sin_madre.yaml"],
    "A en vivo": ["--config", "configs/default.yaml", "--en-vivo"],
}
HIJO = r"""
import sys, tkinter
def _mainloop(self, n=0):
    self.update()
    print("VENTANA_DIBUJADA", flush=True)
    self.destroy()
tkinter.Tk.mainloop = _mainloop
tkinter.Misc.mainloop = _mainloop
from aco_gemelo.__main__ import main
sys.exit(main(["visor"] + sys.argv[1:]))
"""


def una(argumentos: list[str]) -> tuple[float, float]:
    t0 = time.perf_counter()
    proc = subprocess.Popen([sys.executable, "-u", "-X", "utf8", "-c", HIJO, *argumentos], cwd=GEMELO,
                            stdout=subprocess.PIPE, text=True, encoding="utf-8")
    listo = ventana = float("nan")
    for linea in proc.stdout:
        ahora = time.perf_counter() - t0
        if linea.startswith(("Ensayo listo", "Abriendo el visor en vivo")):
            listo = ahora
        elif linea.startswith("VENTANA_DIBUJADA"):
            ventana = ahora
    proc.wait()
    if proc.returncode:
        raise SystemExit(f"falló: {argumentos}")
    return listo, ventana


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeticiones", type=int, default=3)
    args = parser.parse_args()
    print(f"{time.strftime('%Y-%m-%d %H:%M %z')} · Python {sys.version.split()[0]} · {args.repeticiones} repeticiones")
    print("| Caso | mensaje a (s) | ventana dibujada a (s) |")
    print("|---|---|---|")
    for nombre, argumentos in CASOS.items():
        medidas = [una(argumentos) for _ in range(args.repeticiones)]
        fmt = lambda xs: " · ".join(f"{x:.1f}".replace(".", ",") for x in xs)  # noqa: E731
        print(f"| {nombre} | {fmt(m[0] for m in medidas)} | {fmt(m[1] for m in medidas)} |")


if __name__ == "__main__":
    main()
