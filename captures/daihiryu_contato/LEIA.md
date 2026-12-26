# DAIHIRYU I e II • áreas de colisão, dano e contagem de abates

[Painel de colisões](index.html) · [Resumo por modelo](resumo.csv) · [Ensaios](ensaios.csv) · [Munição](armas.csv) · [Ondas](ondas.csv) · [Conferência das 58 campanhas](conferencia_58.csv)

## O que programar

Os chefes das fases 6 e 11 são ondas de aviões. Cada avião grande tem HP próprio e uma caixa retangular. Não há ciclos de resistência como nas AYAKOes. O choque corporal aceito zera o HP restante do avião atingido. Os grandes contam para o percentual tanto no abate a tiros quanto no choque, inclusive quando o jogador cai ou a escolta recebe o impacto.

| Engine | Modelos locais | Endereços dos modelos no banco 0 | Referência +1C | HP cheio | Dano no choque | Abate na onda |
|---|---|---|---|---:|---:|---|
| 1943 | M069 / M072 | A47F / A49F | A6DE | 8 | 32 | +1 |
| 1943 | M073 / M070 | A083 / A0A3 | A42A | 20 | 80 | +1 |
| Kai | M050 / M049 | A4E7 / A507 | A7A7 | 12 | 48 | +1 |
| Kai | M072 / M073 | A088 / A0A8 | A492 | 24 | 96 | +1 |
| 1943 | M035 / M009 | AA29 / AB85 | 5EAF | 5 / 6 | 40 / 48 | 0 |
| Kai | M036 / M010 | AAE7 / AC43 | 5FB6 | 5 / 6 | 40 / 48 | 0 |
| 1943 | M071 / M024 | 99A9 / 8477 | 5A59 | 1 | 8 | 0 |
| Kai | M054 / M025 | 99AE / 8477 | 5B6A | 1 | 8 | 0 |

Os identificadores M são locais à engine. M072 é da família de 8 HP no clássico e da de 24 no Kai. Para identificar a aeronave no port, guarde a engine, o modelo e seu endereço. Os modelos pequenos 8477 e os médios já estavam presentes na entrada das ondas em que foram observados. Os médios apareceram nessa sobreposição na fase 6 das duas partidas. Não há evidência de que sejam exclusivos dessa fase.

## Geometria

Os endereços e deslocamentos são hexadecimais. HP, pixels, estados nos CSVs e contagens são decimais. Use A para o avião inimigo, T para o disparo e P para o jogador. Em cada eixo, a distância absoluta deve ser menor **ou igual** à soma dos raios. Os dois eixos precisam passar no mesmo teste.

| Porte | Estado hex | Raio do alvo X / Y | Limites com tiro normal | Limites com P sem escolta | E131 |
|---|---|---|---|---|---|
| Grande | 40 | 16 / 16 | ±24 / ±24 | ±23 / ±21 | ímpar |
| Médio | 20 | 10 / 10 | ±18 / ±18 | ±17 / ±15 | par |
| Pequeno | 10 | 7 / 7 | ±15 / ±15 | ±14 / ±12 | par |

Os raios do inimigo estão em A[0C] e A[0D]. Os de T vêm de T[06] e T[07]. Os de P vêm de P[10] e P[11]. O avião sem escolta tem raios 7 e 5, e o tiro normal tem 8 e 8. A escolta altera o raio horizontal em voo. Os valores do painel para contato pressupõem o avião sozinho.

| Porte | Comparação horizontal do tiro | Vertical do tiro | Horizontal de P | Vertical de P |
|---|---|---|---|---|
| Grande | T[02] vs A[42] | T[03] vs A[43] | P[22] vs A[42] | P[03]+8 vs A[43] |
| Médio | T[02]+8 vs A[22] | T[03]+8 vs A[03] | P[22] vs A[22] | P[03]+8 vs A[03] |
| Pequeno | T[02] vs A[02] | T[03] vs A[03] | P[22] vs A[02]+8 | P[03] vs A[03] |

Calcular as somas de coordenadas com aritmética de byte antes da comparação. O eixo +03 cresce para cima na tela girada. Para grandes no recorte de 224 × 256, o centro para contato é (A[42]−16, 255−A[43]). Para tiros, é (A[42]−8, 247−A[43]). Há deslocamento de oito pixels à direita e oito para cima. Para os médios os centros coincidem em (A[22]−16, 255−A[03]) e para os pequenos em (A[02]−8, 247−A[03]). A sobreposição no painel é uma projeção da RAM sobre uma imagem de referência em movimento. Usar os registros dos ensaios para o teste pixel a pixel.

## Resolução do dano

1. O ramo de tiro verifica primeiro os projéteis ativos de 1P e depois os de 2P, quando elegíveis. Um impacto válido encerra a busca daquele alvo na passagem em curso. Se a força é menor que o HP, subtraí-la do HP e consumir o tiro. Em igualdade, ambos se esgotam. Se a força supera o HP, o projétil segue com o saldo. Os ensaios de excesso usaram HP + 3 e preservaram três unidades na saída da rotina.
2. Sem impacto de tiro aceito, testar o contato de 1P antes de 2P. A vulnerabilidade de P depende de +07. Em 27 casos com os dois jogadores sobre o mesmo alvo, a atribuição foi sempre de 1P. Com 1P protegido e 2P elegível, o abate foi de 2P nos 27 casos.
3. Sem escolta, calcular o dano com o HP restante antes de zerá-lo. Grandes descontam 4 × HP, médios e pequenos medidos descontam 8 × HP. Se o dano superar a energia, gravar energia zero e estado 04. Na igualdade, a energia chega a zero e o estado segue 02 nessa rotina. Não aplicar o salto direto das AYAKOes aos grandes do DAIHIRYU.
4. Com escolta ativa, o jogador conserva energia e o inimigo perde todo o HP restante. Nos grandes, ambas as engines transformam o estado 01 em 03 e o 03 em 08. Nos médios e pequenos, o 1943 segue essa mesma regra e o Kai passa de 01 diretamente para 08. Os estados da escolta foram injetados separadamente.
5. A contagem dos grandes depende de E164 ativo. No 1943, total em E552 e abates em E553. No Kai, total de 16 bits em E552 e abates de 16 bits em E554. Incrementar uma vez por abate. Atribuição de dono em +0E, com 1 para 1P e 2 para 2P. Evitar converter um incremento bruto em uma porcentagem fixa.

### Dois impactos no mesmo quadro

No 1943 D08, fase 6, com 64 de energia, o pequeno em FDE0 tirou 8 no choque e o médio em FA40 tirou mais 40 no mesmo intervalo. O saldo foi 16. O primeiro tiro acertar um avião não impede que outro colida com o jogador. O relatório separa os efeitos pelo IX da CPU. [Outras escritas](outros_impactos.csv) registra consequências em outros atores e projéteis após o início de cada teste. O campo energia1 de ensaios.csv isola o efeito do alvo escolhido.

## Diferenças entre as ondas

| Chefe | Jogo | Grandes de menor HP | Grandes de maior HP | Pequenos nascidos na onda | Energia máxima observada | Saldo após choque com o maior HP |
|---|---|---:|---:|---:|---:|---|
| I | 1943 | 3 | 6 | 22 | 72 | 0, destruído |
| I | Kai | 4 | 5 | 22 | 72 | 0, destruído |
| II | 1943 | 5 | 4 | 30 | 88 | 8, sobrevive |
| II | Kai | 5 | 4 | 34 | 88 | 0, destruído |

Nestas quatro passagens sem disparos durante a observação, os totais de grandes foram nove em cada onda. As entradas anteriores com outras condições registraram 9/10 no clássico e 8/9 no Kai. Use a contagem construída pelo roteiro em tempo de execução. O número de grandes da passagem não determina a resistência individual.

Conferência dos registros existentes das fases 6 e 11 de 58 campanhas com 1P, 2P e dupla, nas dificuldades amostradas. Os 3.262 registros das famílias grandes tiveram os mesmos raios 16/16. Foram 1.023 com 8 HP e 539 com 20 no clássico, 1.110 com 12 e 590 com 24 no Kai. A conferência inclui a fase aérea anterior ao chefe e possíveis repetições. Não confundir esses números com os totais só do combate. A amostra não cobre D5, D7 e D12.

## Pontos de referência no Z80

| Trecho fixo | 1943 | Kai |
|---|---|---|
| Grandes, paridade e elegibilidade | 644E–6495 | 6583–65CA |
| Grandes, caixas do tiro | 6498–64C7 | 65CD–65FC |
| Grandes, força e crédito | 64CA–6516 | 65FF–664B |
| Grandes, finalização e percentual | 6535–6558 | 666A–6692 |
| Grandes, contato e escolta | 6559–65A8 | 6693–66E2 |
| Grandes, subtração e destruição | 65A9–65DA | 66E3–6714 |
| Médios, teste de tiros | 5CE9 | 5DFA |
| Médios, dano por contato | 5E1A | 5F21 |
| Pequenos, teste de tiros | 567D | 5789 |
| Pequenos, dano por contato | 5792 | 5893 |

As colunas PC dos CSVs são endereços após as instruções monitoradas. O identificador bruto id em amostras e ensaios é HL durante a escrita do byte +08 do modelo, portanto oito acima do início da estrutura. O campo template já desconta oito.

## Coleta e reprodução

As ROMs inglesas 1943h10000 e 1943h11111 foram carregadas dos estados D08/P1 das fases 6 e 11. A observação protegeu o jogador e não forçou inimigos, formação ou HP da onda. Foram coletados estados auxiliares por modelo em cena. Em seguida cada teste restaurou uma dessas amostras e preparou os campos necessários em RAM imediatamente antes da decisão de colisão. A CPU nativa executou os testes e escreveu os resultados. Os testes de 2P usam um registro preparado para contato. Não são campanhas completas adicionais em dupla.

Foram 27 combinações de jogo, fase e modelo com 22 casos cada, totalizando 594. O tiro normal e o choque foram medidos no canto inclusivo, nos limites de cada eixo e um pixel fora. Também foram verificados igualdade e excesso de força, impacto simultâneo, HP intacto e reduzido, escolta, energia igual e inferior ao dano, energia máxima do trecho, 2P e contato simultâneo de ambos. As demais armas usam os raios observados em ayako_contato/armas.csv e a geometria confirmada para estes alvos. Os dados históricos de armas incluem opções forçadas.

A partir de F:\mame-src, execute em sequência com a trava de CPU. Os comandos de emulação usam apenas um MAME por vez. Os arquivos .sta auxiliares ficam nas respectivas subpastas dos ensaios.

```
python capture_scripts/console_refs/tarefa_limitada.py --campaign --seconds 850 --build-processes 4 capture_scripts/daihiryu_contato.py onda
python capture_scripts/console_refs/tarefa_limitada.py --seconds 600 --build-processes 4 capture_scripts/daihiryu_contato.py testes
python capture_scripts/console_refs/tarefa_limitada.py --seconds 600 --build-processes 4 capture_scripts/daihiryu_contato.py extras
python capture_scripts/console_refs/tarefa_limitada.py --seconds 600 capture_scripts/daihiryu_conferencia.py
python capture_scripts/console_refs/tarefa_limitada.py --seconds 600 capture_scripts/daihiryu_relatorio.py
```
