"""Tempo por palavra: casa o roteiro com a transcrição e acha as frases-âncora."""
import difflib
import re
import unicodedata


def norma(s):
    s = unicodedata.normalize('NFKD', s.lower())
    return re.sub(r'[^a-z0-9]', '', ''.join(ch for ch in s if not unicodedata.combining(ch)))


def casar_roteiro(ouvidas, roteiro):
    """Troca as palavras ouvidas pela grafia do roteiro, mantendo o tempo do áudio."""
    certas = [p for p in roteiro.split() if norma(p)]
    a, b = [norma(p) for p in certas], [norma(o['p']) for o in ouvidas]
    tempos = [None] * len(certas)
    for bloco in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        for k in range(bloco.size):
            o = ouvidas[bloco.b + k]
            tempos[bloco.a + k] = (o['i'], o['f'])
    achadas = sum(t is not None for t in tempos)
    fim_total = ouvidas[-1]['f'] if ouvidas else 0
    i = 0
    while i < len(tempos):
        if tempos[i] is None:
            j = i
            while j < len(tempos) and tempos[j] is None:
                j += 1
            ini = tempos[i - 1][1] if i else (ouvidas[0]['i'] if ouvidas else 0)
            fim = tempos[j][0] if j < len(tempos) else fim_total
            passo = max(0.0, fim - ini) / (j - i)
            for k in range(i, j):
                tempos[k] = (ini + passo * (k - i), ini + passo * (k - i + 1))
            i = j
        i += 1
    palavras = [{'p': p, 'i': round(t[0], 3), 'f': round(t[1], 3)} for p, t in zip(certas, tempos)]
    return palavras, achadas / max(1, len(certas))


def achar(palavras, frase, desde=0.0):
    """Tempo em que `frase` começa a ser falada, a partir de `desde`. None se não achar."""
    alvo = [norma(x) for x in frase.split() if norma(x)]
    if not alvo:
        return None
    base = [norma(p['p']) for p in palavras]
    n = len(alvo)
    for i in range(len(base) - n + 1):
        if palavras[i]['i'] >= desde - 0.05 and base[i:i + n] == alvo:
            return palavras[i]['i']
    melhor, quando = 0.0, None
    junto = ' '.join(alvo)
    for i in range(len(base) - n + 1):
        if palavras[i]['i'] < desde - 0.05:
            continue
        nota = difflib.SequenceMatcher(None, junto, ' '.join(base[i:i + n])).ratio()
        if nota > melhor:
            melhor, quando = nota, palavras[i]['i']
    return quando if melhor >= 0.8 else None
