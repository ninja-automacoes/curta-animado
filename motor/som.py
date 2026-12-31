"""Efeitos e trilha gerados por código (nada baixado, nada com dono) e a mistura final."""
import subprocess
import wave

import numpy as np

SR = 48000


def _t(d):
    return np.arange(int(d * SR)) / SR


def _ruido(d, semente=1):
    return np.random.default_rng(semente).uniform(-1, 1, int(d * SR))


def _passa(x, corte):
    """Passa-baixa simples; `corte` pode variar no tempo."""
    a = np.broadcast_to(1 - np.exp(-2 * np.pi * np.asarray(corte) / SR), x.shape)
    y, v = np.empty_like(x), 0.0
    for i in range(len(x)):
        v += a[i] * (x[i] - v)
        y[i] = v
    return y


def _nota(f, d, queda=6.0, harm=(1, 0.4, 0.15)):
    t = _t(d)
    s = sum(h * np.sin(2 * np.pi * f * (i + 1) * t) for i, h in enumerate(harm))
    return s * np.exp(-queda * t) * np.minimum(1, t / 0.006)


def _junta(*partes):
    n = max(int(ini * SR) + len(x) for ini, x in partes)
    r = np.zeros(n)
    for ini, x in partes:
        i = int(ini * SR)
        r[i:i + len(x)] += x
    return r


def vento():
    t = _t(0.34)
    return _passa(_ruido(0.34), 300 + 5200 * np.sin(np.pi * t / 0.34) ** 2) * np.sin(np.pi * t / 0.34) ** 2 * 0.55


def pop():
    t = _t(0.13)
    return np.sin(2 * np.pi * (320 * t + 2400 * t * t)) * np.exp(-28 * t) * np.minimum(1, t / 0.004) * 0.6


def clique():
    t = _t(0.05)
    return (_ruido(0.05) * 0.25 + np.sin(2 * np.pi * 900 * t)) * np.exp(-110 * t) * 0.25


def baque():
    t = _t(0.34)
    return np.sin(2 * np.pi * (120 * t - 120 * t * t)) * np.exp(-13 * t) * 0.9 + _passa(_ruido(0.34), 700) * np.exp(-30 * t)


def carimbo():
    return _junta((0, baque()), (0, clique() * 2))


def sino():
    return _nota(1318, 0.9, 5, (1, 0.3, 0.45)) * 0.35


def moeda():
    return _junta((0, _nota(1976, 0.25, 14) * 0.3), (0.08, _nota(2637, 0.6, 7) * 0.3))


def brilho():
    return _junta(*[(i * 0.06, _nota(f, 0.4, 9) * 0.2) for i, f in enumerate((1047, 1319, 1568, 2093, 2637))])


def surpresa():
    t = _t(0.3)
    return np.sin(2 * np.pi * (260 * t + 1500 * t * t)) * np.sin(np.pi * t / 0.3) * 0.35


def erro():
    return _junta((0, _nota(220, 0.22, 7, (1, 0.6, 0.4)) * 0.4), (0.17, _nota(165, 0.42, 6, (1, 0.6, 0.4)) * 0.4))


def apito():
    t = _t(1.0)
    env = np.minimum(1, t / 0.06) * np.minimum(1, (1.0 - t) / 0.3)
    s = sum(np.sin(2 * np.pi * f * t + 2 * np.sin(2 * np.pi * 5 * t)) for f in (587, 698, 880))
    return (s / 3 + _passa(_ruido(1.0), 2500) * 0.25) * env * 0.3


def trem():
    partes = []
    for i in range(8):
        partes.append((i * 0.2, _passa(_ruido(0.12, i), 900) * np.exp(-24 * _t(0.12)) * (0.9 if i % 2 == 0 else 0.6)))
    return _junta(*partes)


def passos():
    return _junta(*[(i * 0.24, _passa(_ruido(0.09, i), 600) * np.exp(-40 * _t(0.09)) * 0.9) for i in range(5)])


def papel():
    t = _t(0.3)
    return (_ruido(0.3) - _passa(_ruido(0.3), 2000)) * np.abs(np.sin(2 * np.pi * 11 * t)) * np.exp(-9 * t) * 0.22


SONS = {f.__name__: f for f in (vento, pop, clique, baque, carimbo, sino, moeda, brilho, surpresa, erro, apito, trem, passos, papel)}


def trilha(dur, clima='leve'):
    """Cama discreta de cordas beliscadas, em laço."""
    acordes = {'leve': [(261.6, 329.6, 392.0), (220.0, 261.6, 329.6), (174.6, 220.0, 261.6), (196.0, 246.9, 293.7)],
               'misterio': [(220.0, 261.6, 329.6), (207.7, 246.9, 329.6), (174.6, 220.0, 261.6), (164.8, 207.7, 246.9)]}[clima]
    passo = 0.3 if clima == 'leve' else 0.42
    partes, i = [], 0
    ordem = (0, 1, 2, 1, 0, 2, 1, 2)
    while i * passo < dur:
        ac = acordes[(i // 8) % 4]
        partes.append((i * passo, _nota(ac[ordem[i % 8]] * 2, 0.5, 9, (1, 0.25)) * 0.5))
        if i % 4 == 0:
            partes.append((i * passo, _nota(ac[0] / 2, passo * 4, 2.2, (1, 0.3)) * 0.9))
        i += 1
    r = _junta(*partes)[:int(dur * SR)]
    n = len(r)
    fade = int(0.8 * SR)
    r[-fade:] *= np.linspace(1, 0, fade)[-min(n, fade):]
    return r


def ler(ffmpeg, arquivo):
    cru = subprocess.run([ffmpeg, '-v', 'error', '-i', str(arquivo), '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True, check=True).stdout
    return np.frombuffer(cru, dtype=np.float32).astype(np.float64)


def misturar(ffmpeg, narracao, eventos, dur, saida, clima='leve'):
    voz = ler(ffmpeg, narracao) if narracao else np.zeros(1)
    n = int(dur * SR)
    voz = np.pad(voz, (0, max(0, n - len(voz))))[:n]
    pico = np.max(np.abs(voz)) or 1.0
    mix = voz / pico * 0.8
    efeitos = np.zeros(n)
    cache = {}
    for quando, nome in eventos:
        if nome not in SONS:
            raise ValueError(f'som "{nome}" não existe. Use: {", ".join(SONS)}')
        s = cache.setdefault(nome, SONS[nome]())
        i = max(0, int(quando * SR))
        if i < n:
            efeitos[i:i + len(s)] += s[:n - i]
    mix += efeitos * 0.30
    if clima and clima != 'nenhuma':
        cama = np.pad(trilha(dur, clima), (0, n))[:n]
        # abaixa a trilha quando tem voz
        janela = int(0.12 * SR)
        nivel = np.convolve(np.abs(mix), np.ones(janela) / janela, mode='same') if n < SR * 20 else \
            np.interp(np.arange(n), np.arange(0, n, janela),
                      [np.mean(np.abs(voz[i:i + janela])) for i in range(0, n, janela)])
        ganho = np.where(nivel > 0.02, 0.07, 0.14)
        ganho = np.convolve(ganho, np.ones(2400) / 2400, mode='same')
        mix += cama * ganho
    mix = np.tanh(mix * 1.05)
    with wave.open(str(saida), 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((np.clip(mix, -1, 1) * 32767).astype('<i2').tobytes())
