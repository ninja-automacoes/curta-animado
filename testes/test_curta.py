import json
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))
import preparar

PY = str(preparar.PY)


def roda(*args):
    return subprocess.run([PY, "-B", str(RAIZ / "curta.py"), *map(str, args)], capture_output=True, text=True)


def copia(tmp_path, origem, nome="cenas.py"):
    destino = tmp_path / nome
    shutil.copy(origem, destino)
    return destino


def test_reprova_exemplo_ruim(tmp_path):
    r = roda("conferir", copia(tmp_path, RAIZ / "testes" / "ruim_cenas.py"))
    assert r.returncode == 1, r.stdout + r.stderr
    for n in (2, 3):
        assert f"ERRO  cena {n}: rosto tapado" in r.stdout
    assert "cena 3: um objeto tapa a câmera" in r.stdout
    assert "cena 3: a legenda cai no rosto" in r.stdout
    assert "cena 3: cena quase toda lisa" in r.stdout


def test_exemplo_passa(tmp_path):
    shutil.copy(RAIZ / "exemplo" / "palavras.json", tmp_path)
    r = roda("conferir", copia(tmp_path, RAIZ / "exemplo" / "cenas.py"))
    assert r.returncode == 0, r.stdout + r.stderr
    assert "0 erro(s)" in r.stdout
    assert "falta" not in r.stdout and "mesmo ângulo" not in r.stdout, r.stdout
    assert (tmp_path / "folha.jpg").stat().st_size > 10_000


def test_objeto_atras_da_legenda(tmp_path):
    shutil.copy(RAIZ / "exemplo" / "palavras.json", tmp_path)
    cenas = copia(tmp_path, RAIZ / "exemplo" / "cenas.py")
    s = cenas.read_text(encoding="utf-8")
    assert "-0.42, 0.42," in s
    cenas.write_text(s.replace("-0.42, 0.42,", "-0.42, 0.56,"), encoding="utf-8")   # o relógio onde passava atrás
    r = roda("conferir", cenas)
    assert r.returncode == 1, r.stdout + r.stderr
    assert "ERRO  cena 2: objeto importante atrás da legenda: relogio" in r.stdout


DESENHADA = """from motor.api import *
from pecas import *

Ana = Pessoa("crianca")


@importante
def etiqueta(m):
    L.ret(0.3, 0.14, L.mat("#fff6d8", emis=0.96), pai=m, loc=(0, -0.2, -0.5), linha=0.01)
    L.texto("ENCOMENDA", 0.05, L.mat("#15111f", emis=1), m, (0, -0.22, -0.5), maxw=0.26)


def quadro_(c, t, T):
    cam = camera(c, olhar=(0.0, 0.0, 1.2), distancia=3.2, angulo=10, altura=0.2)
    sala()
    etiqueta(pessoa(cam, Ana, 0.0, 0.0))


cena("a", 0.0, 1.0, legenda="pelo correio")(quadro_)
cena("b", 1.0, 2.0, legenda="pelo correio")(quadro_)
"""


def test_objeto_desenhado_pela_cena_e_enquadramento(tmp_path):
    cenas = tmp_path / "cenas.py"
    cenas.write_text(DESENHADA, encoding="utf-8")
    r = roda("conferir", cenas)
    assert "ERRO  cena 1: objeto importante atrás da legenda: etiqueta" in r.stdout, r.stdout + r.stderr
    assert "falta close" in r.stdout and "falta plano de detalhe" in r.stdout
    assert "cenas 1 e 2 quase no mesmo ângulo" in r.stdout


def test_legenda_por_palavras():
    codigo = "import json,sys;from motor import pos;g=pos.grupos(json.load(open(sys.argv[1],encoding='utf-8'))['palavras']);print(json.dumps(g))"
    r = subprocess.run([PY, "-B", "-c", codigo, str(RAIZ / "exemplo" / "palavras.json")], cwd=RAIZ, capture_output=True, text=True, check=True)
    g = json.loads(r.stdout)
    assert all(len(s.split()) <= 3 and i < f for i, f, s in g)
    assert all(a[1] <= b[0] + 1e-6 for a, b in zip(g, g[1:]))


def test_alinhar_usa_tempo_ouvido():
    codigo = ("from motor import alinhar;o=[{'p':'ola','i':0.5,'f':0.9},{'p':'mundo','i':2.0,'f':2.6}];"
              "p,t=alinhar.casar_roteiro(o,'Olá, mundo.');assert t==1 and p[1]['i']==2.0 and p[0]['p']=='Olá,'")
    subprocess.run([PY, "-B", "-c", codigo], cwd=RAIZ, check=True)


def test_preparar_encontra_blender():
    r = subprocess.run([sys.executable, "-B", str(RAIZ / "curta.py"), "preparar"], capture_output=True, text=True)
    assert r.returncode == 0 and "Blender encontrado" in r.stdout


def test_sem_lixo_nem_caminho_local():
    assert not list(RAIZ.rglob("__pycache__"))
    for p in RAIZ.rglob("*"):
        if p.is_file() and p.suffix in {".py", ".md", ".txt", ".json"}:
            assert ("/" + "Users" + "/") not in p.read_text(encoding="utf-8", errors="ignore"), p
