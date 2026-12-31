"""Exemplo original: uma caneca de oficina tenta virar foguete."""
import math
from motor.api import *
from motor.blender.boneco import andar

Lia = Pessoa("jovem", camisa="#d95c4a")
Teo = Pessoa("adulto", camisa="#3978b8")


def sala(c, cor="#d9b38c"):
    cam = c.cam
    L.caixa(12, 8, .12, L.mat("#6c88a8"), loc=(0, 2, -.08), linha=.02)
    L.caixa(12, .12, 5, L.mat(cor), loc=(0, 5.6, 2.4), linha=.02)
    L.caixa(7, .12, 2.4, L.mat("#f4dfb2"), loc=(0, 5.5, 3.3), linha=.02)
    L.caixa(.12, 1.2, 2.3, L.mat("#8c5b3a"), loc=(-4.1, 5.35, 1.2), linha=.02)
    L.caixa(3.8, 1.4, .15, L.mat("#b86f43"), loc=(0, 1.1, 1.5), linha=.02)
    luz_suave("#ffe0b0", .8, (25, -20, 10))


@cena("oficina", 0, 2.1, "zoom", "Uma caneca também pode voar")
def oficina(c, t, T):
    c.cam = camera(c, (0, 0, 3.0), pitch=17, foco=5.0, zoom=1.0 + .08 * t)
    sala(c, "#d8ae93")
    boneco_3d(c.cam, Lia, 240, 690, 4.2, R=145,
              expressao={"olhos": "grande" if t < 1.0 else "aberto", "boca": "o" if t < .45 else "sorriso"},
              virado=-8, maos=[(-130, 560), (120, 540)], corpo=1.55)
    boneco_3d(c.cam, Teo, 505, 710, 5.0, R=120,
              expressao={"olhos": "feliz", "boca": "sorriso"}, virado=20, corpo=1.7)
    L.bola(105, 105, 125, L.pintado("#f3f2e7"), loc=(0, -1.1, 2.25), linha=.025)
    L.cil(75, 70, L.mat("#e65b4f"), loc=(0, -1.1, 2.37), linha=.02)


@cena("botao", 2.1, 4.1, "corte", "Aperte o botão")
def botao(c, t, T):
    c.cam = camera(c, (0, 0, 2.5), pitch=26, foco=3.8, zoom=1.15)
    sala(c, "#a9c7dd")
    boneco_3d(c.cam, Lia, 245, 700, 3.9, R=155,
              expressao={"olhos": "aberto", "boca": "riso"}, virado=-10,
              maos=[(80, 570), (160, 610)], corpo=1.5)
    p = c.cam.P(360, 690, 3.3)
    L.caixa(1.5, .8, .25, L.mat("#4d557e"), loc=(p.x, p.y, .55), linha=.02)
    L.bola(.28, .28, .23, L.mat("#ff6b5e", emis=.2), loc=(p.x, p.y - .12, .82), linha=.018)
    L.texto("DECOLAR", .22, L.mat("#fff1c1", emis=1), loc=(p.x, p.y - .18, .58), rot=(math.pi / 2, 0, 0))


@cena("voo", 4.1, 6.2, "chicote", "E a pequena nave subiu")
def voo(c, t, T):
    c.cam = camera(c, (0, 0, 3.1), pitch=10, foco=6.0, zoom=1.0)
    L.caixa(12, 8, .12, L.mat("#77b3d7"), loc=(0, 2, -.08), linha=.02)
    luz_suave("#fff6d0", 1.0, (-20, -30, 30))
    for x, z, s in [(-2.6, 3.7, 1), (2.8, 4.2, 1.3), (0, 5.1, .8)]:
        L.bola(.55 * s, .22 * s, .22 * s, L.mat("#ffffff", emis=.2), loc=(x, 2.0, z), linha=.01)
    y = 980 - 230 * min(1, t / 1.6)
    boneco_3d(c.cam, Lia, 360, y, 4.5, R=135,
              expressao={"olhos": "grande", "boca": "riso"}, virado=0,
              maos=[(-150, 590), (150, 590)], corpo=1.45, inclinacao=-8)
    L.cil(.44, .8, L.mat("#e65b4f"), loc=(0, 1.3, 1.9 + t * .65), linha=.025)


@cena("pouso", 6.2, 8.4, "zoom", "Toda invenção começa pequena")
def pouso(c, t, T):
    c.cam = camera(c, (0, 0, 3.0), pitch=18, foco=5.0, zoom=1.0)
    sala(c, "#b7d89d")
    fase = t * 1.7
    pes, salto, _ = andar(fase, 125, 760, 70)
    boneco_3d(c.cam, Lia, 260 + 80 * min(1, t), 760 + salto, 4.4, R=140,
              expressao={"olhos": "feliz", "boca": "sorriso"}, virado=3,
              pes=pes, corpo=1.5)
    boneco_3d(c.cam, Teo, 520, 770, 5.2, R=120,
              expressao={"olhos": "feliz", "boca": "riso"}, virado=12, corpo=1.7)
    L.bola(.35, .35, .3, L.mat("#e65b4f"), loc=(.8, -.8, .95), linha=.018)
    texto_mundo(c.cam, "IDEIAS PEQUENAS, VOO GRANDE", 360, 350, 4.8, 30, "#fff3c5")
