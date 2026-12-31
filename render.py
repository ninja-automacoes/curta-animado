"""Dentro do Blender: blender -b -P render.py -- cenas.py pasta [--checar | n n n]."""
import importlib.util
import json
import math
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
import bpy
from bpy_extras.object_utils import world_to_camera_view as w2c
from mathutils import Vector

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
args = sys.argv[sys.argv.index("--") + 1:]
arquivo, saida = Path(args[0]), Path(args[1])
saida.mkdir(parents=True, exist_ok=True)
spec = importlib.util.spec_from_file_location("cenas_projeto", arquivo)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)
from motor import api


def dono(o):
    while o:
        if "boneco" in o:
            return o
        o = o.parent
    return None


def geometria():
    """rostos na tela (720x1280), quanto de cada um está tapado e o que há na frente da lente."""
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    cam = sc.camera
    sc.render.resolution_x, sc.render.resolution_y = 720, 1280
    origem = cam.matrix_world.translation
    rostos = []
    for g in [o for o in bpy.data.objects if "rosto" in o]:
        rx, ry, rz = g["rosto"]
        eu = dono(g)
        tapado, total, us, vs = 0, 0, [], []
        for fx in (-0.6, -0.3, 0, 0.3, 0.6):
            for fz in (-0.55, -0.25, 0, 0.25):
                p = g.matrix_world @ Vector((fx * rx, -ry * max(0.04, 1 - fx * fx - fz * fz) ** 0.5 * 1.02, fz * rz))
                c = w2c(sc, cam, p)
                us.append(c.x * 720)
                vs.append((1 - c.y) * 1280)
                if not (0 <= c.x <= 1 and 0 <= c.y <= 1):
                    continue
                total += 1
                d = p - origem
                hit, loc, nor, _, obj, _ = sc.ray_cast(dg, origem, d.normalized(), distance=d.length - 0.02)
                if hit and dono(obj.original) != eu:
                    tapado += 1
        if total:
            rostos.append({"caixa": [min(us), min(vs), max(us), max(vs)], "tapado": tapado / total, "dist": (g.matrix_world.translation - origem).length})
    perto = min([r["dist"] for r in rostos], default=4.0)
    q = cam.matrix_world.to_quaternion()
    quadro = [q @ v for v in cam.data.view_frame(scene=sc)]
    tr, br, bl, tl = quadro
    na_frente, n = {}, 0
    for i in range(12):
        for j in range(20):
            a, b = (i + 0.5) / 12, (j + 0.5) / 20
            d = (tl.lerp(tr, a)).lerp(bl.lerp(br, a), b).normalized()
            n += 1
            hit, loc, nor, _, obj, _ = sc.ray_cast(dg, origem, d)
            if hit and abs(nor.z) < 0.9 and (loc - origem).length < perto * 0.85 and not dono(obj.original):
                na_frente[obj.name] = na_frente.get(obj.name, 0) + 1
    pecas = {}
    for o in bpy.data.objects:
        if "peca" not in o or o.type == "EMPTY":
            continue
        pts = [w2c(sc, cam, o.matrix_world @ Vector(c)) for c in o.bound_box]
        if all(p.z > 0 for p in pts):
            xs, ys = [p.x * 720 for p in pts], [(1 - p.y) * 1280 for p in pts]
            # letra é medida também sozinha: barbante ou moldura em volta não dilui uma palavra tapada
            for k in [o["peca"]] + ([f'{o["peca"]} {o.name}'] if o.type == "FONT" else []):
                a = pecas.setdefault(k, [720, 1280, 0, 0])
                a[:] = [min(a[0], max(0, min(xs))), min(a[1], max(0, min(ys))), max(a[2], min(720, max(xs))), max(a[3], min(1280, max(ys)))]
    return {"rostos": rostos, "frente": max(na_frente.values(), default=0) / n,
            "pecas": [{"nome": k.split()[0], "caixa": v} for k, v in pecas.items() if v[2] > v[0] and v[3] > v[1]]}


dur = max(c.fim for c in api.cenas())
inicio = time.time()
if "--checar" in args:
    rel = []
    for i, c in enumerate(api.cenas()):
        for k, f in enumerate((0.08, 0.5, 0.92)):
            t = c.inicio + (c.fim - c.inicio) * f
            cam_ = api.montar_quadro(t).cam
            item = {"angulo": round(math.degrees(cam_.yaw), 1), "cena": i + 1, "nome": c.nome, "t": round(t, 2), "legenda": c.legenda, "png": f"c{i + 1}_{k}.png", **geometria()}
            s = bpy.context.scene.render
            s.resolution_x, s.resolution_y, s.resolution_percentage = 720, 1280, 50
            s.filepath = str(saida / item["png"])
            bpy.ops.render.render(write_still=True)
            rel.append(item)
    (saida / "geometria.json").write_text(json.dumps(rel, ensure_ascii=False))
else:
    lista = [int(x) for x in args[2:]] or range(round(dur * api.FPS))
    for n in lista:
        alvo = saida / f"{n:04d}.png"
        if alvo.exists():
            continue
        api.montar_quadro(n / api.FPS)
        tmp = saida / f"tmp_{n:04d}.png"
        bpy.context.scene.render.filepath = str(tmp)
        bpy.ops.render.render(write_still=True)
        tmp.rename(alvo)
(saida / "cenas.json").write_text(json.dumps({"duracao": dur, "cenas": [[c.nome, c.inicio, c.fim, c.transicao, c.legenda] for c in api.cenas()]}, ensure_ascii=False))
print(f"SEGUNDOS {time.time() - inicio:.1f}", flush=True)
