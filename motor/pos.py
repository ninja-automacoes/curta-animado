"""Acabamento de cada quadro (brilho, vinheta, cor, halos) e legenda por palavras. Tela 720x1280."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

FONTES = ["/System/Library/Fonts/Supplemental/Arial Black.ttf", "C:/Windows/Fonts/ariblk.ttf",
          "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
LEGENDA_Y = 901                     # centro da legenda
_vin = {}


def fonte(tam):
    for f in FONTES:
        if os.path.exists(f):
            return ImageFont.truetype(f, tam)
    return ImageFont.load_default(tam)


def grupos(palavras, maximo=3, letras=18):
    """junta as palavras em legendas curtas; quebra na pontuação e na pausa."""
    out, atual = [], []
    for p in palavras:
        if atual and (len(atual) >= maximo or len(" ".join(x["p"] for x in atual + [p])) > letras
                      or atual[-1]["p"][-1:] in ".!?:," or p["i"] - atual[-1]["f"] > 0.35):
            out.append(atual)
            atual = []
        atual.append(p)
    if atual:
        out.append(atual)
    res = [[g[0]["i"], g[-1]["f"] + 0.25, " ".join(x["p"] for x in g)] for g in out]
    for a, b in zip(res, res[1:]):
        a[1] = min(a[1], b[0])
    return res


def legenda_em(gs, t):
    for i, f, s in gs:
        if i <= t < f:
            return s, 1 + 0.12 * max(0, 1 - (t - i) / 0.12)
    return "", 1.0


def acaba(img, palavra="", pop=1.0, halos=()):
    img = img.convert("RGB")
    k = img.width / 720
    a = np.asarray(img, np.float32) / 255
    b = np.asarray(img.resize((180, 320)), np.float32) / 255
    b = np.clip((b - 0.78) / 0.22, 0, 1) * b
    b = Image.fromarray((b * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6)).resize(img.size, Image.BILINEAR)
    a = 1 - (1 - a) * (1 - np.asarray(b, np.float32) / 255 * 0.28)
    if a.shape[:2] not in _vin:
        h, w = a.shape[:2]
        y, x = np.mgrid[0:h, 0:w]
        r = np.sqrt(((x - w / 2) / (w * 0.75)) ** 2 + ((y - h / 2) / (h * 0.66)) ** 2)
        _vin[a.shape[:2]] = (1 - 0.34 * np.clip((r - 0.5) / 0.6, 0, 1) ** 1.5)[..., None].astype(np.float32)
    for x, y, raio, cor, forca in halos:
        yy, xx = np.ogrid[0:a.shape[0], 0:a.shape[1]]
        g = np.exp(-(((xx - x * k) ** 2 + (yy - y * k) ** 2) / (raio * k) ** 2))[..., None].astype(np.float32) * forca
        a = 1 - (1 - a) * (1 - g * np.array(cor, np.float32) / 255)
    a = a * _vin[a.shape[:2]]
    lum = a @ np.array([0.299, 0.587, 0.114], np.float32)
    a = np.clip(lum[..., None] + (a - lum[..., None]) * 1.08, 0, 1)
    out = Image.fromarray((a * 255 + 0.5).astype(np.uint8))
    if palavra:
        d = ImageDraw.Draw(out)
        tam = round(45 * pop * k)
        while d.textlength(palavra, font=fonte(tam)) > 640 * k:
            tam -= 2
        d.text((360 * k, LEGENDA_Y * k), palavra, font=fonte(tam), anchor="mm", fill="white", stroke_width=round(5 * k), stroke_fill="#0d0a14")
    return out


def legendas_de(dados, cenas):
    """palavras.json manda; sem ele, a legenda escrita em cada cena."""
    if dados:
        return grupos(dados["palavras"])
    return [[i, f, leg] for _, i, f, _, leg in cenas if leg]
