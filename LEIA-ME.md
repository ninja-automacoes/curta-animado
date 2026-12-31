# curta-animado

Curtas verticais desenhados por código no Blender, sem gerador de imagem ou vídeo e sem API paga. Copie esta pasta para as skills do seu agente e peça um curta.

## Som: de onde vem

`motor/som.py` gera por fórmula os efeitos (vento, pop, clique, brilho, sino) e a trilha, na hora do render. Nada é baixado nem gravado de terceiros; pode repassar. O exemplo não tem voz: a narração é de quem faz o vídeo. A fonte da legenda é a do sistema de quem renderiza e não vai no pacote.

## Exemplo

`exemplo/` é uma história inventada ("o relógio da vó"), seis cenas, 11,4 s. `palavras.json` foi marcado à mão, já que não há áudio.

## Testes

    python3 -m pytest -p no:cacheprovider testes

Precisa do Blender e de ter rodado `preparar`. `testes/ruim_cenas.py` é um exemplo ruim de propósito: o `conferir` tem que reprová-lo.
