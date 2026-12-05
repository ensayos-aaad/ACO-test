"""Paridad tick a tick entre el gemelo determinista y el mundo en NetLogo (criterio 16.4 de D-001).

Para cada caso corre el mismo ensayo dos veces, con la misma configuración y la misma semilla:

- A: el gemelo determinista (``Simulacion.avanzar``), leyendo después de cada tick la posición y el
  ``ok`` de cada agente y la feromona de cada celda **sin redondear** desde ``sim.mundo`` (no desde
  ``Resultado.feromona``, que guarda 6 decimales; ``06-revision_hechos.md``, punto 2), y los bytes de cada
  ``PERCEPCION`` que manda el mundo (un espía en ``canal.enviar``);
- B: NetLogo sin ventana + ``puente.py``, con el registro por tick que escribe el modelo (también los bytes de
  cada ``PERCEPCION``: H1 de ``revision_netlogo.md``; los campos ``ocupada`` y ``nido`` no cambian la conducta
  de las agentes, así que sin esto un error en ellos pasaría).

PASA si son **idénticos** (``==``, sin tolerancia; K2) en cada tick y en todos los campos del
``Resultado``, y si las **reglas del mundo** dan lo mismo en la tabla que escribe NetLogo al empezar: ``mover``
desde cada celda en las 8 direcciones (frente a ``Mundo.mover``) y la feromona cuantizada en múltiplos de 1/2 nivel
(frente a ``Mundo.feromona_q4``). La tabla la decidió el operador el 2026-12-05: las agentes nunca piden cortar una
esquina, así que sin ella la paridad no ve esa regla (H2 de ``revision_netlogo.md``). Si no, dice lo que difiere.

Uso, desde ``gemelo/``::

    python -X utf8 netlogo/comparar_paridad.py [--rapido] [--procesos 3] [--json informe.json]
"""

from __future__ import annotations

import argparse
import json
import math
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import yaml

AQUI = Path(__file__).resolve().parent
GEMELO = AQUI.parent
sys.path.insert(0, str(GEMELO))
sys.path.insert(0, str(AQUI))

from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.motor import Simulacion  # noqa: E402
from aco_gemelo.protocolo import ID_MUNDO, a_binario, nombre_de  # noqa: E402

import correr_netlogo as C  # noqa: E402
from puente import resultado_a_dict  # noqa: E402

#: Mundo escrito a mano para el caso ``personalizado`` (8 × 6, con una pared y dos pasos).
PERSONALIZADO = {"escenario": "personalizado", "ancho": 8, "alto": 6,
                 "obstaculos": [[3, 0], [3, 1], [3, 2], [3, 4], [5, 1], [5, 2], [5, 3], [5, 4], [5, 5]],
                 "inicio": [0, 5], "meta": [7, 0]}


def casos(rapido: bool = False) -> list[tuple[str, str, int, dict]]:
    """(nombre, yaml base, semilla, cambios al YAML). Los de 16.4; ``rapido`` toma uno de cada tipo."""
    semillas = range(1, 4) if rapido else range(1, 11)
    lista = []
    for yaml_base in ("default.yaml", "aleatorio.yaml", "puente_doble.yaml"):
        for s in semillas if not rapido else [1]:
            lista.append((f"{yaml_base[:-5]}-{s}", yaml_base, s, {}))
    for modo in ("rescate", "difusion"):
        for s in semillas:
            lista.append((f"{modo}-{s}", "default.yaml", s, {"madre": {"modo": modo}}))
    for s in semillas:
        lista.append((f"perdida_retardo-{s}", "default.yaml", s, {"canal": {"p_perdida": 0.2, "retardo": [1, 3]}}))
    for s in semillas:
        lista.append((f"personalizado-{s}", "default.yaml", s, {"mundo": dict(PERSONALIZADO)}))
    if rapido:
        lista = [c for c in lista if c[2] == 1]
    return lista


def escribir_yaml(base: str, cambios: dict, carpeta: Path, nombre: str) -> Path:
    datos = cargar(GEMELO / "configs" / base)
    for seccion, valores in cambios.items():
        if seccion == "mundo" and valores.get("escenario") == "personalizado":
            escalas = {k: v for k, v in (datos.get("mundo") or {}).items() if k in ("tau_max", "unidad_deposito")}
            datos["mundo"] = {**valores, **escalas}
        else:
            datos.setdefault(seccion, {}).update(valores)
    datos.setdefault("ensayo", {})["registrar"] = True
    ruta = carpeta / f"{nombre}.yaml"
    ruta.write_text(yaml.safe_dump(datos, allow_unicode=True), encoding="utf-8")
    return ruta


def correr_gemelo(ruta_yaml: Path, semilla: int):
    datos = cargar(ruta_yaml)
    sim = Simulacion(crear_mundo(datos, semilla), config_ensayo(datos, semilla))
    canal, enviadas = sim.actor_mundo.canal, []
    enviar = canal.enviar

    def espia(msg, *args, **kwargs):  # copia los bytes de cada PERCEPCION del mundo
        if nombre_de(msg) == "PERCEPCION" and msg["src"] == ID_MUNDO:
            enviadas.append(list(a_binario(msg, sim.ctx)))
        return enviar(msg, *args, **kwargs)

    canal.enviar = espia
    registro = []
    while not sim.avanzar():
        m, am = sim.mundo, sim.actor_mundo
        agentes = [(i, x, y, int(am.ok[i])) for i, (x, y) in sorted(am.pos.items())]
        taus = [m.feromona((x, y)) for y in range(m.alto) for x in range(m.ancho)]
        registro.append((sim.tick - 1, agentes, taus, enviadas[:]))
        enviadas.clear()
    return sim.resultado, registro


def medio_nivel(tau: float, tau_max: float) -> int | None:
    """Cuántos medios niveles de q4 es ``tau`` (0 a 30), o ``None`` si no cae en uno. Con tolerancia: con algunos
    ``tau_max`` (10, 20, 100, 0,3…) la ida y vuelta por coma flotante no da el entero exacto (H4 del reporte de QA 010).
    Por eso el contador de medios niveles impares del informe incluye puntos que en coma flotante no son empates exactos
    (con ``tau_max`` 10: 15 contados, 14 exactos); en esos puntos no se prueba el redondeo al par (H-A de
    ``revision_r011.md``). Con ``tau_max`` 0 lanza ``ZeroDivisionError``, como el código anterior (H-H)."""
    k = 2 * 15 * tau / tau_max
    return round(k) if math.isclose(k, round(k), rel_tol=0, abs_tol=1e-9) else None


def diferencia_de_reglas(ruta_yaml: Path, semilla: int, reglas: dict) -> str | None:
    """Compara la tabla de reglas de NetLogo con las reglas del ``Mundo`` de Python en el mismo mundo."""
    mundo = crear_mundo(cargar(ruta_yaml), semilla)
    esperadas = {(x, y, d) for y in range(mundo.alto) for x in range(mundo.ancho) for d in range(8)}
    if set(reglas["mover"]) != esperadas:
        return f"tabla de mover incompleta: {len(reglas['mover'])} de {len(esperadas)} entradas"
    for (x, y, d), destino in sorted(reglas["mover"].items()):
        if mundo.mover((x, y), d) != destino:
            return f"regla mover desde {(x, y)} en la dirección {d}: {mundo.mover((x, y), d)} frente a {destino} en NetLogo"
    medios = [medio_nivel(tau, mundo.tau_max) for tau, _ in reglas["q4"]] if mundo.tau_max else list(range(31))
    if None in medios or sorted(medios) != list(range(31)):
        return f"tabla de q4 incompleta: {len(reglas['q4'])} valores, no los 31 medios niveles de 0 a 15"  # N2
    libre = mundo.celdas_libres()[0]
    for tau, nivel in reglas["q4"]:
        mundo._tau[libre] = tau  # la celda toma ese valor solo para preguntar al Mundo cómo lo cuantiza
        if mundo.feromona_q4(libre) != nivel:
            return f"regla q4 con tau {tau!r}: {mundo.feromona_q4(libre)} frente a {nivel} en NetLogo"
    return None


def primera_diferencia(reg_g: list, reg_n: list) -> str | None:
    for (tg, ag, fg, pg), (tn, an, fn, pn) in zip(reg_g, reg_n):
        if tg != tn:
            return f"tick {tg} frente a {tn} en NetLogo"
        if pg != pn:
            k = next((k for k, (a, b) in enumerate(zip(pg, pn)) if a != b), min(len(pg), len(pn)))
            return (f"tick {tg}: PERCEPCION {k} {pg[k] if k < len(pg) else None} frente a "
                    f"{pn[k] if k < len(pn) else None} en NetLogo")
        if ag != an:
            return f"tick {tg}: agentes {ag} frente a {an} en NetLogo"
        if fg != fn:
            celda = next(k for k, (a, b) in enumerate(zip(fg, fn)) if a != b)
            return f"tick {tg}: feromona de la celda {celda} {fg[celda]!r} frente a {fn[celda]!r} en NetLogo"
    if len(reg_g) != len(reg_n):
        return f"ticks registrados: {len(reg_g)} en el gemelo y {len(reg_n)} en NetLogo"
    return None


def cargar_tau_max(ruta_yaml: Path, semilla: int) -> float:
    return crear_mundo(cargar(ruta_yaml), semilla).tau_max


def comparar_caso(caso: tuple, carpeta: Path, modelo: Path = C.MODELO) -> dict:
    nombre, base, semilla, cambios = caso
    ruta = escribir_yaml(base, cambios, carpeta, nombre)
    esperado, reg_g = correr_gemelo(ruta, semilla)
    nl = C.correr(ruta, semilla, registro=True, modelo=modelo)
    salida = {"caso": nombre, "semilla": semilla, "ticks": esperado.ticks_total, "motivo": esperado.motivo,
              "percepciones": sum(len(f[3]) for f in reg_g),
              "reintentos_de_arranque": nl.get("reintentos_de_arranque", 0)}
    if "error" in nl:
        return {**salida, "pasa": False, "diferencia": f"NetLogo falló: {nl['error'][-500:]}"}
    salida["ms"] = {k: nl["tiempos"].get(k) for k in ("media", "mediana", "p95", "max", "sobre_tope")}
    salida["segundos_netlogo"] = nl["segundos_con_arranque"]
    reg_n = [(t, [tuple(a) for a in ags], taus, ps) for t, ags, taus, ps in nl["registro"]]
    salida["reglas"] = {"mover": len(nl["reglas"]["mover"]), "q4": len(nl["reglas"]["q4"]),
                        "q4_en_medio_nivel": sum(1 for tau, _ in nl["reglas"]["q4"]
                                                 if medio_nivel(tau, cargar_tau_max(ruta, semilla)) in range(1, 31, 2))}
    diferencia = diferencia_de_reglas(ruta, semilla, nl["reglas"]) or primera_diferencia(reg_g, reg_n)
    if diferencia is None:
        obtenido = nl["resultado"]
        obtenido["feromona"] = [[round(v, 6) for v in taus] for _, _, taus, _ in reg_n]
        esperado_d = resultado_a_dict(esperado)
        distintos = sorted(k for k in esperado_d if esperado_d[k] != obtenido.get(k))
        if distintos:
            diferencia = f"Resultado distinto en {distintos}"
    return {**salida, "pasa": diferencia is None, "diferencia": diferencia}


def comparar(lista: list[tuple], procesos: int = 3, modelo: Path = C.MODELO) -> list[dict]:
    with tempfile.TemporaryDirectory() as tmp:
        carpeta = Path(tmp)
        with ThreadPoolExecutor(max_workers=procesos) as pool:
            return list(pool.map(lambda c: comparar_caso(c, carpeta, modelo), lista))


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--rapido", action="store_true", help="un caso de cada tipo (semilla 1)")
    ap.add_argument("--procesos", type=int, default=3)
    ap.add_argument("--json", default=None, help="guardar el informe en este archivo")
    args = ap.parse_args(argv)
    informe = comparar(casos(args.rapido), args.procesos)
    for r in informe:
        estado = "PASA" if r["pasa"] else "NO PASA"
        print(f"{estado:8} {r['caso']:22} ticks={r['ticks']:5} {r['motivo']:20} {r.get('diferencia') or ''}")
    pasan = sum(r["pasa"] for r in informe)
    reintentos = sum(r.get("reintentos_de_arranque", 0) for r in informe)
    arranque = sum(1 for r in informe if (r.get("diferencia") or "").startswith("NetLogo falló"))
    print(f"{pasan} de {len(informe)} idénticos; reintentos de arranque: {reintentos}; "
          f"casos que NetLogo no pudo correr: {arranque}")
    if arranque:
        print("Si fallan por \"Python is not responding\", repítalo con --procesos 1 (REPRODUCIR.md §2.9).")
    if args.json:
        Path(args.json).write_text(json.dumps(informe, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if pasan == len(informe) else 1


if __name__ == "__main__":
    sys.exit(main())
