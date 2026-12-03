"""Mide el visor en vivo (criterio B-4 de PLAN-MEJORAS.md, opción B de la decisión K).

Qué mide, en la pantalla real y con el temporizador real de Tk (no llamando a ``_tic`` a mano):
- el tiempo desde que se crea la ventana hasta que el cuadro 0 está dibujado en pantalla;
- el costo de calcular un tick (``EnsayoEnVivo.avanzar``) sin ventana;
- la velocidad real de reproducción en vivo a 1, 2, 4 y 8 cuadros/s: cuadros mostrados ÷ tiempo de pared, contando
  solo cuadros que hubo que calcular en ese momento (siempre en el borde de lo calculado);
- si los controles caben en la pantalla;
- para comparar, la velocidad real a 8 cuadros/s del visor de repetición (opción A), con el mismo método.

Uso, desde gemelo/:  python -X utf8 docs/informes/medir_en_vivo.py [--json salida.json]
"""

from __future__ import annotations

import argparse
import json
import platform
import statistics
import sys
import time
import tkinter as tk
from dataclasses import replace
from pathlib import Path

import matplotlib

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.motor import Simulacion  # noqa: E402
from aco_gemelo.visor.fuentes import EnsayoEnVivo  # noqa: E402
from aco_gemelo.visor.ventana import Visor  # noqa: E402

CONFIGS = Path(__file__).resolve().parents[2] / "configs"
CUADROS_POR_VELOCIDAD = {1: 8, 2: 12, 4: 24, 8: 40}


def _preparar(nombre: str, semilla: int):
    datos = cargar(CONFIGS / f"{nombre}.yaml")
    config = replace(config_ensayo(datos, semilla), registrar=True)
    return crear_mundo(datos, semilla), config


def costo_tick(nombre: str, semilla: int) -> dict:
    mundo, config = _preparar(nombre, semilla)
    vivo = EnsayoEnVivo(mundo, config)
    tiempos = []
    while True:
        t0 = time.perf_counter()
        sigue = vivo.avanzar()
        tiempos.append((time.perf_counter() - t0) * 1000)
        if not sigue:
            break
    tiempos = tiempos[:-1]  # el último no hace nada (ya no quedaba cuadro); el cierre va en la llamada anterior
    return {"ticks": len(tiempos), "mediana_ms": round(statistics.median(tiempos), 2),
            "p95_ms": round(sorted(tiempos)[int(0.95 * len(tiempos))], 2), "max_ms": round(max(tiempos), 2)}


def ventana(nombre: str, semilla: int) -> dict:
    mundo, config = _preparar(nombre, semilla)
    raiz = tk.Tk()
    t0 = time.perf_counter()
    v = Visor(raiz, mundo, titulo="medición", fuente=EnsayoEnVivo(mundo, config))
    raiz.update()
    primer_cuadro_ms = (time.perf_counter() - t0) * 1000
    pantalla = (raiz.winfo_screenwidth(), raiz.winfo_screenheight())
    abajo = max(w.winfo_rooty() + w.winfo_height() for w in (v.estado, v.boton_reproducir, v.deslizador))
    controles_visibles = abajo <= pantalla[1]
    velocidades = {}
    for vel, n in CUADROS_POR_VELOCIDAD.items():
        v.reproductor.fijar_velocidad(vel)
        v.reproductor.ir_a(v.reproductor.ultimo)  # se reproduce desde el borde de lo calculado: cada cuadro se calcula
        inicio_indice = v.reproductor.indice
        inicio_calc = len(v.cuadros)
        v.alternar()
        t = time.perf_counter()
        while v.reproductor.indice - inicio_indice < n and not v.fuente.terminado:
            raiz.update()
            time.sleep(0.001)
        dt = time.perf_counter() - t
        mostrados = v.reproductor.indice - inicio_indice
        v.alternar()
        raiz.update()
        velocidades[vel] = {"cuadros": mostrados, "calculados_en_el_momento": len(v.cuadros) - inicio_calc,
                            "segundos": round(dt, 3), "cuadros_por_s": round(mostrados / dt, 2)}
    tamano = (raiz.winfo_width(), raiz.winfo_height())
    raiz.destroy()
    return {"primer_cuadro_ms": round(primer_cuadro_ms, 1), "pantalla": pantalla, "ventana": tamano,
            "controles_visibles": controles_visibles, "velocidades": velocidades}


def repeticion(nombre: str, semilla: int, vel: int = 8, n: int = 40) -> dict:
    """La misma medición, a ``vel`` cuadros/s, con el visor de repetición (opción A): sirve de comparación."""
    mundo, config = _preparar(nombre, semilla)
    resultado = Simulacion(mundo, config).correr()
    raiz = tk.Tk()
    v = Visor(raiz, crear_mundo(*_datos_semilla(nombre, semilla)), resultado, config.n_agentes, "medición")
    raiz.update()
    v.reproductor.fijar_velocidad(vel)
    v.alternar()
    t = time.perf_counter()
    while v.reproductor.indice < n:
        raiz.update()
        time.sleep(0.001)
    dt = time.perf_counter() - t
    mostrados = v.reproductor.indice
    raiz.destroy()
    return {"velocidad": vel, "cuadros": mostrados, "segundos": round(dt, 3), "cuadros_por_s": round(mostrados / dt, 2)}


def _datos_semilla(nombre: str, semilla: int):
    return cargar(CONFIGS / f"{nombre}.yaml"), semilla


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--json")
    args = parser.parse_args()
    medidas = {"metodo": {"python": platform.python_version(), "matplotlib": matplotlib.__version__,
                          "tk": tk.TkVersion, "sistema": platform.platform(), "procesador": platform.processor(),
                          "fecha": time.strftime("%Y-%m-%d %H:%M %z")}}
    for nombre in ("default", "aleatorio"):
        medidas[nombre] = {"semilla": 0, "costo_tick": costo_tick(nombre, 0), "ventana": ventana(nombre, 0),
                           "repeticion_a_8": repeticion(nombre, 0)}
    texto = json.dumps(medidas, indent=2, ensure_ascii=False)
    print(texto)
    if args.json:
        Path(args.json).write_text(texto + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
