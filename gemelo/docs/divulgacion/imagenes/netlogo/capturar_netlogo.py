"""Captura real de la demostración en NetLogo con ventana (criterio 16.7 de D-001).

Uso (desde ``gemelo/``; necesita pantalla y NetLogo 7.0.4; tarda ≈ 1 min)::

    python -B -X utf8 docs/divulgacion/imagenes/netlogo/capturar_netlogo.py [--ticks 150]

Escribe una copia temporal del modelo (``netlogo/demo_captura.nlogox``, ignorada por git y borrada al final)
que solo agrega un procedimiento ``startup``: al abrirse en NetLogo hace lo mismo que pulsar ``setup`` y
luego ``un tick`` N veces, y escribe una marca con el estado. Python arranca ``NetLogo.exe`` con ``ACO_PYTHON`` =
este intérprete (el campo "ruta de Python" queda vacío, como lo usaría el operador con la variable), espera la marca,
mide el rectángulo de la ventana de NetLogo con la API de Windows (``GetWindowRect`` y el marco visible de DWM),
comprueba que la ventana está delante y sin otra encima (``ventana_tapada``, F-041), captura la pantalla recortada a
ese rectángulo y cierra NetLogo. Escribe ``netlogo_ventana*.png`` y ``medidas_netlogo*.json`` junto al script.

Hasta la ronda 011 también exportaba la interfaz con ``export-interface`` (``netlogo_interfaz*.png``), pero esa imagen
salía con los monitores de antes de ``setup`` (0 y N/A). El operador decidió quitarla (R11-5, 2026-12-05): la captura
de la ventana muestra lo mismo con los valores reales.
"""

from __future__ import annotations

import argparse
import ctypes
import ctypes.wintypes as wt
import json
import os
import subprocess
import sys
import time
from pathlib import Path

from PIL import ImageGrab

AQUI = Path(__file__).resolve().parent
GEMELO = AQUI.parents[3]
NETLOGO_DIR = GEMELO / "netlogo"
MODELO = NETLOGO_DIR / "aco_mundo.nlogox"
COPIA = NETLOGO_DIR / "demo_captura.nlogox"
sys.path.insert(0, str(NETLOGO_DIR))
import correr_netlogo as C  # noqa: E402

user32 = ctypes.windll.user32
user32.GetForegroundWindow.restype = wt.HWND
user32.WindowFromPoint.argtypes = [wt.POINT]
user32.WindowFromPoint.restype = wt.HWND
user32.GetAncestor.argtypes = [wt.HWND, ctypes.c_uint]
user32.GetAncestor.restype = wt.HWND


def _barra(p: Path) -> str:
    return str(p).replace("\\", "/")


def escribir_copia(ticks: int, marca: Path) -> None:
    texto = MODELO.read_text(encoding="utf-8")
    ancla = "to setup\n"
    if texto.count(ancla) != 1:
        raise ValueError("no encuentro 'to setup' una sola vez en el modelo")
    startup = (f'to startup\n  setup\n  repeat {ticks} [ if estado != "terminado" and estado != "error" [ go ] ]\n'
               f'  display\n'
               f'  file-open "{_barra(marca)}"\n  file-print (word estado " " ticks " " ms-ultimo)\n  file-close\nend\n\n')
    COPIA.write_text(texto.replace(ancla, startup + ancla), encoding="utf-8")


def ventanas_del_proceso(titulo: str) -> list[tuple]:
    hallados = []

    @ctypes.WINFUNCTYPE(ctypes.c_bool, wt.HWND, wt.LPARAM)
    def cada(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            n = user32.GetWindowTextLengthW(hwnd)
            buf = ctypes.create_unicode_buffer(n + 1)
            user32.GetWindowTextW(hwnd, buf, n + 1)
            if titulo in buf.value:
                r = wt.RECT()
                user32.GetWindowRect(hwnd, ctypes.byref(r))
                hallados.append((buf.value, (r.left, r.top, r.right, r.bottom), hwnd))
        return True

    user32.EnumWindows(cada, 0)
    return hallados


def marco_visible(hwnd) -> tuple[int, int, int, int]:
    """Rectángulo visible de la ventana (sin el borde invisible que Windows 10 suma a ``GetWindowRect``)."""
    r = wt.RECT()
    ctypes.windll.dwmapi.DwmGetWindowAttribute(hwnd, 9, ctypes.byref(r), ctypes.sizeof(r))  # EXTENDED_FRAME_BOUNDS
    return (r.left, r.top, r.right, r.bottom)


def ventana_tapada(hwnd, marco: tuple[int, int, int, int]) -> str | None:
    """``None`` si ``hwnd`` es la ventana de delante y es la que se ve en el centro y cerca de las 4 esquinas de
    ``marco``; si no, dónde no lo es. Así la captura de pantalla no recoge otra ventana del escritorio (F-041)."""
    if user32.GetForegroundWindow() != hwnd:
        return "otra ventana tiene el foco"
    l, t, r, b = marco
    puntos = {"centro": ((l + r) // 2, (t + b) // 2), "arriba a la izquierda": (l + 20, t + 20),
              "arriba a la derecha": (r - 20, t + 20), "abajo a la izquierda": (l + 20, b - 20),
              "abajo a la derecha": (r - 20, b - 20)}
    for nombre, (x, y) in puntos.items():
        encima = user32.WindowFromPoint(wt.POINT(x, y))
        if user32.GetAncestor(encima, 2) != hwnd:  # GA_ROOT
            return f"otra ventana encima, {nombre}"
    return None


def area_de_trabajo() -> tuple[int, int, int, int]:
    r = wt.RECT()
    ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(r), 0)  # SPI_GETWORKAREA
    return (r.left, r.top, r.right, r.bottom)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ticks", type=int, default=150)
    ap.add_argument("--espera", type=float, default=240.0)
    ap.add_argument("--nombre", default="", help="sufijo de los archivos (p. ej. final)")
    args = ap.parse_args(argv)
    sufijo = f"_{args.nombre}" if args.nombre else ""
    marca = AQUI / "marca_captura.txt"
    ventana_png = AQUI / f"netlogo_ventana{sufijo}.png"
    marca.unlink(missing_ok=True)
    escribir_copia(args.ticks, marca)
    env = {**os.environ, "ACO_PYTHON": sys.executable}
    exe = C.carpeta_netlogo() / "NetLogo.exe"
    t0 = time.perf_counter()
    proc = subprocess.Popen([str(exe), str(COPIA)], env=env)
    medidas: dict = {"hora_inicio": time.strftime("%Y-%m-%d %H:%M:%S"), "ticks_pedidos": args.ticks,
                     "pantalla": [user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)],
                     "area_de_trabajo": list(area_de_trabajo()), "aco_python": sys.executable}
    try:
        while not marca.exists() and time.perf_counter() - t0 < args.espera:
            time.sleep(0.5)
        if not marca.exists():
            medidas["error"] = f"sin la marca de NetLogo tras {args.espera} s"
            return 1
        time.sleep(2.0)  # que la ventana termine de repintar después del último tick
        estado, ticks, ms = marca.read_text(encoding="utf-8").split()
        medidas.update({"segundos_hasta_exportar": round(time.perf_counter() - t0, 1), "estado": estado,
                        "ticks": int(float(ticks)), "ms_ultimo_tick": float(ms)})
        ventanas = ventanas_del_proceso("demo_captura")
        medidas["ventanas"] = [{"titulo": t, "rect": list(r)} for t, r, _ in ventanas]
        medidas["cabe_en_area_de_trabajo"] = all(r[0] >= 0 and r[1] >= 0 and r[2] <= medidas["area_de_trabajo"][2]
                                                  and r[3] <= medidas["area_de_trabajo"][3] for _, r, _ in ventanas)
        if ventanas:
            _, (l, t, r, b), hwnd = max(ventanas, key=lambda v: (v[1][2] - v[1][0]) * (v[1][3] - v[1][1]))
            v = marco_visible(hwnd)
            medidas["ventana"] = {"rect_getwindowrect": [l, t, r, b], "marco_visible": list(v),
                                  "ancho": v[2] - v[0], "alto": v[3] - v[1], "maximizada": bool(user32.IsZoomed(hwnd))}
            user32.SetForegroundWindow(hwnd)
            time.sleep(1.0)
            tapada = ventana_tapada(hwnd, v)
            if tapada:
                # Privacidad (F-041): la captura toma la pantalla, no la ventana; si otra ventana está encima,
                # se capturaría lo que el operador tenga abierto. No se guarda nada.
                medidas["error"] = f"la ventana de NetLogo no está delante ({tapada}); no se capturó la pantalla"
                return 1
            ImageGrab.grab(bbox=(max(v[0], 0), max(v[1], 0), v[2], v[3])).save(ventana_png)
            medidas["capturas"] = [f"{ventana_png.name} (pantalla recortada al marco visible de la ventana)"]
    finally:
        medidas["hora_fin"] = time.strftime("%Y-%m-%d %H:%M:%S")
        subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
        COPIA.unlink(missing_ok=True)
        marca.unlink(missing_ok=True)
        (AQUI / f"medidas_netlogo{sufijo}.json").write_text(json.dumps(medidas, ensure_ascii=False, indent=1), encoding="utf-8")
        print(json.dumps(medidas, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
