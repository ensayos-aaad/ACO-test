"""Capturas de pantalla reales del visor de repetición, para el manual de usuario.

Uso (desde ``gemelo/``; necesita una pantalla y que nada tape la ventana mientras se captura)::

    python -X utf8 -W ignore docs/divulgacion/imagenes/visor/capturar.py

Para cada caso corre el ensayo igual que la orden ``visor`` (``ejecutar(..., registrar=True)`` de ``__main__``), construye
la ventana real (``Visor`` sobre un ``tkinter.Tk``), la lleva a cuadros concretos con los métodos del propio visor
(``inicio``, ``fin`` y ``reproductor.ir_a`` + ``mostrar``) y captura la ventana con su barra de título y sus controles
con ``PIL.ImageGrab`` (pantalla real, no ``savefig``). Escribe los PNG junto al script y ``medidas.json`` con lo medido.
No escribe nada más; el YAML de "sin madre" se genera aquí mismo desde ``configs/default.yaml`` (no se toca ``configs/``).
"""

from __future__ import annotations

import ctypes
import json
import sys
import time
import tkinter as tk
from ctypes import wintypes
from pathlib import Path

import yaml
from PIL import ImageGrab

AQUI = Path(__file__).resolve().parent
GEMELO = AQUI.parents[3]
sys.path.insert(0, str(GEMELO))

from aco_gemelo.__main__ import ejecutar  # noqa: E402
from aco_gemelo.config import cargar, config_ensayo  # noqa: E402
from aco_gemelo.visor.ventana import Visor  # noqa: E402

# (nombre, configuración, semilla a reemplazar o None, modo de madre a forzar o None)
CASOS = [
    ("default", "configs/default.yaml", None, None),
    ("default_semilla7", "configs/default.yaml", 7, None),
    ("aleatorio", "configs/aleatorio.yaml", None, None),
    ("aleatorio_semilla3", "configs/aleatorio.yaml", 3, None),  # la verificadora falla (ejercicio de práctica)
    ("puente_doble", "configs/puente_doble.yaml", None, None),
    ("default_sin_madre", "configs/default.yaml", None, "ausente"),
]


def rect_ventana(raiz: tk.Tk) -> tuple[int, int, int, int]:
    """Rectángulo de la ventana completa (con barra de título y borde), en píxeles de pantalla."""
    hwnd = ctypes.windll.user32.GetParent(raiz.winfo_id())
    r = wintypes.RECT()
    # DWMWA_EXTENDED_FRAME_BOUNDS = 9: rectángulo visible. GetWindowRect incluye ~8 px invisibles a izquierda, derecha
    # y abajo (Windows 10), por donde se colaba el escritorio en las capturas.
    ctypes.windll.dwmapi.DwmGetWindowAttribute(wintypes.HWND(hwnd), 9, ctypes.byref(r), ctypes.sizeof(r))
    # El marco visible tiene 1 px de borde semitransparente que se mezcla con el escritorio: se descarta en los 4 lados.
    return r.left + 1, r.top + 1, r.right - 1, r.bottom - 1


def al_frente(raiz: tk.Tk) -> None:
    raiz.lift()
    raiz.attributes("-topmost", True)
    for _ in range(5):
        raiz.update()
        time.sleep(0.05)
    raiz.focus_force()
    for _ in range(5):
        raiz.update()
        time.sleep(0.05)


def capturar(raiz: tk.Tk, destino: Path, recorte=None) -> tuple[int, int]:
    al_frente(raiz)
    izq, arr, der, aba = rect_ventana(raiz) if recorte is None else recorte(raiz)
    imagen = ImageGrab.grab(bbox=(izq, arr, der, aba), all_screens=True)
    imagen.save(destino)
    return imagen.size


def recorte_barra(raiz: tk.Tk, visor: Visor):
    b = visor._barra
    return b.winfo_rootx(), b.winfo_rooty(), b.winfo_rootx() + b.winfo_width(), b.winfo_rooty() + b.winfo_height()


def preparar_datos(nombre, ruta, semilla, modo):
    ruta = GEMELO / ruta
    if modo is not None:  # YAML temporal: copia de default.yaml con otro modo de madre (queda junto a las capturas)
        datos = yaml.safe_load(ruta.read_text(encoding="utf-8"))
        datos["madre"]["modo"] = modo
        ruta = AQUI / f"{nombre}.yaml"
        ruta.write_text("# Generado por capturar.py: copia de configs/default.yaml con madre.modo = " + modo + "\n"
                        + yaml.safe_dump(datos, allow_unicode=True, sort_keys=False), encoding="utf-8")
    datos = cargar(ruta)
    return ruta, datos, (datos.get("semilla", 0) if semilla is None else semilla)


def caso(nombre, ruta, semilla_arg, modo, medidas):
    ruta, datos, semilla = preparar_datos(nombre, ruta, semilla_arg, modo)
    t0 = time.perf_counter()
    mundo, _, res = ejecutar(datos, semilla, "determinista", registrar=True)
    t_ensayo = time.perf_counter() - t0
    n = config_ensayo(datos, semilla).n_agentes
    t1 = time.perf_counter()
    raiz = tk.Tk()
    v = Visor(raiz, mundo, res, n, titulo=f"Gemelo ACO · {Path(ruta).name} · semilla {semilla} · madre: {res.modo_madre}")
    raiz.update()
    t_ventana = time.perf_counter() - t1
    ultimo = v.reproductor.ultimo
    asent = next((c.tick for c in v.cuadros if c.asentadas == n), None)
    mitad = ultimo // 2
    entre = (asent + ultimo) // 2 if asent is not None else None
    marcas = [("cuadro0", 0), ("mitad", mitad)]
    if asent is not None:
        marcas.append(("asentadas", asent))
        if entre not in (asent, ultimo):
            marcas.append(("verificando", entre))
    marcas.append(("final", ultimo))
    m = {"nombre": nombre, "config": str(Path(ruta).relative_to(GEMELO)) if Path(ruta).is_relative_to(GEMELO) else str(ruta),
         "semilla": semilla, "motivo": res.motivo, "ticks_total": res.ticks_total, "cuadros": ultimo + 1,
         "asentadas": res.asentadas, "ticks_asentadas": res.ticks_asentadas, "primer_cuadro_con_todas_asentadas": asent,
         "verificada": res.verificada, "largo_verificado": res.largo_verificado, "largo_optimo": res.largo_optimo,
         "modo_madre": res.modo_madre, "mundo": f"{mundo.ancho}x{mundo.alto}", "inicio": mundo.inicio, "meta": mundo.meta,
         "n_obstaculos": len(mundo.obstaculos), "n_agentes": n, "t_ensayo_s": round(t_ensayo, 2),
         "t_ventana_s": round(t_ventana, 2), "capturas": {}, "mecanismos": res.mecanismos,
         "minsize": raiz.minsize(), "geometria_inicial": raiz.geometry(), "pantalla": (raiz.winfo_screenwidth(), raiz.winfo_screenheight())}
    for etiqueta, i in marcas:
        v.reproductor.ir_a(i)
        v.mostrar()
        raiz.update()
        v.reproductor.pausar()
        archivo = f"{nombre}_{etiqueta}.png"
        tam = capturar(raiz, AQUI / archivo)
        m["capturas"][archivo] = {"cuadro": i, "tamano_px": list(tam), "texto_estado": v.estado.cget("text")}
    if nombre == "default":
        v.reproductor.ir_a(mitad)
        v.mostrar()
        tam = capturar(raiz, AQUI / "barra_de_controles.png", lambda r: recorte_barra(r, v))
        m["capturas"]["barra_de_controles.png"] = {"cuadro": mitad, "tamano_px": list(tam), "texto_estado": v.estado.cget("text")}
    raiz.destroy()
    medidas.append(m)
    print(nombre, m["motivo"], m["ticks_total"], m["ticks_asentadas"], m["t_ventana_s"])


def main() -> None:
    try:  # coordenadas reales de pantalla (sin escalado) para que la captura coincida con la ventana
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    medidas: list[dict] = []
    for c in CASOS:
        caso(*c, medidas)
    (AQUI / "medidas.json").write_text(json.dumps(medidas, indent=1, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
