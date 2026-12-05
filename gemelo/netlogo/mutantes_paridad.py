"""Los 4 mutantes de la prueba de paridad (criterio 16.4 de D-001) y uno más (H1): la prueba debe fallar con cada uno.

Cada mutante es una copia de ``aco_mundo.nlogox`` con un error a propósito en una regla del mundo:

1. ``redondeo_normal``: la feromona percibida con el ``round`` de NetLogo (sube los .5) en vez del redondeo al par.
2. ``evaporar_antes``: evapora antes de aplicar las ACCION (deposita después de evaporar).
3. ``cortar_esquinas``: deja moverse en diagonal aunque una celda ortogonal esté bloqueada.
4. ``otro_orden``: aplica las ACCION en el orden inverso de agente.
5. ``vecina_sin_bits`` (fuera de los 4 de 16.4; H1 de ``revision_netlogo.md``): manda siempre ``ocupada`` = 0 y
   ``nido`` = 0 en las vecinas. Las agentes no leen esos dos campos, así que solo lo ve la comparación byte a byte
   de las ``PERCEPCION``.

La copia se escribe junto al modelo (``mutante_*.nlogox``, ignorada por git), porque el Python que arranca
NetLogo busca ``puente.py`` en la carpeta del modelo, y se borra al terminar. DETECTADO = al menos un caso
de ``comparar_paridad.casos()`` corre y da NO PASA por una diferencia (no por un fallo de NetLogo).

Uso, desde ``gemelo/``::

    python -X utf8 netlogo/mutantes_paridad.py [--todos] [--json informe.json]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))

import comparar_paridad as CP  # noqa: E402
import correr_netlogo as C  # noqa: E402

MUTANTES = {
    "redondeo_normal": ("report redondear-par (15 * f / tau-max) ;; regla: cuantizar",
                        "report round (15 * f / tau-max) ;; regla: cuantizar"),
    "evaporar_antes": ("  aplicar-acciones item 0 r\n  evaporar\n",
                       "  evaporar\n  aplicar-acciones item 0 r\n"),
    "cortar_esquinas": ("  if mx != 0 and my != 0 and not (libre-xy? (x + mx) y and libre-xy? x (y + my)) "
                        "[ report false ] ;; regla: sin cortar esquinas",
                        "  ;; regla: sin cortar esquinas (quitada por el mutante)"),
    "otro_orden": ("foreach acciones [ b -> ;; regla: orden de las ACCION",
                   "foreach reverse acciones [ b -> ;; regla: orden de las ACCION"),
    "vecina_sin_bits": ("[ 1 ] [ 0 ]) * 32\n         + (ifelse-value c = nido [ 1 ] [ 0 ]) * 16",
                        "[ 1 ] [ 0 ]) * 0\n         + (ifelse-value c = nido [ 1 ] [ 0 ]) * 0"),
}


def escribir_mutante(nombre: str) -> Path:
    original, cambio = MUTANTES[nombre]
    texto = C.MODELO.read_text(encoding="utf-8")
    if texto.count(original) != 1:
        raise ValueError(f"{nombre}: el texto a cambiar no aparece una sola vez en el modelo")
    ruta = AQUI / f"mutante_{nombre}.nlogox"
    ruta.write_text(texto.replace(original, cambio), encoding="utf-8")
    return ruta


def probar(nombre: str, lista: list[tuple], procesos: int = 3) -> dict:
    ruta = escribir_mutante(nombre)
    try:
        informe = CP.comparar(lista, procesos, modelo=ruta)
    finally:
        ruta.unlink(missing_ok=True)
    fallan = [r["caso"] for r in informe if not r["pasa"]]
    errores = [r["caso"] for r in informe if (r.get("diferencia") or "").startswith("NetLogo falló")]
    # Un NetLogo que no corre (por ejemplo, el mutante rompe la sintaxis) no cuenta: detectar es que el
    # ensayo corra y la comparación encuentre la diferencia.
    return {"mutante": nombre, "detectado": any(c not in errores for c in fallan),
            "casos_que_fallan": fallan, "fallos_de_netlogo": errores,
            "primera_diferencia": next((r["diferencia"] for r in informe if not r["pasa"]), None)}


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--todos", action="store_true", help="todos los casos de 16.4 (por defecto, uno de cada tipo)")
    ap.add_argument("--json", default=None)
    args = ap.parse_args(argv)
    lista = CP.casos(rapido=not args.todos)
    informe = [probar(nombre, lista) for nombre in MUTANTES]
    for r in informe:
        print(f"{'DETECTADO' if r['detectado'] else 'SOBREVIVE':10} {r['mutante']:16} "
              f"fallan {len(r['casos_que_fallan'])} de {len(lista)}: {r['primera_diferencia']}")
    if args.json:
        Path(args.json).write_text(json.dumps(informe, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0 if all(r["detectado"] for r in informe) else 1


if __name__ == "__main__":
    sys.exit(main())
