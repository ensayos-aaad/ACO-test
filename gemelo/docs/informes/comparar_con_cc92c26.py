"""B-1 y B-2 contra el motor de antes de la opción B (commit ``cc92c26``): comprobación única, no es parte de la suite.

Extrae ``gemelo/aco_gemelo`` de ``cc92c26`` con ``git archive`` en una carpeta temporal, corre los mismos ensayos con ese
código y con el del árbol de trabajo (en procesos separados) y compara:
- el ``Resultado`` del código viejo con el de ``correr()`` nuevo y con el de ``avanzar()`` tick a tick (campo por campo);
- los cuadros del visor en vivo (``EnsayoEnVivo``) con los de ``cuadros()``.

Uso, desde gemelo/:  python -X utf8 docs/informes/comparar_con_cc92c26.py
(Lo pidió el revisor, H3 de revision_B.md: que la comparación clave quedara en el repositorio.)
"""

from __future__ import annotations

import pickle
import subprocess
import sys
import tarfile
import tempfile
from io import BytesIO
from pathlib import Path

GEMELO = Path(__file__).resolve().parents[2]
COMMIT = "cc92c26"
CONFIGS = ("default", "aleatorio", "puente_doble")
SEMILLAS = (0, 1, 2, 7)
VARIANTES = ("archivo", "sin_madre", "perdida_retardo", "rescate", "difusion", "limite_1", "limite_60")

CORRER = r'''
import pickle, sys
from dataclasses import replace
raiz, gemelo, salida, nuevo = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4] == "1"
sys.path.insert(0, raiz)
from aco_gemelo.config import cargar, config_ensayo, crear_mundo
from aco_gemelo.madre import Modo
from aco_gemelo.motor import Simulacion
CONFIGS, SEMILLAS, VARIANTES = %r, %r, %r

def armar(cfg, semilla, variante):
    datos = cargar(f"{gemelo}/configs/{cfg}.yaml")
    c = replace(config_ensayo(datos, semilla), registrar=True)
    if variante == "sin_madre":
        c = replace(c, madre=replace(c.madre, modo=Modo.AUSENTE))
    elif variante == "perdida_retardo":
        c = replace(c, p_perdida=0.2, retardo=(1, 3))
    elif variante in ("rescate", "difusion"):
        c = replace(c, madre=replace(c.madre, modo=Modo[variante.upper()]))
    elif variante.startswith("limite_"):
        c = replace(c, limite=int(variante.split("_")[1]))
    return datos, c

casos = {}
for cfg in CONFIGS:
    for semilla in SEMILLAS:
        for variante in VARIANTES:
            datos, c = armar(cfg, semilla, variante)
            caso = {"correr": Simulacion(crear_mundo(datos, semilla), c).correr().__dict__}
            if nuevo:
                from aco_gemelo.cuadros import cuadros
                from aco_gemelo.visor.fuentes import EnsayoEnVivo
                sim = Simulacion(crear_mundo(datos, semilla), c)
                while not sim.avanzar():
                    pass
                caso["avanzar"] = sim.resultado.__dict__
                vivo = EnsayoEnVivo(crear_mundo(datos, semilla), c)
                vivo.hasta_el_final()
                r = Simulacion(crear_mundo(datos, semilla), c).correr()
                caso["cuadros_iguales"] = vivo.cuadros == cuadros(crear_mundo(datos, semilla), r, c.n_agentes)
                caso["vivo_igual"] = vivo.resultado == r
            casos[(cfg, semilla, variante)] = caso
pickle.dump(casos, open(salida, "wb"))
''' % (CONFIGS, SEMILLAS, VARIANTES)


def main() -> int:
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        archivo = subprocess.run(["git", "archive", COMMIT, "gemelo/aco_gemelo"], cwd=GEMELO.parent,
                                 capture_output=True, check=True).stdout
        with tarfile.open(fileobj=BytesIO(archivo)) as tar:
            tar.extractall(tmp / "viejo", filter="data")
        script = tmp / "correr.py"
        script.write_text(CORRER, encoding="utf-8")
        for nombre, raiz, nuevo in (("viejo", tmp / "viejo" / "gemelo", "0"), ("nuevo", GEMELO, "1")):
            subprocess.run([sys.executable, "-I", "-X", "utf8", str(script), str(raiz), str(GEMELO),
                            str(tmp / f"{nombre}.pkl"), nuevo], check=True)
        viejo = pickle.loads((tmp / "viejo.pkl").read_bytes())
        nuevo = pickle.loads((tmp / "nuevo.pkl").read_bytes())
    distintos, motivos, modos = [], set(), set()
    for clave, v in viejo.items():
        n = nuevo[clave]
        a = v["correr"]
        for cual in ("correr", "avanzar"):
            if n[cual] != a:
                distintos.append((clave, cual, [f for f in a if a[f] != n[cual][f]]))
        if not n["cuadros_iguales"]:
            distintos.append((clave, "cuadros"))
        if not n["vivo_igual"]:
            distintos.append((clave, "vivo"))
        motivos.add(a["motivo"])
        modos.add(a["modo_madre"])
    print(f"Ensayos: {len(viejo)} ({len(CONFIGS)} configuraciones × {len(SEMILLAS)} semillas × {len(VARIANTES)} variantes)")
    print(f"Modos de la madre: {sorted(modos)}; motivos: {sorted(motivos)}")
    print(f"Distintos: {distintos or 'ninguno'}")
    print("Resultado:", "PASA" if not distintos else "NO PASA")
    return 0 if not distintos else 1


if __name__ == "__main__":
    sys.exit(main())
