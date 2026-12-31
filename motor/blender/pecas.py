"""Peças soltas, em metros. Chão em z=0, a câmera olha para +y. Toda peça aceita cor e posição."""
import functools, math, random
import bpy
import lib as L

PRETO = "#15111f"
L.PAREDE |= {"#f2c58a", "#7fb8c9", "#e59a86", "#a9c98a", "#c7b3e0", "#f1d98a", "#8ea6d8", "#e9e4d6", "#41508f"}
L.PISO |= {"#b98a62", "#c49770", "#ad7f5a", "#8fa8c8", "#9ab3d2", "#86a0c2", "#b9b6c4", "#c6c3d0", "#adaabb"}
CORES = ["#3b7be8", "#22a58a", "#8a4fd0", "#d9902c", "#d93a2c", "#f2c23a"]


_P = {"dentro": 0, "n": 0}


def _marca(fn):
    """anota o que a cena pôs com uma peça: é objeto da história, e o conferir olha se ficou atrás da legenda."""
    @functools.wraps(fn)
    def peca(*a, **k):
        if _P["dentro"]:
            return fn(*a, **k)
        antes = set(bpy.data.objects)
        _P["dentro"] += 1
        try:
            r = fn(*a, **k)
        finally:
            _P["dentro"] -= 1
        _P["n"] += 1
        for o in set(bpy.data.objects) - antes:
            o["peca"] = f"{fn.__name__} {_P['n']}"
        return r
    return peca


# a cena que desenha o próprio objeto (etiqueta, carta, selo) marca a função com @importante
importante = _marca


def cenario(fn):
    """palco: o que ele monta é fundo e não entra na checagem da legenda."""
    @functools.wraps(fn)
    def palco(*a, **k):
        _P["dentro"] += 1
        try:
            return fn(*a, **k)
        finally:
            _P["dentro"] -= 1
    return palco


def cx(x, y, z, sx, sy, sz, cor, linha=0.014, emis=0.0, rot=0.0, chanfro=0.012, pai=None):
    """caixa com a BASE em z."""
    return L.caixa(sx, sy, sz, L.mat(cor, emis=emis), pai, (x, y, z + sz / 2), (0, 0, math.radians(rot)), linha, chanfro)


def piso(cores=("#b98a62", "#c49770", "#ad7f5a"), lado=0.6, x=4.0, y0=-4.0, y1=8.0, tabua=False):
    L.caixa(2 * x, y1 - y0, 0.04, L.mat("#5a4438"), loc=(0, (y0 + y1) / 2, -0.04))
    r = random.Random(3)
    ly = lado * (3 if tabua else 1)
    for i in range(int(2 * x / lado) + 1):
        yy = y0 - (i % 3) * lado * (tabua and 1)
        while yy < y1:
            x0 = -x + i * lado
            L.malha("chao", [(x0 + 0.012, yy + 0.012, 0), (x0 + lado - 0.012, yy + 0.012, 0), (x0 + lado - 0.012, yy + ly - 0.012, 0), (x0 + 0.012, yy + ly - 0.012, 0)], [(0, 1, 2, 3)], L.mat(r.choice(cores)))
            yy += ly


def parede(p0, p1, cor, alt=3.4, rodape="#f4f2ec", faixa=None, blocos=False):
    (ax, ay), (bx, by) = p0, p1
    comp, ang = math.hypot(bx - ax, by - ay), math.atan2(by - ay, bx - ax)
    o = L.vazio(((ax + bx) / 2, (ay + by) / 2, 0), (0, 0, ang))
    L.caixa(comp, 0.06, alt, L.mat(cor), o, (0, 0.03, alt / 2), linha=0.02)
    lado = -0.005 if (-ax * -math.sin(ang) + -ay * math.cos(ang)) < 0 else 0.065    # enfeite do lado de quem olha
    if rodape:
        L.caixa(comp, 0.02, 0.16, L.mat(rodape), o, (0, lado, 0.08), linha=0.01)
    if faixa:
        L.caixa(comp, 0.02, 0.09, L.mat(faixa), o, (0, lado, 1.05), linha=0.01)
    if blocos:
        for j in range(int(alt / 0.36)):
            L.curva([(-comp / 2, lado, 0.36 * j + 0.2), (comp / 2, lado, 0.36 * j + 0.2)], 0.006, L.mat("#3a3550", emis=1, alpha=0.35), o, liso=False, ponta=False)
            x = -comp / 2 + (0.45 if j % 2 else 0.9)
            while x < comp / 2:
                L.curva([(x, lado, 0.36 * j + 0.2), (x, lado, 0.36 * j + 0.56)], 0.006, L.mat("#3a3550", emis=1, alpha=0.35), o, liso=False, ponta=False)
                x += 0.9
    return o


def forro(z=3.3, cor="#e3e6f0", y0=0.0, y1=7.0, x=4.0, luz="#ffffff"):
    L.malha("forro", [(-x, y0, z), (x, y0, z), (x, y1, z), (-x, y1, z)], [(0, 3, 2, 1)], L.mat(cor, emis=0.93))
    for i in range(int(2 * x / 0.8) + 1):
        L.curva([(-x + i * 0.8, y0, z - 0.01), (-x + i * 0.8, y1, z - 0.01)], 0.007, L.mat("#8d92ac", emis=1), liso=False, ponta=False)
    for j in range(int((y1 - y0) / 0.8) + 1):
        L.curva([(-x, y0 + j * 0.8, z - 0.01), (x, y0 + j * 0.8, z - 0.01)], 0.007, L.mat("#8d92ac", emis=1), liso=False, ponta=False)
    for px_ in (-1.2, 0.4):
        for py_ in (y1 - 1.3, y1 - 3.6):
            L.caixa(0.8, 0.55, 0.03, L.mat(luz, emis=1.2), loc=(px_, py_, z - 0.03), linha=0.014)


def janela(x, y, z=1.2, w=1.3, h=1.2, ceu="#a9dcff", noite=False, moldura="#f4f2ec"):
    cx(x, y, z, w, 0.06, h, moldura)
    cx(x, y - 0.04, z + 0.07, w - 0.14, 0.02, h - 0.14, "#1d2a6b" if noite else ceu, emis=1, linha=0)
    r = random.Random(int(x * 31 + w * 7))
    if noite:
        L.bola(0.1, 0.02, 0.1, L.mat("#fff2b0", emis=1), loc=(x + w * 0.24, y - 0.07, z + h * 0.74))
        for _ in range(14):
            L.bola(0.012, 0.01, 0.012, L.mat("#ffffff", emis=1), loc=(x + r.uniform(-0.4, 0.4) * w, y - 0.07, z + r.uniform(0.15, 0.9) * h))
    else:
        bx = x - w / 2 + 0.09
        while bx < x + w / 2 - 0.25:
            bw, bh = r.uniform(0.16, 0.28), r.uniform(0.25, 0.65) * h
            cx(bx + bw / 2, y - 0.06, z + 0.07, bw, 0.01, bh, r.choice(["#6f97d6", "#86a9e0", "#5f86c8"]), emis=1, linha=0)
            bx += bw + 0.02
    cx(x, y - 0.08, z + 0.07, 0.045, 0.02, h - 0.14, moldura, linha=0.008)
    cx(x, y - 0.08, z + h * 0.5, w - 0.14, 0.02, 0.045, moldura, linha=0.008)
    cx(x, y - 0.09, z - 0.07, w + 0.12, 0.16, 0.07, moldura)


def quadro(x, y, z=1.7, w=0.6, h=0.45, cor="#8a5530"):
    cx(x, y, z, w, 0.04, h, cor)
    cx(x, y - 0.03, z + 0.05, w - 0.1, 0.01, h - 0.1, "#bfe4ff", emis=0.95, linha=0)
    L.placa([(-w * 0.35, 0), (-w * 0.05, h * 0.5), (w * 0.25, 0)], L.mat("#5878c8"), loc=(x, y - 0.045, z + 0.06))
    L.bola(0.05, 0.01, 0.05, L.mat("#ffd23a", emis=1), loc=(x + w * 0.22, y - 0.05, z + h * 0.65))


def mural(x, y, z=1.45, w=0.9, h=0.65):
    cx(x, y, z, w, 0.04, h, "#8a5530")
    cx(x, y - 0.03, z + 0.05, w - 0.1, 0.01, h - 0.1, "#d9a25e", linha=0)
    r = random.Random(int(x * 17 + z * 5))
    for i in range(3):
        for j in range(2):
            px_, pz = x - w * 0.3 + i * w * 0.3, z + 0.1 + j * h * 0.4
            cx(px_, y - 0.045, pz, w * 0.2, 0.008, h * 0.3, r.choice(["#fff3b0", "#ffffff", "#bfe4ff", "#ffc7c0"]), emis=0.95, linha=0.006, rot=0)
            for k in (0.08, 0.17):
                L.curva([(px_ - w * 0.07, y - 0.056, pz + h * k), (px_ + w * 0.07, y - 0.056, pz + h * k)], 0.005, L.mat("#6a6a88", emis=1))
            L.bola(0.022, 0.015, 0.022, L.mat("#e8402f", emis=1), loc=(px_, y - 0.06, pz + h * 0.28))


def relogio(x, y, z=2.3, r=0.3, hora=3.0, minuto=0.0, cor="#d93a2c"):
    def disco(raio, c, prof, linha=0.014):
        L.placa([(raio * math.cos(a * math.pi / 16), raio * math.sin(a * math.pi / 16)) for a in range(32)], L.mat(c, emis=0.96), loc=(x, y - prof, z), esp=0.02, linha=linha)
    disco(r, cor, 0.0, 0.022)
    disco(r * 0.82, "#fffaf0", 0.025)
    for i in range(12):
        a = i * math.pi / 6
        L.curva([(x + math.sin(a) * r * k, y - 0.05, z + math.cos(a) * r * k) for k in (0.64, 0.74)], 0.01, L.mat(PRETO, emis=1))
    for ang, comp, esp in ((hora / 12, 0.45, 0.028), (minuto / 60, 0.68, 0.018)):
        a = ang * 2 * math.pi
        L.curva([(x, y - 0.06, z), (x + math.sin(a) * r * comp, y - 0.06, z + math.cos(a) * r * comp)], esp, L.mat(PRETO, emis=1))


def estante(x, y, w=1.0, h=2.2, cor="#6b4a3a"):
    cx(x, y, 0, w, 0.3, h, cor, linha=0.02)
    r = random.Random(int(x * 13 + h * 3))
    n = int(h / 0.45)
    for j in range(n):
        z = 0.1 + j * (h - 0.1) / n
        cx(x, y - 0.16, z, w - 0.1, 0.02, (h - 0.1) / n - 0.06, "#2b2233", linha=0)
        px_ = x - w / 2 + 0.09
        while px_ < x + w / 2 - 0.12:
            lw, alt = r.uniform(0.05, 0.09), r.uniform(0.2, 0.32)
            cx(px_ + lw / 2, y - 0.19, z, lw, 0.05, alt, r.choice(CORES), linha=0.008, chanfro=0)
            px_ += lw + 0.008


def planta(x, y, z=0.0, s=1.0):
    L.revol([(0.13 * s, 0), (0.19 * s, 0.3 * s)], L.pintado("#c0552c"), loc=(x, y, z), linha=0.014)
    r = random.Random(int(x * 7 + y * 11) + 2)
    for i in range(13):
        a, c = r.uniform(0, 6.28), r.uniform(0.02, 0.22) * s
        L.bola(0.11 * s, 0.07 * s, 0.17 * s, L.pintado(r.choice(["#2c9a4a", "#37ad57", "#23823d"])), loc=(x + math.cos(a) * c, y + math.sin(a) * c * 0.5, z + (0.4 + r.uniform(0, 0.4)) * s), rot=(0, math.cos(a) * 0.6, 0), linha=0.012, seg=16)


def mesa(x, y, w=1.4, d=0.7, h=0.8, tampo="#e6c28e", pe="#8a5530", saia=False, rot=0.0):
    o = L.vazio((x, y, 0), (0, 0, math.radians(rot)))
    cx(0, 0, h - 0.07, w, d, 0.07, tampo, linha=0.018, pai=o)
    for sx in (-1, 1):
        cx(sx * (w / 2 - 0.08), 0, 0, 0.08, d - 0.1, h - 0.07, pe, pai=o)
    if saia:
        cx(0, 0.02, h * 0.3, w - 0.16, 0.04, h * 0.6, pe, pai=o)
    return o


def cadeira(x, y, cor="#4a6fc0", rot=0.0):
    o = L.vazio((x, y, 0), (0, 0, math.radians(rot)))
    cx(0, 0, 0.45, 0.5, 0.48, 0.08, cor, pai=o)
    cx(0, 0.22, 0.6, 0.48, 0.08, 0.55, cor, pai=o, chanfro=0.03)
    cx(0, 0, 0.08, 0.07, 0.07, 0.37, PRETO, pai=o)
    cx(0, 0, 0.03, 0.55, 0.09, 0.05, PRETO, pai=o)


def monitor(x, y, z=0.8, tela="#7fd0ff"):
    cx(x, y, z, 0.2, 0.14, 0.03, "#2d2b44")
    cx(x, y + 0.02, z + 0.03, 0.05, 0.03, 0.1, "#2d2b44")
    cx(x, y, z + 0.12, 0.58, 0.05, 0.38, "#2d2b44")
    cx(x, y - 0.03, z + 0.15, 0.52, 0.01, 0.32, tela, emis=0.95, linha=0)
    for j, w in enumerate((0.34, 0.24, 0.3)):
        cx(x - 0.22 + w / 2, y - 0.04, z + 0.39 - j * 0.08, w, 0.005, 0.025, "#ffffff", emis=1, linha=0)


def caneca(x, y, z=0.8, cor="#d8362b"):
    L.cil(0.065, 0.14, L.pintado(cor), loc=(x, y, z + 0.07), linha=0.01)
    L.curva([(x + 0.06, y, z + 0.11), (x + 0.12, y, z + 0.07), (x + 0.06, y, z + 0.03)], 0.015, L.mat(cor), ponta=False)


def papeis(x, y, z=0.8, n=5, rot=12.0):
    for i in range(n):
        cx(x + 0.008 * i, y, z + 0.012 * i, 0.3, 0.22, 0.01, "#f7f5ee", linha=0.005, rot=rot + 4 * (i % 2), chanfro=0)


def caixas(x, y, s=1.0):
    z = 0.0
    for w, h, d in ((0.62, 0.42, 0.0), (0.5, 0.36, 0.05), (0.34, 0.26, -0.04)):
        cx(x + d * s, y, z, w * s, 0.45 * s, h * s, "#c79355", linha=0.016)
        cx(x + d * s, y - 0.23 * s, z + h * s * 0.55, w * s * 0.18, 0.01, h * s * 0.45, "#e8cf9a", linha=0)
        z += h * s


def luminaria(x, y, z=0.8, acesa=True):
    cx(x, y, z, 0.18, 0.18, 0.03, "#2d2b44")
    L.curva([(x, y, z), (x - 0.04, y, z + 0.28), (x + 0.1, y, z + 0.42)], 0.015, L.mat("#2d2b44"))
    L.revol([(0.14, 0), (0.05, 0.14)], L.pintado("#f2c23a"), loc=(x + 0.14, y, z + 0.32), linha=0.012)
    if acesa:
        L.bola(0.07, 0.07, 0.04, L.mat("#fff6c0", emis=1.3), loc=(x + 0.14, y, z + 0.32))


def porta(x, y, cor="#8a5530", aberta=False, fundo="#ffd98a"):
    cx(x, y, 0, 1.08, 0.08, 2.3, "#f4f2ec", linha=0.02)
    cx(x, y - 0.05, 0, 0.92, 0.02, 2.2, fundo if aberta else cor, emis=1.0 if aberta else 0.0, linha=0.012)
    if aberta:
        o = L.vazio((x - 0.46, y - 0.07, 0), (0, 0, math.radians(-112)))
        cx(0.46, 0, 0, 0.92, 0.05, 2.2, cor, linha=0.018, pai=o)
    else:
        for z in (0.2, 1.25):
            cx(x, y - 0.07, z, 0.66, 0.01, 0.82, cor, linha=0.012)
        L.bola(0.045, 0.045, 0.045, L.mat("#ffd23a", emis=1), loc=(x + 0.32, y - 0.11, 1.1), linha=0.008)


def poste(x, y):
    L.cil(0.05, 3.0, L.mat("#2d2b44"), loc=(x, y, 1.5), linha=0.014)
    L.bola(0.16, 0.16, 0.2, L.mat("#fff0a8", emis=1.2), loc=(x, y, 3.05), linha=0.018)


def arvore(x, y, s=1.0):
    L.cil(0.11 * s, 1.3 * s, L.mat("#7a5236"), loc=(x, y, 0.65 * s), linha=0.018)
    for dx, dz, rr in ((0, 1.75, 0.6), (-0.4, 1.45, 0.42), (0.42, 1.5, 0.45), (0.05, 2.2, 0.42)):
        L.bola(rr * s, rr * 0.8 * s, rr * s, L.pintado("#3da05a"), loc=(x + dx * s, y + abs(dx) * 0.1, dz * s), linha=0.022)


def texto(s, x, y, z, tam=0.16, cor=PRETO, maxw=1.2):
    return L.texto(s, tam, L.mat(cor, emis=1), loc=(x, y, z), maxw=maxw)


# piso, parede e forro ficam de fora: são fundo
for _n in ("cx", "janela", "quadro", "mural", "relogio", "estante", "planta", "mesa", "cadeira", "monitor", "caneca",
           "papeis", "caixas", "luminaria", "porta", "poste", "arvore", "texto"):
    globals()[_n] = _marca(globals()[_n])
