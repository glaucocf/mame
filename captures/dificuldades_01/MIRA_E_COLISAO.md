# Escolha do alvo e prioridade de impacto em 1943 e Kai

Análise das ROMs híbridas inglesas `1943h10000` e `1943h11111`. As duas usam a
mesma regra de mira dirigida e a mesma ordem nas rotinas de colisão examinadas.
Os endereços e dados de memória abaixo estão em hexadecimal. Quadros, distâncias
e HP estão em decimal.

## Mira dirigida

| Situação no momento de calcular a direção | Alvo escolhido |
|---|---|
| Somente um jogador com estado diferente de zero | O jogador ativo |
| Ambos ativos e diferença vertical de 32 pixels ou mais | O avião mais acima na tela |
| Ambos ativos e diferença vertical de 0 a 31 pixels | 1P quando `E148 = 00`, 2P quando `E148 = FF` |

A rotina comum começa em `051B` no 1943 e `047B` no Kai. Ela consulta
`F208` e `F288`, depois subtrai `F283` de `F203`. A coordenada bruta do
campo `+03` cresce em direção ao topo na orientação vertical usada no jogo.
O teste `CP 20` inclui a distância exata de 32 no ramo que escolhe o mais
adiantado. A separação horizontal e a distância até o atirador não entram
nessa escolha. Só depois, em `054C` ou `04AC`, o jogo usa os dois eixos do
alvo selecionado para calcular a direção a partir do inimigo.

O seletor `E148` é global. A inicialização em `0F4F` ou `0EAF` grava zero.
O contador de oito bits `E001` é incrementado em `008C–008F`. Quando o
processamento dos atores encontra esse contador em zero, complementa `E148`
em `1AAF–1AB9` ou `1A4B–1A55`. Por isso vários inimigos podem mirar no mesmo
jogador durante uma janela. A alternância não ocorre a cada disparo. Na
amostra cooperativa da dificuldade 1, as duas ROMs mostraram as mesmas trocas.

| Quadro de RAM | E001 | E148 | Alvo se a diferença vertical for menor que 32 |
|---:|---|---|---|
| 1.282 | 00 | 00 | 1P |
| 1.538 | 00 | FF | 2P |
| 1.794 | 00 | 00 | 1P |
| 2.050 | 00 | FF | 2P |

O intervalo observado foi de 256 quadros. Para reproduzir a regra, conservar
o contador e suas reinicializações. Um relógio iniciado no primeiro disparo
poderia mudar o jogador selecionado. No banco 4, `9387/9445` chamam a mira
imediatamente antes de criar o projétil. A sequência em leque `B131/B1EF`
também parte dessa mira. Trajetórias fixas e rotinas que não chamam esse
seletor precisam ser tratadas separadamente.

## Dois tiros contra o mesmo alvo

Os registros de tiro têm 32 bytes. O banco 1 seleciona o bloco pelo campo
`+05` do avião e copia esse identificador para o campo `+09` do tiro.

| Jogador | Início dos nove registros, com passo hexadecimal 20 | Dono em +09 |
|---|---|---|
| 1P | F380 até F480 | 00 |
| 2P | F4A0 até F5A0 | 01 |

No ramo comum, cada jogador precisa estar em estado `02` para participar da
varredura. Com ambos nesse estado, a busca começa em `F380` com 18 registros
e avança por endereço. Só tiros em estado `02` que passam nos testes dos
dois eixos podem atingir o alvo. O primeiro impacto válido encerra a busca
para aquele alvo nessa passagem. Se um tiro de cada jogador satisfaz os testes,
**1P tem prioridade**. A força ou a idade do tiro não altera essa ordem.

- Se o alvo resiste, o jogo desconta a força do primeiro tiro, põe esse tiro
  em estado `04` e retorna. Não soma o dano do segundo tiro.
- Se o tiro zera o HP, o alvo recebe em `+0E` o dono do tiro mais um. A rotina
  de pontos consulta esse campo. Se o dano excedeu o HP, o tiro vencedor
  conserva a força restante. Com dano igual ao HP, ele entra em estado `04`.
- O tiro de 2P continua disponível se nada mais o consumir. Pode acertar outro
  alvo ou o mesmo em uma verificação futura se ainda houver sobreposição.
  Partes independentes de um chefe são alvos distintos.

O quadro de disparo pode ser diferente do quadro do impacto. O ramo comum
verifica colisões com `E131` par, após o incremento módulo quatro. Há outras
rotinas com paridade oposta. Para o port, preservar o momento da verificação
e a ordem por registro. Agrupar o dano de todos os tiros do quadro alteraria
resistência, pontuação e sobrevivência dos projéteis.

| Caminho | 1943 | Kai |
|---|---|---|
| Banco 1, seleção dos registros e gravação do dono | 9765, 9786, 97F3 | 97C9, 97EA, 9858 |
| Fixo, paridade e escolha dos registros no ramo comum | 5647, 5657 | 5753, 5763 |
| Testes de sobreposição, avanço se o tiro falhar | 5688, 5716 | 5794, 5822 |
| HP maior que dano, saída após o impacto | 56DA → 5730 | 57E6 → 583C |
| Dono do abate, início da seleção do placar | 56FD, 230C | 5809, 22A8 |
| Outras varreduras que também começam com 1P quando ambos são elegíveis | 5CC3, 609E, 6467 | 5DD4, 61D3, 659C |

A regra acima trata de tiros dos jogadores. O contato físico e o tratamento
de itens têm caminhos próprios. Por exemplo, a verificação de um projétil
inimigo contra os aviões em `615E/6293` chama 2P antes de 1P. Isso não
determina a escolha de alvo ao disparar.

## Conferência em partidas já gravadas

Amostras do início da fase 1, dificuldade 1, ambos ativos. Os intervalos
correspondem às linhas de `eventos.csv`. O resultado está no registro seguinte
de `ram.zlib`. Os dois tiros tinham força 1 e estavam dentro dos limites nos
dois eixos. Nos quatro casos o tiro de 1P passou a `04` e o de 2P ficou em `02`.

| Jogo | Intervalo → RAM | Alvo | Tiro 1P | Tiro 2P | HP | Dono do abate em +0E |
|---|---:|---|---|---|---|---|
| 1943 | 2.888 → 2.889 | F5C0 | F380 | F4E0 | 1 → 0 | 01 |
| 1943 | 6.186 → 6.187 | FDC0 | F3C0 | F500 | 3 → 2 | — |
| Kai | 2.996 → 2.997 | F5E0 | F3A0 | F4C0 | 1 → 0 | 01 |
| Kai | 7.332 → 7.333 | FDC0 | F3C0 | F4C0 | 4 → 3 | — |

No exemplo de 1943 em 6.186, o centro bruto do alvo é (66, 240) e a soma
dos raios é 15 em cada eixo. O tiro de 1P está a (3, 7) pixels do centro e o
de 2P a (5, 15). O teste aceita igualdade no limite. No exemplo do Kai em
7.332, as distâncias são (15, 1) e (13, 1). Mesmo com 2P mais próximo do
centro, o tiro selecionado foi o de 1P.

Fontes locais usadas na conferência incluem os [eventos de 1943](campaign/1943h10000/D01/P3/eventos.csv)
e [eventos do Kai](campaign/1943h11111/D01/P3/eventos.csv), os registros de RAM
das mesmas pastas e as listagens [1943](disassembly/1943h10000/fixed.asm)
e [Kai](disassembly/1943h11111/fixed.asm). A leitura foi parcial e não exigiu
nova emulação.
