"""Puente entre el modelo NetLogo (el mundo) y los agentes y la madre del gemelo (Python).

Artefacto 16, diseño aprobado en la ronda D-001 (``.handoff/diseno/D-001/07-acuerdo.md``):

- NetLogo tiene el mundo y el reloj: obstáculos, feromona, movimientos y evaporación viven en los
  patches. Este módulo **no** corre esas reglas: al crearse, cambia ``percibir``, ``aplicar_accion``,
  ``depositar`` y ``evaporar`` de su ``Mundo`` por funciones que fallan (criterio 16.1). El ``Mundo``
  de Python solo arma el escenario (YAML + semilla) y da el largo óptimo y el conocimiento de la madre.
- Un viaje por tick (diagrama ``D-001_secuencia_acordada.png``): NetLogo manda las ``PERCEPCION`` de
  los agentes activos y recibe las ``ACCION`` más el estado de la fase. Al terminar, un **viaje de
  cierre** con las ``PERCEPCION`` finales, que se leen sin ponerlas en el canal (K1 de
  ``05-critica_claude.md``).
- Los mensajes entre el mundo y las agentes cruzan solo como bytes del protocolo, en listas de enteros (P5 b,
  decisión 2, criterio 16.3); además cruzan, una vez, el escenario y, en cada tick, el estado de la fase (H4 de
  ``revision_netlogo.md``). Cada trama se valida: largo exacto, tipo y vuelta ``a_binario(de_binario(b)) == b``.
- ``motor/simulacion.py`` no se toca (decisión 1 B): este módulo lleva su propia copia de las fases
  (``_avanzar_fase``, ``_soltar``, ``_lanzar_verificadora``), del registro por tick y del cierre
  (``_resultado``, ``_mecanismos``, vaciado B4). Son copias de ``simulacion.py`` (líneas 200–370 en
  ``e91c77c``); la prueba de paridad (16.4) vigila que no se separen.

Diferencia declarada con el gemelo: la madre del tick ``t`` corre antes de que NetLogo aplique las
``ACCION`` de ``t`` (en el gemelo, después). Solo cambiaría algo si el canal usara la posición de los
actores, y eso solo pasa con mensajes de cabecera corta, que hoy nadie envía (``canal.py:199-210``;
``06-revision_hechos.md``, punto 4). Lo confirma la paridad.
"""

from __future__ import annotations

import json
import sys
from dataclasses import asdict, replace
from pathlib import Path
from typing import Any

_GEMELO = Path(__file__).resolve().parents[1]
if str(_GEMELO) not in sys.path:
    sys.path.insert(0, str(_GEMELO))

from aco_gemelo.agente import Agente, Estado  # noqa: E402
from aco_gemelo.agente.agente import MOTIVOS_RUTA  # noqa: E402
from aco_gemelo.canal import CanalMemoria  # noqa: E402
from aco_gemelo.config import cargar, config_ensayo, crear_mundo  # noqa: E402
from aco_gemelo.madre import Madre, Modo  # noqa: E402
from aco_gemelo.motor.simulacion import ConfigEnsayo, Resultado  # noqa: E402
from aco_gemelo.mundo import Mundo  # noqa: E402
from aco_gemelo.mundo.mundo import Celda  # noqa: E402
from aco_gemelo.protocolo import (  # noqa: E402
    FLAG_ACK,
    ID_DIFUSION,
    ID_MADRE,
    ID_MUNDO,
    Contexto,
    a_binario,
    byte_a_celda,
    celda_a_byte,
    crear,
    de_binario,
    nombre_de,
)

#: Reglas del mundo que viven en NetLogo; en el ``Mundo`` de Python quedan prohibidas (16.1).
REGLAS_DEL_MUNDO = ("percibir", "aplicar_accion", "depositar", "evaporar")
#: Largo en bytes de las dos tramas que cruzan (``protocolo.tamanos``).
LARGO = {"PERCEPCION": 18, "ACCION": 9}
#: Código del motivo de cierre, el mismo del mensaje FIN.
CODIGO_MOTIVO = {"verificada": 0, "limite": 1, "verificadora_fallo": 2, "abortado": 3}


class ErrorDeTrama(ValueError):
    """Una trama que llegó de NetLogo no es un mensaje válido del protocolo (16.3)."""


def _prohibida(nombre: str):
    def falla(*_args, **_kwargs):
        raise RuntimeError(f"Mundo.{nombre} no se usa con NetLogo: el mundo vive en los patches (16.1)")
    return falla


def _entero_de_byte(valor: Any) -> int:
    if isinstance(valor, bool) or not isinstance(valor, (int, float)):
        raise ErrorDeTrama(f"byte no numérico: {valor!r}")
    if isinstance(valor, float):
        if not valor.is_integer():
            raise ErrorDeTrama(f"byte no entero: {valor!r}")
        valor = int(valor)
    if not 0 <= valor <= 255:
        raise ErrorDeTrama(f"byte fuera de 0–255: {valor}")
    return valor


def leer_trama(trama: Any, nombre: str, ctx: Contexto) -> dict:
    """Valida y decodifica una trama (lista de enteros 0–255) del tipo ``nombre``.

    Lanza ``ErrorDeTrama`` si no es una lista, si algún valor no es un byte, si el largo no es el
    exacto, si no se puede decodificar, si es de otro tipo o si al volver a codificarla no da los
    mismos bytes.
    """
    if not isinstance(trama, (list, tuple)):
        raise ErrorDeTrama(f"{nombre}: se esperaba una lista de bytes, llegó {type(trama).__name__}")
    datos = bytes(_entero_de_byte(v) for v in trama)
    if len(datos) != LARGO[nombre]:
        raise ErrorDeTrama(f"{nombre}: {len(datos)} bytes; deben ser {LARGO[nombre]}")
    try:
        msg = de_binario(datos, ctx)
    except ValueError as error:
        raise ErrorDeTrama(f"{nombre}: no se puede decodificar ({error})") from error
    if nombre_de(msg) != nombre:
        raise ErrorDeTrama(f"se esperaba {nombre} y llegó {nombre_de(msg)}")
    if a_binario(msg, ctx) != datos:
        raise ErrorDeTrama(f"{nombre}: al volver a codificarla no da los mismos bytes")
    return msg


class Puente:
    """Los agentes y la madre del gemelo, conectados a un mundo que corre en NetLogo.

    Uso desde NetLogo (``aco_mundo.nlogox``), un tick por ``go``:

    1. ``Puente.desde_yaml(ruta, semilla)`` y ``escenario()`` para dibujar el mundo.
    2. ``empezar()``: la fase del tick 0 (quiénes salen, si el ensayo ya termina).
    3. ``paso(percepciones)`` en cada tick: devuelve ``[acciones, terminó, activos, verificadora]``.
    4. ``cerrar(percepciones)`` una vez, con las ``PERCEPCION`` finales: arma el ``Resultado``.
    """

    def __init__(self, mundo: Mundo, config: ConfigEnsayo | None = None) -> None:
        self.mundo = mundo
        for nombre in REGLAS_DEL_MUNDO:
            setattr(mundo, nombre, _prohibida(nombre))
        self.config = cfg = config or ConfigEnsayo()
        self.ctx = Contexto(mundo.ancho, mundo.alto, 8)
        # Espejo de lo que NetLogo informa en cada PERCEPCION; el canal lo usa para la difusión por radio.
        self.pos: dict[int, Celda] = {}
        self.canal = CanalMemoria(
            self.ctx, posicion=lambda i: self.pos.get(i), radio=cfg.radio, p_perdida=cfg.p_perdida,
            retardo=cfg.retardo, semilla=cfg.semilla, formato=cfg.formato)
        self.canal.registrar(ID_MUNDO)  # mismo orden de alta que el gemelo: mundo, madre, agentes
        self.activos: set[int] = set()
        self.bloqueadas = 0
        self.historial: list[tuple[int, int, Celda]] = []
        self.con_madre = cfg.madre.modo is not Modo.AUSENTE
        self.madre = Madre(self.canal, cfg.madre, self.ctx)
        self._config_agente = replace(
            cfg.agente, con_madre=self.con_madre, verificadora=False,
            informa_mapa=cfg.madre.modo in (Modo.RESCATE, Modo.DIFUSION))
        self.agentes = [Agente(i, self.canal, self._config_agente, cfg.semilla)
                        for i in range(1, cfg.n_agentes + 1)]
        for agente in self.agentes:
            self._agregar(agente.id, activo=cfg.salida_cada == 0)
        self.verificadora: Agente | None = None
        self.ticks_asentadas: int | None = None
        self.serie: list[dict[str, float]] = []
        self.mapa_madre: list[tuple[int, int]] = []
        self.abortado = False
        self.tick = 0
        self.termino = False
        self.resultado: Resultado | None = None
        self._atendidos: set[int] = set()  #: agentes cuya ACCION salió en el último viaje
        self.tramas = {"PERCEPCION": 0, "ACCION": 0}  #: tramas que cruzaron, por tipo (16.3)
        self._empezado = False
        if self.con_madre:  # B1, como en el gemelo: la madre anuncia el ensayo
            self.canal.enviar(crear(
                "INICIO", src=ID_MADRE, dst=ID_DIFUSION, tick=0, flags=FLAG_ACK,
                ancho_m1=mundo.ancho - 1, alto_m1=mundo.alto - 1, nido=celda_a_byte(mundo.inicio),
                vecindad=1, modo_com=0, modo_madre=int(cfg.madre.modo), verificadora=0,
                semilla=cfg.semilla & 0xFFFF, delta_t=cfg.madre.delta_t, K=cfg.agente.K))

    @classmethod
    def desde_yaml(cls, ruta: str | Path, semilla: int | None = None) -> Puente:
        """Arma el puente con un YAML del gemelo; ``semilla`` (≥ 0) reemplaza a la del archivo."""
        datos = cargar(ruta)
        return cls(crear_mundo(datos, semilla), config_ensayo(datos, semilla))

    # ------------------------------------------------------------------ lo que pide NetLogo

    def escenario(self) -> list:
        """Lo que NetLogo necesita para armar el mundo, una sola vez al iniciar.

        ``[ancho, alto, [x, y] del nido, [x, y] de la meta, tau_max, unidad_deposito, rho, n_agentes,
        limite, [[x, y] de cada obstáculo], tau0]``, con ``y`` hacia abajo como en el gemelo.
        """
        m, cfg = self.mundo, self.config
        return [m.ancho, m.alto, list(m.inicio), list(m.meta), m.tau_max, m.unidad_deposito, cfg.rho,
                cfg.n_agentes, cfg.limite, [list(c) for c in sorted(m.obstaculos)], m.tau0]

    def empezar(self) -> list:
        """Fase del tick 0. Devuelve ``[terminó, activos, id de la verificadora nueva o 0]``."""
        if self._empezado:
            raise RuntimeError("empezar() ya se llamó; para otro ensayo, otro Puente")
        self._empezado = True
        return self._fase()

    def paso(self, percepciones: list) -> list:
        """Un tick: las ``PERCEPCION`` de NetLogo entran al canal y salen las ``ACCION``.

        Devuelve ``[acciones, terminó, activos, verificadora]``: ``acciones`` son tramas ``ACCION``
        (listas de 9 enteros) en orden de agente; las demás, la fase del tick siguiente.
        """
        if not self._empezado:
            raise RuntimeError("Falta empezar()")
        if self.termino:
            raise RuntimeError("El ensayo ya terminó: falta el viaje de cierre, cerrar()")
        t = self.tick
        mensajes = self._recibir_percepciones(percepciones, t)
        self.canal.avanzar(t)
        for msg in mensajes:
            self.canal.enviar(msg)
        for agente in self._actores():
            agente.paso(t)
        acciones = sorted((m for m in self.canal.recibir(ID_MUNDO) if nombre_de(m) == "ACCION"),
                          key=lambda m: m["src"])  # orden fijo, por agente (B5)
        tramas = []
        for msg in acciones:
            datos = a_binario(msg, self.ctx)
            if len(datos) != LARGO["ACCION"]:
                raise ErrorDeTrama(f"ACCION de {len(datos)} bytes")
            tramas.append(list(datos))
        self.tramas["ACCION"] += len(tramas)
        self._atendidos = {m["src"] for m in acciones}
        self.madre.paso(t)
        self._registrar_tick()
        self.tick += 1
        return [tramas, *self._fase()]

    def cerrar(self, percepciones: list) -> list:
        """Viaje de cierre: lee las ``PERCEPCION`` finales **sin** ponerlas en el canal y arma el resultado.

        Devuelve ``[código del motivo, ticks_total, verificada (0/1), largo_verificado o -1, bloqueadas]``
        para mostrarlo en la ventana; el ``Resultado`` completo queda en ``self.resultado``.
        """
        if not self.termino:
            raise RuntimeError("El ensayo no ha terminado: el viaje de cierre va al final")
        if self.resultado is not None:
            raise RuntimeError("El viaje de cierre ya se hizo")
        self._recibir_percepciones(percepciones, self.tick)
        self.resultado = r = self._resultado()
        for agente in self._actores():  # entrega el FIN
            agente.paso(self.tick)
        return [CODIGO_MOTIVO[r.motivo], r.ticks_total, int(r.verificada),
                -1 if r.largo_verificado is None else r.largo_verificado, r.bloqueadas]

    def guardar_resultado(self, ruta: str | Path) -> None:
        """Escribe el ``Resultado`` en JSON (lo usan ``correr_netlogo.py`` y la prueba de paridad)."""
        if self.resultado is None:
            raise RuntimeError("No hay resultado: falta el viaje de cierre")
        Path(ruta).write_text(json.dumps(resultado_a_dict(self.resultado), ensure_ascii=False),
                              encoding="utf-8")

    # ------------------------------------------------------------------ tramas

    def _recibir_percepciones(self, percepciones: list, t: int) -> list[dict]:
        """Valida las PERCEPCION de un viaje y cuenta lo que dejaron las ACCION del viaje anterior."""
        if not isinstance(percepciones, (list, tuple)):
            raise ErrorDeTrama("Se esperaba la lista de PERCEPCION de los agentes activos")
        mensajes = [leer_trama(p, "PERCEPCION", self.ctx) for p in percepciones]
        destinos = [m["dst"] for m in mensajes]
        if destinos != sorted(self.activos):
            raise ErrorDeTrama(f"PERCEPCION para {destinos}; los activos son {sorted(self.activos)}")
        for msg in mensajes:
            if msg["src"] != ID_MUNDO:
                raise ErrorDeTrama(f"PERCEPCION con src {msg['src']}; debe ser el mundo ({ID_MUNDO})")
            if msg["tick"] != t % 65536:
                raise ErrorDeTrama(f"PERCEPCION del tick {msg['tick']}; el puente va en {t % 65536}")
        self.tramas["PERCEPCION"] += len(mensajes)
        for msg in mensajes:  # orden por agente, como ActorMundo.aplicar_acciones
            i = msg["dst"]
            self.pos[i] = byte_a_celda(msg["pos"])
            if i in self._atendidos:
                self.bloqueadas += not msg["ok"]
                if self.config.registrar:
                    self.historial.append((t - 1, i, self.pos[i]))
        self._atendidos = set()
        return mensajes

    # ------------------------------------------------------------------ fases (copia de simulacion.py)

    def _agregar(self, id_agente: int, activo: bool = True) -> None:
        self.pos[id_agente] = self.mundo.inicio
        if activo:
            self.activos.add(id_agente)

    def _actores(self) -> list[Agente]:
        return self.agentes + ([self.verificadora] if self.verificadora else [])

    def _todas_asentadas(self) -> bool:
        return all(a.estado is Estado.ASENTADA for a in self.agentes)

    def _lanzar_verificadora(self) -> Agente:
        config = replace(self._config_agente, verificadora=True, informa_mapa=False)
        self.verificadora = Agente(self.config.n_agentes + 1, self.canal, config, self.config.semilla)
        self._agregar(self.verificadora.id)
        return self.verificadora

    def _soltar(self) -> None:
        cada = self.config.salida_cada
        if cada:
            for j, agente in enumerate(self.agentes):
                if self.tick >= j * cada:
                    self.activos.add(agente.id)

    def _avanzar_fase(self) -> tuple[bool, Agente | None]:
        self._soltar()
        if self.verificadora is None:
            if self._todas_asentadas():
                self.ticks_asentadas = self.tick
                return False, self._lanzar_verificadora()
            if all(a.estado in (Estado.ASENTADA, Estado.FALLIDA) for a in self.agentes):
                self.abortado = True  # B2: ninguna puede seguir
                return True, None
            return False, None
        return self.verificadora.estado in (Estado.ASENTADA, Estado.FALLIDA), None

    def _fase(self) -> list:
        """Lo que en el gemelo pasa al empezar un tick (``Simulacion.avanzar``): límite, luego fase."""
        nueva = None
        if self.tick < self.config.limite:
            self.termino, nueva = self._avanzar_fase()
        else:
            self.termino = True
        return [int(self.termino), sorted(self.activos), 0 if nueva is None else nueva.id]

    # ------------------------------------------------------------------ registro y cierre (copia)

    def _conocimiento(self) -> float | None:
        from aco_gemelo.metricas import conocimiento_del_mundo

        return conocimiento_del_mundo(self.madre, self.mundo) if self.con_madre else None

    def _registrar_tick(self) -> None:
        """Como ``Simulacion._registrar_tick``, salvo la feromona: está en NetLogo (registro aparte)."""
        if not self.config.registrar:
            return
        trafico = self.canal.trafico
        self.serie.append({
            "tick": self.tick,
            "llegaron": sum(a.llegadas >= 1 for a in self.agentes),
            "asentadas": sum(a.estado is Estado.ASENTADA for a in self.agentes),
            "conocimiento": self._conocimiento(),
            "bytes_madre": trafico[2].bytes + trafico[3].bytes,
        })
        ancho = self.mundo.ancho

        def bits(celdas) -> int:
            return sum(1 << (y * ancho + x) for x, y in celdas)

        self.mapa_madre.append((bits(self.madre.conocidas), bits(self.madre.obstaculos)))

    def _mecanismos(self) -> dict[str, int]:
        todas = self._actores()
        m = {
            "rescates_enviados": self.madre.rescates_enviados,
            "recluta_enviados": self.madre.recluta_enviados,
            "rutas_enviadas": self.madre.rutas_enviadas,
            "rutas_difundidas": self.madre.rutas_difundidas,
            "mapas_difundidos": self.madre.mapas_difundidos,
            "rutas_pedidas": sum(a.rutas_pedidas for a in todas),
            "rutas_heredadas": sum(a.rutas_heredadas for a in todas),
            "rutas_ignoradas": sum(sum(a.rutas_ignoradas.values()) for a in todas),
        }
        for motivo in MOTIVOS_RUTA:
            m[f"rescate_{motivo}"] = sum(a.rescates.get(motivo, 0) for a in todas)
        m["rescate_sin_clasificar"] = m["rescates_enviados"] - sum(
            m[f"rescate_{motivo}"] for motivo in MOTIVOS_RUTA)
        return m

    def _resultado(self) -> Resultado:
        v = self.verificadora
        verificada = v is not None and v.estado is Estado.ASENTADA
        if verificada:
            motivo = "verificada"
        elif v is not None and v.estado is Estado.FALLIDA:
            motivo = "verificadora_fallo"
        elif self.abortado:
            motivo = "abortado"
        else:
            motivo = "limite"
        conocimiento = self._conocimiento()
        if self.con_madre and v is not None:  # B4: la madre lee lo que aún venga en camino
            for extra in range(self.config.retardo[1] + 1):
                if self.madre.verificacion is not None:
                    break
                self.canal.avanzar(self.tick + extra)
                self.madre.leer()
        trafico = None if self.con_madre else self.canal.resumen()
        self.canal.enviar(crear("FIN", src=ID_MADRE, dst=ID_DIFUSION, tick=self.tick % 65536,
                                motivo=CODIGO_MOTIVO[motivo]))
        return Resultado(
            motivo=motivo,
            asentadas=self.ticks_asentadas is not None,
            verificada=verificada,
            ticks_asentadas=self.ticks_asentadas,
            ticks_total=self.tick,
            largo_optimo=self.mundo.largo_optimo(),
            largo_verificado=len(v.ruta) - 1 if verificada else None,
            bloqueadas=self.bloqueadas,
            trafico=trafico or self.canal.resumen(),
            memoria_madre=self.madre.memoria_usada() if self.con_madre else 0,
            modo_madre=self.config.madre.modo.name.lower(),
            conocimiento=conocimiento,
            historial=self.historial,
            serie=self.serie,
            feromona=[],  # está en NetLogo: la agrega correr_netlogo.py desde el registro
            ruta_verificada=list(v.ruta) if verificada else None,
            mecanismos=self._mecanismos(),
            memoria_madre_max=self.madre.memoria_max if self.con_madre else 0,
            madre_verificacion=self.madre.verificacion if self.con_madre else None,
            mapa_madre=self.mapa_madre,
        )


def ruta_config(texto: str) -> Path:
    """Ruta de un YAML escrita en la ventana: absoluta, o relativa a la carpeta ``gemelo/``."""
    ruta = Path(texto)
    if ruta.is_absolute():
        return ruta
    return _GEMELO / ruta


def resultado_a_dict(resultado: Resultado) -> dict:
    """``Resultado`` como diccionario con listas (lo mismo que da JSON), para guardar y comparar."""
    return json.loads(json.dumps(asdict(resultado)))
