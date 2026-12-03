"""Capturas de pantalla reales del visor EN VIVO, para la sección "Modo en vivo" del manual.

Uso (desde ``gemelo/``; necesita pantalla y que nada tape la ventana mientras se captura; tarda ~1 min porque reproduce
de verdad, con el temporizador de Tk, hasta la mitad del ensayo)::

    python -X utf8 -W ignore docs/divulgacion/imagenes/visor/capturar_en_vivo.py

Construye la ventana igual que ``visor.abrir_en_vivo`` (``Visor(raiz, mundo, titulo=..., fuente=EnsayoEnVivo(...))``) sobre
``configs/default.yaml`` con la semilla del archivo, y captura con ``PIL.ImageGrab`` recortando a la ventana visible
(``DwmGetWindowAttribute(9)`` menos 1 px por lado, igual que ``capturar.py``). Escribe ``en_vivo_*.png`` y
``medidas_en_vivo.json`` junto al script; no escribe nada más.
"""

from __future__ import annotations

import ctypes
import json
import subprocess
import sys
import time
import tkinter as tk
from ctypes import wintypes
from pathlib import Path

from PIL import ImageGrab

AQUI = Path(__file__).resolve().parent
GEMELO = AQUI.parents[3]
sys.path.insert(0, str(GEMELO))

from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.visor.fuentes import EnsayoEnVivo  # noqa: E402
from aco_gemelo.visor.ventana import Visor  # noqa: E402

CONFIG = "configs/default.yaml"
CUADRO_MITAD = 380  # mitad del ensayo de 760 ticks (medido en capturar.py / evidencia_manual_visor.md, caso A)


def rect_ventana(raiz):
    hwnd = ctypes.windll.user32.GetParent(raiz.winfo_id())
    r = wintypes.RECT()
    ctypes.windll.dwmapi.DwmGetWindowAttribute(wintypes.HWND(hwnd), 9, ctypes.byref(r), ctypes.sizeof(r))
    return r.left + 1, r.top + 1, r.right - 1, r.bottom - 1


def al_frente(raiz):
    raiz.lift()
    raiz.attributes("-topmost", True)
    for _ in range(5):
        raiz.update()
        time.sleep(0.05)
    raiz.focus_force()
    for _ in range(5):
        raiz.update()
        time.sleep(0.05)


def capturar(raiz, v, destino, medidas, nota=""):
    al_frente(raiz)
    antes = v.estado.cget("text")
    imagen = ImageGrab.grab(bbox=rect_ventana(raiz), all_screens=True)
    imagen.save(AQUI / destino)
    medidas["capturas"][destino] = {
        "tamano_px": list(imagen.size), "texto_estado_al_pedir": antes, "texto_estado_al_terminar": v.estado.cget("text"),
        "cuadro": v.reproductor.indice, "ultimo_calculado": v.reproductor.ultimo, "boton_reproducir": v.boton_reproducir.cget("text"),
        "terminado": v.fuente.terminado, "nota": nota}
    print(destino, medidas["capturas"][destino])


def bombear(raiz, segundos):
    fin = time.perf_counter() + segundos
    while time.perf_counter() < fin:
        raiz.update()
        time.sleep(0.005)


def terminal(args):
    """Corre la orden real; la ventana (si se abre) no se usa: se mata al cabo de 6 s o termina sola (error)."""
    p = subprocess.Popen([sys.executable, "-u", "-X", "utf8", "-W", "ignore", "-m", "aco_gemelo", *args], cwd=GEMELO,
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
    try:
        salida, error = p.communicate(timeout=6)
    except subprocess.TimeoutExpired:
        p.kill()
        salida, error = p.communicate()
        return {"args": args, "stdout": salida, "stderr": error, "codigo": "sigue abierta a los 6 s (se mató)"}
    return {"args": args, "stdout": salida, "stderr": error, "codigo": p.returncode}


def main():
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    medidas = {"config": CONFIG, "capturas": {}}
    medidas["terminal_abrir"] = terminal(["visor", "--config", CONFIG, "--en-vivo"])
    medidas["terminal_hilos"] = terminal(["visor", "--config", CONFIG, "--en-vivo", "--motor", "hilos"])
    medidas["terminal_hilos_sincronos"] = terminal(["visor", "--config", CONFIG, "--en-vivo", "--motor", "hilos_sincronos"])

    datos = cargar(GEMELO / CONFIG)
    semilla = datos.get("semilla", 0)
    mundo = crear_mundo(datos, semilla)
    config = config_ensayo(datos, semilla)
    config.registrar = True
    medidas["semilla"] = semilla
    medidas["n_agentes"] = config.n_agentes
    raiz = tk.Tk()
    v = Visor(raiz, mundo, titulo=f"Gemelo ACO · default.yaml · semilla {semilla} · madre: {config.madre.modo.name.lower()} · en vivo",
              fuente=EnsayoEnVivo(mundo, config))
    raiz.update()
    medidas["titulo"] = raiz.title()
    medidas["geometria"] = raiz.geometry()
    medidas["pantalla"] = [raiz.winfo_screenwidth(), raiz.winfo_screenheight()]

    capturar(raiz, v, "en_vivo_a_cuadro0.png", medidas, "recién abierta, en pausa")

    # (b) reproduce de verdad (temporizador de Tk, 8 cuadros/s) hasta la mitad del ensayo
    t0 = time.perf_counter()
    v.alternar()
    while v.reproductor.indice < CUADRO_MITAD:
        raiz.update()
        time.sleep(0.005)
    medidas["segundos_hasta_mitad"] = round(time.perf_counter() - t0, 1)
    capturar(raiz, v, "en_vivo_b_reproduciendo.png", medidas, "reproduciendo, cuadro >= 380")

    # (d) pausa y vuelve atrás con ◀ desde lo calculado (5 veces)
    v.alternar()
    raiz.update()
    for _ in range(5):
        v.anterior()
        raiz.update()
    capturar(raiz, v, "en_vivo_d_atras.png", medidas, "tras pausar y pulsar ◀ 5 veces")

    # (c) ⏭: calcula lo que falta y muestra el final
    t1 = time.perf_counter()
    v.fin()
    raiz.update()
    medidas["segundos_fin"] = round(time.perf_counter() - t1, 2)
    res = v.resultado
    medidas["resultado"] = {"motivo": res.motivo, "ticks_total": res.ticks_total, "verificada": res.verificada,
                            "largo_verificado": res.largo_verificado, "largo_optimo": res.largo_optimo,
                            "ruta_verificada_len": len(res.ruta_verificada) if res.ruta_verificada else None,
                            "mecanismos": res.mecanismos, "modo_madre": res.modo_madre}
    capturar(raiz, v, "en_vivo_c_final.png", medidas, "tras ⏭")
    raiz.destroy()
    (AQUI / "medidas_en_vivo.json").write_text(json.dumps(medidas, indent=1, ensure_ascii=False, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
