"""Bonecos 3D: toon 3D no Blender (EEVEE), contorno por casco invertido e layout em pixels da tela 720x1280."""
import math, random, os
import bpy, bmesh
from mathutils import Vector, Matrix

CPU = bool(os.environ.get("CJ_CPU"))   # prévia sem placa: Cycles no processador, sem o degrau do cel
F = 1400.0                      # focal em pixels (tela 720x1280)
W, H = 720, 1280
AMB = [0.5, 0.5, 0.6]
_mats = {}
_fontes = {}


def rgb(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]


def limpa(amb=(0.5, 0.5, 0.6), fundo="#101020"):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    _mats.clear()
    _fontes.clear()
    AMB[:] = amb
    s = bpy.context.scene
    s.render.engine = "BLENDER_EEVEE"
    s.render.resolution_x, s.render.resolution_y = W, H
    s.render.resolution_percentage = 150          # layout em 720x1280, sai 1080x1920
    s.render.image_settings.file_format = "PNG"
    s.view_settings.view_transform = "Standard"
    s.eevee.taa_render_samples = 24
    if CPU:
        s.render.engine = "CYCLES"
        s.render.resolution_percentage = int(os.environ.get("CJ_RES", "100"))
        c = s.cycles
        c.device, c.samples, c.use_denoising = "CPU", 10, False
        c.max_bounces = c.diffuse_bounces = c.glossy_bounces = 0
        c.transparent_max_bounces = 32
    w = bpy.data.worlds.new("w")
    s.world = w
    w.use_nodes = True
    nt = w.node_tree
    bg = nt.nodes["Background"]
    # o mundo não ilumina a cena (ambiente vai no material), só aparece no fundo
    lp = nt.nodes.new("ShaderNodeLightPath")
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    nt.links.new(lp.outputs["Is Camera Ray"], mul.inputs[0])
    mul.inputs[1].default_value = 1.0
    nt.links.new(mul.outputs[0], bg.inputs["Strength"])
    bg.inputs["Color"].default_value = (*rgb(fundo), 1)


MADEIRA = {"#8a5530", "#c98b55", "#c58a55", "#c9773f", "#b9793a", "#b9854f", "#e6c28e", "#7a5236", "#5c3b26", "#a9683a", "#d9822f", "#63301e", "#9a4a22"}
PAREDE = {"#8fd596", "#86cd8e", "#98da9e", "#7cbf86", "#76b880", "#82c38c", "#2b5fc4", "#2352ac"}
PISO = {"#7d9fd4", "#87a9da", "#7596cc", "#1565ea", "#1a70f0", "#1662dc"}


def _acabamento(nt, cor, cor_out):
    """veio e brilho na madeira, mancha de tom na parede, reflexo no piso (ruído na posição do mundo)."""
    N, L = nt.nodes.new, nt.links.new
    if cor not in MADEIRA | PAREDE | PISO:
        return cor_out
    pos = N("ShaderNodeNewGeometry").outputs["Position"]

    def ruido(esc, de, ate, a, b, detalhe=2.0):
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = esc
        L(pos, mp.inputs["Vector"])
        nz = N("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = detalhe
        L(mp.outputs[0], nz.inputs["Vector"])
        mr = N("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        for n, v in (("From Min", de), ("From Max", ate), ("To Min", a), ("To Max", b)):
            mr.inputs[n].default_value = v
        L(nz.outputs["Fac"], mr.inputs["Value"])
        return mr.outputs["Result"]

    def vezes(c, f):
        v = N("ShaderNodeVectorMath")
        v.operation = "SCALE"
        L(c, v.inputs[0])
        L(f, v.inputs["Scale"])
        return v.outputs[0]

    def clareia(c, f, para):
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        L(f, mx.inputs[0])
        L(c, mx.inputs[6])
        mx.inputs[7].default_value = (*rgb(para), 1)
        return mx.outputs[2]

    if cor in {"#63301e", "#9a4a22"}:            # sala do idoso: só o veio escuro
        return vezes(cor_out, ruido((1.3, 14.0, 26.0), 0.42, 0.58, 0.76, 1.0, 3.0))
    if cor in MADEIRA:
        cor_out = vezes(cor_out, ruido((1.3, 14.0, 26.0), 0.42, 0.58, 0.8, 1.1, 3.0))
        return clareia(cor_out, ruido((1.1, 1.1, 2.6), 0.55, 0.8, 0.0, 0.08, 0.0), "#ffe9c4")
    if cor in PAREDE:
        cor_out = vezes(cor_out, ruido((0.9, 0.9, 1.5), 0.36, 0.64, 0.88, 1.07))
        return vezes(cor_out, ruido((7.0, 7.0, 7.0), 0.4, 0.6, 0.95, 1.04))
    return clareia(cor_out, ruido((1.3, 0.45, 1.0), 0.45, 0.78, 0.0, 0.14, 0.0), "#e4efff")


def mat(cor, emis=0.0, nome=None, alpha=1.0, listras=None):
    """cel: cor * (ambiente + luz difusa com degrau macio). listras=(cor2, (sx,sy,sz)) faz veio de madeira."""
    chave = (cor, emis, alpha, str(listras), nome)
    if chave in _mats:
        return _mats[chave]
    m = bpy.data.materials.new(nome or cor)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    N, L = nt.nodes.new, nt.links.new
    out = N("ShaderNodeOutputMaterial")
    em = N("ShaderNodeEmission")
    base = N("ShaderNodeRGB")
    base.outputs[0].default_value = (*rgb(cor), 1)
    cor_out = base.outputs[0]
    if listras:
        cor2, esc = listras
        tc = N("ShaderNodeTexCoord")
        mp = N("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = esc
        L(tc.outputs["Object"], mp.inputs["Vector"])
        nz = N("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 1.0
        nz.inputs["Detail"].default_value = 3.0
        L(mp.outputs[0], nz.inputs["Vector"])
        mr = N("ShaderNodeMapRange")
        mr.interpolation_type = "SMOOTHSTEP"
        mr.inputs["From Min"].default_value = 0.46
        mr.inputs["From Max"].default_value = 0.56
        L(nz.outputs["Fac"], mr.inputs["Value"])
        mx = N("ShaderNodeMix")
        mx.data_type = "RGBA"
        L(mr.outputs["Result"], mx.inputs[0])
        L(cor_out, mx.inputs[6])
        mx.inputs[7].default_value = (*rgb(cor2), 1)
        cor_out = mx.outputs[2]
    cor_out = _acabamento(nt, cor, cor_out)
    if emis:
        L(cor_out, em.inputs["Color"])
        em.inputs["Strength"].default_value = emis
    elif CPU:
        amb = N("ShaderNodeVectorMath")
        amb.operation = "MULTIPLY"
        L(cor_out, amb.inputs[0])
        amb.inputs[1].default_value = [x + 0.2 for x in AMB] if nome == "pele" else AMB
        L(amb.outputs[0], em.inputs["Color"])
        dif = N("ShaderNodeBsdfDiffuse")
        L(cor_out, dif.inputs["Color"])
        add = N("ShaderNodeAddShader")
        L(em.outputs[0], add.inputs[0])
        L(dif.outputs[0], add.inputs[1])
        em = add
    else:
        dif = N("ShaderNodeBsdfDiffuse")
        dif.inputs["Color"].default_value = (1, 1, 1, 1)
        s2r = N("ShaderNodeShaderToRGB")
        L(dif.outputs[0], s2r.inputs[0])
        mr = N("ShaderNodeMapRange")
        mr.data_type = "FLOAT_VECTOR"
        mr.interpolation_type = "SMOOTHSTEP"
        v = {i.identifier: i for i in mr.inputs}
        v["From_Min_FLOAT3"].default_value = (0.02, 0.02, 0.02)
        v["From_Max_FLOAT3"].default_value = (0.75, 0.75, 0.75)
        v["To_Max_FLOAT3"].default_value = (0.75, 0.75, 0.75)
        L(s2r.outputs[0], v["Vector"])
        soma = N("ShaderNodeVectorMath")
        L({o.identifier: o for o in mr.outputs}["Vector"], soma.inputs[0])
        soma.inputs[1].default_value = [x + 0.2 for x in AMB] if nome == "pele" else AMB
        mul = N("ShaderNodeVectorMath")
        mul.operation = "MULTIPLY"
        L(cor_out, mul.inputs[0])
        L(soma.outputs[0], mul.inputs[1])
        L(mul.outputs[0], em.inputs["Color"])
    if alpha < 1:
        tr = N("ShaderNodeBsdfTransparent")
        mx = N("ShaderNodeMixShader")
        mx.inputs[0].default_value = alpha
        L(tr.outputs[0], mx.inputs[1])
        L(em.outputs[0], mx.inputs[2])
        L(mx.outputs[0], out.inputs["Surface"])
        m.surface_render_method = "BLENDED"
    else:
        L(em.outputs[0], out.inputs["Surface"])
    _mats[chave] = m
    return m


def _emissao(nome):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m, nt, em


def _degraus(nt, valor, faixas):
    """rampa em degraus: faixas [(a partir de, cor linear)]; valor em 0..1."""
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.interpolation = "LINEAR"
    el = r.color_ramp.elements
    pts = []
    for i, (p, c) in enumerate(faixas):
        if i:
            pts.append((p - 0.025, faixas[i - 1][1]))
        pts.append((p + (0.025 if i else 0), c))
    while len(el) < len(pts):
        el.new(0.5)
    for e, (p, c) in zip(el, pts):
        e.position = min(1, max(0, p))
        e.color = (*c, 1)
    nt.links.new(valor, r.inputs["Fac"])
    return r.outputs["Color"]


def _ponto(nt, a, b):
    d = nt.nodes.new("ShaderNodeVectorMath")
    d.operation = "DOT_PRODUCT"
    nt.links.new(a, d.inputs[0])
    if isinstance(b, tuple):
        d.inputs[1].default_value = b
    else:
        nt.links.new(b, d.inputs[1])
    mr = nt.nodes.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = -1
    mr.inputs["From Max"].default_value = 1
    nt.links.new(d.outputs["Value"], mr.inputs["Value"])
    return mr.outputs["Result"]


def pintado(cor, pele=False):
    """personagem: sombra pintada no lado de baixo/direita, fio de luz na borda e brilho em cima."""
    chave = ("pint", cor, pele)
    if chave in _mats:
        return _mats[chave]
    m, nt, em = _emissao("pintado")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    vt = nt.nodes.new("ShaderNodeVectorTransform")
    vt.vector_type, vt.convert_from, vt.convert_to = "NORMAL", "WORLD", "CAMERA"
    nt.links.new(geo.outputs["Normal"], vt.inputs[0])
    f = _ponto(nt, vt.outputs[0], (-0.62, 0.78, 0.0))
    base = [c * min(1.0, a + (0.53 if pele else 0.55)) for c, a in zip(rgb(cor), AMB)]
    somb = [base[0] * (0.74 if pele else 0.5), base[1] * (0.6 if pele else 0.46), base[2] * (0.72 if pele else 0.68)]
    borda = [min(1, s * 0.55 + q * 0.45) for s, q in zip(somb, rgb("#ffb27a"))]
    luz = [min(1, b * 1.12 + 0.02) for b in base]
    cor_out = _degraus(nt, f, [(0.0, borda), (0.075, somb), (0.29, base), (0.9, luz)])
    nt.links.new(cor_out, em.inputs["Color"])
    _mats[chave] = m
    return m


def vidro(escuro="#7d0c22", meio="#d91f28", claro="#ff5a3a", borda="#ff9a86"):
    chave = ("vidro", escuro, meio)
    if chave in _mats:
        return _mats[chave]
    m, nt, em = _emissao("vidro")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    L_ = Vector((-0.55, -0.45, 0.7)).normalized()
    difuso = _ponto(nt, geo.outputs["Normal"], tuple(L_))
    cor = _degraus(nt, difuso, [(0.0, rgb(escuro)), (0.56, rgb(meio)), (0.83, rgb(claro))])

    def mistura(fator, a, b):
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(fator, mx.inputs[0])
        nt.links.new(a, mx.inputs[6])
        mx.inputs[7].default_value = (*rgb(b), 1)
        return mx.outputs[2]

    olho = _ponto(nt, geo.outputs["Normal"], geo.outputs["Incoming"])
    rim = _degraus(nt, olho, [(0.0, (1, 1, 1)), (0.69, (0, 0, 0))])
    cor = mistura(rim, cor, borda)
    meio_v = nt.nodes.new("ShaderNodeVectorMath")
    meio_v.operation = "ADD"
    nt.links.new(geo.outputs["Incoming"], meio_v.inputs[0])
    meio_v.inputs[1].default_value = tuple(L_)
    nz = nt.nodes.new("ShaderNodeVectorMath")
    nz.operation = "NORMALIZE"
    nt.links.new(meio_v.outputs[0], nz.inputs[0])
    esp = _degraus(nt, _ponto(nt, geo.outputs["Normal"], nz.outputs[0]), [(0.0, (0, 0, 0)), (0.985, (1, 1, 1))])
    cor = mistura(esp, cor, "#ffffff")
    nt.links.new(cor, em.inputs["Color"])
    _mats[chave] = m
    return m


def mat_linha():
    if "linha" not in _mats:
        m = bpy.data.materials.new("linha")
        m.use_nodes = True
        nt = m.node_tree
        nt.nodes.clear()
        out = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (*rgb("#15111f"), 1)
        nt.links.new(em.outputs[0], out.inputs["Surface"])
        if CPU:          # o Cycles ignora o descarte de face de trás
            N = nt.nodes.new
            geo, lp, ou = N("ShaderNodeNewGeometry"), N("ShaderNodeLightPath"), N("ShaderNodeMath")
            ou.operation = "MAXIMUM"
            nt.links.new(geo.outputs["Backfacing"], ou.inputs[0])
            nt.links.new(lp.outputs["Is Shadow Ray"], ou.inputs[1])
            mx, tr = N("ShaderNodeMixShader"), N("ShaderNodeBsdfTransparent")
            nt.links.new(ou.outputs[0], mx.inputs[0])
            nt.links.new(em.outputs[0], mx.inputs[1])
            nt.links.new(tr.outputs[0], mx.inputs[2])
            nt.links.new(mx.outputs[0], out.inputs["Surface"])
        m.use_backface_culling = True
        m.use_backface_culling_shadow = True
        _mats["linha"] = m
    return _mats["linha"]


def obj(nome, me, pai=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    o = bpy.data.objects.new(nome, me)
    bpy.context.scene.collection.objects.link(o)
    o.location, o.rotation_euler = loc, rot
    if pai:
        o.parent = pai
    return o


def vazio(loc=(0, 0, 0), rot=(0, 0, 0), pai=None):
    return obj("e", None, pai, loc, rot)


def contorno(o, esp):
    if esp <= 0:
        return o
    o.data.materials.append(mat_linha())
    md = o.modifiers.new("c", "SOLIDIFY")
    md.thickness = esp
    md.offset = 1
    md.use_flip_normals = True
    md.use_even_offset = True
    md.use_rim = False
    md.material_offset = len(o.data.materials) - 1
    return o


def malha(nome, verts, faces, m, pai=None, loc=(0, 0, 0), rot=(0, 0, 0), liso=False, linha=0):
    me = bpy.data.meshes.new(nome)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    if liso:
        for p in me.polygons:
            p.use_smooth = True
    me.materials.append(m)
    o = obj(nome, me, pai, loc, rot)
    return contorno(o, linha)


def caixa(sx, sy, sz, m, pai=None, loc=(0, 0, 0), rot=(0, 0, 0), linha=0, chanfro=0, topo=None):
    """topo=(fx, fy) encolhe a face de cima."""
    fx, fy = topo or (1, 1)
    x, y, z = sx / 2, sy / 2, sz / 2
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * fx, -y * fy, z), (x * fx, -y * fy, z),
         (x * fx, y * fy, z), (-x * fx, y * fy, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = malha("cx", v, f, m, pai, loc, rot, linha=linha)
    if chanfro:
        md = o.modifiers.new("b", "BEVEL")
        md.width, md.segments = chanfro, 2
        o.modifiers.move(len(o.modifiers) - 1, 0)
    return o


def revol(perfil, m, pai=None, loc=(0, 0, 0), rot=(0, 0, 0), linha=0, seg=40, esc=(1, 1), liso=True):
    """sólido de revolução: perfil [(raio, z)] de baixo pra cima; esc=(x,y) achata."""
    v, f = [], []
    for r, z in perfil:
        for i in range(seg):
            a = 2 * math.pi * i / seg
            v.append((r * math.cos(a) * esc[0], r * math.sin(a) * esc[1], z))
    n = len(perfil)
    for j in range(n - 1):
        for i in range(seg):
            a, b = j * seg + i, j * seg + (i + 1) % seg
            f.append((a, b, b + seg, a + seg))
    f.append(tuple(reversed(range(seg))))
    f.append(tuple(range((n - 1) * seg, n * seg)))
    o = malha("rv", v, f, m, pai, loc, rot, linha=linha)
    if liso:
        for p in o.data.polygons[:-2] if False else o.data.polygons:
            p.use_smooth = len(p.vertices) == 4
    return o


def cil(r, h, m, **k):
    return revol([(r, -h / 2), (r, h / 2)], m, **k)


def bola(rx, ry, rz, m, pai=None, loc=(0, 0, 0), rot=(0, 0, 0), linha=0, seg=40):
    n = 20
    perfil = [(math.sin(math.pi * j / n) or 1e-4, -math.cos(math.pi * j / n) * rz) for j in range(n + 1)]
    perfil = [(max(r, 0.02), z) for r, z in perfil]
    return revol([(r * rx, z) for r, z in perfil], m, pai, loc, rot, linha, seg, esc=(1, ry / rx))


def curva(pts, r, m, pai=None, fecha=False, liso=True, ponta=True, loc=(0, 0, 0)):
    cu = bpy.data.curves.new("k", "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth, cu.bevel_resolution = r, 3
    cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER" if liso else "POLY")
    if liso:
        sp.bezier_points.add(len(pts) - 1)
        for p, co in zip(sp.bezier_points, pts):
            p.co = co
            p.handle_left_type = p.handle_right_type = "AUTO"
    else:
        sp.points.add(len(pts) - 1)
        for p, co in zip(sp.points, pts):
            p.co = (*co, 1)
    sp.use_cyclic_u = fecha
    cu.materials.append(m)
    o = obj("k", cu, pai, loc)
    if ponta and not fecha:
        for q in (pts[0], pts[-1]):
            bola(r, r, r, m, pai, Vector(q) + Vector(loc), seg=10)
    return o


def placa(pts, m, pai=None, loc=(0, 0, 0), rot=(0, 0, 0), esp=0.004, linha=0):
    """polígono no plano XZ (de frente pra -Y), extrudado em esp."""
    n = len(pts)
    v = [(x, -esp / 2, z) for x, z in pts] + [(x, esp / 2, z) for x, z in pts]
    f = [tuple(range(n)), tuple(reversed(range(n, 2 * n)))]
    f += [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)]
    return malha("pl", v, f, m, pai, loc, rot, linha=linha)


def ret(w, h, m, **k):
    return placa([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], m, **k)


def elipse(rx, rz, m, n=28, **k):
    return placa([(rx * math.cos(2 * math.pi * i / n), rz * math.sin(2 * math.pi * i / n)) for i in range(n)], m, **k)


def _fonte_padrao():
    for caminho in (
        "/System/Library/Fonts/Supplemental/Arial Black.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
    ):
        if os.path.exists(caminho):
            return caminho
    return None


def texto(s, tam, m, pai=None, loc=(0, 0, 0), rot=(math.pi / 2, 0, 0), fonte=None, esp=0.002, maxw=0):
    cu = bpy.data.curves.new("t", "FONT")
    cu.body = s
    cu.size = tam
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.extrude = esp
    fonte = fonte or _fonte_padrao()
    if fonte and fonte not in _fontes:
        _fontes[fonte] = bpy.data.fonts.load(fonte)
    if fonte:
        cu.font = _fontes[fonte]
    cu.materials.append(m)
    o = obj("t", cu, pai, loc, rot)
    if maxw:
        bpy.context.view_layer.update()
        w = o.dimensions.x
        if w > maxw:
            o.scale = (maxw / w,) * 3
    return o


class Cam:
    def __init__(self, pos=(0, 0, 2), pitch=0.0, yaw=0.0, foco=6.0, fstop=None):
        global CAM
        CAM = self
        c = bpy.data.cameras.new("c")
        c.sensor_fit, c.sensor_height = "VERTICAL", 36
        c.lens = 36 * F / H
        self.o = obj("cam", c)
        bpy.context.scene.camera = self.o
        self.pos, self.pitch, self.yaw = Vector(pos), math.radians(pitch), math.radians(yaw)
        self.poe()
        if fstop:
            c.dof.use_dof = True
            c.dof.focus_distance, c.dof.aperture_fstop = foco, fstop

    def amplia(self, s, de=(360, 640), para=(360, 640)):
        """zoom de lente: o pixel `de` do quadro de partida aparece em `para`, ampliado s vezes."""
        self.o.data.lens = 36 * F / H * s
        self.o.data.shift_x = (360 + (de[0] - 360) * s - para[0]) / H
        self.o.data.shift_y = (para[1] - 640 - (de[1] - 640) * s) / H

    def poe(self, dx=0, dy=0, dz=0, pitch=0, yaw=0, zoom=1.0):
        self.o.location = self.pos + Vector((dx, dy, dz))
        self.o.rotation_euler = (math.pi / 2 - self.pitch - math.radians(pitch), 0, self.yaw + math.radians(yaw))
        self.o.data.lens = 36 * F / H * zoom

    def P(self, u, v, d):
        """ponto do mundo que cai no pixel (u,v) da câmera de partida, à profundidade d."""
        x, up = (u - W / 2) / F * d, (H / 2 - v) / F * d
        p, y = self.pitch, self.yaw
        q = Vector((x, d * math.cos(p) + up * math.sin(p), -d * math.sin(p) + up * math.cos(p)))
        return self.pos + Matrix.Rotation(y, 3, "Z") @ q

    def frente(self, u, v, d):
        """empty de frente pra câmera no pixel (u,v); devolve (empty, tamanho de 1 px)."""
        return vazio(self.P(u, v, d), (-self.pitch, 0, self.yaw)), d / F


def sol(rot, forca=1.0, cor="#ffffff", ang=8):
    l = bpy.data.lights.new("s", "SUN")
    l.energy, l.color, l.angle = math.pi * forca, rgb(cor), math.radians(ang)
    return obj("s", l, rot=tuple(math.radians(a) for a in rot))


def ponto(loc, watts, cor, raio=0.2):
    l = bpy.data.lights.new("p", "POINT")
    l.energy, l.color, l.shadow_soft_size = watts, rgb(cor), raio
    return obj("p", l, loc=loc)


def apaga(o):
    for f in list(o.children):
        apaga(f)
    bpy.data.objects.remove(o, do_unlink=True)
