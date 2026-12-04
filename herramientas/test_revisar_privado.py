"""Pruebas de `revisar_privado.py` con las muestras del revisor (H3 de `gemelo/docs/informes/revision_bloque_G.md`).

Desde la raíz: C:/Users/Usuario/anaconda3/envs/aco-gemelo/python.exe -I -X utf8 -m pytest herramientas -q -p no:cacheprovider
Los valores de las muestras son inventados y se arman por partes para que el escáner no marque este archivo.
"""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parent))
import revisar_privado as rp  # noqa: E402

POSITIVOS = {
    "a.env.txt": "DB_PASS" + 'WORD="hunter2hunter2"\n',
    "b.txt": "AWS_SECRET_ACCESS_KEY=wJalrXUtnFEMIK7MDENGbPxRfiCYEXAMPLEKEY\n",
    "c.sh": "export API_KEY=abcdef123456\n",
    "d.json": '{"pass' + 'word": "supersecret123"}\n',
    "e.yaml": "password: hunter2\n",
    "f.txt": "-----BEGIN PGP " + "PRIVATE KEY BLOCK-----\n",
    "g.py": 'OPENAI_KEY = "sk-proj-' + "A" * 28 + '"\n',
    "h.txt": "Authorization: Bear" + "er eyJ" + "hbGciOiJIUzI1NiJ9.eyJzdWIiOiIxMjM0NTY3ODkwIn0.abc\n",
    "diseño.md": "correo: juan.perez" + "@" + "gmail.com\n",
    "i.yaml": "api_key: abcdefghij123\n",
    "j.txt": "ghp_" + "abcdefghijklmnopqrstuvwxyz0123456789" + "\n",
    "k.txt": "-----BEGIN RSA " + "PRIVATE KEY-----\n",
    "l.py": "pass" + 'word = "s3cretoLargo"\n',
    # Muestras de la segunda revisión (N4 de revision_bloque_G2.md)
    "m.yaml": "pass" + 'word: "correct horse battery staple"\n',
    "n.ipynb": '"    api_' + 'key = \\"abcdef123456\\"\\n",\n',
    "o.txt": "DATABASE_URL=postgres://admin:" + "s3cr3t0" + "@localhost:5432/db\n",
    "p.txt": "Authorization: Bas" + "ic dXNlcjpwYXNzd29yZA==\n",
    "q.txt": "Authorization: Tok" + "en 0123456789abcdef0123\n",
    "r.txt": "Cookie: session" + "id=abcdef0123456789abcd\n",
    "s.ini": "pw" + "d = hunter2hunter2\n",
    # Tercera revisión (P2 a de revision_bloque_G3.md): valor sin comillas con un comentario detrás
    "t.env.txt": "DB_PASS" + "WORD=Hunter2Hunter2 # comentario\n",
    "u.yaml": "pass" + "word: Hunter2Hunter2  # nota\n",
}
NEGATIVOS = {
    "n1.py": "token = obtener()\n",
    "n2.py": "clave = x\n",
    "n3.py": 'password = input("clave: ")\n',
    "n4.py": "@pytest.fixture\n",
    "n5.md": "Co-Authored-By: Claude <noreply" + "@anthropic.com>\n",
    "n6.txt": "url = git" + "@github.com:usuario/repo.git\n",
    "n7.py": "token = siguiente_token_de_la_lista\n",
    "n8.py": "token_actual = self.siguiente\n",
    "n9.yaml": "tokens_por_tick: 12345678\n",
    "n10.yaml": "api_key: <tu clave aquí>\n",
    "n11.md": "TOKEN = siguiente_token_de_la_lista\n",
    "n12.yaml": "token_ttl: 300sec\n",
    "n13.md": "postgres://usuario:<clave>@localhost/db\n",
    "n14.yaml": "password: None\n",
}


def test_lee_lo_preparado_y_no_el_disco(tmp_path, monkeypatch):
    """N3: lo que va al commit es el índice; si el disco cambió después de `git add`, manda el índice."""
    import subprocess
    monkeypatch.chdir(tmp_path)
    subprocess.run(["git", "init", "-q"], check=True)
    f = tmp_path / "conf.yaml"
    f.write_text("api_key: abcdefghij123\n", encoding="utf-8")
    subprocess.run(["git", "add", "conf.yaml"], check=True)
    f.write_text("api_key: <tu clave>\n", encoding="utf-8")
    assert rp.revisar("conf.yaml", preparado=True), "debía ver la clave del índice"
    assert rp.revisar("conf.yaml") == [], "el disco ya no tiene la clave"
    assert rp.main([]) == 1


@pytest.mark.parametrize("nombre,texto", POSITIVOS.items())
def test_positivo(tmp_path, nombre, texto):
    f = tmp_path / nombre
    f.write_text(texto, encoding="utf-8")
    assert rp.revisar(str(f)), nombre


@pytest.mark.parametrize("nombre,texto", NEGATIVOS.items())
def test_negativo(tmp_path, nombre, texto):
    f = tmp_path / nombre
    f.write_text(texto, encoding="utf-8")
    assert rp.revisar(str(f)) == [], nombre


def test_utf16_se_lee(tmp_path):
    f = tmp_path / "u.txt"
    f.write_text("contacto: ana" + "@" + "ejemplo.org\n", encoding="utf-16")
    assert rp.revisar(str(f))


def test_env_por_nombre(tmp_path):
    f = tmp_path / ".env"
    f.write_text("", encoding="utf-8")
    assert rp.revisar(str(f))


def test_carpeta_se_recorre(tmp_path):
    (tmp_path / "sub").mkdir()
    (tmp_path / "sub" / "x.yaml").write_text("api_key: abcdefghij123\n", encoding="utf-8")
    assert len(rp.archivos(False, [str(tmp_path)])) == 1


def test_sin_archivos_no_es_pasa(monkeypatch, capsys):
    monkeypatch.setattr(rp, "archivos", lambda todo, rutas: [])
    assert rp.main([]) == 1
