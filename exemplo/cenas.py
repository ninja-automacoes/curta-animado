"""O relógio da vó: história inventada, seis cenas, cinco palcos."""
import math
from motor.api import *
from pecas import *

Celeste = Pessoa("idoso", "#f3c9a8", "#7a3b78", ("coque", "#d6d3e0"), "vestido", ("oculos", "brinco"))
Davi = Pessoa("crianca", "#ffd9b8", "#2a8f5a", ("topete", "#b5541f"), "listrada")
Iara = Pessoa("adulto", "#b97d55", "#3b6fd0", ("cacheado", "#231c28"), "avental", ("brinco",))


@cena("casa", 0.0, 2.0)
def casa(c, t, T):
    cam = camera(c, olhar=(0.0, 0.5, 1.16), distancia=4.3 - 0.35 * t, angulo=19 - 3 * t, altura=0.75, rolar=2)
    sala(hora=(7, 0 if t < 1.2 else 40))
    mesa(0.75, 0.5, 0.7, 0.5, 0.72)
    caneca(0.62, 0.45, 0.72)
    pessoa(cam, Davi, -0.42, 0.1, olhos="grande", boca="o", sob=(0.12, 0.2), olhar=(0.6, -0.8), virado=14, inclinacao=-6,
           maos=[(-1.1, 2.0), (1.5, -0.2) if t > 0.6 else (1.0, 2.0)])
    pessoa(cam, Celeste, 0.45, 0.85, olhos="feliz", boca="sorriso", virado=-18)


@cena("rua", 2.0, 3.9)
def na_rua(c, t, T):
    x = -0.45 + 0.42 * t
    cam = camera(c, olhar=(x * 0.5, 0.2, 1.3), distancia=3.9, angulo=-22 + 5 * t, altura=0.7)
    rua(placa="CONSERTOS")
    pessoa(cam, Davi, x, -0.1, olhos="aberto", boca="linha", sob=(0.0, -0.2), olhar=(1, 0), virado=18, anda=t, maos=[(-0.75, 2.55), (0.75, 2.55)])
    relogio(x + 0.02, -0.42, 0.42, 0.18, 7, 40)


@cena("oficina", 3.9, 5.8)
def oficina(c, t, T):
    # plano de detalhe: só o relógio e a mão que mexe nele, sem rosto
    camera(c, olhar=(-0.2, 0.75, 1.05), distancia=1.55 - 0.12 * t, angulo=21 - 4 * t, altura=0.25, rolar=-2)
    sala_madeira()
    relogio(-0.22, 0.75, 1.02, 0.17, 7, 40)
    x = -0.07 + 0.025 * math.sin(t * 9)
    L.curva([(0.45, 0.6, 0.78), (0.14, 0.6, 0.9), (x, 0.66, 1.0)], 0.014, L.mat(PRETO, emis=1))
    L.bola(0.034, 0.034, 0.034, L.mat(PRETO, emis=1), loc=(x, 0.66, 1.0))


@cena("noite", 5.8, 7.6)
def noite(c, t, T):
    cam = camera(c, olhar=(0.0, 0.85, 1.8), distancia=2.15 - 0.2 * t, angulo=-8 - 3 * t, altura=0.0, fstop=4.0)   # close
    predio_noite()
    pessoa(cam, Davi, 0.0, 0.85, altura=1.82, olhos="grande" if t > 0.8 else "meio", boca="linha", sob=(0.04, -0.2),
           olhar=(1 if t > 1.2 else -1, 0), virado=4, maos=[(-1.3, 1.25), (1.3, 1.25)])


@cena("corredor", 7.6, 9.4)
def espia(c, t, T):
    cam = camera(c, olhar=(0.0, 0.5, 1.15), distancia=3.3 - 0.4 * t, angulo=13, altura=0.55, rolar=-5)
    corredor(cor="#8ea6d8", noite=True, placa="SALA")
    pessoa(cam, Davi, -0.22, 0.2, olhos="grande", boca="o" if t > 0.7 else "linha", sob=(0.16, 0.25), olhar=(0.9, -0.2), virado=-6 + 26 * min(1, t),
           gota=t > 0.9, maos=[(-0.9, 1.9), (0.3, 1.2)])


@cena("segredo", 9.4, 11.4)
def segredo(c, t, T):
    cam = camera(c, olhar=(0.0, 0.5, 1.35), distancia=4.2 - 0.55 * t, angulo=-18 + 4 * t, altura=0.6, rolar=2)
    sala(cor="#a9c98a", hora=(7, 40 if t < 0.5 else 35))
    pessoa(cam, Celeste, 0.28, 0.75, olhos="feliz" if t > 0.9 else "aberto", boca="alegre" if t > 0.9 else "o", sob=(0.08, 0.0),
           olhar=(-1, 0.3), virado=-14, maos=[(-1.6, -0.2), (0.9, 2.1)])
    pessoa(cam, Davi, -0.48, 0.0, olhos="feliz" if t > 1.1 else "grande", boca="alegre" if t > 1.1 else "o", virado=20, olhar=(0.9, -0.6))
