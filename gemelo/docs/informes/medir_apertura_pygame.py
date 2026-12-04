"""Mide cuánto tarda en aparecer el primer cuadro del visor pygame desde que se lanza la orden (sin intervención humana).

Método: desde ``gemelo/``, para cada modo (repetición y ``--en-vivo``) y cada repetición, anota ``t0 = perf_counter()``,
lanza ``python -B -X utf8 -W ignore -m aco_gemelo visor --config configs/default.yaml [--en-vivo] --pygame`` y consulta cada
~20 ms la lista de ventanas de nivel superior (``EnumWindows``) buscando una visible cuyo título termine en ``pygame``
y sea del proceso lanzado. Dos instantes: ``t_ventana`` (la ventana existe y está visible) y ``t_cuadro`` (la zona de
dibujo de la ventana, leída con ``PIL.ImageGrab``, ya no es de un solo color: hay mapa dibujado). Después cierra la
ventana con ``WM_CLOSE`` y espera al proceso. ``ImageGrab`` lee la pantalla, no la ventana: si otra ventana tapa la del
visor, lee esa otra y ``t_cuadro`` sale igual (falso positivo). Solo da ``None`` si en 30 s nunca hay más de 20 colores.

    python -B -X utf8 docs/informes/medir_apertura_pygame.py [--repeticiones 3] [--salida f.json]
"""

from __future__ import annotations

import argparse
import ctypes
import json
import subprocess
import sys
import time
from ctypes import wintypes
from pathlib import Path

from PIL import ImageGrab

GEMELO = Path(__file__).resolve().parents[2]
user32 = ctypes.windll.user32
EnumProc = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)


def ventana_del_proceso(pid: int):
    hallada = []

    def cb(hwnd, _):
        if user32.IsWindowVisible(hwnd):
            p = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(p))
            if p.value == pid:
                n = user32.GetWindowTextLengthW(hwnd)
                b = ctypes.create_unicode_buffer(n + 1)
                user32.GetWindowTextW(hwnd, b, n + 1)
                if b.value.endswith("pygame"):
                    hallada.append((hwnd, b.value))
        return True

    user32.EnumWindows(EnumProc(cb), 0)
    return hallada[0] if hallada else None


def zona_cliente(hwnd):
    r = wintypes.RECT()
    user32.GetClientRect(hwnd, ctypes.byref(r))
    p = wintypes.POINT(0, 0)
    user32.ClientToScreen(hwnd, ctypes.byref(p))
    return p.x, p.y, p.x + r.right, p.y + r.bottom


def dibujada(hwnd) -> bool:
    img = ImageGrab.grab(bbox=zona_cliente(hwnd), all_screens=True)
    return len(set(img.getdata())) > 20  # la ventana en blanco o negra tiene 1 color; con mapa, decenas


def una(modo_vivo: bool) -> dict:
    orden = [sys.executable, "-B", "-X", "utf8", "-W", "ignore", "-m", "aco_gemelo", "visor", "--config",
             "configs/default.yaml"] + (["--en-vivo"] if modo_vivo else []) + ["--pygame"]
    t0 = time.perf_counter()
    p = subprocess.Popen(orden, cwd=GEMELO, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t_ventana = t_cuadro = titulo = None
    hwnd = None
    while time.perf_counter() - t0 < 30 and p.poll() is None:
        if hwnd is None:
            h = ventana_del_proceso(p.pid)
            if h:
                hwnd, titulo = h[0], h[1]
                t_ventana = time.perf_counter() - t0
        elif dibujada(hwnd):
            t_cuadro = time.perf_counter() - t0
            break
        time.sleep(0.02)
    if hwnd:
        user32.PostMessageW(hwnd, 0x0010, 0, 0)  # WM_CLOSE
    try:
        codigo = p.wait(timeout=10)
    except subprocess.TimeoutExpired:
        p.kill()
        codigo = "se mató a los 10 s"
    r = lambda x: None if x is None else round(x, 2)
    return {"modo": "en vivo" if modo_vivo else "repetición", "t_ventana_s": r(t_ventana), "t_cuadro_s": r(t_cuadro),
            "titulo": titulo, "codigo_de_salida": codigo}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repeticiones", type=int, default=3)
    ap.add_argument("--salida", default=str(Path(__file__).with_name("medidas_pygame") / "apertura.json"))
    a = ap.parse_args()
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    out = {"hora": time.strftime("%Y-%m-%d %H:%M:%S"), "corridas": []}
    for _ in range(a.repeticiones):
        for vivo in (False, True):
            c = una(vivo)
            out["corridas"].append(c)
            print(c, flush=True)
            time.sleep(1.0)
    Path(a.salida).write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
