# AYAKO I, II e III • colisão de tiros e do avião

[Abrir painel](index.html) · [24 choques](choques.csv) · [84 testes de limite e prioridade](limites.csv) · [Raios das armas](armas.csv) · [Posições nas amostras](geometria.csv)

## Resultado comum às duas engines

As fases 3, 9 e 14 inicializam o controlador com 3, 4 e 5 ciclos. Cada ciclo tem 64 HP no clássico ou 72 no Kai. Os desenhos das hélices e dos canhões não fornecem caixas independentes nessa rotina. Para um avião vulnerável sem escolta, usar o HP restante do ciclo imediatamente antes do choque.

1. Se HP ≥ 32, gravar energia 0 e estado 04 de destruição. O Z80 testa o carry nas três rotações de A para a esquerda. Qualquer bit ligado entre 7, 6 e 5 causa o salto direto. Não truncar o produto em oito bits.
2. Para HP de 1 a 31, subtrair 8 × HP da energia. Apenas o empréstimo da subtração leva ao estado 04. Na igualdade a energia chega a 0, mas o estado imediato permanece 02. No caminho sem empréstimo o jogador recebe a reação de dano em +0E.
3. Se o bit baixo de +04 estiver ligado, a escolta intercepta o choque antes da subtração. No clássico 01 vira 03 e 03 vira 08. No Kai tanto 01 quanto 03 viram 08. Nesses quatro testes a energia ficou em 64.
4. Em todo choque aceito, inclusive com escolta, zerar +0B do controlador, gravar o jogador em +0E, desativar a colisão e encaminhar à resposta de fim do ciclo. A atualização seguinte reduz +10 e espelha o contador em E1AF. Se ainda há ciclos recarrega +0B e restaura +09 em 07. No último, inicia a derrota. O choque não usa um dano fixo contra a AYAKO.

Os seis testes de ciclo cheio tiveram destruição imediata de 1P. Em outros seis, com HP ajustado para 1 e energia para 64, 1P ficou com 56 e a chefe perdeu um ciclo. Foram também realizados seis ensaios adicionais por engine em AYAKO I para igualdade, excesso, 32 HP, escoltas 01 e 03 e último ciclo. Na igualdade, após o primeiro contato a energia ficou zerada sem destruição. No 1943 o choque seguinte com a chefe ocorreu no tick 50. No Kai o registro de projétil F080 causou a destruição no tick 48. Estes ticks são locais ao checkpoint, não durações universais.

## Caixas e fórmulas

Endereços e deslocamentos são hexadecimais. Distâncias e HP são decimais. A é o controlador, P é o avião e T o registro do tiro. Os dois eixos devem passar simultaneamente. A igualdade pertence à área de impacto.

| Teste | Eixo horizontal | Eixo vertical |
|---|---|---|
| Tiro | abs(T[02] − A[02]) ≤ A[0C] + T[06] | abs(T[03] − A[03]) ≤ A[0D] + T[07] |
| Contato | abs((A[02] + 8) − P[22]) ≤ A[0C] + P[10] | abs(P[03] − A[03]) ≤ A[0D] + P[11] |

O jogador tem P[22] = P[02] + 16 em voo normal. Usar o byte nativo quando disponível. O Z80 soma e compara em oito bits. O retângulo das asas tem raios 80 e 16. O da fuselagem tem 16 e 64. O controlador começa com asas. Quando +11 é ímpar, ele troca de região e soma −16 a +03 ao entrar na fuselagem ou +16 na volta. Com ROT270, a fuselagem fica 16 pixels abaixo, descontado o deslocamento do chefe. O temporizador é recarregado com C8 no 1943 e 64 hex no Kai. Usar o estado do controlador em lugar de uma troca rígida por quadro de vídeo.

Na imagem do MAME de 224 × 256, usei o centro lógico da célula em +8, com x = A[02] − 8 e y = 247 − A[03]. A projeção da região inativa serve para comparar as duas sobre a mesma pose. O cálculo do acerto usa as fórmulas de RAM acima, sem depender da imagem. Os centros de geometria.csv valem para as amostras mostradas. A área acompanha o controlador.

| Região | Raios próprios | Com tiro normal | Com avião sozinho |
|---|---|---|---|
| Asas | ±80 / ±16 | ±88 / ±24 | ±87 / ±21 |
| Fuselagem | ±16 / ±64 | ±24 / ±72 | ±23 / ±69 |

A região +0C/+0D é compartilhada entre tiro e contato. Só uma vale na passagem. O ramo comum exige E131 par e o controlador apto. Os tiros em estado 02 são verificados primeiro. Um impacto válido encerra a passagem para esse alvo. Se nenhum tiro for aceito, tenta contato de 1P e depois de 2P. Com o subtipo do controlador igual a zero e P[07] zerado, o contato é descartado. Por isso as campanhas com invencibilidade não demonstravam esse dano.

## Referências Z80

| Trecho | 1943 | Kai |
|---|---|---|
| Banco 0, modelo do controlador | AA74 | AB3D |
| Banco 0, troca de caixa | AABD–AAE3 | AB86–ABAC |
| Banco 0, decremento do ciclo e recarga | AB09–AB1D | ABD5–ABE9 |
| Fixo, paridade e elegibilidade | 5647–5685 | 5753–5791 |
| Fixo, sobreposição do tiro | 5688–56B7 | 5794–57C3 |
| Fixo, contato e elegibilidade de P | 571C–576D | 5828–5879 |
| Fixo, escolta | 576F–578F | 587B–5890 |
| Fixo, dano a P e destruição | 5792–57BB | 5893–58BC |
| Fixo, zerar HP do chefe e gravar jogador | 57BE–57CA | 58BF–58CB |
| Fixo, encaminhamento à resposta | 5973 | 5A83 |

Os endereços dos CSVs de escrita registram o PC após a instrução. Por exemplo, a escrita de HP em 57BE aparece como 57C2 e a de 58BF como 58C3.

## Proveniência e reprodução

Os ensaios partiram dos seis checkpoints antigos de 1943h10111 e 1943h11000, que usam arte cruzada. O coletor conferiu a identidade do programa da CPU principal com 1943h10000 e 1943h11111 nos registros D08. O painel usa os PNGs já existentes em ayako_02. As posições do avião foram controladas em RAM e a invencibilidade do teste anterior foi retirada para os choques. As variantes alteram energia, HP, ciclos e estado da escolta conforme o nome. Nenhuma ROM ou estado original foi regravado.

Cada ensaio de limite posicionou no instante do teste um tiro normal de força 1 e raios 8 / 8 ou o avião com raios 7 / 5. Foram sete verificações por região e por encontro. Em cada eixo, um pixel além falhou. O canto no limite dos dois eixos acertou. Houve ainda a verificação de tiro e avião simultâneos. Nos 12 casos simultâneos o tiro prevaleceu. Para as demais armas, os raios são leituras dos registros históricos gifs_armas_01, inclusive opções antes forçadas por cheat. Os limites dessas armas são deduções do código. Os impactos de geometria.csv vêm dos 42 ensaios históricos de tiro normal. A identificação da escolta veio da rotina do jogador e dos estados de RAM, sem depender da coleta de um item durante a batalha.

A partir da raiz de F:\mame-src, uma tarefa por vez, para repetir os testes e depois reconstruir o painel, use

```
python capture_scripts/console_refs/tarefa_limitada.py --seconds 600 --build-processes 4 capture_scripts/ayako_contato.py
python capture_scripts/console_refs/tarefa_limitada.py --seconds 120 capture_scripts/ayako_contato_relatorio.py
```

O limite de processos acomoda o emulador como filho do coletor. Cada instância termina antes da próxima. O ensaio se concentra em 1P. A ordem de 2P foi conferida no assembly.
