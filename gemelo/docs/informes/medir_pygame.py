"""Mide el visor pygame con una ventana real (criterios P-3 y P-4 de F3, ``PLAN-MEJORAS.md``).

- **P-3, velocidad real.** Para cada velocidad pedida (1, 2, 4, 8, 15 y 30 cuadros/s) reproduce el ensayo con el mismo
  bucle de la ventana (``VisorPygame.una_vuelta``) y anota la hora (``time.perf_counter``) de cada cuadro nuevo. La
  velocidad real es (cuadros − 1) / (hora del último − hora del primero). Se miden ``--cuadros`` cuadros por velocidad
  (como mucho ``--segundos`` segundos), en repetición y en vivo, ``--repeticiones`` veces.
- **P-4, pantalla.** Compara el rectángulo de la ventana (``GetWindowRect``, con su borde y su título) con el área de
  trabajo de la pantalla (``SPI_GETWORKAREA``, la pantalla sin la barra de tareas).

Uso, desde ``gemelo/``::

    python -X utf8 docs/informes/medir_pygame.py [--config configs/default.yaml] [--repeticiones 3] [--salida f.json]

Es solo para Windows (usa ``ctypes.windll``). Abre y cierra una ventana por medición.
"""

from __future__ import annotations

import argparse
import ctypes
import json
import platform
import sys
import time
from ctypes import wintypes
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.motor import Simulacion  # noqa: E402
from aco_gemelo.visor.fuentes import EnsayoEnVivo, FuenteRepeticion  # noqa: E402
from aco_gemelo.visor.pygame_visor import VELOCIDADES_PYGAME, VisorPygame, pygame  # noqa: E402


def _area_de_trabajo() -> dict:
    r = wintypes.RECT()
    ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0)  # SPI_GETWORKAREA
    pantalla = (ctypes.windll.user32.GetSystemMetrics(0), ctypes.windll.user32.GetSystemMetrics(1))
    return {"pantalla": pantalla, "area_de_trabajo": (r.left, r.top, r.right, r.bottom)}


def _rectangulo_de_la_ventana() -> tuple[int, int, int, int]:
    hwnd = pygame.display.get_wm_info()["window"]
    r = wintypes.RECT()
    ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(r))
    return r.left, r.top, r.right, r.bottom


def _abrir(datos, semilla: int, en_vivo: bool) -> VisorPygame:
    config = config_ensayo(datos, semilla)
    config.registrar = True
    mundo = crear_mundo(datos, semilla)
    if en_vivo:
        fuente = EnsayoEnVivo(mundo, config)
    else:
        fuente = FuenteRepeticion(mundo, Simulacion(crear_mundo(datos, semilla), config).correr(), config.n_agentes)
    return VisorPygame(mundo, fuente, "medición del visor pygame")


def _velocidad(v: VisorPygame, pedida: int, cuadros: int, segundos: float) -> dict:
    v.reproductor.fijar_velocidad(pedida)
    v.alternar()
    horas, indice = [], v.reproductor.indice
    inicio = time.perf_counter()
    while v.reproductor.reproduciendo and len(horas) < cuadros and time.perf_counter() - inicio < segundos:
        v.una_vuelta()
        if v.reproductor.indice != indice:
            indice = v.reproductor.indice
            horas.append(time.perf_counter())
    v.alternar() if v.reproductor.reproduciendo else None
    real = (len(horas) - 1) / (horas[-1] - horas[0]) if len(horas) > 1 else float("nan")
    return {"pedida": pedida, "cuadros": len(horas), "real": round(real, 3), "proporcion": round(real / pedida, 4)}


def medir(config: str, repeticiones: int, cuadros: int, segundos: float) -> dict:
    datos = cargar(config)
    semilla = datos.get("semilla", 0)
    salida = {"config": config, "semilla": semilla, "pygame": pygame.version.ver,
              "sdl": ".".join(map(str, pygame.get_sdl_version())), "python": platform.python_version(),
              "metodo": __doc__.split("\n\n")[1], "cuadros_por_velocidad": cuadros, "segundos_maximos": segundos,
              **_area_de_trabajo(), "corridas": []}
    for repeticion in range(repeticiones):
        for en_vivo in (False, True):
            v = _abrir(datos, semilla, en_vivo)
            for _ in range(20):  # que la ventana termine de aparecer antes de medir
                v.una_vuelta()
            ventana = _rectangulo_de_la_ventana()
            izq, arr, der, aba = salida["area_de_trabajo"]
            corrida = {"repeticion": repeticion, "modo": "en vivo" if en_vivo else "repetición",
                       "tamano_cliente": v.tamano, "celda": v.celda, "ventana": ventana,
                       "cabe": ventana[0] >= izq and ventana[1] >= arr and ventana[2] <= der and ventana[3] <= aba,
                       "velocidades": []}
            for pedida in VELOCIDADES_PYGAME:
                if not en_vivo:  # en vivo sigue desde donde quedó, para que cada cuadro se calcule al mostrarlo
                    v.inicio()
                corrida["velocidades"].append(_velocidad(v, pedida, cuadros, segundos))
            v.cerrar()
            salida["corridas"].append(corrida)
            print(corrida["modo"], "cabe" if corrida["cabe"] else "NO CABE", ventana,
                  [(m["pedida"], m["real"]) for m in corrida["velocidades"]], flush=True)
    return salida


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    p.add_argument("--config", default="configs/default.yaml")
    p.add_argument("--repeticiones", type=int, default=3)
    p.add_argument("--cuadros", type=int, default=60)
    p.add_argument("--segundos", type=float, default=12.0)
    p.add_argument("--salida", help="guarda las medidas en JSON")
    a = p.parse_args()
    medidas = medir(a.config, a.repeticiones, a.cuadros, a.segundos)
    medidas["fecha"] = time.strftime("%Y-%m-%d %H:%M %z")
    if a.salida:
        Path(a.salida).write_text(json.dumps(medidas, ensure_ascii=False, indent=1), encoding="utf-8")
        print("Guardado en", a.salida)


if __name__ == "__main__":
    main()
