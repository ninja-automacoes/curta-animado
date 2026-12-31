"""Palcos prontos. Gente em pé entre y=-0.5 e y=1.5; o fundo começa em y=2.2. `itens` liga e desliga objetos."""
import math, random
import lib as L
from pecas import *


def _luz(forca=0.6, cor="#fff0da"):
    L.sol((42, 28, 0), forca, cor, 18)


def _fundo(cor, faixa=None, blocos=False, rodape="#f4f2ec", y=2.4, x=2.3, lado_cor=None, alt=3.4):
    parede((-x, y), (x, y), cor, alt, rodape, faixa, blocos)
    parede((-x, -4), (-x, y), lado_cor or cor, alt, rodape, faixa, blocos)
    parede((x, y), (x, -4), lado_cor or cor, alt, rodape, faixa, blocos)


@cenario
def escritorio(cor="#7fb8c9", chao=("#8fa8c8", "#9ab3d2", "#86a0c2"), itens=("janela", "mural", "estante", "mesas", "planta", "relogio"), movel="#ee7040"):
    piso(chao)
    _fundo(cor, faixa="#f4f2ec", y=3.4, x=2.6)
    forro(3.2, y0=-4, y1=3.4, x=2.6)
    _luz()
    if "janela" in itens:
        janela(-0.55, 3.36, 1.25, 1.3, 1.3)
    if "mural" in itens:
        mural(0.65, 3.37, 1.6, 0.8, 0.6)
    if "relogio" in itens:
        relogio(0.6, 3.36, 2.62, 0.22, 9, 5)
    if "estante" in itens:
        estante(1.6, 3.2, 0.8, 1.9, "#3c3f6b")
    if "mesas" in itens:
        for mx in (-1.0, 0.95):
            mesa(mx, 2.35, 1.2, 0.6, 0.78, "#f1f2f7", movel, True)
            monitor(mx - 0.15, 2.4, 0.78)
            caneca(mx + 0.35, 2.2, 0.78)
            papeis(mx + 0.15, 2.2, 0.78, 3)
    if "planta" in itens:
        planta(-1.85, 2.9, 0, 1.3)


@cenario
def corredor(cor="#f2c58a", chao=("#b9b6c4", "#c6c3d0", "#adaabb"), itens=("portas", "quadros", "planta", "placa"), porta_cor="#3f6fb0", placa="SALA 3", noite=False):
    piso(chao, 0.55, y1=9)
    for s in (-1, 1):
        parede((s * 1.35, -4), (s * 1.35, 7), cor, 3.2, "#8a5530", "#f4f2ec", True)
    parede((-1.35, 7), (1.35, 7), cor, 3.2, "#8a5530", blocos=True)
    forro(3.1, y1=7, x=1.35, luz="#8fa0e8" if noite else "#ffffff")
    _luz(0.3 if noite else 0.55, "#b8c4ff" if noite else "#fff0da")
    if "portas" in itens:
        porta(0.0, 6.95, porta_cor, noite)
        for s, yy in ((-1, 3.0), (1, 4.4)):
            o = L.vazio((s * 1.32, yy, 0))
            cx(0, 0, 0, 0.06, 1.0, 2.25, "#f4f2ec", pai=o)
            cx(-s * 0.04, 0, 0, 0.02, 0.86, 2.16, porta_cor, pai=o)
            L.bola(0.045, 0.045, 0.045, L.mat("#ffd23a", emis=1), loc=(s * 1.25, yy - 0.3, 1.05), linha=0.008)
    if "quadros" in itens:
        for s, yy, cor_ in ((-1, 1.9, "#d93a2c"), (1, 2.6, "#22a58a"), (-1, 4.6, "#f2c23a")):
            cx(s * 1.31, yy, 1.45, 0.04, 0.6, 0.55, "#4a3a30")
            cx(s * 1.28, yy, 1.5, 0.02, 0.5, 0.45, cor_, emis=0.9, linha=0)
    if "placa" in itens:
        cx(0, 6.9, 2.45, 0.9, 0.04, 0.3, "#fff6d8", emis=1)
        texto(placa, 0, 6.85, 2.6, 0.17, maxw=0.8)
    if "planta" in itens:
        planta(-1.05, 4.2, 0, 1.2)


@cenario
def sala(cor="#e59a86", chao=("#b98a62", "#c49770", "#ad7f5a"), itens=("janela", "quadro", "estante", "planta", "relogio"), noite=False, hora=(7, 0)):
    piso(chao, 0.28, tabua=True)
    _fundo(cor, rodape="#f4f2ec", y=2.4, x=1.75, blocos=False, faixa="#f4f2ec")
    for i in range(-8, 9):
        cx(i * 0.22, 2.39, 0.16, 0.012, 0.005, 0.86, "#f4f2ec", linha=0, emis=0.4)
    forro(3.1, "#f4e6d4", y0=-4, y1=2.4, x=1.75, luz="#8fa0e8" if noite else "#fff6d0")
    _luz(0.34 if noite else 0.58, "#b8c4ff" if noite else "#ffe8c4")
    if "janela" in itens:
        janela(-0.72, 2.36, 1.3, 0.85, 1.1, noite=noite)
    if "relogio" in itens:
        relogio(0.12, 2.36, 2.35, 0.27, *hora)
    if "quadro" in itens:
        quadro(0.12, 2.37, 1.45, 0.45, 0.4)
    if "estante" in itens:
        estante(0.98, 2.22, 0.75, 1.9, "#8a5530")
    if "planta" in itens:
        planta(-1.4, 1.95, 0, 1.25)


@cenario
def sala_madeira(cor="#c58a55", chao=("#8a5530", "#7a5236", "#a9683a"), itens=("prateleiras", "relogios", "bancada", "luminaria", "janela")):
    piso(chao, 0.3, tabua=True)
    L.MADEIRA |= {cor}
    _fundo(cor, rodape="#63301e", y=2.4, x=1.75)
    for i in range(-7, 8):
        cx(i * 0.25, 2.39, 0.16, 0.018, 0.008, 3.2, "#63301e", linha=0)
    forro(3.1, "#e8d2b0", y0=-4, y1=2.4, x=1.75, luz="#fff0c0")
    _luz(0.55, "#ffdca8")
    if "prateleiras" in itens:
        r = random.Random(8)
        for z in (1.45, 2.05):
            cx(-0.75, 2.24, z, 1.1, 0.26, 0.05, "#63301e")
            x = -1.22
            while x < -0.3:
                w, h = r.uniform(0.1, 0.2), r.uniform(0.14, 0.34)
                cx(x + w / 2, 2.2, z + 0.05, w, 0.14, h, r.choice(CORES), linha=0.01)
                x += w + 0.04
    if "relogios" in itens:
        relogio(0.35, 2.36, 2.35, 0.24, 10, 10, "#22a58a")
        relogio(0.88, 2.36, 1.88, 0.19, 1, 35, "#f2c23a")
        relogio(0.32, 2.36, 1.66, 0.15, 5, 50)
    if "janela" in itens:
        janela(1.3, 2.36, 1.3, 0.55, 0.9, moldura="#63301e")
    if "bancada" in itens:
        mesa(0.0, 0.72, 2.0, 0.55, 0.86, "#e6c28e", "#7a5236", True)
        papeis(-0.62, 0.68, 0.86, 3)
        for i in range(5):
            L.bola(0.04, 0.04, 0.012, L.mat("#b9b8c4"), loc=(-0.15 + i * 0.11, 0.55 + 0.07 * (i % 2), 0.875), linha=0.008)
    if "luminaria" in itens:
        luminaria(0.55, 0.78, 0.86)


@cenario
def rua(ceu="#a9dcff", chao=("#b9b6c4", "#c6c3d0", "#adaabb"), casas=("#e59a86", "#f1d98a", "#7fb8c9", "#c7b3e0"), itens=("casas", "arvore", "poste", "nuvens"), placa="PADARIA"):
    piso(chao, 0.5, x=5, y1=3.2)
    L.caixa(30, 0.1, 14, L.mat(ceu, emis=1), loc=(0, 9, 5))
    _luz(0.62)
    if "casas" in itens:
        x = -2.25
        for i, cor in enumerate(casas):
            w, h = (1.35, 1.6, 1.3, 1.5)[i % 4], (3.0, 2.45, 3.4, 2.7)[i % 4]
            cx(x + w / 2, 3.4, 0, w, 0.3, h, cor, linha=0.025)
            cx(x + w / 2, 3.3, h, w + 0.12, 0.45, 0.16, "#8a3f2e", linha=0.022)
            porta(x + w / 2 - 0.2, 3.22, ("#3f6fb0", "#8a5530", "#22805f", "#a23c50")[i % 4])
            janela(x + w / 2 + 0.28 * (w - 0.9), 3.22, 2.4, 0.5, 0.55, ceu="#dff2ff")
            if i == 1:
                for k in range(8):
                    cx(x + 0.1 + k * (w - 0.2) / 7, 3.0, 2.05, (w - 0.2) / 7, 0.35, 0.16, ("#d93a2c", "#f7f5ee")[k % 2], linha=0.01)
                texto(placa, x + w / 2, 2.8, 2.33, 0.2, maxw=w * 0.9)
            x += w + 0.04
    if "nuvens" in itens:
        for nx, nz in ((-1.6, 4.6), (1.2, 5.3), (2.8, 4.2)):
            for dx, rr in ((0, 0.42), (-0.4, 0.28), (0.42, 0.3)):
                L.bola(rr, 0.1, rr * 0.7, L.mat("#ffffff", emis=1), loc=(nx + dx, 8.5, nz))
    if "casas" in itens:
        planta(-0.9, 2.95, 0, 1.0)
        planta(0.75, 2.95, 0, 0.85)
        caixas(1.05, 2.0, 0.7)
    if "arvore" in itens:
        arvore(1.55, 2.5, 1.0)
    if "poste" in itens:
        poste(-1.35, 2.2)


@cenario
def predio_noite(cor="#2b3576", janelas=("#1f4fb4", "#2560c8", "#1a429c"), acesa="#ffd45a", ceu="#1b2470"):
    """fachada com a janela do personagem no centro: ponha a pessoa em x=0, y=0, altura=2.0 (meio corpo)."""
    L.caixa(40, 0.1, 20, L.mat(ceu, emis=1), loc=(0, 9, 5))
    _luz(0.35, "#cfd8ff")
    r = random.Random(11)
    for i in range(70):
        L.bola(0.018, 0.01, 0.018, L.mat("#ffffff", emis=1), loc=(r.uniform(-3.5, 3.5), 8.8, r.uniform(1, 8)))
    L.bola(0.34, 0.05, 0.34, L.mat("#fff2b0", emis=1), loc=(1.6, 8.8, 5.4))
    y = 0.55
    L.caixa(2.6, 0.2, 1.05, L.mat(cor), loc=(0, y, 0.52), linha=0.022)
    L.caixa(2.6, 0.2, 1.2, L.mat(cor), loc=(0, y, 3.1), linha=0.022)
    for s in (-1, 1):
        L.caixa(0.75, 0.2, 1.45, L.mat(cor), loc=(s * 0.98, y, 1.77), linha=0.022)
    cx(0, y + 0.5, 0.9, 1.4, 0.04, 1.8, acesa, emis=1)
    cx(0, y - 0.14, 1.0, 1.34, 0.14, 0.09, "#c9ccdc")
    for s in (-1, 1):
        cx(s * 0.6, y - 0.12, 1.08, 0.06, 0.06, 1.45, "#c9ccdc")
        cx(s * 0.5, y + 0.05, 1.1, 0.2, 0.05, 1.4, "#e8707a", emis=0.8)
    cx(0, y - 0.12, 2.47, 1.3, 0.06, 0.07, "#c9ccdc")
    planta(0.45, y - 0.2, 1.09, 0.38)
    caneca(-0.45, y - 0.2, 1.09, "#d8362b")
    for x in (-1.02, 1.02):
        for z in (0.2, 1.5, 2.85):
            cx(x, y - 0.12, z, 0.46, 0.03, 0.62, acesa if r.random() < 0.3 else r.choice(janelas), emis=1)
            cx(x, y - 0.15, z, 0.04, 0.02, 0.62, "#111a4e", emis=1, linha=0)
    for x in (-0.55, 0.05, 0.6):
        for z in (0.15, 3.0):
            cx(x, y - 0.12, z, 0.42, 0.03, 0.55, r.choice(janelas), emis=1)
    for z in (0.98, 2.68):
        cx(0, y - 0.13, z - 0.14, 2.6, 0.08, 0.09, "#111a4e", emis=1)
    for x, h in ((-2.4, 3.6), (-1.7, 2.6), (1.75, 3.0), (2.5, 4.1)):
        cx(x, 3.0, 0, 0.75, 0.4, h, "#232c80", emis=1)
        for j in range(int(h / 0.35)):
            for i in (-0.18, 0.18):
                if r.random() < 0.35:
                    cx(x + i, 2.78, 0.15 + j * 0.35, 0.14, 0.02, 0.14, r.choice(["#8fb0ff", "#ffd98a"]), emis=1, linha=0)


PALCOS = {"escritorio": escritorio, "corredor": corredor, "sala": sala, "sala_madeira": sala_madeira, "rua": rua, "predio_noite": predio_noite}
