---
name: curta-animado
description: Transforma uma narração num curta animado vertical (MP4 1080x1920, 30 fps) desenhado por código no Blender, com palcos prontos, personagens originais, câmera, legenda por palavras e efeitos sonoros. Use quando pedirem um curta, Short ou Reel animado, "anima essa narração", ou ideias e roteiro pra um curta assim.
---

# Curta animado

Você faz o trabalho técnico para uma pessoa leiga, em português simples. `SKILL` é a pasta deste arquivo. `PROJETO` é uma pasta nova por vídeo; nunca grave dentro de `SKILL`.

## 0. Preparar

Precisa de Python 3.10 a 3.13 e do Blender (grátis, blender.org). Rode `python3 SKILL/curta.py preparar`. Ele acha o Blender e instala o resto em `~/.curta-animado-3d`. Se faltar algo, diga à pessoa o que baixar e pare.

## 1. Áudio ou ideia

Pergunte: "Você já tem o áudio da narração, ou quer ajuda com ideia e roteiro?" Sem áudio, siga `referencias/roteiro.md`: **primeiro pergunte a duração**, só depois mande as 10 ideias, faça o roteiro, peça a aprovação, e a pessoa grava. Não invente fato, depoimento nem resultado.

Número com unidade de tempo é duração: "20 a 30 segundos" responde quanto o vídeo dura, não escolhe a ideia 20 nem a 8. Ideia escolhida é um número solto de 1 a 10 ou o assunto dela; na dúvida, pergunte.

## 2. Tempo de cada palavra

Ponha o áudio em `PROJETO/narracao.<ext>` e a fala em `PROJETO/roteiro.txt`:

    python3 SKILL/curta.py transcrever PROJETO/narracao.m4a --roteiro PROJETO/roteiro.txt

Sai `palavras.json` com o tempo medido de cada palavra (na primeira vez baixa o modelo, uns 500 MB). Se "casadas com o roteiro" ficar abaixo de 90%, o áudio e o texto diferem: confira. A legenda sai desse arquivo.

## 3. Plano de cenas

Antes de código, leia `referencias/cenas.md` e escreva uma linha por cena: tempo, fala, palco, quem aparece, o gesto na palavra, a câmera. Uma cena a cada 1,5 a 2,5 s, cortando nas pausas do `palavras.json`. Mostre o plano à pessoa e siga direto para a montagem, sem pedir ok; se ela pedir mudança, mude.

## 4. Montar

Escreva `PROJETO/cenas.py` partindo de `SKILL/exemplo/cenas.py`. Use os palcos e as peças; desenhe peça nova só se a fala pedir um objeto que não existe, e marque-a com `@importante`.

## 5. Conferir e olhar

    python3 SKILL/curta.py conferir PROJETO/cenas.py
    python3 SKILL/curta.py quadros PROJETO/cenas.py --t 1.2 3.5

`conferir` dá ERRO para rosto tapado, objeto tapando a câmera, legenda no rosto, objeto da história atrás da legenda e cena quase toda lisa; dá aviso quando falta close ou plano de detalhe, ou quando cenas vizinhas repetem o ângulo. Zere os erros, resolva os avisos e então **abra `folha.jpg` e pelo menos um quadro por cena em tamanho cheio**: o programa não vê história, gesto, objeto cortado pela borda nem sobreposição feia. Faça sempre uma segunda volta: o primeiro resultado costuma ter gente pequena, pose dura e canto vazio.

## 6. Renderizar

    python3 SKILL/curta.py render PROJETO/cenas.py -o PROJETO/video.mp4

Se interromper, rode de novo: continua dos quadros prontos. **Mudou `cenas.py`, apague `PROJETO/quadros`.** Assista o resultado inteiro antes de entregar.

## Limites honestos

- É desenho 3D simples: braços e pernas são traços, mãos são bolinhas, não há dedos, sincronia labial nem gente de costas ou de perfil (dá pra virar uns 30 graus).
- O acabamento de luz, textura e atuação fica abaixo de um curta feito plano a plano por um animador. Os palcos são poucos; lugar novo pede código.
- Os cortes são secos; não há fusão nem desfoque de movimento.
- Os efeitos sonoros são gerados pelo próprio código. Não há voz pronta: a narração é da pessoa.
- Tempo medido: 19 min do áudio ao MP4 para um vídeo de 23 s, num Mac com placa (cerca de 1,2 s por quadro no render). Sem placa de vídeo demora muito mais. Windows e Linux não foram testados.
