# Como planejar e montar uma cena

## O plano, antes do código

| tempo | fala | palco | quem e o gesto | câmera |
|---|---|---|---|---|
| 0,0 a 2,0 | "O relógio da vó atrasava" | sala | menino aponta, avó sorri | aproxima, girada 19° |
| 2,0 a 3,9 | "Davi levou pra consertar" | rua | anda com o relógio | do outro lado, acompanha |

Regras que fazem a cena funcionar:

1. A cena mostra a fala **no instante** em que ela é dita. O gesto muda na palavra (`boca="o" if t < 0.8 else "sorriso"`).
2. Vizinhas mudam de cor, de distância e de ângulo (`angulo` positivo numa, negativo na outra; pelo menos 8 graus de diferença).
3. Ninguém fica parado: câmera sempre anda um pouco e cada cena tem um gesto além de piscar.
4. Rosto grande: quem fala ou reage a 3 a 4,5 m. Plano aberto a mais de 5 m, no máximo um.
   A cada 6 cenas, pelo menos um **close** e um **plano de detalhe** (ver "Close e detalhe").
5. Rosto na metade de cima; a legenda fica no peito (y 901 de 1280) sozinha.
6. Objeto da história (relógio, chave, carta) grande, perto da mão e fora da faixa da legenda (y 865 a 937). O `conferir` dá erro se mais de 30% dele ficar atrás. Ele vê as peças (`pecas`, `cx`) e o que você marcar (ver "Objeto desenhado pela cena"); não vê o que é do palco.

## Esqueleto

    from motor.api import *
    from pecas import *

    Ana = Pessoa("adulto", "#b97d55", "#3b6fd0", ("cacheado", "#231c28"), "avental", ("brinco",))

    @cena("oficina", 3.9, 5.8)
    def oficina(c, t, T):          # t = segundos dentro da cena, T = no vídeo
        cam = camera(c, olhar=(0.0, 0.6, 1.3), distancia=4.0 - 0.3 * t, angulo=21, altura=1.0, rolar=-2)
        sala_madeira()
        pessoa(cam, Ana, 0.3, 1.2, boca="sorriso", virado=-16)

Medidas em metros: x para a direita, y para o fundo, z para cima. Gente entre y = -0.5 e y = 1.5.

## Câmera

`olhar` é o ponto que cai no meio da tela (z 1,15 a 1,4 para gente em pé). `distancia` menor aproxima. `angulo` gira em volta (-25 a 25). `altura` é quanto a câmera fica acima do ponto (0 de frente, 1 olhando de cima). `rolar` inclina a tela. Faça qualquer um depender de `t` para ter movimento.

## Close e detalhe

Close: um rosto toma a tela. `camera(c, olhar=(x, y, altura_do_rosto), distancia=1.9, altura=0.1, ...)` com a mesma `altura` de `pessoa` (adulto 1,75, idoso 1,66, criança 1,2).

Detalhe: só o objeto da história, grande, sem rosto no quadro (uma mão pode entrar). `camera(c, olhar=(x, y, z_do_objeto), distancia=1.5, ...)` e deixe as pessoas de fora dessa cena.

O `conferir` avisa quando falta um dos dois ou quando duas vizinhas têm quase o mesmo ângulo.

## Objeto desenhado pela cena

Se você desenhar o objeto com `L.placa`, `L.curva`, `L.texto` e afins (etiqueta, carta, selo, cartaz), ponha o desenho numa função com `@importante`. Sem isso o `conferir` não sabe que ele existe.

    @importante
    def etiqueta(pessoa_):                    # o nome da função sai na mensagem de erro
        L.ret(0.3, 0.14, L.mat("#fff6d8", emis=0.96), pai=pessoa_, loc=(0, -0.2, -0.45), linha=0.01)
        L.texto("ENCOMENDA", 0.05, L.mat("#15111f", emis=1), pessoa_, (0, -0.22, -0.45), maxw=0.26)

    etiqueta(pessoa(cam, Ana, 0.0, 0.0))      # `pessoa` devolve o boneco; a origem é o meio do rosto

Uma função por objeto: se ela desenhar coisas espalhadas, a medida junta tudo numa caixa só e o erro pode escapar.

## Palcos

Todos aceitam cor e `itens=(...)` para tirar objetos.

| palco | parâmetros | itens |
|---|---|---|
| `escritorio` | cor, chao (3 cores), movel | janela mural estante mesas planta relogio |
| `corredor` | cor, porta_cor, placa, noite | portas quadros planta placa |
| `sala` | cor, noite, hora=(h, min) | janela quadro estante planta relogio |
| `sala_madeira` | cor | prateleiras relogios bancada luminaria janela |
| `rua` | ceu, casas (4 cores), placa | casas arvore poste nuvens |
| `predio_noite` | cor, janelas, acesa, ceu | a pessoa vai em x=0, y=0.85, altura=1.82 |

## Peças soltas (`pecas`)

`mesa cadeira monitor caneca papeis caixas luminaria porta poste arvore janela quadro mural relogio estante planta parede piso forro texto` e `cx(x, y, z, largura, fundo, alto, cor)` para qualquer outra coisa. Objeto na mão é uma peça posta na frente do peito (y um pouco menor que o da pessoa). Peça nova: junte `cx`, `L.bola`, `L.cil`, `L.curva` com contorno (`linha=0.014`).

## Personagens

`Pessoa(idade, pele, camisa, cabelo=(corte, cor), roupa, acessorios)`

- idade: `crianca` `adulto` `idoso`
- corte: `curto franja coque cacheado rabo longo topete tufos careca`
- roupa: `camiseta camisa gravata jaleco avental moletom listrada vestido`
- acessórios: `oculos bone fones laco brinco cachecol cracha`

Dê a cada um silhueta e cor diferentes. Crie os seus; não copie personagem de ninguém.

`pessoa(cam, quem, x, y, ...)`: `olhos` aberto grande ponto feliz meio fechado; `boca` linha triste sorriso cinico o dentes riso alegre gargalhada; `sob=(altura, inclinação)` (+ preocupado, - bravo); `olhar=(x, y)`; `virado` graus; `inclinacao`; `maos=[(x, y), (x, y)]` em cabeças a partir do rosto, y para baixo (`(1.5, -0.2)` aponta, `(1.2, 0.2)` acena); `anda=t` passos; `gota=True` suor; `altura` do rosto em metros.

## Depois do conferir

Erro "rosto tapado": suba a pessoa, mude `angulo` ou tire a peça. "Tapa a câmera": a peça está perto demais da lente. "Legenda no rosto": aproxime o `olhar` do chão ou afaste a câmera. "Lisa": use um palco ou ligue mais itens.
