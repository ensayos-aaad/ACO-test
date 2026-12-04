"""Capturas reales del visor PYGAME, para la sección del manual 07 sobre ese visor.

Uso (desde ``gemelo/``; necesita pantalla; tarda ≈ 15 s: reproduce de verdad a 30 cuadros/s hasta la mitad, unos 12,6 s)::

    python -B -X utf8 -W ignore docs/divulgacion/imagenes/visor/capturar_pygame.py

Abre ``VisorPygame`` con ventana REAL (controlador de video de Windows, no ``dummy``) sobre ``configs/default.yaml`` con
la semilla del archivo, igual que la orden ``visor --pygame`` (``__main__._visor``), lleva al visor a cada estado con sus
métodos y guarda ``v.pantalla`` con ``pygame.image.save``. Esa superficie es solo el área de dibujo de la ventana: no
incluye la barra de título, el borde ni el escritorio. Escribe ``pygame_*.png`` y ``medidas_pygame.json`` junto al script.
"""

from __future__ import annotations

import json
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
GEMELO = AQUI.parents[3]
sys.path.insert(0, str(GEMELO))

from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.motor import Simulacion  # noqa: E402
from aco_gemelo.visor.fuentes import EnsayoEnVivo, FuenteRepeticion  # noqa: E402
from aco_gemelo.visor.pygame_visor import VisorPygame, pygame  # noqa: E402

CONFIG = "configs/default.yaml"


def titulo(datos, config_, semilla, en_vivo):
    return (f"Gemelo ACO · default.yaml · semilla {semilla} · madre: {config_.madre.modo.name.lower()}"
            f"{' · en vivo' if en_vivo else ''} · pygame")


def capturar(v, destino, medidas, nota=""):
    pygame.image.save(v.pantalla, str(AQUI / destino))
    medidas["capturas"][destino] = {
        "tamano_px": list(v.pantalla.get_size()), "titulo_ventana": pygame.display.get_caption()[0],
        "texto_estado": v.texto_estado, "cuadro": v.reproductor.indice, "ultimo": v.reproductor.ultimo,
        "reproduciendo": v.reproductor.reproduciendo, "velocidad": v.reproductor.velocidad,
        "terminado": v.fuente.terminado, "rotulo_del_dibujo": __import__("aco_gemelo.cuadros", fromlist=["x"]).texto_cuadro(
            v.fuente.resultado, v.mostrado, v.final), "nota": nota, "hora": time.strftime("%Y-%m-%d %H:%M:%S")}
    print(destino, medidas["capturas"][destino], flush=True)


def vueltas(v, n=20):
    for _ in range(n):
        v.una_vuelta()


def abrir(datos, semilla, en_vivo, limite=None):
    config = config_ensayo(datos, semilla)
    config.registrar = True
    if limite is not None:
        config.limite = limite
    mundo = crear_mundo(datos, semilla)
    if en_vivo:
        fuente = EnsayoEnVivo(mundo, config)
    else:
        fuente = FuenteRepeticion(mundo, Simulacion(crear_mundo(datos, semilla), config).correr(), config.n_agentes)
    v = VisorPygame(mundo, fuente, titulo(datos, config, semilla, en_vivo))
    vueltas(v)  # que la ventana termine de aparecer
    return v, config


def main():
    datos = cargar(GEMELO / CONFIG)
    semilla = datos.get("semilla", 0)
    medidas = {"config": CONFIG, "semilla": semilla, "pygame": pygame.version.ver,
               "controlador_de_video": None, "capturas": {}}

    # Repetición
    v, config = abrir(datos, semilla, False)
    medidas["controlador_de_video"] = pygame.display.get_driver()
    medidas["pantalla"] = list(v.tamano_pantalla)
    medidas["n_agentes"] = config.n_agentes
    medidas["ticks_total"] = v.fuente.resultado.ticks_total
    capturar(v, "pygame_a_cuadro0.png", medidas, "repetición, recién abierta, en pausa")

    mitad = v.reproductor.ultimo // 2
    v.reproductor.fijar_velocidad(30)
    v.alternar()
    t0 = time.perf_counter()
    while v.reproductor.indice < mitad:  # reproduce de verdad, con el reloj del visor
        v.una_vuelta()
    medidas["segundos_hasta_mitad"] = round(time.perf_counter() - t0, 1)
    capturar(v, "pygame_b_mitad.png", medidas, f"reproduciendo a 30 cuadros/s, cuadro >= {mitad}")
    v.alternar()
    v.fin()
    r = v.fuente.resultado
    medidas["resultado"] = {"motivo": r.motivo, "ticks_total": r.ticks_total, "verificada": r.verificada,
                            "largo_verificado": r.largo_verificado, "largo_optimo": r.largo_optimo,
                            "ruta_verificada_len": len(r.ruta_verificada) if r.ruta_verificada else None,
                            "mecanismos": r.mecanismos, "modo_madre": r.modo_madre}
    capturar(v, "pygame_c_final.png", medidas, "último cuadro, tras fin()")
    v.cerrar()

    # En vivo
    v, _ = abrir(datos, semilla, True)
    capturar(v, "pygame_d_en_vivo_cuadro0.png", medidas, "en vivo, recién abierta (criterio P-7)")
    v.cerrar()

    # En vivo con límite 0
    v, _ = abrir(datos, semilla, True, limite=0)
    capturar(v, "pygame_e_en_vivo_limite0.png", medidas, "en vivo con limite 0 (P-7: marcador a la derecha)")
    v.cerrar()

    (AQUI / "medidas_pygame.json").write_text(json.dumps(medidas, indent=1, ensure_ascii=False, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
