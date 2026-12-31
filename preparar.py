#!/usr/bin/env python3
"""Instala o que o motor precisa numa pasta própria (~/.curta-animado). Roda uma vez, no Mac ou no Windows."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

CASA = Path(os.environ.get('CURTA_CASA', Path.home() / '.curta-animado-3d'))
VENV = CASA / 'venv'
PY = VENV / ('Scripts/python.exe' if os.name == 'nt' else 'bin/python')
PACOTES = ['numpy', 'pillow', 'imageio-ffmpeg', 'faster-whisper', 'av==16.1.0']   # av 19 quebra o faster-whisper
BOM = ((3, 10), (3, 13))


def versao(cmd):
    try:
        s = subprocess.run(cmd + ['-c', 'import sys;print(sys.version_info[0], sys.version_info[1])'],
                           capture_output=True, text=True, timeout=30)
        return tuple(int(x) for x in s.stdout.split()) if s.returncode == 0 else None
    except Exception:
        return None


def achar_python():
    cands = [[sys.executable]]
    if os.name == 'nt':
        cands += [['py', f'-3.{m}'] for m in (12, 13, 11, 10)]
    cands += [[n] for n in ('python3.12', 'python3.13', 'python3.11', 'python3.10', 'python3', 'python')]
    for c in cands:
        v = versao(c)
        if v and BOM[0] <= v <= BOM[1]:
            return c
    return None


def pronto():
    return PY.exists() and subprocess.run([str(PY), '-c', 'import PIL, numpy, imageio_ffmpeg, faster_whisper'],
                                          capture_output=True).returncode == 0


def achar_blender():
    candidatos = []
    if os.name == "nt":
        candidatos += [r"C:\Program Files\Blender Foundation\Blender\blender.exe",
                       r"C:\Program Files\Blender Foundation\Blender 4.0\blender.exe"]
    elif sys.platform == "darwin":
        candidatos += ["/Applications/Blender.app/Contents/MacOS/Blender",
                       "/opt/homebrew/bin/blender", "/usr/local/bin/blender"]
    else:
        candidatos += ["/usr/bin/blender", "/usr/local/bin/blender"]
    achado = shutil.which("blender")
    if achado:
        candidatos.insert(0, achado)
    for p in candidatos:
        if Path(p).exists():
            return str(p)
    return None


def entrar():
    """roda o resto dentro do ambiente preparado."""
    if Path(sys.prefix).resolve() == VENV.resolve():
        return
    if not pronto() and main():
        sys.exit(1)
    os.execv(str(PY), [str(PY)] + sys.argv)


def main():
    if not achar_blender():
        print('Falta o Blender (grátis): baixe em https://www.blender.org/download/ , instale e rode de novo.')
        return 1
    print('Blender encontrado:', achar_blender())
    if pronto():
        print('tudo pronto:', PY)
        return 0
    CASA.mkdir(parents=True, exist_ok=True)
    py, uv = achar_python(), shutil.which('uv')
    if not PY.exists():
        if py:
            subprocess.run(py + ['-m', 'venv', str(VENV)], check=True)
        elif uv:
            subprocess.run([uv, 'venv', '--python', '3.12', '--seed', str(VENV)], check=True)
        else:
            print('Falta o Python 3.12. Baixe em https://www.python.org/downloads/release/python-31210/ '
                  '(no Windows marque "Add python.exe to PATH") e rode de novo.')
            return 1
    print('instalando (só na primeira vez, alguns minutos)...', flush=True)
    subprocess.run([str(PY), '-m', 'pip', 'install', '--quiet', '--upgrade', 'pip'], check=False)
    subprocess.run([str(PY), '-m', 'pip', 'install', '--quiet'] + PACOTES, check=True)
    if not pronto():
        print('instalou mas não carregou. No Windows, instale o "Microsoft Visual C++ Redistributable" (x64); '
              'no Linux, o pacote libegl1.')
        return 1
    print('tudo pronto:', PY)
    return 0


if __name__ == '__main__':
    sys.exit(main())
