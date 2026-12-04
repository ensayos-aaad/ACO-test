"""Busca datos privados en los archivos que van a un commit (bloque G12 de PLAN-MEJORAS.md; acuerdo 4.7).

Es una red, no una garantía: lo que no encuentra no prueba que no haya nada. Antes de un commit, además, se mira la
lista de archivos.

Qué revisa:
- por defecto, los archivos preparados (`git diff --cached`), leyendo **el contenido preparado** (`git show :<ruta>`),
  que es lo que va al commit, no la copia del disco (N3 de `revision_bloque_G2.md`);
- con `--todo`, los versionados **y** los nuevos sin versionar (salvo los que ignora `.gitignore`);
- con rutas, esas rutas (una carpeta se recorre entera).
Sale con 1 si encuentra algo que parezca privado o un archivo de texto que no pudo leer. No cambia nada.

Uso, desde la raíz:
    C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -I -X utf8 herramientas/revisar_privado.py [--todo] [rutas...]

Lo que busca:
- nombres de archivo que no deben versionarse (`.env`, llaves, credenciales, configuración local de Claude Code);
- claves y tokens por su forma: llaves privadas (también PGP), GitHub, Anthropic y otras `sk-…`, Google, AWS, Slack,
  `Bearer …`, `Authorization: Basic/Token …`, JWT, identificadores de sesión y usuario:clave dentro de una URL;
- asignaciones a nombres que contienen password, passwd, pwd, contraseña, secret, api_key, access_key o token, también
  compuestos (`DB_PASSWORD`), en JSON (`"password": "…"`) y con comillas escapadas (como en los `.ipynb`): con el valor
  entre comillas (puede tener espacios) en cualquier archivo, y sin comillas solo al empezar la línea y fuera del código
  fuente (YAML, INI, `.env`, `export X=…`); valores de 6 caracteres o más, salvo números, números con unidad (`300sec`),
  palabras en minúscula unidas por guion bajo (`siguiente_token_de_la_lista`) y marcadores (`...`, `<…>`);
- direcciones de correo, salvo las de `PERMITIDOS` (como la de los créditos de los commits y `git@` de los remotos).

No es exhaustivo (revisiones del revisor: `gemelo/docs/informes/revision_bloque_G.md`, H3, y `revision_bloque_G2.md`,
N4): no ve secretos con nombres que no contengan esas palabras (en particular `clave`, que aquí es una palabra de todos
los días), valores de menos de 6 caracteres, ni datos personales como teléfonos o documentos. `.env.example` se marca
a propósito, como cualquier `.env.*`. Tampoco ve (`revision_bloque_G3.md`, P2): valores que empiezan con `$` (se toman
por variables), dígitos seguidos de hasta 4 letras (se toman por número con unidad), frases en minúscula unidas por
guion bajo ni valores con una comilla dentro. Marca de más: prosa entre comillas detrás de esas palabras. Los valores
sin comillas con un comentario detrás (`X=valor # nota`) sí se ven.

Los archivos borrados no se cuentan (P3): revisados = lista menos los borrados. Un commit de solo borrados da el aviso y
rc 1, y eso es lo esperable. Los
binarios (imágenes, PDF) no se leen. Las rutas con el usuario de Windows (`C:/Users/...`) no se marcan: están en el baúl
(BAUL.md, B-015).
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

NOMBRES_PROHIBIDOS = [
    re.compile(p, re.I) for p in (
        r"(^|/)\.env(\..*)?$", r"\.(pem|key|p12|pfx|keystore|jks)$", r"(^|/)id_(rsa|dsa|ecdsa|ed25519)$",
        r"(^|/)credentials?[^/]*\.json$", r"(^|/)client_secret[^/]*\.json$", r"(^|/)secrets?\.(ya?ml|json|env|txt)$",
        r"(^|/)\.claude/settings\.local\.json$", r"(^|/)\.netrc$", r"(^|/)token\.json$",
    )
]

_NOMBRE = r"[A-Za-z0-9_]*(?:password|passwd|pwd|contraseña|secret|api[_-]?key|access[_-]?key|token)[A-Za-z0-9_]*"
PATRONES = {
    "llave privada": re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY(?: BLOCK)?-----"),
    "token de GitHub": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b"),
    "clave sk-": re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_\-]{20,}"),
    "clave de Google": re.compile(r"\bAIza[0-9A-Za-z_\-]{35}\b"),
    "clave de AWS": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "token de Slack": re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}"),
    "token Bearer": re.compile(r"\bBearer\s+[A-Za-z0-9\-_.=]{20,}"),
    "JWT": re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\."),
    "Authorization Basic/Token": re.compile(r"\bAuthorization:\s*(?:Basic|Token)\s+[A-Za-z0-9+/=_\-.]{8,}", re.I),
    "identificador de sesión": re.compile(r"\b(?:sessionid|session_id|PHPSESSID|JSESSIONID)=[A-Za-z0-9]{16,}", re.I),
    "clave en una URL": re.compile(r"\b[a-z][a-z0-9+.\-]*://[^\s:/@<$*]+:[^\s@/<$*]+@", re.I),
    "correo": re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b"),
}
ASIGNACION_CON_COMILLAS = re.compile(rf"{_NOMBRE}\\?['\"]?\s*[:=]\s*\\?['\"]([^'\"\\\n]{{6,}})\\?['\"]", re.I)
ASIGNACION_SIN_COMILLAS = re.compile(rf"^\s*(?:export\s+)?{_NOMBRE}['\"]?\s*[:=]\s*([^\s'\"#]{{6,}})\s*(?:#.*)?$", re.I)

# Coincidencias aceptadas a propósito.
PERMITIDOS = {"noreply@anthropic.com"}          # créditos de los commits (Co-Authored-By)
PERMITIDOS_RE = [re.compile(r"^git@")]          # remotos de git (git@github.com:usuario/repo.git)
VALOR_INOCUO = re.compile(r"^(?:\d+(?:[.,]\d+)?[a-z]{0,4}|(?i:true|false|null|none)|\.{3}|<[^>]*>|\$\{?\w+\}?"
                          r"|[a-z]+(?:_[a-z]+)+)$")

EXTENSIONES_BINARIAS = {".png", ".gif", ".jpg", ".jpeg", ".mp4", ".pdf", ".pyc", ".zip", ".ico", ".xlsx", ".docx",
                        ".whl", ".exe", ".dll", ".xopp", ".gz"}
EXTENSIONES_CODIGO = {".py", ".ipynb", ".js", ".ts", ".java", ".c", ".cpp", ".h", ".hpp", ".ino", ".nlogo"}


def _git(*args: str) -> list[str]:
    salida = subprocess.run(["git", "-c", "core.quotepath=off", *args, "-z"], capture_output=True, check=True)
    return [p for p in salida.stdout.decode("utf-8").split("\0") if p]


def archivos(todo: bool, rutas: list[str]) -> list[str]:
    if rutas:
        lista: list[str] = []
        for r in rutas:
            p = Path(r)
            if p.is_dir():
                lista += sorted(str(f) for f in p.rglob("*") if f.is_file() and ".git" not in f.parts)
            else:
                lista.append(r)
        return lista
    if todo:
        return _git("ls-files", "--cached", "--others", "--exclude-standard")
    return _git("diff", "--cached", "--name-only", "--diff-filter=ACMR")


def leer_preparado(ruta: str) -> bytes | None:
    """Contenido preparado para el commit (`git show :<ruta>`), o None si la ruta no está en el índice."""
    salida = subprocess.run(["git", "show", ":" + ruta.replace("\\", "/")], capture_output=True)
    return salida.stdout if salida.returncode == 0 else None


def leer(archivo: Path, datos: bytes | None = None) -> str | None:
    if datos is None:
        datos = archivo.read_bytes()
    if datos[:2] in (b"\xff\xfe", b"\xfe\xff") or (datos and datos.count(b"\0") > len(datos) // 4):
        try:
            return datos.decode("utf-16")
        except UnicodeDecodeError:
            return None
    for codif in ("utf-8-sig", "cp1252"):
        try:
            return datos.decode(codif)
        except UnicodeDecodeError:
            continue
    return None


def _permitido(texto: str) -> bool:
    return texto in PERMITIDOS or any(p.search(texto) for p in PERMITIDOS_RE)


def revisar(ruta: str, preparado: bool = False) -> list[str]:
    hallazgos = []
    normal = ruta.replace("\\", "/")
    for p in NOMBRES_PROHIBIDOS:
        if p.search(normal):
            hallazgos.append(f"{ruta}: nombre de archivo que no debe versionarse ({p.pattern})")
    archivo = Path(ruta)
    datos = leer_preparado(ruta) if preparado else None
    if preparado and datos is None:
        return hallazgos + [f"{ruta}: no está en el índice de git (no se revisó)"]
    if not preparado and not archivo.is_file():
        return hallazgos + [f"{ruta}: no existe o no es un archivo (no se revisó)"]
    if archivo.suffix.lower() in EXTENSIONES_BINARIAS:
        return hallazgos
    texto = leer(archivo, datos)
    if texto is None:
        return hallazgos + [f"{ruta}: no se pudo leer como texto (revisarlo a mano)"]
    es_codigo = archivo.suffix.lower() in EXTENSIONES_CODIGO
    for n, linea in enumerate(texto.splitlines(), 1):
        for nombre, patron in PATRONES.items():
            for m in patron.finditer(linea):
                if not _permitido(m.group(0)):
                    hallazgos.append(f"{ruta}:{n}: {nombre}: {m.group(0)[:60]}")
        reglas = [ASIGNACION_CON_COMILLAS] + ([] if es_codigo else [ASIGNACION_SIN_COMILLAS])
        for regla in reglas:
            for m in regla.finditer(linea):
                if not VALOR_INOCUO.match(m.group(1)):
                    hallazgos.append(f"{ruta}:{n}: asignación de secreto: {m.group(0).strip()[:60]}")
    return hallazgos


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    todo = "--todo" in argv
    rutas = [a for a in argv if a != "--todo"]
    lista = archivos(todo, rutas)
    preparado = not todo and not rutas  # sin rutas ni --todo: lo que va al commit
    hallazgos = [h for r in lista for h in revisar(r, preparado)]
    for h in hallazgos:
        print(h)
    binarios = sum(Path(r).suffix.lower() in EXTENSIONES_BINARIAS for r in lista)
    print(f"{len(lista)} archivos revisados ({binarios} binarios sin leer); {len(hallazgos)} posibles datos privados.")
    if not lista:
        print("Aviso: no había ningún archivo que revisar (¿falta `git add <lista>`?).")
    return 1 if hallazgos or not lista else 0


if __name__ == "__main__":
    sys.exit(main())
