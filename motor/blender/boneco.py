"""Bonecos nossos (contorno grosso, cabeça redonda, braço fino). Tudo em pixels da tela, origem no centro da cabeça."""
import math, zlib
import bpy
import lib as L

PRETO = "#15111f"


def vida(t):
    """respira, vira a cabeça e pisca: todo boneco em cena, inclusive os parados do fundo."""
    for o in bpy.data.objects:
        tipo = o.get("vida")
        if not tipo:
            continue
        f = o["fase"]
        if tipo == "cabeca":
            o.rotation_euler = (0, o["base"] + 0.045 * math.sin(t * 2.1 + f), 0)
        elif tipo == "giro":
            o.rotation_euler = (0, 0, o["base"] + 0.13 * math.sin(t * 1.3 + f * 2) * math.sin(t * 0.55 + f))
        elif tipo == "trabalha":
            o.location.z = o["base"] + o["amp"] * math.sin(t * 5 + f)
        elif tipo == "tronco":
            o.scale.x = o["base"] * (1 + 0.022 * math.sin(t * 2.6 + f))
        else:
            o.hide_render = (t + f * 0.7) % 2.7 > 0.13


def boneco(cam, u, v, d, R=110, tipo="adulto", expr=None, turn=0.0, maos=None, pes=None, corpo=1.8, tilt=0.0, gota=False, camisa=None, cabelo_=None, roupa="camiseta", acess=(), pele_="#ffd9b8"):
    """devolve o empty raiz. maos/pes = [(x,y)] em pixels relativos à cabeça (y pra baixo)."""
    raiz, px = cam.frente(u, v, d)
    expr = expr or {}
    Q = lambda x, y, dy=0: (x * px, dy * px, -y * px)
    r = R * px
    pele = L.pintado(pele_, pele=True)
    preto = L.mat(PRETO, emis=1)
    lw = max(6.5, R * 0.072) * px
    cabeca = L.vazio((0, 0, 0), (0, math.radians(tilt), 0), raiz)
    raiz["boneco"] = 1
    giro = L.vazio((0, 0, 0), (0, 0, math.radians(turn)), cabeca)
    rx, ry, rz = r, r * 0.82, r * 0.93
    L.bola(rx, ry, rz, pele, giro, linha=lw)
    giro["rosto"] = (rx, ry, rz)
    if tipo == "idoso":
        for lado in (-1, 1):
            L.curva([(lado * 0.64 * r, -ry * 0.76, -0.14 * r), (lado * 0.56 * r, -ry * 0.8, -0.26 * r)], 0.012 * r, L.mat("#b9806a", emis=1), giro)
    fase = zlib.crc32(f"{tipo}{camisa}{cabelo_}".encode()) % 997 / 997 * 6.28
    for o, b in ((cabeca, math.radians(tilt)), (giro, math.radians(turn))):
        o["vida"], o["base"], o["fase"] = ("cabeca" if o is cabeca else "giro"), b, fase

    def fr(x, y, fora=2.5):          # ponto na frente da cabeça, x,y em fração de R
        X, Z = x * r, -y * r
        k = max(0.04, 1 - (X / rx) ** 2 - (Z / rz) ** 2)
        return (X, -ry * math.sqrt(k) - fora * px, Z)

    def traco(pts, esp=0.035, fecha=False, liso=True):
        return L.curva([fr(*p, 3.0) for p in pts], esp * r, preto, giro, fecha=fecha, liso=liso)

    def chapa(nome, cont, m, fora):
        """polígono colado na curva da cabeça: anéis até o centro. Uma face só, reta, deixa a pele furar."""
        n = len(cont)
        mx, my = sum(x for x, _ in cont) / n, sum(y for _, y in cont) / n
        pts = [fr(mx + (x - mx) * k, my + (y - my) * k, fora) for k in (1.0, 0.66, 0.33) for x, y in cont] + [fr(mx, my, fora)]
        fs = []
        for i in range(n):
            j = (i + 1) % n
            fs += [(i, j, n + j, n + i), (n + i, n + j, 2 * n + j, 2 * n + i), (2 * n + i, 2 * n + j, 3 * n)]
        return L.malha(nome, pts, fs, m, giro, liso=True)

    def disco(cx, cy, a, b, m, fora, n=24):
        return chapa("d", [(cx + a * math.cos(2 * math.pi * i / n), cy + b * math.sin(2 * math.pi * i / n)) for i in range(n)], m, fora)

    olhos = expr.get("olhos", "aberto")
    boca = expr.get("boca", "linha")
    sob = expr.get("sob", (0.0, 0.0))     # (altura, inclinação: + = preocupado, - = bravo)
    olhar = expr.get("olhar", (0.0, 0.0))
    ey = -0.04
    for lado in (-1, 1):
        cx = lado * 0.34
        if olhos in ("aberto", "grande"):
            a = 0.2 if olhos == "aberto" else 0.25
            disco(cx, ey, a + 0.045, a + 0.06, preto, 3)
            disco(cx, ey, a - 0.005, a + 0.01, L.mat("#ffffff", emis=1), 5)
            disco(cx + olhar[0] * 0.07, ey + olhar[1] * 0.07, a * 0.42, a * 0.5, preto, 7)
            disco(cx + olhar[0] * 0.07 - 0.025, ey + olhar[1] * 0.07 - 0.035, 0.022, 0.022, L.mat("#ffffff", emis=1), 9)
        elif olhos == "ponto":
            disco(cx, ey, 0.075, 0.1, preto, 4)
        elif olhos == "feliz":
            traco([(cx - 0.16, ey + 0.06), (cx, ey - 0.08), (cx + 0.16, ey + 0.06)], 0.045)
        elif olhos == "meio":
            disco(cx + olhar[0] * 0.05, ey + 0.04, 0.075, 0.07, preto, 4)
            traco([(cx - 0.17, ey - 0.02), (cx, ey - 0.035), (cx + 0.17, ey - 0.02)], 0.035)
        else:
            traco([(cx - 0.15, ey), (cx, ey + 0.035), (cx + 0.15, ey)], 0.04)
        h, inc = sob
        esp = 0.085 if tipo == "idoso" else 0.055
        by = ey - 0.34 - h
        corb = L.mat("#8d8c96", emis=1) if tipo == "idoso" else preto
        L.curva([fr(cx - 0.17, by - inc * lado * 0.6, 4), fr(cx, by - 0.03, 4), fr(cx + 0.17, by + inc * lado * 0.6, 4)], esp * r, corb, giro)
    if olhos in ("aberto", "grande", "ponto", "meio") and not expr.get("oculos"):
        for lado in (-1, 1):
            cx = lado * 0.34
            a = {"aberto": 0.25, "grande": 0.3, "ponto": 0.11, "meio": 0.13}[olhos]
            pal = [disco(cx, ey, a, a + 0.015, pele, 12), L.curva([fr(cx - 0.15, ey, 14), fr(cx, ey + 0.035, 14), fr(cx + 0.15, ey, 14)], 0.04 * r, preto, giro, ponta=False)]   # as bolinhas da ponta não piscam junto
            for o in pal:
                o["vida"], o["fase"] = "palpebra", fase
                o.hide_render = True
    if expr.get("oculos"):     # óculos escuros
        for lado in (-1, 1):
            disco(lado * 0.34, ey + 0.02, 0.27, 0.2, preto, 12)
            traco_ = [fr(lado * 0.34 - 0.15, ey - 0.04, 14), fr(lado * 0.34 - 0.04, ey - 0.1, 14)]
            L.curva(traco_, 0.018 * r, L.mat("#8f9ac4", emis=1), giro)
        L.curva([fr(-0.1, ey - 0.02, 13), fr(0, ey - 0.06, 13), fr(0.1, ey - 0.02, 13)], 0.03 * r, preto, giro)
    if expr.get("grau") or "oculos" in acess:       # óculos de grau
        for lado in (-1, 1):
            traco([(lado * 0.34 + dx, ey + dy) for dx, dy in ((-0.24, -0.16), (0.24, -0.16), (0.24, 0.16), (-0.24, 0.16))], 0.035, True, False)
        traco([(-0.1, ey - 0.05), (0.1, ey - 0.05)])
    my = 0.45
    if boca == "linha":
        traco([(-0.13, my), (0.13, my)])
    elif boca == "triste":
        traco([(-0.17, my + 0.07), (0, my - 0.03), (0.17, my + 0.07)])
    elif boca == "sorriso":
        traco([(-0.22, my - 0.05), (0, my + 0.09), (0.22, my - 0.05)])
    elif boca == "cinico":
        traco([(-0.18, my + 0.02), (0.02, my + 0.05), (0.21, my - 0.07)])
    elif boca == "o":
        disco(0, my + 0.04, 0.13, 0.17, preto, 4)
        disco(0, my + 0.11, 0.08, 0.07, L.mat("#e0556a", emis=1), 6)
    elif boca in ("dentes", "riso"):
        a, b = 0.3, 0.165
        cont = []
        for i in range(32):
            t = 2 * math.pi * i / 32
            c, s = math.cos(t), math.sin(t)
            cont.append((a * math.copysign(abs(c) ** 0.6, c), my + 0.03 + b * math.copysign(abs(s) ** 0.6, s)))
        chapa("boca", cont, L.mat("#ffffff", emis=1), 3)
        traco(cont, 0.032, fecha=True, liso=False)
        traco([(a * k / 4, my + 0.03) for k in range(-4, 5)], 0.018)          # vários pontos: reta de 2 afunda na cabeça
        for x in (-0.15, 0, 0.15):
            traco([(x, my + 0.03 + b * k / 3) for k in range(-3, 4)], 0.018)

    elif boca in ("alegre", "gargalhada"):      # sorriso aberto em D; gargalhada = boca escura com língua
        ri = boca == "gargalhada"
        a, alto = (0.27, 0.34) if ri else (0.33, 0.22)
        topo = [(-a + 2 * a * i / 12, my - 0.08 + 0.04 * (1 - (i / 6 - 1) ** 2)) for i in range(13)]
        base = [(a * math.cos(k), my - 0.08 + alto * math.sin(k)) for k in [math.pi * i / 16 for i in range(1, 16)]]
        cont = topo + base
        chapa("boca", cont, L.mat("#6e1f33" if ri else "#ffffff", emis=1), 3)
        if ri:
            disco(0, my + 0.17, 0.13, 0.065, L.mat("#f0647a", emis=1), 4)
            L.malha("dt", [fr(x, y, 5) for x, y in topo] + [fr(x * 0.9, y + 0.065, 5) for x, y in topo], [(i, i + 1, i + 14, i + 13) for i in range(12)], L.mat("#ffffff", emis=1), giro)
        else:
            traco([(x * 0.92, y + 0.085) for x, y in topo], 0.018)
        traco(cont, 0.034, fecha=True, liso=False)

    def cabelo(cor, corte, incha=1.045, linha=True):
        """casca da esfera onde corte(x,y,z) (normalizado, z pra cima, y<0 é a frente) é verdadeiro."""
        nu, nv = 240, 160
        V, Fc = [], []
        for j in range(nv + 1):
            th = math.pi * j / nv
            for i in range(nu):
                ph = 2 * math.pi * i / nu
                n = (math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th))
                V.append((n[0] * rx * incha, n[1] * ry * incha, n[2] * rz * incha))
        for j in range(nv):
            for i in range(nu):
                q = (j * nu + i, (j + 1) * nu + i, (j + 1) * nu + (i + 1) % nu, j * nu + (i + 1) % nu)
                c = [sum(V[k][a] for k in q) / 4 for a in range(3)]
                if corte(c[0] / rx / incha, c[1] / ry / incha, c[2] / rz / incha):
                    Fc.append(q)
        usados = sorted({k for q in Fc for k in q})
        novo = {k: i for i, k in enumerate(usados)}
        L.malha("cab", [V[k] for k in usados], [tuple(novo[k] for k in q) for q in Fc], L.pintado(cor), giro, liso=True, linha=lw * 0.6 if linha else 0)

    est, cc = cabelo_ if cabelo_ else ("curto", "#3a2a22")
    def bolas(lst):
        for x, y, z, sx in lst:
            L.bola(sx * r, sx * 0.8 * r, sx * 0.9 * r, L.pintado(cc), giro, (x * r, y * r, z * r), linha=lw * 0.6, seg=24)
    frente_z = {"curto": 0.62, "franja": 0.34, "coque": 0.6, "cacheado": 0.62, "rabo": 0.55, "longo": 0.5}
    if est in frente_z:
        base = frente_z[est]
        baixo = -0.55 if est in ("longo", "franja") else -0.2
        def c(x, y, z):
            if y > 0.2:
                return z > baixo
            if abs(x) > 0.82 and est in ("longo", "franja"):
                return z > -0.5
            return z > base + (0.16 * x if est in ("curto", "rabo") else 0.0) + 0.12 * x * x
        cabelo(cc, c, 1.06)
    if est == "coque":
        bolas([(0, 0.15, 1.08, 0.36)])
    elif est == "cacheado":
        bolas([(math.cos(k) * 0.86, -0.12 + 0.1 * (k % 2), 0.28 + math.sin(k) * 0.74, 0.27) for k in [math.pi * i / 8 for i in range(9)]])
    elif est == "rabo":
        bolas([(0.92, 0.25, 0.45, 0.3), (1.14, 0.3, 0.14, 0.24), (1.2, 0.32, -0.18, 0.17)])
    elif est == "longo":
        bolas([(s_ * 0.88, 0.25, z_, 0.3) for s_ in (-1, 1) for z_ in (-0.2, -0.55, -0.85)])
    elif est == "topete":
        cabelo(cc, lambda x, y, z: z > (-0.15 if y > 0.2 else 0.66), 1.05)
        bolas([(-0.2, -0.25, 0.92, 0.3), (0.12, -0.28, 1.02, 0.34), (0.42, -0.18, 0.9, 0.24)])
    elif est == "tufos":
        bolas([(s_ * 0.93, 0.05, z_, 0.2) for s_ in (-1, 1) for z_ in (0.22, -0.02)])
    if est not in ("careca", "tufos"):
        L.curva([(x * rx * 1.09, -math.sqrt(max(0.02, 1 - x * x - z * z)) * ry * 1.09 - 2 * px, z * rz * 1.09) for x, z in ((-0.6, 0.66), (-0.42, 0.8), (-0.18, 0.89))],
                0.022 * r, L.mat("#ffffff", emis=0.55, alpha=0.6), giro)
    if "bone" in acess:
        cor_b = "#2f7d5c"
        cabelo(cor_b, lambda x, y, z: z > 0.6 + 0.05 * y, 1.11)
        L.bola(0.62 * r, 0.36 * r, 0.07 * r, L.pintado(cor_b), giro, (0, -0.86 * r, 0.64 * r), linha=lw * 0.6)
    if "fones" in acess:
        L.curva([(math.cos(k) * rx * 1.16, 0, math.sin(k) * rz * 1.16) for k in [math.pi * i / 12 for i in range(13)]], 0.06 * r, preto, giro)
        bolas_cor = L.pintado("#e8a51c")
        for s_ in (-1, 1):
            L.bola(0.16 * r, 0.24 * r, 0.27 * r, bolas_cor, giro, (s_ * rx * 1.06, 0, 0), linha=lw * 0.6)
    if "laco" in acess:
        for s_ in (-1, 1):
            L.bola(0.2 * r, 0.1 * r, 0.14 * r, L.pintado("#e8443a"), giro, ((0.42 + s_ * 0.17) * r, -0.62 * r, 0.93 * r), linha=lw * 0.6)
    if "brinco" in acess:
        for s_ in (-1, 1):
            L.bola(0.08 * r, 0.08 * r, 0.08 * r, L.mat("#ffd23a", emis=1), giro, (s_ * rx * 1.0, -0.15 * r, -0.36 * r), linha=lw * 0.4)
    if gota:
        g = [(0, -0.2), (0.07, -0.05), (0.1, 0.04), (0.05, 0.11), (-0.05, 0.11), (-0.1, 0.04), (-0.07, -0.05)]
        L.placa([(x * r, -y * r) for x, y in g], L.mat("#8fe0ff", emis=1), giro, fr(-0.7, -0.42, 14), linha=0)

    # corpo
    camisa = camisa or "#2fb6a3"
    y0 = 0.88 * R
    h = corpo * R
    wt, wb = 0.52 * R, 0.62 * R
    if roupa == "vestido":
        wt, wb = 0.42 * R, 0.86 * R
    elif roupa == "moletom":
        wt, wb = 0.62 * R, 0.66 * R
    perfil = [(0.12, 0), (0.55, 0.012), (0.85, 0.06), (1.0, 0.18), (1.0, 0.86), (0.9, 0.95), (0.6, 0.99), (0.1, 1.0)]
    prof = [((wt + (wb - wt) * (1 - t)) * k * px, -(y0 + h * (1 - t)) * px) for k, t in perfil]
    tronco = L.revol(prof, L.pintado("#eef0f6" if roupa == "jaleco" else camisa), raiz, linha=lw, esc=(1, 0.55))
    tronco["vida"], tronco["fase"], tronco["base"] = "tronco", fase, tronco.scale.x
    fy = -0.56 * min(wt, wb) - 5
    Pl = lambda pts, cor, dy=0, emis=0: L.placa([(x * px, -y * px) for x, y in pts], L.mat(cor, emis=emis), raiz, (0, (fy - dy) * px, 0), esp=2 * px)
    disco_c = lambda cx, cy, a_, cor, dy=4: Pl([(cx + a_ * math.cos(k), cy + a_ * math.sin(k)) for k in [j * math.pi / 8 for j in range(16)]], cor, dy)
    t = y0
    if roupa in ("camisa", "gravata", "jaleco"):
        if roupa == "jaleco":
            Pl([(-0.2 * R, t + 4), (0.2 * R, t + 4), (0, t + 0.6 * R)], camisa, 1)
        for s_ in (-1, 1):
            Pl([(0, t + 14), (s_ * 0.3 * R, t + 4), (s_ * 0.2 * R, t + 0.3 * R)], "#f7f5ff", 3)
        if roupa == "gravata":
            gy = t + 0.14 * R
            Pl([(-0.07 * R, gy), (0.07 * R, gy), (0.12 * R, gy + 0.68 * R), (0, gy + 0.86 * R), (-0.12 * R, gy + 0.68 * R)], "#c8332a", 5)
        else:
            for k in (0.55, 0.85, 1.15):
                disco_c(0, t + k * R, 0.045 * R, "#2b2740")
    elif roupa == "avental":
        Pl([(-0.3 * R, t + 0.42 * R), (0.3 * R, t + 0.42 * R), (0.44 * R, t + h - 6), (-0.44 * R, t + h - 6)], "#e6c28e", 4)
        for s_ in (-1, 1):
            L.curva([Q(s_ * 0.34 * R, t + 8, fy - 6), Q(s_ * 0.28 * R, t + 0.45 * R, fy - 8)], 3.5 * px, L.mat("#8a5530"), raiz)
        Pl([(-0.17 * R, t + 0.95 * R), (0.17 * R, t + 0.95 * R), (0.17 * R, t + 1.22 * R), (-0.17 * R, t + 1.22 * R)], "#c58a55", 8)
    elif roupa == "moletom":
        L.curva([Q(-0.4 * R, t + 8, fy - 6), Q(0, t + 0.34 * R, fy - 10), Q(0.4 * R, t + 8, fy - 6)], 0.07 * R * px, L.pintado(camisa), raiz)
        for s_ in (-1, 1):
            L.curva([Q(s_ * 0.12 * R, t + 0.3 * R, fy - 12), Q(s_ * 0.14 * R, t + 0.8 * R, fy - 12)], 2.6 * px, L.mat("#f7f5ff"), raiz)
        Pl([(-0.32 * R, t + 1.05 * R), (0.32 * R, t + 1.05 * R), (0.4 * R, t + 1.4 * R), (-0.4 * R, t + 1.4 * R)], "#2b2740", 4)
    elif roupa == "listrada":
        for k in (0.35, 0.7, 1.05, 1.4):
            if k < corpo - 0.15:
                Pl([(-wt * 0.93, t + k * R), (wt * 0.93, t + k * R), (wt * 0.95, t + k * R + 0.15 * R), (-wt * 0.95, t + k * R + 0.15 * R)], "#f7f5ff", 3)
    elif roupa == "vestido":
        for fx, fz in ((-0.22, 0.6), (0.2, 0.45), (0.08, 1.0), (-0.3, 1.25), (0.34, 1.28)):
            disco_c(fx * R, t + fz * R, 0.07 * R, "#f7f5ff")
        L.curva([Q(-0.2 * R, t + 6, fy - 4), Q(0, t + 0.24 * R, fy - 6), Q(0.2 * R, t + 6, fy - 4)], 4 * px, L.mat("#f7f5ff"), raiz)
    if "cachecol" in acess:
        L.curva([Q(-0.45 * R, t + 6, fy), Q(0, t + 0.2 * R, fy - 14), Q(0.45 * R, t + 6, fy)], 0.12 * R * px, L.pintado("#e8a51c"), raiz)
        L.curva([Q(0.2 * R, t + 0.18 * R, fy - 16), Q(0.3 * R, t + 0.75 * R, fy - 16)], 0.11 * R * px, L.pintado("#e8a51c"), raiz)
    if "cracha" in acess:
        cy = t + 0.95 * R
        Pl([(-0.17 * R, cy - 0.2 * R), (0.17 * R, cy - 0.2 * R), (0.17 * R, cy + 0.22 * R), (-0.17 * R, cy + 0.22 * R)], "#ffffff", 12, 1)
        for s_ in (-1, 1):
            L.curva([Q(s_ * 0.3 * R, t + 8, fy - 9), Q(0, cy - 0.2 * R, fy - 12)], 3 * px, L.mat("#3d7be0", emis=1), raiz)

    esp = max(6.0, R * 0.062) * px
    fim = y0 + h
    maos = maos if maos is not None else [(-0.85 * R, fim - 0.3 * R), (0.85 * R, fim - 0.3 * R)]
    for i, m in enumerate(maos):
        if m is None:
            continue
        s = -1 if i == 0 else 1
        om = (s * wt * 0.86, y0 + 0.28 * R)
        x, y = m[0], m[1]
        frente = fy - 18 if abs(x) < wb else -20
        meio = (m[2], m[3]) if len(m) > 3 else ((om[0] + x) / 2 + s * 0.22 * R, (om[1] + y) / 2 + 0.12 * R)
        L.curva([Q(*om, 0), Q(*meio, frente / 2), Q(x, y, frente)], esp, preto, raiz)
        L.bola(0.13 * R * px, 0.13 * R * px, 0.13 * R * px, preto, raiz, Q(x, y, frente), seg=16)
    for i, p in enumerate(pes or []):
        s = -1 if i == 0 else 1
        qd = (s * wb * 0.42, fim - 6)
        x, y = p[0], p[1]
        joelho = (p[2], p[3]) if len(p) > 3 else ((qd[0] + x) / 2 + s * 0.06 * R, (qd[1] + y) / 2)
        ponta = p[4] if len(p) > 4 else s
        L.curva([Q(*qd), Q(*joelho), Q(x, y)], esp, preto, raiz)
        L.curva([Q(x, y), Q(x + ponta * 0.3 * R, y + 2, -6)], esp * 1.6, preto, raiz)
    return raiz


def andar(fase, R, chao, passada, sentido=-1, alto=0.42):
    """passo com peso: pé de apoio fica no chão e corre pra trás; o outro sobe em arco e o joelho dobra.
    fase em ciclos. devolve (pes, sobe_do_corpo_px, balanço -1..1)."""
    pes = []
    for i, s in enumerate((-1, 1)):
        p = (fase + 0.5 * i) % 1.0
        quadril = s * 0.22 * R
        if p < 0.58:
            x, h = 0.5 - p / 0.58, 0.0
        else:
            q = (p - 0.58) / 0.42
            x, h = -0.5 + q * q * (3 - 2 * q), math.sin(math.pi * q)
        X = quadril + sentido * x * passada
        Y = chao - h * alto * R
        jx = (quadril + X) / 2 + sentido * (0.1 + 0.34 * h) * R
        jy = chao - (chao - 3.0 * R) * 0.45 - h * 0.3 * R
        pes.append((X, Y, jx, jy, sentido))
    c = math.cos(4 * math.pi * (fase - 0.08))
    return pes, 0.11 * R * c, math.sin(2 * math.pi * fase)
