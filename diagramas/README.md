# diagramas/ — diagramas antes del código

Bloque G1 de `PLAN-MEJORAS.md` (decisiones L1, L3 y L5 de `DECISIONES-PRUEBA.md`). **`BRUJULA.md`** es el mapa del
proceso: quién hace qué en cada paso, con "ESTÁS AQUÍ".

| Carpeta | Qué va | Quién lo usa |
|---|---|---|
| `drawio/` | **Fuente** de cada diagrama (`.drawio`, una página por archivo) | Se edita con draw.io de escritorio o la extensión de VS Code |
| `png/` | El PNG exportado de cada `.drawio`, con el mismo nombre | El operador lo mira sin depender de que algo renderice |
| `respaldo/` | Solo en los diagramas clave: el mismo diagrama en PlantUML (`.puml` + su PNG) | Por si draw.io no está en otra máquina |

Además, los diagramas clave llevan una versión en Mermaid dentro del `.md` que los usa (GitHub la dibuja sola).

- Nombres: `<ronda o artefacto>_<tipo>_<tema>`, por ejemplo `D-001_componentes_netlogo.drawio`. Tipos: `componentes`,
  `secuencia`, `estados`, `flujo` y `capas`. Los diagramas de una entrada del baúl llevan su id
  (`B-026_flujo_inyeccion_dialectica.drawio`) y se muestran en `BAUL.md`.
- Cada elemento lleva su marca: **EXISTE** (archivo:línea), **NUEVO** o **POR DECIDIR**.
- Exportar, desde la raíz, con el Python del entorno (`<python>` = `C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe`,
  no el del PATH): `<python> -I -X utf8 diagramas/exportar.py` (solo lo que cambió) o `--todo`. Comprobar sin exportar:
  `<python> -I -X utf8 diagramas/exportar.py --comprobar` (sale con 1 si un PNG falta o está viejo, o si en `png/` hay
  un PNG **HUÉRFANO** en `png/` o `respaldo/`, sin su `.drawio` o `.puml`). Las huellas quedan en `huellas.json`, que se escribe tras cada exportación.
- draw.io se cayó una vez al exportar y funcionó al repetir (`BAUL.md`, B-022): `exportar.py` reintenta una vez.
- En PlantUML, el `@startuml` va sin nombre o con el mismo nombre del archivo; si no, el PNG sale con otro nombre.
- No exportar con `-e` (diagrama incrustado en el PNG): el archivo salía ilegible.
- Al cerrar un bloque se conserva el diagrama aprobado y se agrega, con otro nombre, el de lo que quedó.
