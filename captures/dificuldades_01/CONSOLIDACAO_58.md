# 1943 e Kai • Comportamento das 58 campanhas

[Explorar campanhas e fases](comparativo_58.html) · [Critérios da coleta](LEIA.md) · [Mira e colisão](MIRA_E_COLISAO.md) · [Condições dos segredos](../segredos_01/CONDICOES.md)

## Decisões para o port

As duas versões compartilham a tabela de dificuldade, a drenagem predominante de energia e a prioridade de impacto. **O Kai exige regras próprias de lotação na dupla, disparos por família, destroços e distribuição de armas.** Para reproduzir as diferenças, conserve a ordem dos eventos por quadro, o limite de vagas e os contadores compartilhados com os itens secretos.

| Medida | 1943 | Kai com 16 fases |
|---|---:|---:|
| ROM inglesa | 1943h10000 | 1943h11111 |
| Campanhas completas | 29 | 29 |
| Projéteis inimigos nas 16 fases | 114.811 | 139.967 |
| Projéteis por mil quadros nas fases 3 a 16 | 25,25 | 29,57 |
| Mesma taxa sem a fase 16 | 20,07 | 23,77 |
| Taxa só na fase 16 | 70,38 | 73,36 |
| Duração da fase 2 em quadros, incluindo transição | 9.469 a 14.453 | 138.723 a 143.693 |
| Destroços da rotina banco 4, PC 8383 | 896 | 5.486 |
| Reposições de emergência do coletor | 21 | 18 |
| Gatos criados / trocas de arma | 9 / 9 | 20 / 17 |
| Mobi-chan criados / abates comprovados | 13 / 12 | 104 / 87 |

O Kai registrou **17,1% mais projéteis por mil quadros** nas fases 3 a 16. Ficou acima do 1943 em 25 dos 29 pares de mesmo modo e dificuldade. Ao retirar D1/1P das duas ROMs por causa do primeiro coletor, as taxas passam a 25,28 e 29,80. O aumento de destroços dessa rotina foi de 6,12 vezes. Eles ocupam registros de atores e ficam fora da contagem de projéteis.

A fase 2 do Kai inclui a longa rolagem inicial enquanto os aviões aguardam. O corte nas fases 3 a 16 elimina essa espera das taxas comparadas. A duração da fase inclui trechos sem controle, deslocamentos e possíveis prolongamentos do combate. Para cada conjunto, a taxa usa a soma dos nascimentos de projéteis dividida pela soma dos quadros, vezes mil. Ela mede o que chegou a surgir durante o percurso. Para programar a cadência de cada inimigo, use a rotina do ator e suas condições de disparo.

## Dificuldade e progressão

D1 é a mais fácil, D8 é Normal e D16 a mais difícil. As colunas de taxa usam apenas 1P nas fases 3 a 16. Os parâmetros da ROM cobrem inclusive D5, D7 e D12, que ficaram sem campanha no plano final. O traço indica ausência de partida.

| D | Ajuste E1D0 | E1D1 hex | E1D2 inicial | Corte E1D3 | 1943 / mil | Kai / mil |
|---|---:|---:|---:|---:|---:|---:|
| 1 | −4 | 00 | 8 | 60% | 24,49 | 22,45 |
| 2 | −3 | 10 | 8 | 60% | 19,96 | 26,46 |
| 3 | −2 | 20 | 8 | 60% | 21,45 | 23,84 |
| 4 | −2 | 30 | 8 | 60% | 21,96 | 25,57 |
| 5 | −1 | 40 | 8 | 60% | — | — |
| 6 | −1 | 50 | 8 | 70% | 22,97 | 28,83 |
| 7 | 0 | 60 | 8 | 70% | — | — |
| 8 | 0 | 70 | 8 | 70% | 24,11 | 29,66 |
| 9 | 0 | 80 | 9 | 80% | 25,05 | 26,69 |
| 10 | +1 | 90 | 10 | 80% | 25,47 | 35,41 |
| 11 | +1 | A0 | 11 | 90% | 33,16 | 35,15 |
| 12 | +2 | B0 | 12 | 90% | — | — |
| 13 | +2 | C0 | 13 | 100% | 37,75 | 41,46 |
| 14 | +3 | D0 | 14 | 100% | 37,40 | 32,88 |
| 15 | +4 | E0 | 15 | 100% | 40,80 | 39,29 |
| 16 | +5 | F0 | 16 | 100% | 39,26 | 39,51 |

**O salto depende da fase.** Com 1P, de D1–4 para D13–16, o 1943 sobe de 21,97 para 38,83 e o Kai de 24,59 para 38,39 por mil quadros. Excluindo também a fase 16, os valores vão de 19,15 para 28,42 e de 22,22 para 29,67. Há inversões entre níveis adjacentes. Em Kai D13/2P, só a fase 16 levou 85.937 quadros e produziu 8.489 projéteis. Esse caso pesa na média de 2P.

- **Limites.** E1D0 é um ajuste com sinal sobre a base de E1D4, que controla a disponibilidade para projéteis em F000. E1D2 inicializa E1D6 para os atores de F5C0. O roteiro pode alterar os dois limites. E1D7 guarda D menos um. Os picos observados nas fases 3 a 16 foram de 14 simultâneos em 10 campanhas, 15 em 10 e 16 em 38.
- **Trajetória.** E1D1 seleciona uma linha de 16 posições. A soma com E450 indexa a tabela idêntica de 256 bytes em 6D36/6EB3. O seletor E1D5 participa da inicialização do projétil em 3900/38F7. Conservar a tabela e a atualização por quadro. A variação do índice não estabelece um multiplicador linear de velocidade.
- **Destruição.** E1D3 é o limiar comparado com E454 no banco 1, 920D/9228. Aplicar somente aos caminhos que fazem essa comparação. D13 a D16 exigem 100% ali. A tabela sozinha não explica cada repetição de combate nem demonstra aumento geral de HP.
- **Disparo.** A partir de D10, uma rotina do banco 4 em B129/B1E7 passa de uma tentativa para três, na direção central e com desvios de duas unidades. A falta de vagas pode limitar a salva. Outras famílias já produzem trios antes de D10. A partir de D11, 9ECB/9F89 altera o contador IX+12 de 4 para 3. O efeito desse contador precisa ser delimitado por família.
- **Fase 11.** No 1943, zero projéteis nas 15 campanhas medidas até D9 e de 26 a 92 nas 14 a partir de D10. No Kai houve de 3 a 120 em todas as 29. Até D9, os 511 projéteis do Kai nessa fase se dividem entre IX associado a M073 (348) e M050 (163). É uma diferença localizada que a média geral esconde. A associação temporal com D10 por si só não identifica a instrução responsável.

## 1P, 2P e dupla

A comparação abaixo usa as mesmas oito dificuldades em todos os modos, D1, D2, D3, D4, D13, D14, D15 e D16. Cada linha agrega oito campanhas. Itens, reposições e totais de tiros abrangem as 16 fases.

| Jogo | Modo | Tiros | Por mil F3–16 | Por mil F3–15 | Apoios | Gatos / trocas | Robôs / abates |
|---|---|---:|---:|---:|---:|---:|---:|
| 1943 | 1P | 41.928 | 31,50 | 24,13 | 9 | 4 / 4 | 2 / 2 |
| 1943 | 2P | 37.162 | 28,03 | 22,18 | 12 | 2 / 2 | 5 / 4 |
| 1943 | Dupla | 15.354 | 13,58 | 11,66 | 0 | 3 / 3 | 5 / 5 |
| Kai | 1P | 45.330 | 32,52 | 26,31 | 3 | 8 / 5 | 29 / 23 |
| Kai | 2P | 47.194 | 34,82 | 26,22 | 15 | 7 / 7 | 31 / 29 |
| Kai | Dupla | 21.785 | 18,51 | 16,24 | 0 | 4 / 4 | 26 / 18 |

**A dupla ficou abaixo de cada modo solo nos 16 confrontos pareados** de jogo e dificuldade nas fases 3 a 16. Isso é compatível com dois aviões eliminando ameaças mais cedo. A medição junta pontaria, armas, itens, ocupação dos registros e tempo de sobrevivência dos inimigos. Programar um desconto global de dificuldade para a dupla distorceria o resultado.

**O Kai chega a abrir mais vagas para a dupla.** Em 6E13–6E3F, com F208 e F288 ativos, o jogo soma dois à base de projéteis, limita a 16 e só então aplica o ajuste de D e limita entre 0 e 16. Em 6E81–6E98 soma dois à base de E1D6 até 16. As rotinas equivalentes do 1943 em 6CC2 e 6D1B omitem esses acréscimos. Exemplo com base 15 e D1 no primeiro caminho, o Kai em dupla chega a 12 após o ajuste de −4. A ordem das operações importa.

2P teve taxa maior que 1P em apenas dois dos oito pares do 1943 e em quatro dos oito do Kai. Sem a fase 16, a comparação solo no Kai fica em 26,31 e 26,22. O conjunto não demonstra vantagem intrínseca do avião escolhido por posição de controle.

- Na mira dirigida dos dois jogos, uma distância vertical de pelo menos 32 pixels seleciona o avião mais acima. Com 0 a 31, E148 seleciona 1P ou 2P, alternando quando E001 passa por zero. Foram observados intervalos de 256 quadros. Trajetórias fixas seguem seu próprio roteiro.
- Na colisão comum, varrem-se os nove registros de disparo de 1P antes dos nove de 2P. O primeiro impacto válido encerra a busca daquele ator. Em empate válido, 1P tem prioridade. O crédito acompanha o projétil vencedor. Contato físico segue outra rotina. Para uma opção futura de equilíbrio, manter essa mudança separada do modo fiel ao arcade.

## Energia e armas

Todos os 74 aviões ativos começaram com **64**. A maior capacidade amostrada foi **104** em cada uma das 58 campanhas. Dos 48.967 intervalos qualificados de perda natural de uma unidade, 48.853 duraram 160 quadros (99,77%), 95 duraram 161, 12 duraram 162 e 7 duraram 163. A referência inicial para o port é 160 quadros sob controle, preservando pausas de estado e transições. As exceções não demonstram uma mudança da drenagem por dificuldade.

A invencibilidade mascara dano recebido. O coletor repôs energia abaixo de 9 em 39 ocasiões, todas no solo. Essas intervenções ficam fora dos ganhos nativos. Ao reunir escritas do mesmo quadro, jogador e ator, inclusive a correção pelo teto, houve 4.905 recargas nativas com saldo positivo. A sobrevivência real sem assistência continua em aberto.

| Arma recebida em hex | 01 | 02 | 03 | 04 | 08 | 10 | 30 | 50 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 1943 | 564 | 251 | 58 | 639 | 199 | 9 | 0 | 0 |
| Kai | 0 | 0 | 170 | 347 | 302 | 194 | 16 | 17 |

São mudanças de arma ligadas a itens, sujeitas à arma anterior. O Kai usa a progressão de laser comum 10 e 30 e reserva 50 ao gato. A rotina 59B2 grava 50 e a de 59BC trata o laser comum. Não houve obtenção natural de 01 e 02 no Kai nessas campanhas. As contagens excluem o disparo básico e não medem o número de balas disparadas.

## Famílias de inimigos

Para localizar onde a pressão de fogo muda, associei IX no nascimento do projétil ao ator presente no quadro anterior. Houve correspondência em 251.248 dos 254.778 registros. Os 3.530 restantes continuam nos totais. As designações visuais são referências do catálogo anterior com arte cruzada. O par de construtores e o comportamento precisam acompanhar o número de modelo.

| Referência do catálogo | 1943 / Kai | 1943 total | Kai total | 1943 D1–4 → D13–16 | Kai D1–4 → D13–16 |
|---|---|---:|---:|---:|---:|
| Torre, série 490 | M059 / M061 | 22.644 | 27.708 | 1.860 → 5.752 | 2.688 → 7.031 |
| Avião pequeno, série 280 | M047 / M047 | 12.854 | 13.431 | 703 → 4.411 | 967 → 3.147 |
| Série 320 | M035 / M036 | 5.880 | 7.089 | 500 → 1.701 | 751 → 1.609 |
| Série 666 | M011 / M012 | 5.348 | 8.866 | 718 → 871 | 1.499 → 1.388 |
| Série 304 | M023 / M024 | 4.261 | 5.112 | 275 → 938 | 388 → 1.215 |

Os totais são projéteis associados por ROM nas 29 partidas. As setas usam apenas 1P, quatro campanhas em cada extremo. A família 280 cresce fortemente, enquanto a 666 do Kai chega a registrar menos disparos no grupo difícil. Contagens incluem tempo em cena e repetições. IX é uma pista de origem, sujeita a atores auxiliares e reutilização de registros. O campo +0B tem funções distintas entre modelos. Estas contagens não justificam um fator único de HP ou cadência.

## Segredos e condições de aparição

Cada linha conta atores distintos pelo registro de RAM e intervalo de vida. Nas duas colunas centrais a ordem é **criado / visível / contato provável**. Visível indica a assinatura gráfica esperada na RAM, mesmo quando a renderização física pode estar encoberta. Para o símbolo, a criação é a do avião precursor. Para o broto, o contato da tabela é o segundo.

| Item | 1943 | Kai | Regra a preservar |
|---|---:|---:|---|
| Morango | 145 / 138 / 134 | 145 / 144 / 140 | Alvo invisível de 10 HP, depois toque para 10.000 |
| Barril | 261 / 219 / 212 | 261 / 242 / 242 | 11 HP, abertura e contato para 10.000 |
| Vaca | 125 / 121 / 121 | 130 / 130 / 130 | 11 HP, depois contato para 20.000 |
| Broto | 541 / 451 / 450 | 549 / 489 / 485 | Primeiro toque invisível vale 500, quatro etapas de 20 atualizações, segundo toque vale 2.000 |
| Símbolo | 148 / 50 / 48 | 148 / 55 / 54 | Derrubar o avião especial de 1 HP, recolher para 5.000 e temporizador de arma 40 hex |
| Gato | 9 / 9 / 9 | 20 / 20 / 20 | Contato concede laser 10 hex no 1943 ou 50 hex no Kai |
| Libélula | 0 / 0 / 0 | 0 / 0 / 0 | Exige oito créditos disponíveis, 1 HP, vale 10.000 ao abater |

O contato provável combina assinatura gráfica anterior, remoção do ator por 59C6/5AD7 e IY em F200 ou F280. A rotina também pode limpar atores por outros motivos. Atribuição de pontos exigiria conferir a escrita do placar. Nos itens com troca de arma e no abate do robô, há evidência adicional do efeito.

- **Fixos e variáveis.** Em todas as 58 campanhas houve cinco alvos de morango e nove de barril. Os alvos de vaca variaram de quatro a seis e os brotos de 18 a 19. Não deduzir o roteiro só pelos itens que ganharam desenho. Os cursores dos alvos ficam no [mapa de condições](../segredos_01/CONDICOES.md).
- **Símbolo.** Fases 3, 6, 11 e 14. As 42 campanhas solo tiveram quatro precursores cada e as 16 duplas tiveram oito cada. A segunda criação depende de F208 e F288 ativos. Os dois modelos compartilham o PC após a cópia e têm referências distintas em +1C. No 1943 são 74AB e 751E, no Kai 766C e 76DF. O símbolo coletável usa 09C/09D, paleta 0 e subtipo 12 decimal.
- **Broto em dupla.** Nos oito níveis comuns, o 1943 mostrou 139 de 151 com 1P, 152 de 152 com 2P e 66 de 144 em dupla. No Kai, 152 de 152, 151 de 151 e 92 de 152. A quantidade criada se manteve próxima. A diferença ocorreu sobretudo na ativação por contato e na trajetória percorrida.
- **Libélula.** E312 precisa ter pelo menos oito créditos no evento e um registro deve estar livre. As campanhas começaram com três créditos antes dos Starts. O resultado zero é esperado e deixa o comportamento em jogo sem validação dinâmica.

### Gatinho da sorte

Em **57 campanhas com observação da condição**, houve exatamente sete consultas por campanha, 399 no total. A primeira campanha 1943 D1/1P não registrava a consulta. A leitura dos atores cobre as 58. Os pontos são cursores lógicos E411, em hexadecimal.

| Fase | Cursor | Gatos no 1943 | Gatos no Kai |
|---|---|---:|---:|
| 2 | A300 | 0 | 4 |
| 3 | B201 | 3 | 0 |
| 4 | 9481 e 1807 | 2 | 14 |
| 7 | A101 | 0 | 0 |
| 10 | 9203 | 2 | 1 |
| 14 | A181 | 2 | 1 |

No 1943 houve 10 resultados favoráveis em 196 consultas e nove criações. A exceção foi D3/1P, fase 14, quadro 128.213, sem comprovação da causa imediata. No Kai foram 20 em 203, todas seguidas de criação. O gato apareceu em 7 das 29 campanhas do 1943 e 16 das 29 do Kai. A ausência na fase 7 não elimina o evento do roteiro.

Testar o valor anterior de E00E com os quatro bits baixos em zero e preservar o avanço de 99 hex. A rotina também precisa de vaga. Os disparos inimigos alteram o mesmo contador em 77 hex. Uma mudança na ordem, quantidade ou quadro dos tiros pode mudar o gato que virá depois. O marcador de bônus 08 também pode levar ao teste no 1943. No Kai esse caminho leva ao laser comum. A identificação do gato combina construtor, gráficos 5C4/5CC na paleta 9 e subtipo 10 ou 15 conforme a ROM.

Foram **26 mudanças de arma comprovadas** em 29 encontros com contato provável. No Kai D14, D15 e D16 com 1P, a fase 4 repetiu a mesma sequência. Primeiro gato no quadro 163.688 e mudança para 50 hex em 163.762. Segundo gato em 166.852 e remoção em 166.892 com 50 hex ainda ativo. Nesses três casos, a ausência de nova troca é compatível com regravar a mesma arma. Nas duplas, os três contatos do 1943 se dividiram entre 1P uma vez e 2P duas. No Kai, os quatro ficaram com 1P. A amostra de sete contatos não determina prioridade de coleta.

### Mobi-chan, o robô com arma

No 1943 apareceu em 12 de 29 campanhas. No Kai apareceu em **todas as 29**. Os 104 robôs do Kai se concentraram nas fases 1 (24), 16 (23), 4 (16) e 12 (14). Foram 12 abates confirmados entre 13 no 1943 e 87 entre 104 no Kai. Em dupla, o 1943 registrou cinco abates do 1P. O Kai registrou seis do 1P e doze do 2P, além de oito sem abate qualificado.

| Observação direta da condição | Campanhas | Testes | Favoráveis | Criados no quadro seguinte |
|---|---:|---:|---:|---:|
| 1943 | 20 | 155 | 10 | 10 |
| Kai | 21 | 1.195 | 92 | 78 |

**Os 14 resultados favoráveis do Kai sem criação tinham zero vagas livres no teste.** Duas coisas precisam coexistir, uma consulta favorável e espaço no conjunto permitido de atores. O Kai fez muito mais consultas na amostra instrumentada. As frequências favoráveis de 6,45% e 7,70% são descritivas. Os roteiros se repetem e essas consultas não são sorteios independentes.

Na explosão do navio, preservar a sequência de destroços e a soma de 77 hex em E009. Os quatro bits baixos anteriores devem valer 9. Banco 4, PC após a cópia 8364, código de pontuação 8F, 1 HP e 100.000 pontos ao destruir. Para validar o abate foi exigida a queda de +0B a zero no ator certo, com IX no alvo e IY em F380–F49F para 1P ou F4A0–F5BF para 2P. Os 17 casos sem registro da consulta foram incluídos apenas nas contagens baseadas em atores e impactos.

## Referências para validar o port

1. Conferir energia inicial 64, intervalos sob controle e teto observado 104. Separar dano, consumo, ganhos, correção pelo teto e reposição externa.
2. Conferir D9 e D10 na fase 11, D10 e D11 na rotina do contador e D13 no teste de destruição. Verificar o resultado das duas rotinas de vagas com ambos ativos.
3. Reproduzir a sequência dos dois gatos do Kai D14/1P e o cenário de falta de vagas do robô. Comparar os eventos antes e depois do quadro, inclusive os contadores usados pelos disparos.
4. Comparar o caso extremo da fase 16 com as outras 15 fases separadas. Tratar a longa transição inicial do Kai como uma decisão de compatibilidade. As taxas publicadas não exigem inserir espera artificial no port.
5. Manter uma opção fiel para a ordem de impactos e guardar qualquer regra alternativa de equilíbrio como escolha de projeto. Medir HP por tipo de ator e dano real ao jogador em uma etapa própria.

## Cobertura e rastreabilidade

Foram conferidos **13.933.788 quadros, 58 campanhas, 928 passagens de fase**, sequência das 16 fases, retorno após a última, integridade dos registros e jogadores ativos. Foram lidos os dados existentes em campaign, com uma partida por condição. A amostra não fornece probabilidades independentes nem determina tudo que poderia surgir em outra rota.

Usou-se invencibilidade, nenhuma imposição de arma, item ou HP inimigo e reposição registrada em energia baixa. Para 2P sozinho, Start2 inicia ambos e o coletor remove 1P uma vez antes da decolagem. A versão inicial de 1943 D1/1P difere na busca de alvos ocultos. Os coletores posteriores também ampliaram a instrumentação. Um campo vazio na contagem de testes indica ausência de observação. Os quadros são relativos à campanha. Uma escrita registrada no intervalo N normalmente aparece na imagem de RAM N+1.

- [Campanhas](consolidacao_58/campanhas.csv) e [fases](consolidacao_58/fases.csv) contêm totais, quadros, picos e energia. P1, P2 e P3 nas pastas correspondem a 1P, 2P e dupla.
- [Atores secretos](consolidacao_58/segredos.csv) detalha cada instância. Os campos de contato, abate e efeito identificam o jogador. [Consultas](consolidacao_58/sorteios.csv) guarda o valor anterior e posterior em decimal, o quadro e a criação subsequente.
- [Armas](consolidacao_58/armas.csv) separa mudanças por jogador. [Origens](consolidacao_58/origens.csv) agrupa projéteis por rotina, fase e associação de IX. Um grupo reúne o mesmo quadro de nascimento, IX e PC de disparo. Triplos conta grupos de três. O PC do construtor é o endereço após a cópia.
- [Parâmetros extraídos](parametros_dificuldade.csv), [mira e colisão](MIRA_E_COLISAO.md), [condições](../segredos_01/CONDICOES.md) e [rotina do robô](../segredos_01/MOBI.md) documentam a base técnica. Os totais antigos dos relatórios parciais correspondem a amostras anteriores.
- Para reconstruir os seis CSVs na raiz de F:\mame-src, executar `python capture_scripts/console_refs/tarefa_limitada.py --seconds 600 capture_scripts/consolidar_58.py`. Em seguida, `python capture_scripts/console_refs/tarefa_limitada.py --seconds 120 capture_scripts/painel_58.py` monta o painel a partir desta análise e dos CSVs. A interpretação escrita se refere ao conjunto fechado destas 58 campanhas.
