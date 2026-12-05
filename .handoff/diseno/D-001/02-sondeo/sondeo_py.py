"""Lado Python del sondeo de la ronda D-001 (paso 2). Lo importa NetLogo con la extensión `py`.

Mide tres cosas antes de proponer (respuestas P2 y P5 de `01-preguntas.md`):
1. Decimales: si NetLogo y Python dan exactamente los mismos números con las reglas de feromona del gemelo
   (`Mundo.depositar`, `Mundo.evaporar`, `Mundo.feromona_q4`) y la misma regla de redondeo.
2. Bytes: si NetLogo puede armar `PERCEPCION` y leer `ACCION` con aritmética, igual que `aco_gemelo.protocolo`.
3. Costo por tick de la extensión `py` con 6 agentes.

No es código del gemelo: es una medición de diseño. Los resultados van a `R` y `guardar` los escribe en JSON.
"""
from __future__ import annotations

import json
import random
from pathlib import Path

from aco_gemelo.protocolo.codec import a_binario, crear, de_binario

ID_MUNDO = 0xFE


def _mundo_python(rho: float, tau_max: float, unidad: float, n: int) -> tuple[list[float], list[int]]:
    """La misma secuencia que `sondear-decimales` en NetLogo, con las expresiones de `mundo.py`."""
    tau = 0.0
    taus, qs = [], []
    for k in range(n):
        if k % 3 == 0:
            deposito = k % 7  # unidades del campo `deposito` de una ACCION
            tau = min(tau_max, tau + deposito * unidad)  # Mundo.depositar
        tau *= 1 - rho  # Mundo.evaporar
        taus.append(tau)
        qs.append(round(15 * tau / tau_max))  # Mundo.feromona_q4
    return taus, qs


def decimales(R: dict, caso: str, rho: float, tau_max: float, unidad_num: int, unidad_den: int,
              nl_taus: list, nl_qs: list) -> None:
    unidad = unidad_num / unidad_den
    taus, qs = _mundo_python(rho, tau_max, unidad, len(nl_taus))
    distintos = [i for i, (a, b) in enumerate(zip(taus, nl_taus)) if a != float(b)]
    q_distintos = [i for i, (a, b) in enumerate(zip(qs, nl_qs)) if a != int(b)]
    R.setdefault("decimales", []).append({
        "caso": caso, "rho": rho, "tau_max": tau_max, "unidad": f"{unidad_num}/{unidad_den}", "n": len(nl_taus),
        "tau_distintos": len(distintos), "primer_tau_distinto": distintos[0] if distintos else None,
        "q4_distintos": len(q_distintos), "primer_q4_distinto": q_distintos[0] if q_distintos else None,
        "max_tau": max(taus), "min_tau_no_cero": min((t for t in taus if t > 0), default=None),
    })


def redondeo(R: dict, valores: list, nl_round: list) -> None:
    R["redondeo"] = [{"x": x, "python_round": round(x), "netlogo_round": int(r)} for x, r in zip(valores, nl_round)]


# ------------------------------------------------------------------ bytes


def percepciones_esperadas(R: dict, casos: list) -> None:
    """`casos`: [campos, bytes de NetLogo]; compara con `a_binario(crear("PERCEPCION", ...))`."""
    malos = 0
    for campos, nl_bytes in casos:
        src, dst, seq, tick, flags, pos, ok, vecinas = campos
        msg = crear("PERCEPCION", src=int(src), dst=int(dst), seq=int(seq), tick=int(tick), flags=int(flags),
                    pos=int(pos), ok=int(ok),
                    vecinas=[{"clase": int(c), "ocupada": int(o), "nido": int(n), "fero": int(f)}
                             for c, o, n, f in vecinas])
        malos += list(a_binario(msg)) != [int(b) for b in nl_bytes]
    R["percepcion_netlogo_vs_python"] = {"casos": len(casos), "distintos": malos}


def acciones_muestra(n: int, semilla: int) -> list:
    """`n` mensajes ACCION al azar: [bytes, campos esperados]."""
    azar = random.Random(semilla)
    salida = []
    for _ in range(n):
        campos = dict(src=azar.randrange(1, 254), dst=ID_MUNDO, seq=azar.randrange(256),
                      tick=azar.randrange(65536), flags=0, accion=azar.randrange(4), dir=azar.randrange(8),
                      deposito=azar.randrange(256))
        msg = crear("ACCION", **campos)
        orden = ["src", "dst", "seq", "tick", "flags", "accion", "dir", "deposito"]
        salida.append([list(a_binario(msg)), [campos[k] for k in orden]])
    return salida


def acciones_comparar(R: dict, muestra: list, nl_leidos: list) -> None:
    malos = sum([int(v) for v in leido] != esperado for (_, esperado), leido in zip(muestra, nl_leidos))
    R["accion_leida_en_netlogo"] = {"casos": len(muestra), "distintos": malos}


# ------------------------------------------------------------------ costo


def muestra_percepcion() -> list[int]:
    vecinas = [{"clase": i % 4, "ocupada": i % 2, "nido": int(i == 0), "fero": (3 * i) % 16} for i in range(9)]
    return list(a_binario(crear("PERCEPCION", src=ID_MUNDO, dst=1, tick=5, pos=0x23, ok=1, vecinas=vecinas)))


def responder(p: list) -> list[int]:
    """Lo mínimo que hará el puente por agente: leer la PERCEPCION y devolver una ACCION, en bytes."""
    m = de_binario(bytes(int(b) for b in p))
    acc = crear("ACCION", src=m["dst"], dst=ID_MUNDO, tick=m["tick"], accion=2, dir=3, deposito=1)
    return list(a_binario(acc))


def responder_lote(ps: list) -> list[list[int]]:
    return [responder(p) for p in ps]


def costos(R: dict, datos: list) -> None:
    n_agentes, n_ticks, t_vacio, t_uno, t_lote = datos
    R.setdefault("costo", []).append({
        "n_agentes": n_agentes, "n_ticks": n_ticks,
        "ms_por_tick_llamada_vacia_por_agente": 1000 * t_vacio / n_ticks,
        "ms_por_tick_un_viaje_por_agente": 1000 * t_uno / n_ticks,
        "ms_por_tick_un_viaje_por_tick": 1000 * t_lote / n_ticks,
    })


def guardar(R: dict, ruta: str) -> None:
    casa = str(Path.home()).replace("\\", "/")
    texto = json.dumps(R, ensure_ascii=False, indent=2).replace(casa, "~").replace(casa.replace("/", "\\\\"), "~")
    Path(ruta).write_text(texto + "\n", encoding="utf-8")
