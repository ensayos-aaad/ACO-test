"""Mutantes a mano del visor pygame (F3): comprueba que cada prueba detecta el defecto que dice detectar.

Cada mutante cambia una sola cosa en una copia del gemelo (en una carpeta temporal; el repositorio no se toca) y corre
contra esa copia solo el grupo de pruebas que debería detectarlo. Un mutante está "detectado" si al menos una prueba
falla. m1–m10 son los de la evidencia; a, b y c son los de la revisión (``revision_pygame.md``, H1); m11 es el de H4;
m12–m15 son los de P-7 (H1 de la ronda 008 de QA; m13 muta el visor Tk, m14 y m15 el reproductor; m15 es el r6 de la
revisión de P-7).

Uso, desde ``gemelo/``::

    python -X utf8 docs/informes/mutantes_pygame.py [nombre ...]

Sin nombres corre todos. Cada mutante tiene un tope de 900 s: una prueba que se cuelga cuenta como "COLGADO".
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

GEMELO = Path(__file__).resolve().parents[2]
VISOR = "aco_gemelo/visor/pygame_visor.py"

# nombre: (archivo, texto original, texto mutado, pruebas que deben detectarlo)
MUTANTES = {
    "m1_sin_hora_absoluta": (VISOR, "        self._proximo += intervalo\n", "        self._proximo = ahora_ms + intervalo\n",
                             "test_p3_la_cadencia"),
    "m2_tic_sin_calcular": (VISOR, "            self._calcular(1)  # en vivo: muestra", "            pass  # en vivo: muestra",
                            "test_p1_los_mismos or test_p2_en_vivo_sin_paso_extra_reproduciendo"),
    "m3_sin_ajustar_a_pantalla": (VISOR, "        celda = min(CELDA_MAXIMA, alto_util // m.alto, ancho_util // m.ancho)",
                                  "        celda = CELDA_MAXIMA", "test_p4_la_ventana_cabe"),
    "m4_sin_mas_espanol": (VISOR, 'elif getattr(evento, "unicode", "") == "+":', "elif False:", "test_p4_teclado"),
    "m5_import_no_diferido": ("aco_gemelo/visor/__init__.py", "from .reproductor import VELOCIDADES, Reproductor\n",
                              "from .reproductor import VELOCIDADES, Reproductor\nfrom . import pygame_visor\n",
                              "test_p6_importar"),
    "m6_fin_sin_calcular": (VISOR, "            self.fuente.hasta_el_final()\n", "            pass\n",
                            "test_p2_fin or test_p2_en_vivo_sin_paso_extra_con"),
    "m7_velocidades_globales": ("aco_gemelo/visor/reproductor.py",
                                "        i = self.velocidades.index(self.velocidad)\n"
                                "        self.velocidad = self.velocidades[min(i + 1, len(self.velocidades) - 1)]",
                                "        i = VELOCIDADES.index(self.velocidad)\n"
                                "        self.velocidad = VELOCIDADES[min(i + 1, len(VELOCIDADES) - 1)]",
                                "test_p3_velocidades or test_p4_teclado"),
    "m8_siguiente_sin_calcular": (VISOR, "        if self.reproductor.al_final and not self.fuente.terminado:\n"
                                         "            self._calcular(1)\n        self._accion(self.reproductor.siguiente)",
                                  "        self._accion(self.reproductor.siguiente)",
                                  "test_p2_en_vivo_sin_paso_extra_con or test_p5_limite_1"),
    "m9_raton_sin_soltar": (VISOR, "            self._arrastrando = False\n", "            pass\n", "test_p4_raton"),
    "m10_color_fijo": (VISOR, "    v = max(0.0, min(1.0, v))\n", "    v = 1.0\n", "test_p4_colores or test_p4_el_dibujo"),
    "a_pinta_el_cuadro_anterior": (VISOR, "        cuadro = self.mostrado\n",
                                   "        cuadro = self.cuadros[max(0, self.reproductor.indice - 1)]\n",
                                   "test_p1_los_mismos"),
    "b_sin_verificadora": (VISOR, '            self._pastilla(v, C["verificadora"], "V", altura)\n', "            pass\n",
                           "test_p1_los_mismos"),
    "c_rotulo_nunca_final": (VISOR, "texto_cuadro(self.fuente.resultado, cuadro, final)",
                             "texto_cuadro(self.fuente.resultado, cuadro, False)", "test_p1_los_mismos"),
    "m11_sin_repeticion_de_teclas": (VISOR, "        pygame.key.set_repeat(500, 33)\n", "", "test_p4_mantener"),
    # P-7 (H1 de la ronda 008 de QA): el marcador de avance con 0 cuadros
    "m12_pygame_marcador_a_la_derecha": (VISOR, "        x = b.x + b.width * self.reproductor.fraccion\n",
                                         "        ultimo = self.reproductor.ultimo\n"
                                         "        x = b.x + (b.width * self.reproductor.indice / ultimo if ultimo "
                                         "else b.width)\n", "test_p7"),
    "m13_tk_deslizador_a_la_derecha": ("aco_gemelo/visor/ventana.py",
                                       "        tope = max(1, self.reproductor.ultimo)\n"
                                       "        self.deslizador.configure(to=tope)\n"
                                       "        self.deslizador.set(i if self.reproductor.ultimo else "
                                       "self.reproductor.fraccion)\n",
                                       "        self.deslizador.configure(to=self.reproductor.ultimo)\n"
                                       "        self.deslizador.set(i)\n", "test_p7"),
    "m14_fraccion_siempre_a_la_derecha": ("aco_gemelo/visor/reproductor.py",
                                          "            return 1.0 if self.completo else 0.0\n",
                                          "            return 1.0\n", "test_p7"),
    # r6 de la revisión de P-7 (H1): a la derecha mientras se reproduce sin terminar
    "m15_fraccion_a_la_derecha_reproduciendo": ("aco_gemelo/visor/reproductor.py",
                                                "            return 1.0 if self.completo else 0.0\n",
                                                "            return 1.0 if self.completo or self.reproduciendo "
                                                "else 0.0\n", "test_p7"),
}


def correr(nombre: str, base: Path) -> str:
    archivo, original, mutado, seleccion = MUTANTES[nombre]
    copia = base / nombre
    for carpeta in ("aco_gemelo", "tests", "configs"):
        shutil.copytree(GEMELO / carpeta, copia / carpeta, ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copy(GEMELO / "pyproject.toml", copia)
    f = copia / archivo
    texto = f.read_text(encoding="utf-8")
    if texto.count(original) != 1:
        return "ERROR: el texto a mutar no aparece exactamente una vez"
    f.write_text(texto.replace(original, mutado), encoding="utf-8")
    orden = [sys.executable, "-I", "-X", "utf8", "-m", "pytest", "-q", "-W", "ignore", "-p", "no:cacheprovider",
             "tests/test_pygame.py", "-k", seleccion]
    try:
        r = subprocess.run(orden, cwd=copia, capture_output=True, text=True, timeout=900)
    except subprocess.TimeoutExpired:
        return "COLGADO (900 s)"
    lineas = r.stdout.strip().splitlines()
    ultima = lineas[-1] if lineas else f"(sin salida, código {r.returncode})"
    return ("DETECTADO   " if r.returncode != 0 else "NO DETECTADO") + "  " + ultima


def main() -> None:
    nombres = sys.argv[1:] or list(MUTANTES)
    with tempfile.TemporaryDirectory(prefix="mutantes_pygame_") as tmp:
        for nombre in nombres:
            print(f"{nombre:30s}", correr(nombre, Path(tmp)), flush=True)


if __name__ == "__main__":
    main()
