"""Corre ensayos con el mundo en NetLogo, sin ventana (artefacto 16; decisión 4 B de D-001).

Usa el Java que trae NetLogo (``runtime/bin/java.exe`` + ``org.nlogo.headless.Main``): en la máquina de desarrollo,
``JAVA_HOME`` apunta a una carpeta que no existe y Java 8 no acepta ``--add-exports`` (``06-revision_hechos.md``,
fila 35; K6 de ``05-critica_claude.md``).

Uso, desde ``gemelo/``, con el Python del entorno ``aco-gemelo``::

    python -X utf8 netlogo/correr_netlogo.py --config configs/default.yaml [--semilla N] [--salida carpeta]

Deja en la carpeta de salida ``estado.txt``, ``resultado.json``, ``tiempos.txt`` (ms de cada tick) y, con
``--registro``, ``registro.txt`` (estado de cada tick). Variable opcional: ``NETLOGO`` (carpeta de NetLogo 7.0.4).
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import subprocess
import sys
import tempfile
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
GEMELO = AQUI.parent
MODELO = AQUI / "aco_mundo.nlogox"
TOPE_MS = 10.0  #: tope de aviso por tick (16.5): señala, no reprueba
REINTENTOS_DE_ARRANQUE = 2  #: tope de reintentos del error "Python is not responding"
PAUSA_DE_REINTENTO_S = 2.0  #: espera antes del reintento n: n × esta pausa (R11-1)


def carpeta_netlogo() -> Path:
    return Path(os.environ.get("NETLOGO", "C:/Program Files/NetLogo 7.0.4"))


def _barra(p: Path | str) -> str:
    return str(p).replace("\\", "/")


def _correr_experimento(modelo: Path, setup: str, carpeta: Path, timeout: float,
                        env: dict | None = None) -> subprocess.CompletedProcess:
    nl = carpeta_netlogo()
    xml = ('<?xml version="1.0" encoding="utf-8"?>\n<experiments><experiment name="e" repetitions="1" '
           'sequentialRunOrder="true" runMetricsEveryStep="false" timeLimit="1">'
           f'<setup>{setup.replace("&", "&amp;").replace("<", "&lt;")}</setup><go>esperar</go>'
           '<metrics><metric>0</metric></metrics></experiment></experiments>\n')
    exp = carpeta / "exp.xml"
    exp.write_text(xml, encoding="utf-8")
    orden = [str(nl / "runtime" / "bin" / "java.exe"), "-XX:MaxRAMPercentage=25", "-Dfile.encoding=UTF-8",
             f"-Dnetlogo.extensions.dir={nl / 'extensions'}",
             "--add-exports=java.base/java.lang=ALL-UNNAMED",
             "--add-exports=java.desktop/sun.awt=ALL-UNNAMED",
             "--add-exports=java.desktop/sun.java2d=ALL-UNNAMED",
             "-classpath", str(nl / "app" / "netlogo-7.0.4.jar"), "org.nlogo.headless.Main",
             "--model", str(modelo), "--setup-file", str(exp),
             "--table", str(carpeta / "tabla.csv"), "--threads", "1"]
    return subprocess.run(orden, capture_output=True, text=True, timeout=timeout, env=env)


def leer_estado(carpeta: Path) -> dict[str, str]:
    archivo = carpeta / "estado.txt"
    if not archivo.exists():
        return {}
    return dict(linea.split("=", 1) for linea in archivo.read_text(encoding="utf-8").splitlines() if "=" in linea)


def leer_registro(archivo: Path) -> list[tuple]:
    """Registro de NetLogo: por tick, (tick, [(id, x, y, ok)], feromona de cada celda por filas, [bytes de cada
    PERCEPCION que salió en el tick, en el orden en que se mandaron])."""
    filas = []
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        tick, ags, taus, tramas = linea.split("|")
        agentes = [tuple(int(v) for v in a.split(",")) for a in ags.split(";")]
        ps = [[int(float(v)) for v in t.split(",")] for t in tramas.split(";") if t]
        filas.append((int(tick), agentes, [float(v) for v in taus.split()], ps))
    return filas


def leer_reglas(archivo: Path) -> dict:
    """Tabla de reglas de NetLogo: ``mover`` {(x, y, d): (nx, ny) o None} y ``q4`` [(tau, nivel)]."""
    mover, q4 = {}, []
    for linea in archivo.read_text(encoding="utf-8").splitlines():
        partes = linea.split()
        if partes[0] == "m":
            x, y, d, nx, ny = (int(v) for v in partes[1:])
            mover[(x, y, d)] = None if nx == -1 else (nx, ny)
        else:
            q4.append((float(partes[1]), int(float(partes[2]))))
    return {"mover": mover, "q4": q4}


def estadisticas(tiempos: list[float], tope: float = TOPE_MS) -> dict:
    """Mínimo, mediana, p95 y máximo de los ms por tick, y los ticks que pasan el tope de aviso."""
    if not tiempos:
        return {"ticks": 0}
    orden = sorted(tiempos)
    p95 = orden[min(len(orden) - 1, int(0.95 * len(orden)))]
    lentos = [(i, ms) for i, ms in enumerate(tiempos) if ms > tope]
    return {"ticks": len(tiempos), "min": orden[0], "mediana": statistics.median(orden), "p95": p95,
            "max": orden[-1], "media": statistics.fmean(orden), "tope_aviso_ms": tope,
            "sobre_tope": len(lentos), "lentos": lentos[:50]}


def correr(config: str | Path, semilla: int | None = None, salida: str | Path | None = None,
           registro: bool = False, python: str | None = None, modelo: Path = MODELO,
           timeout: float = 1800, env: dict | None = None) -> dict:
    """Corre un ensayo con NetLogo sin ventana y devuelve lo que dejó (estado, resultado, tiempos).

    ``python``: ruta de python.exe para el modelo; ``None`` = este Python; ``""`` = que el modelo use
    ``ACO_PYTHON`` (16.2). ``env``: variables de entorno de NetLogo (por defecto, las de este proceso).
    """
    python = sys.executable if python is None else python
    config = Path(config)
    if not config.is_absolute():
        config = (GEMELO / config).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        carpeta = Path(salida) if salida else Path(tmp)
        carpeta.mkdir(parents=True, exist_ok=True)
        setup = (f'correr-sin-ventana "{_barra(python)}" "{_barra(config)}" {-1 if semilla is None else semilla} '
                 f'"{_barra(carpeta.resolve())}" {"true" if registro else "false"}')
        reintentos = 0
        while True:
            t0 = time.perf_counter()
            r = _correr_experimento(modelo, setup, carpeta, timeout, env)
            segundos = time.perf_counter() - t0
            estado = leer_estado(carpeta)
            # Con varios NetLogo a la vez, la extensión py a veces dice "Python is not responding" al arrancar
            # (11 y 5 veces en dos corridas de 70 ensayos con 3 a la vez; en la ronda 010, QA agotó los reintentos
            # en 6 casos; la causa no se midió). Solo ese error se reintenta, con una pausa creciente (R11-1); que
            # la pausa lo evite no está medido.
            if "not responding" not in estado.get("mensaje", "") or reintentos == REINTENTOS_DE_ARRANQUE:
                break
            reintentos += 1
            time.sleep(PAUSA_DE_REINTENTO_S * reintentos)
        salida_dict: dict = {"rc": r.returncode, "estado": estado, "segundos_con_arranque": round(segundos, 2),
                             "carpeta": str(carpeta) if salida else None,
                             "reintentos_de_arranque": reintentos}
        if r.returncode != 0 or estado.get("estado") != "terminado":
            salida_dict["error"] = (r.stdout[-2000:] + r.stderr[-2000:]).strip() or estado.get("mensaje", "")
            return salida_dict
        salida_dict["resultado"] = json.loads((carpeta / "resultado.json").read_text(encoding="utf-8"))
        # Con 0 ticks (limite 0) NetLogo no crea los archivos: abrir y cerrar sin escribir no deja archivo.
        sin_ticks = salida_dict["resultado"]["ticks_total"] == 0
        archivo = carpeta / "tiempos.txt"
        texto = "" if sin_ticks and not archivo.exists() else archivo.read_text(encoding="utf-8")
        salida_dict["tiempos"] = estadisticas([float(v) for v in texto.split()])
        if registro:
            archivo = carpeta / "registro.txt"
            salida_dict["registro"] = [] if sin_ticks and not archivo.exists() else leer_registro(archivo)
            salida_dict["reglas"] = leer_reglas(carpeta / "reglas.txt")
        return salida_dict


def autoprueba(modelo: Path = MODELO, timeout: float = 300) -> dict[str, str]:
    """Reglas que se prueban dentro de NetLogo, sin Python: choque en esquina y saturación (16.1), tick
    módulo 65536 en la PERCEPCION (16.6)."""
    with tempfile.TemporaryDirectory() as tmp:
        carpeta = Path(tmp)
        salida = carpeta / "autoprueba.txt"
        r = _correr_experimento(modelo, f'autoprueba "{_barra(salida)}"', carpeta, timeout)
        if r.returncode != 0 or not salida.exists():
            return {"error": (r.stdout[-2000:] + r.stderr[-2000:]).strip()}
        return dict(linea.split("=", 1) for linea in salida.read_text(encoding="utf-8").splitlines())


def go_sin_setup(modelo: Path = MODELO, timeout: float = 300) -> dict[str, dict[str, str]]:
    """``go`` antes de ``setup`` (R11-3): con el modelo recién abierto y tras ``clear-all``. Devuelve, por caso,
    ``estado``, ``mensaje`` y ``err`` (``sin_error`` si ``go`` no lanzó un error de NetLogo)."""
    casos = {}
    with tempfile.TemporaryDirectory() as tmp:
        for nombre, antes in (("recien_abierto", ""), ("tras_clear_all", "clear-all ")):
            carpeta = Path(tmp) / nombre
            carpeta.mkdir()
            salida = carpeta / "go.txt"
            setup = (antes + 'let err "sin_error" carefully [ go ] [ set err error-message ] '
                     f'file-open "{_barra(salida)}" file-print (word "estado=" estado) '
                     'file-print (word "mensaje=" mensaje) file-print (word "err=" err) file-close')
            r = _correr_experimento(modelo, setup, carpeta, timeout)
            if r.returncode != 0 or not salida.exists():
                casos[nombre] = {"error": (r.stdout[-2000:] + r.stderr[-2000:]).strip()}
            else:
                casos[nombre] = dict(linea.split("=", 1) for linea in salida.read_text(encoding="utf-8").splitlines())
    return casos


def ciclo(config: str | Path, python: str | None = None, modelo: Path = MODELO, timeout: float = 600) -> dict[str, str]:
    """Casos límite del modelo (16.6): doble ``setup``, ensayo completo y ``go`` después del cierre."""
    python = sys.executable if python is None else python
    config = Path(config)
    if not config.is_absolute():
        config = (GEMELO / config).resolve()
    with tempfile.TemporaryDirectory() as tmp:
        carpeta = Path(tmp)
        salida = carpeta / "ciclo.txt"
        r = _correr_experimento(modelo, f'autoprueba-ciclo "{_barra(python)}" "{_barra(config)}" "{_barra(salida)}"',
                                carpeta, timeout)
        if r.returncode != 0 or not salida.exists():
            return {"error": (r.stdout[-2000:] + r.stderr[-2000:]).strip()}
        return dict(linea.split("=", 1) for linea in salida.read_text(encoding="utf-8").splitlines())


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--config", required=True, help="YAML del gemelo (relativo a gemelo/ o absoluto)")
    ap.add_argument("--semilla", type=int, default=None)
    ap.add_argument("--salida", default=None, help="carpeta para estado, resultado, tiempos y registro")
    ap.add_argument("--registro", action="store_true", help="guardar el estado de cada tick")
    ap.add_argument("--python", default=None, help="python.exe del entorno (por defecto, este)")
    args = ap.parse_args(argv)
    if args.semilla is not None and args.semilla < 0:
        ap.error("la semilla debe ser un entero mayor o igual que 0")
    r = correr(args.config, args.semilla, args.salida, args.registro, args.python)
    if "error" in r:
        print(f"falló (rc {r['rc']}): {r['error']}")
        return 1
    res, t = r["resultado"], r["tiempos"]
    print(f"motivo={res['motivo']} ticks={res['ticks_total']} verificada={res['verificada']} "
          f"bloqueadas={res['bloqueadas']} python={r['estado'].get('python')}")
    if t["ticks"] == 0:  # limite 0 (R11-2, H2 del reporte de QA 010)
        print("ms por tick: sin ticks (0 ticks)")
        return 0
    print(f"ms por tick: min={t['min']:.0f} mediana={t['mediana']:.0f} p95={t['p95']:.0f} max={t['max']:.0f} "
          f"media={t['media']:.2f}; sobre el tope de {t['tope_aviso_ms']:.0f} ms: {t['sobre_tope']} de {t['ticks']} "
          f"(resolución del reloj de NetLogo: 1 ms)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
