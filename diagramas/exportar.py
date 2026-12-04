"""Exporta los diagramas a PNG y detecta los PNG viejos (bloque G1 de PLAN-MEJORAS.md, decisión L5).

Fuentes y salidas:
- `drawio/<nombre>.drawio` → `png/<nombre>.png` con draw.io de escritorio (`-x -f png -s 2`). Sin `-e`: con el
  diagrama incrustado el PNG salía ilegible para Pillow (comprobado el 2026-12-04). Una página por archivo: draw.io
  exporta solo la primera.
- `respaldo/<nombre>.puml` → `respaldo/<nombre>.png` con PlantUML (Java). El `@startuml` debe ir sin nombre o con el
  mismo nombre del archivo. Los de componentes y estados pueden necesitar Graphviz, que no se probó (BAUL.md, B-020).

`huellas.json` guarda, por cada fuente, el sha256 de la fuente con que se exportó su PNG y el del PNG.

Uso, desde la raíz del repositorio (<python> = C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe, no el del PATH):
    <python> -I -X utf8 diagramas/exportar.py              # exporta lo que cambió
    <python> -I -X utf8 diagramas/exportar.py --todo       # exporta todo
    <python> -I -X utf8 diagramas/exportar.py --comprobar  # no exporta; sale con 1 si un PNG falta, es viejo o huérfano

Variables de entorno opcionales: `DRAWIO` (ruta de draw.io.exe) y `PLANTUML_JAR` (ruta de plantuml.jar).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DRAWIO_POR_DEFECTO = Path("C:/Program Files/draw.io/draw.io.exe")


def huella(ruta: Path) -> str:
    return hashlib.sha256(ruta.read_bytes()).hexdigest()


def fuentes(base: Path) -> list[tuple[Path, Path]]:
    """(fuente, png esperado) de cada diagrama, en orden."""
    pares = [(f, base / "png" / (f.stem + ".png")) for f in sorted((base / "drawio").glob("*.drawio"))]
    pares += [(f, f.with_suffix(".png")) for f in sorted((base / "respaldo").glob("*.puml"))]
    return pares


def buscar_drawio() -> Path:
    ruta = Path(os.environ.get("DRAWIO", DRAWIO_POR_DEFECTO))
    if not ruta.exists():
        sys.exit(f"No encuentro draw.io en {ruta}. Indique la ruta con la variable DRAWIO.")
    return ruta


def buscar_plantuml() -> Path:
    if "PLANTUML_JAR" in os.environ:
        ruta = Path(os.environ["PLANTUML_JAR"])
    else:
        candidatos = sorted((Path.home() / ".vscode" / "extensions").glob("jebbs.plantuml-*/plantuml.jar"))
        if not candidatos:
            sys.exit("No encuentro plantuml.jar. Indique la ruta con la variable PLANTUML_JAR.")
        ruta = candidatos[-1]
    if not ruta.exists():
        sys.exit(f"No encuentro {ruta}.")
    return ruta


def exportar(fuente: Path, png: Path) -> None:
    png.parent.mkdir(parents=True, exist_ok=True)
    if fuente.suffix == ".drawio":
        orden = [str(buscar_drawio()), "-x", "-f", "png", "-s", "2", "-o", str(png), str(fuente)]
    else:
        orden = ["java", "-jar", str(buscar_plantuml()), "-tpng", "-charset", "UTF-8", str(fuente)]
    # draw.io (Electron) se cayó una vez sin motivo y funcionó al repetir (BAUL.md, B-022): un solo reintento.
    for intento in (1, 2):
        salida = subprocess.run(orden, capture_output=True, text=True, timeout=180)
        if salida.returncode == 0 and png.exists():
            break
        if intento == 1 and fuente.suffix == ".drawio":
            print(f"draw.io falló con {fuente.name}; reintento una vez")
            continue
        pista = ""
        if fuente.suffix == ".puml" and salida.returncode == 0:
            pista = (f"\nPlantUML no escribió {png.name}: ¿el @startuml lleva otro nombre? Debe ir sin nombre o con "
                     f"'{fuente.stem}'.")
        sys.exit(f"Falló la exportación de {fuente.name}:{pista}\n{salida.stdout}\n{salida.stderr}")
    if png.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit(f"{png.name} no es un PNG válido.")


def guardar(archivo_huellas: Path, registro: dict, base: Path) -> None:
    vigentes = {f.relative_to(base).as_posix() for f, _ in fuentes(base)}
    limpio = {k: v for k, v in sorted(registro.items()) if k in vigentes}
    archivo_huellas.write_text(json.dumps(limpio, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None, base: Path = AQUI) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--todo", action="store_true", help="exporta todos los diagramas, aunque no hayan cambiado")
    p.add_argument("--comprobar", action="store_true",
                   help="solo comprueba; sale con 1 si hay PNG viejos, faltantes o huérfanos")
    args = p.parse_args(argv)
    for flujo in (sys.stdout, sys.stderr):  # sin esto, «→» rompe la salida redirigida (H4, revision_bloque_G.md)
        if hasattr(flujo, "reconfigure"):
            flujo.reconfigure(encoding="utf-8")

    archivo_huellas = base / "huellas.json"
    registro = json.loads(archivo_huellas.read_text(encoding="utf-8")) if archivo_huellas.exists() else {}
    problemas = 0
    for fuente, png in fuentes(base):
        clave = fuente.relative_to(base).as_posix()
        anterior = registro.get(clave, {})
        al_dia = (png.exists() and anterior.get("fuente") == huella(fuente)
                  and anterior.get("png") == huella(png))
        if args.comprobar:
            if not al_dia:
                problemas += 1
                print(f"VIEJO o FALTA  {clave} → {png.relative_to(base).as_posix()}")
            else:
                print(f"al día         {clave}")
            continue
        if al_dia and not args.todo:
            print(f"al día         {clave}")
            continue
        exportar(fuente, png)
        registro[clave] = {"fuente": huella(fuente), "png": huella(png)}
        guardar(archivo_huellas, registro, base)  # tras cada uno: si el siguiente falla, lo ya hecho queda anotado
        print(f"exportado      {clave} → {png.relative_to(base).as_posix()}")

    # PNG sin su fuente: en png/ (sin .drawio) y en respaldo/ (sin .puml; p. ej., un @startuml con otro nombre, N7 de
    # revision_bloque_G2.md).
    esperados = {png for _, png in fuentes(base)}
    for carpeta, fuente_esperada in (("png", ".drawio"), ("respaldo", ".puml")):
        ruta = base / carpeta
        for h in sorted(ruta.glob("*.png")) if ruta.exists() else []:
            if h not in esperados:
                problemas += 1
                print(f"HUÉRFANO       {h.relative_to(base).as_posix()} (sin su {fuente_esperada})")
    if not args.comprobar:
        guardar(archivo_huellas, registro, base)
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
