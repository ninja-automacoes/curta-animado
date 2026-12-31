"""API: cenas, palcos, pessoas e câmera. Tudo em metros; o chão é z=0 e a câmera olha para +y."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "blender"))
import lib as L
import pecas
from boneco import boneco, vida, andar
from palcos import PALCOS, escritorio, corredor, sala, sala_madeira, rua, predio_noite
from mathutils import Matrix, Vector

FPS = 30
_CENAS = []
_CTX = {"t": 0.0}


class Pessoa:
    """idade: crianca | adulto | idoso. cabelo: (corte, cor). roupa: camiseta camisa gravata jaleco avental moletom listrada vestido.
    acessorios: oculos bone fones laco brinco cachecol cracha."""
    def __init__(self, idade="adulto", pele="#ffd9b8", camisa="#2fb6a3", cabelo=("curto", "#3a2a22"), roupa="camiseta", acessorios=()):
        self.idade, self.pele, self.camisa, self.cabelo, self.roupa, self.acessorios = idade, pele, camisa, cabelo, roupa, tuple(acessorios)


class Cena:
    def __init__(self, nome, inicio, fim, montar, transicao="corte", legenda=""):
        self.nome, self.inicio, self.fim, self.montar, self.transicao, self.legenda = nome, inicio, fim, montar, transicao, legenda
        self.cam = None

    @property
    def duracao(self):
        return self.fim - self.inicio


def cena(nome, inicio, fim, transicao="corte", legenda=""):
    def marca(fn):
        _CENAS.append(Cena(nome, float(inicio), float(fim), fn, transicao, legenda))
        return fn
    return marca


def camera(ctx, pos=None, pitch=18, foco=None, fstop=2.2, zoom=1.0, olhar=(0, 0.3, 1.25), distancia=5.2, angulo=14.0, altura=0.9, rolar=0.0):
    """por padrão: mira em `olhar` (cai no meio da tela), a `distancia` m, girada `angulo` graus e `altura` m acima.
    pos=(x,y,z) + pitch trava a câmera à mão."""
    if pos is None:
        a = math.radians(angulo)
        o = Vector(olhar)
        pos = o + Vector((math.sin(a) * distancia, -math.cos(a) * distancia, altura))
        d = o - pos
        pitch = math.degrees(math.atan2(-d.z, math.hypot(d.x, d.y)))
        cam = L.Cam(tuple(pos), pitch=pitch, yaw=angulo, foco=foco or d.length, fstop=fstop)
    else:
        cam = L.Cam(pos, pitch=pitch, foco=foco or 5.0, fstop=fstop)
    cam.poe(zoom=zoom)
    cam.zoom, cam.rolar = zoom, rolar
    ctx.cam = cam
    return cam


def luz_suave(cor="#fff0d0", forca=0.75, pos=(35, -25, 0)):
    L.sol(pos, forca, cor, 18)


def boneco_3d(cam, pessoa, u, v, d, R=110, expressao=None, virado=0, maos=None, pes=None, corpo=1.8, inclinacao=0, gota=False):
    return boneco(cam, u, v, d, R=R, tipo=pessoa.idade, expr=expressao, turn=virado, maos=maos, pes=pes, corpo=corpo,
                  tilt=inclinacao, gota=gota, camisa=pessoa.camisa, cabelo_=pessoa.cabelo, roupa=pessoa.roupa,
                  acess=pessoa.acessorios, pele_=pessoa.pele)


def pessoa(cam, quem, x, y, olhos="aberto", boca="sorriso", sob=(0.0, 0.0), olhar=(0.0, 0.0), virado=0, inclinacao=0,
           maos=None, anda=None, sentido=1, pular=0.0, gota=False, altura=None):
    """põe a pessoa em pé no chão em (x, y). maos: [(x,y),(x,y)] em 'cabeças' a partir do rosto, y para baixo.
    anda=t faz os passos. altura = altura do centro da cabeça em metros."""
    crianca = quem.idade == "crianca"
    r = 0.27 if crianca else 0.3
    alt = altura or (1.2 if crianca else 1.66 if quem.idade == "idoso" else 1.75)
    q = Matrix.Rotation(-cam.yaw, 3, "Z") @ (Vector((x, y, alt + pular)) - cam.pos)
    p = cam.pitch
    d = q.y * math.cos(p) - q.z * math.sin(p)
    up = q.y * math.sin(p) + q.z * math.cos(p)
    u, v, R = 360 + L.F * q.x / d, 640 - L.F * up / d, r * L.F / d
    q0 = Matrix.Rotation(-cam.yaw, 3, "Z") @ (Vector((x, y, 0)) - cam.pos)
    chao_v = 640 - L.F * (q0.y * math.sin(p) + q0.z * math.cos(p)) / (q0.y * math.cos(p) - q0.z * math.sin(p))
    chao = max(2.6 * R, chao_v - v - pular * L.F / d)
    corpo = max(0.9, min(1.9, chao / R - 0.88 - (0.75 if crianca else 1.3)))
    if anda is not None:
        pes, sobe, bal = andar(anda * 1.7, R, chao, 0.9 * R, sentido, 0.35)
        v -= sobe
        pes = [(a, b + sobe, jx, jy + sobe * 0.5, s) for a, b, jx, jy, s in pes]
    else:
        pes, bal = [(-0.3 * R, chao), (0.3 * R, chao)], 0.0
    if maos is None:
        k = 0.88 + corpo
        maos = [(-0.95 - 0.3 * bal, k - 0.25), (0.95 + 0.3 * bal, k - 0.25)]
    maos = [None if m is None else tuple(c * R for c in m) for m in maos]
    fase = _CTX["t"]
    olhos = "fechado" if olhos not in ("feliz",) and (fase + x * 0.7) % 2.9 < 0.09 else olhos
    return boneco_3d(cam, quem, u, v, d, R=R, expressao={"olhos": olhos, "boca": boca, "sob": sob, "olhar": olhar},
                     virado=virado, maos=maos, pes=pes, corpo=corpo, inclinacao=inclinacao + 3 * bal, gota=gota)


def respirar_e_piscar(t):
    vida(t)


def texto_mundo(cam, texto, u, v, d, tamanho=42, cor="#fff5dd"):
    raiz, px = cam.frente(u, v, d)
    return L.texto(texto, tamanho * px, L.mat(cor, emis=1), raiz, (0, -0.01, 0), maxw=620 * px)


def limpa(amb=(0.62, 0.66, 0.8), fundo="#182342"):
    L.limpa(amb=amb, fundo=fundo)


def cena_atual(t):
    for c in _CENAS:
        if c.inicio - 1e-6 <= t < c.fim - 1e-6:
            return c
    return _CENAS[-1]


def montar_quadro(t):
    c = cena_atual(t)
    c.cam = None
    _CTX["t"] = t
    limpa()
    c.montar(c, t - c.inicio, t)
    if c.cam is None:
        raise RuntimeError(f"cena sem câmera: {c.nome}")
    respirar_e_piscar(t)
    r = getattr(c.cam, "rolar", 0.0)
    if r:
        c.cam.o.rotation_euler.rotate_axis("Z", math.radians(r))
    return c


def cenas():
    return list(_CENAS)
