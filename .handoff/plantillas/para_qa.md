# Ronda NNN — entrega de Desarrollo a QA

- **Fecha y hora:** AAAA-MM-DD HH:MM -0500 (del reloj, no estimada)
- **Commit base:** `xxxxxxx` (los cambios de la entrega están sobre este commit, sin commit propio si así se indica)
- **Quién entrega:** Claude (orquestadora)
- **Revisión interna previa:** PASA / NO PASA / NO PROBADO (`gemelo/docs/informes/...`)

## Objetivo del cambio

Una o dos frases: qué problema resuelve y qué criterio (de `ARTEFACTOS.md` o C1–C6) toca.

## Archivos modificados

| Archivo | Qué cambió |
|---|---|
| `ruta` | ... |

## Técnicas y librerías usadas (trazabilidad)

Desde la ronda 004 (idea del operador en `IDEAS.md`, 2026-12-02: trazar lo que usa la IA).

| Qué (técnica, librería o función) | Dónde | Por qué |
|---|---|---|
| ... | `ruta` | ... |

## Cómo probarlo

Comandos exactos (ver `.handoff/README.md`, "Entorno y comandos"), sobre una copia en `%TEMP%/aco-qa/ronda-NNN/`.

```
<python> -B -I -X utf8 -m pytest ...
```

## Casos borde que QA debería validar

1. ...

## Lo que Desarrollo no probó

- ...

## Resultados esperados

Lo que debería dar cada comando si el cambio es correcto (cifras, número de pruebas, archivos que no deben cambiar).
