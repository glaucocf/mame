# Percentual de destruição dos alvos

Pesquisa local de 17/11/2026 nas engines inglesas: `1943h10111` (engine 1943, arte Kai) e `1943h11000` (engine Kai, arte 1943).

## Resultado

O jogo armazena o resultado final em **E454**, em binário: 100 decimal é 0x64. Há três formas de alimentar esse resultado:

| Família | O que é contabilizado |
|---|---|
| Navios | HP inicial e dano das partes cadastradas na tabela de componentes do alvo |
| Ayako I/II/III | Duração do combate ao destruir completamente; ciclos completos de HP removidos se o alvo escapar |
| Daihiryu | Aviões gerados e abatidos na sequência final da fase |

São contadores de lógica. O cenário desenhado e a quantidade de gráficos de explosão não entram diretamente nessas contas.

## Navios: dano ponderado pelo HP das partes

Na engine clássica:

- E552: soma do HP inicial dos componentes cadastrados.
- E553: crédito de dano acumulado nesses componentes.
- E560: índice/quantidade dos componentes cadastrados.
- E571 em diante: tabela que conserva o HP de referência de cada componente.
- Registro de objeto +0F: índice na tabela; zero indica ausência desse vínculo.

Os construtores em 30D7/3101 copiam o registro, cadastram o HP inicial e o somam ao total. As rotinas de destruição, como 59A3–59B7 e 5DB1–5DC5, creditam o HP cadastrado e zeram a entrada. A remoção em 59D5–59EF também pode creditar a diferença entre o HP inicial e o restante: dano parcial conta mesmo que a peça não tenha sido destruída.

Na engine Kai os acumuladores foram ampliados:

- E552–E553: total, inteiro de 16 bits, little endian.
- E554–E555: dano creditado, inteiro de 16 bits, little endian.

A rotina final verifica E152: quando esse sinal de conclusão integral está ativo, atribui 100. Também atribui 100 se o crédito acumulado iguala o total. Nos demais casos, calcula uma fração e passa por uma tabela de conversão específica do arcade.

## Daihiryu: contagem de aviões

O trecho final ativa E164/E165 e reinicia os acumuladores. Nesse modo:

- A geração contabilizada incrementa o total em uma unidade (clássica: 32CE–32D7).
- A destruição de um avião contabilizado incrementa o crédito em uma unidade (clássica: 654C–6555).
- A conversão final reutiliza a rotina dos navios.

Portanto, os mesmos endereços assumem outra unidade: quantidade de aviões, em vez de soma de HP dos componentes do navio. É necessário preservar essa distinção no port.

## Conversão da fração: preservar a tabela original

Rotina principal no banco 1: clássica 91C3–920A; Kai 91CB–9225.

Para crédito D e total T, fora dos casos especiais de zero e conclusão integral:

```text
q = floor(256 * D / T)
t = [0,1,1,2,3,4,4,5,5,6,6,7,8,8,9,9]
percentual = 10 * t[q >> 4] + t[q & 15]
```

Essa tabela não equivale a arredondar 100*D/T. Exemplo confirmado por memória e imagem: no Daihiryu clássico, 17 abatidos de 19 gerados produziram q=0xE5 e **94% DESTROYED**. Uma divisão percentual comum produziria aproximadamente 89,47%, alterando o comportamento original.

Na clássica a divisão está em 924B–9261 e a tabela em 923B. No Kai a divisão usada aceita os acumuladores de 16 bits (927D–92A6); a tabela fica em 9256.

## Ayako: percentual também mede a duração

E1A1 conta atualizações e, ao atingir 60, volta a zero e incrementa E1A2. Nos ensaios o incremento de E1A2 ocorreu a cada **60 quadros de vídeo emulados**, sem frameskip. O código é chamado pelo processamento normal do jogo enquanto E1A0 está ativo; não usa relógio de parede.

Ao concluir o último ciclo de HP:

```text
percentual = 100 - 10 * floor(E1A2 / 11)
```

| E1A2 na destruição completa | Percentual |
|---|---:|
| 0–10 | 100 |
| 11–21 | 90 |
| 22–32 | 80 |
| 33–43 | 70 |
| 44–50 | 60 |

Cada degrau corresponde a 11 incrementos de 60 quadros, isto é, **660 quadros da contagem nativa**. A Ayako pode ser totalmente destruída e ainda assim mostrar 90%, 80% ou menos.

Ao atingir E1A2=51, o controlador encerra o combate por escape. Nesse caminho:

```text
percentual = 10 * (ciclos_iniciais - ciclos_restantes)
ciclos_iniciais = índice_da_Ayako + 2  # 3, 4 ou 5
```

O HP parcialmente retirado do ciclo ainda aberto não é acrescentado nessa fórmula. O ensaio com disparos tardios retirou um ciclo e produziu **10% DESTROYED**, com missão abortada.

Endereços do banco 0:

| Trecho | Clássica | Kai |
|---|---|---|
| Escape e percentual dos ciclos | AA94–AABA | AB5D–AB83 |
| Destruição e percentual por duração | AB7E–AB95 | AC4A–AC61 |

As regras são comuns às duas engines, embora o HP por ciclo e os disparos alterem quantos quadros o jogador leva para vencer.

## O que dispara a exibição

1. A rotina da família grava E454 e define E452, o estado de sucesso/insucesso.
2. A sequência de encerramento agenda a tarefa de textos. Na clássica, 4AD8 inicia essa sequência; 6B66 agenda a tarefa 27B0.
3. Essa tarefa consulta E458. O valor 2 seleciona a mensagem de missão cumprida; 3 e 4 selecionam mensagens de tentativa fracassada.
4. A rotina de impressão lê E454, separa os dígitos em E455/E456/E457 e escreve os caracteres na RAM de texto. Na clássica: 2CEF–2D72; no Kai: 2CB7–2D3A.

Na clássica os dígitos ocupam D14F/D16F/D18F e o sinal de percentual D1AF, com atributos correspondentes em D54F/D56F/D58F/D5AF. A rotina usa os caracteres normais do jogo.

O limiar de aprovação de navios/Daihiryu fica em E1D3, carregado de uma tabela selecionada pelas opções do jogo. Nos estados testados era **70 decimal**. A Ayako tem seu próprio caminho de conclusão: a destruição completa a aprova diretamente, inclusive quando a fórmula dá 60%.

Uma tentativa fracassada ainda pode mostrar seu percentual calculado. Mais tarde, a rotina de bônus/energia zera E454 quando E452 indica insucesso. Esse zero posterior não é o percentual que apareceu na mensagem de destruição.

## Evidência reproduzível

Foram executados nove ensaios, totalizando **41.900 quadros**, sem frameskip. As únicas escritas de assistência foram invencibilidade/energia do jogador e seleção/duração da arma. Nenhuma escrita alterou HP, contadores ou estados dos inimigos.

| Ensaio | Entradas observadas | Resultado nativo |
|---|---|---:|
| Navio clássico, primeira tentativa | D=57, T=91 | 60 |
| Navio Kai, primeira tentativa | D=48, T=91 | 55 |
| Daihiryu clássico | 17 abatidos / 19 gerados | 94, missão cumprida |
| Daihiryu Kai | 8 abatidos / 14 gerados | 61, missão abortada |
| Ayako clássica, tiro cedo | E1A2=1, destruição completa | 100 |
| Ayako clássica, tiro atrasado | E1A2=24, destruição completa | 80 |
| Ayako clássica, tiro muito tardio | E1A2=51, um ciclo removido | 10, missão abortada |
| Ayako Kai, tiro cedo | E1A2=20, destruição completa | 90 |
| Ayako Kai, sem disparar | E1A2=51, nenhum ciclo removido | 0, missão abortada |

Os registros e imagens estão em `captures/percentual_01/<ROM>/fase_<NN>_<modo>_atraso<NNNN>/`. Cada execução tem configuração, eventos de escrita e capturas a cada 120 quadros, além de imagens próximas a mudanças de resultado. `resultados.json` agrega as entradas e saídas. O analisador verifica as fórmulas contra as escritas nativas, incluindo a conversão peculiar da fração.

Imagens diretas de confirmação:

- Daihiryu clássico 94%: `1943h10111/fase_06_tiro_atraso0061/f04560.png`.
- Ayako Kai totalmente destruída com 90%: `1943h11000/fase_03_tiro_atraso0061/f01680.png`.
- Daihiryu Kai 61% após insucesso: `1943h11000/fase_06_tiro_atraso0061/f04800.png`.
- Ayako clássica escapou com 10%: `1943h10111/fase_03_tiro_atraso3041/f03600.png`.

Os PCs do CSV são os valores expostos pelo MAME durante o write tap, frequentemente já apontando para a instrução posterior. Os endereços de rotina deste documento se referem às instruções que fazem a escrita. A desmontagem foi gerada pelo debugger nativo do MAME e está em `captures/percentual_01/<ROM>/rom/`; trechos de dados são exibidos como instruções nessa listagem linear e devem ser interpretados como tabelas.

Esta coleta exercitou as fases 1, 3 e 6. As rotinas compartilhadas identificam o comportamento das famílias; ela não constitui um novo ensaio individual de todos os navios, de todas as dificuldades ou das exceções de encerramento da Yamato.
