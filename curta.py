#!/usr/bin/env python3
"""preparar | transcrever AUDIO | conferir cenas.py | quadros cenas.py --t 1 2 | render cenas.py -o video.mp4"""
import argparse
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

sys.dont_write_bytecode = True
os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import preparar

LISO_MAX = 0.80        # fração de blocos sem nenhum detalhe
FRENTE_MAX = 0.35      # fração da tela tomada por um objeto na frente das pessoas
ROSTO_MAX = 0.25       # fração do rosto que pode ficar tapada
PECA_MAX = 0.30        # fração de um objeto da história que pode ficar atrás da legenda
CLOSE_MIN = 216        # largura do rosto (tela de 720) a partir da qual o plano é close
DETALHE_MIN = 0.08     # fração da tela que um objeto toma num plano de detalhe, sem rosto
ANGULO_MIN = 8         # graus de diferença entre o ângulo de cenas vizinhas


def blender(*args):
    b = preparar.achar_blender()
    if not b:
        raise SystemExit("Não achei o Blender. Rode: python3 curta.py preparar")
    r = subprocess.run([b, "-b", "-P", str(AQUI / "render.py"), "--", *map(str, args)], capture_output=True, text=True)
    if r.returncode or "Traceback" in r.stderr + r.stdout:
        raise SystemExit((r.stdout + r.stderr)[-3000:])
    return r.stdout


def ffmpeg():
    import imageio_ffmpeg
    return shutil.which("ffmpeg") or imageio_ffmpeg.get_ffmpeg_exe()


def palavras_de(pasta):
    p = pasta / "palavras.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def liso(img):
    """fração de blocos 24x24 (em 360x640) sem textura, linha nem objeto."""
    import numpy as np
    a = np.asarray(img.convert("RGB").resize((360, 640)), np.float32)[:624, :]
    b = a.reshape(26, 24, 15, 24, 3).std(axis=(1, 3)).max(axis=-1)
    return float((b < 4.0).mean())


def na_tela(rosto):
    x0, y0, x1, y1 = rosto["caixa"]
    return 0 <= (x0 + x1) / 2 <= 720 and 0 <= (y0 + y1) / 2 <= 1280


def eh_close(item):
    return any(na_tela(r) and r["caixa"][2] - r["caixa"][0] >= CLOSE_MIN for r in item.get("rostos", []))


def eh_detalhe(item):
    grande = any((p["caixa"][2] - p["caixa"][0]) * (p["caixa"][3] - p["caixa"][1]) >= DETALHE_MIN * 720 * 1280 for p in item.get("pecas", []))
    return grande and not any(na_tela(r) for r in item.get("rostos", []))


def variedade(rel):
    """avisos de enquadramento: falta close, falta detalhe, vizinhas no mesmo ângulo."""
    cenas = {}
    for it in rel:
        cenas.setdefault(it["cena"], []).append(it)
    pede = max(1, len(cenas) // 6)
    out = []
    for nome, teste in (("close", eh_close), ("plano de detalhe", eh_detalhe)):
        tem = sum(any(map(teste, its)) for its in cenas.values())
        if tem < pede:
            out.append(f"falta {nome}: há {tem}, peça pelo menos {pede} (um a cada 6 cenas)")
    meio = [(n, its[len(its) // 2]["angulo"]) for n, its in sorted(cenas.items())]
    for (a, x), (b, y) in zip(meio, meio[1:]):
        if abs(x - y) < ANGULO_MIN:
            out.append(f"cenas {a} e {b} quase no mesmo ângulo ({x:g} e {y:g} graus): varie")
    return out


def problemas(item, img, tem_legenda):
    """lista de (gravidade, mensagem) de um instante conferido."""
    out = []
    leg = (100, 865, 620, 937)
    for r in item.get("rostos", []):
        x0, y0, x1, y1 = r["caixa"]
        if r["tapado"] > ROSTO_MAX:
            out.append(("ERRO", f"rosto tapado ({r['tapado']:.0%}) por objeto na frente"))
        if tem_legenda and x0 < leg[2] and x1 > leg[0] and y0 < leg[3] and y1 > leg[1]:
            out.append(("ERRO", "a legenda cai no rosto"))
        if y1 < 0 or y0 > 1280:
            out.append(("aviso", "um rosto está fora da tela"))
    for p in item.get("pecas", []) if tem_legenda else []:
        x0, y0, x1, y1 = p["caixa"]
        atras = max(0, min(x1, leg[2]) - max(x0, leg[0])) * max(0, min(y1, leg[3]) - max(y0, leg[1])) / ((x1 - x0) * (y1 - y0))
        if atras > PECA_MAX:
            out.append(("ERRO", f"objeto importante atrás da legenda: {p['nome']} ({atras:.0%} dele): suba ou afaste da faixa"))
    com_rosto = any(na_tela(r) for r in item.get("rostos", []))
    if com_rosto and item.get("frente", 0) > FRENTE_MAX:      # sem rosto é plano de detalhe: o objeto enche a tela
        out.append(("ERRO", f"um objeto tapa a câmera ({item['frente']:.0%} da tela)"))
    if img is not None and liso(img) > LISO_MAX:
        out.append(("ERRO", f"cena quase toda lisa ({liso(img):.0%}): use um palco ou mais objetos"))
    if not com_rosto and not eh_detalhe(item):
        out.append(("aviso", "nenhum rosto na tela"))
    return out


def conferir(cenas):
    from PIL import Image, ImageDraw
    from motor import pos
    pasta = cenas.parent
    tmp = pasta / "conferencia"
    shutil.rmtree(tmp, ignore_errors=True)
    blender(cenas, tmp, "--checar")
    rel = json.loads((tmp / "geometria.json").read_text(encoding="utf-8"))
    dados = json.loads((tmp / "cenas.json").read_text(encoding="utf-8"))
    gs = pos.legendas_de(palavras_de(pasta), dados["cenas"])
    ncenas = len(dados["cenas"])
    folha = Image.new("RGB", (270 * ncenas, 1440), "black")
    achados = {}
    for i, it in enumerate(rel):
        img = Image.open(tmp / it["png"]).convert("RGB")
        ini, fim = dados["cenas"][it["cena"] - 1][1:3]
        tem = any(a < fim and b > ini for a, b, _ in gs)
        for g, m in problemas(it, img, tem):
            achados.setdefault((g, it["cena"], m.split(" (")[0]), m)
        texto = pos.legenda_em(gs, it["t"])[0] or next((s for a, b, s in gs if a < fim and b > ini), "")
        pronto = pos.acaba(img, texto).resize((270, 480))
        ImageDraw.Draw(pronto).text((6, 4), f"cena {it['cena']}  {it['t']}s", fill="white", stroke_width=2, stroke_fill="black", font=pos.fonte(15))
        folha.paste(pronto, (270 * (it["cena"] - 1), 480 * (i % 3)))
    folha.save(pasta / "folha.jpg", quality=90)
    for (g, n, _), m in sorted(achados.items(), key=lambda x: x[0][1]):
        print(f"  {g:5} cena {n}: {m}")
    gerais = variedade(rel)
    for m in gerais:
        print(f"  aviso {m}")
    erros = sum(k[0] == "ERRO" for k in achados)
    print(f"{ncenas} cenas, {dados['duracao']:.1f}s. Folha: {pasta / 'folha.jpg'}\n{erros} erro(s), {len(achados) - erros + len(gerais)} aviso(s).")
    return 1 if erros else 0


def quadros(cenas, tempos):
    from PIL import Image
    from motor import pos
    tmp = cenas.parent / "amostras"
    shutil.rmtree(tmp, ignore_errors=True)
    ns = [round(float(t) * 30) for t in tempos]
    blender(cenas, tmp, *ns)
    dados = json.loads((tmp / "cenas.json").read_text(encoding="utf-8"))
    gs = pos.legendas_de(palavras_de(cenas.parent), dados["cenas"])
    for n in ns:
        destino = cenas.parent / f"quadro_{n / 30:05.2f}.png"
        pos.acaba(Image.open(tmp / f"{n:04d}.png"), *pos.legenda_em(gs, n / 30)).save(destino)
        print(destino)
    return 0


def render(cenas, saida):
    """crus em quadros/ (retoma de onde parou; apague a pasta se mudar as cenas), acabados em prontos/."""
    from PIL import Image
    from motor import pos, som
    pasta = cenas.parent
    crus, prontos = pasta / "quadros", pasta / "prontos"
    print(blender(cenas, crus).strip().splitlines()[-2:])
    dados = json.loads((crus / "cenas.json").read_text(encoding="utf-8"))
    gs = pos.legendas_de(palavras_de(pasta), dados["cenas"])
    total = round(dados["duracao"] * 30)
    prontos.mkdir(exist_ok=True)
    for n in range(total):
        pos.acaba(Image.open(crus / f"{n:04d}.png"), *pos.legenda_em(gs, n / 30)).save(prontos / f"{n:04d}.png", compress_level=1)
    narr = next((p for p in sorted(pasta.glob("narracao.*"))), None)
    eventos = []
    for i, (nome, ini, fim, trans, leg) in enumerate(dados["cenas"]):
        if i:
            eventos.append((max(0, ini - 0.08), "vento"))
        eventos.append((ini + 0.35, ("pop", "clique", "brilho", "sino")[i % 4]))
    wav = pasta / "mistura.wav"
    som.misturar(ffmpeg(), str(narr) if narr else None, eventos, dados["duracao"], str(wav))
    subprocess.run([ffmpeg(), "-v", "error", "-y", "-framerate", "30", "-i", str(prontos / "%04d.png"), "-i", str(wav),
                    "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-t", str(dados["duracao"]), str(saida)], check=True)
    print(saida)
    return 0


def transcrever(audio, roteiro):
    from faster_whisper import WhisperModel
    from motor import alinhar
    modelo = WhisperModel("small", device="cpu", compute_type="int8")
    seg, info = modelo.transcribe(str(audio), language="pt", word_timestamps=True)
    ouvidas = [{"p": w.word.strip(), "i": round(w.start, 3), "f": round(w.end, 3)} for s in seg for w in s.words]
    if not ouvidas:
        raise SystemExit("Não ouvi fala nesse áudio.")
    palavras, taxa = ouvidas, 1.0
    if roteiro:
        palavras, taxa = alinhar.casar_roteiro(ouvidas, Path(roteiro).read_text(encoding="utf-8"))
    saida = audio.parent / "palavras.json"
    saida.write_text(json.dumps({"duracao": round(info.duration, 3), "audio": audio.name, "palavras": palavras}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{saida}: {len(palavras)} palavras, {taxa:.0%} casadas com o roteiro")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("comando", choices=["preparar", "transcrever", "conferir", "quadros", "render"])
    p.add_argument("arquivo", nargs="?")
    p.add_argument("--roteiro")
    p.add_argument("--t", nargs="*", default=["1"])
    p.add_argument("-o", "--saida")
    a = p.parse_args(argv)
    if a.comando == "preparar":
        return preparar.main()
    if not a.arquivo:
        p.error("falta o arquivo")
    preparar.entrar()
    arq = Path(a.arquivo).resolve()
    if a.comando == "transcrever":
        return transcrever(arq, a.roteiro)
    if a.comando == "conferir":
        return conferir(arq)
    if a.comando == "quadros":
        return quadros(arq, a.t)
    return render(arq, Path(a.saida).resolve() if a.saida else arq.parent / "video.mp4")


if __name__ == "__main__":
    sys.exit(main())
