# Campanhas, dificuldades e itens secretos

**Fechamento das 58 campanhas** · [Painel com filtros](comparativo_58.html) · [Análise comportamental para o port](CONSOLIDACAO_58.md) · [Seis tabelas de consulta](consolidacao_58/)

As 58 partidas estão completas. As seções de planejamento abaixo preservam o
histórico da coleta. Para os totais finais, use a consolidação.

O [estudo da mira e da prioridade dos impactos](MIRA_E_COLISAO.md) reúne
as regras das duas engines e exemplos cooperativos conferidos na RAM.

## Escopo autorizado

O plano revisto em 24/12/2026 tem **58 campanhas**, cada uma com 16 fases.
Em cada dificuldade roda primeiro o 1943 e depois o Kai.

| Dificuldades na ordem de execução | Modos em cada jogo | Campanhas |
|---|---|---:|
| 1, 16, 2, 15, 3, 14, 4, 13 | 1P, 2P sozinho e ambos | 48 |
| 6, 8, 9, 10, 11 | Apenas 1P | 10 |

As dificuldades 5, 7 e 12 ficam fora das partidas programadas. A tabela do
programa conserva os parâmetros dos 16 níveis. Ao comparar os modos de jogadores,
usar as oito dificuldades da primeira linha. Os demais casos cobrem apenas 1P.
O Kai usado é o híbrido
com as 16 fases, não a versão comercial resumida.

ROMs canônicas: `1943h10000` (inglês, engine/arte/paletas1943) e `1943h11111`
(inglês, engine/arte/paletasKai). Arte de outra engine pode reutilizar códigos
com aparência diferente; não identificar um objeto apenas pelo número gráfico.

O [levantamento de código e itens](DISASSEMBLY_E_ITENS.md) relaciona as rotinas,
as primeiras coletas confirmadas e as condições conhecidas do gatinho.
Atualização posterior: [condições dos segredos](../segredos_01/index.html),
com os seis casos da dificuldade 1, duas coletas naturais do gatinho e libélula
condicionada a 8 créditos. O [Mobi-chan](../segredos_01/MOBI.md) foi localizado
posteriormente: sua animação usa `0C6/0C7/0CE/0CF`; a antiga busca restrita a
`09F` era insuficiente. A primeira auditoria dos 16 casos completos encontrou
26 criações naturais e 21 abates ligados a tiros, com 100.000 pontos confirmados
em um exemplo de cada engine. Essas contagens são daquele fechamento parcial.

O estado real está em [index.html](index.html) e [fila.json](fila.json).
Uma campanha só é concluída depois de passar pelas 16 fases, chegar ao retorno
final e conferir os fluxos gravados. Pilotos de 3000 quadros não contam.

A [passagem técnica](../../capture_scripts/DIFICULDADES_MEMORIA.md) registra
as decisões, as versões e as pendências para outro colega continuar.

## Organização

`campaign/<rom>/D01..D16/P1|P2|P3/`:

- `metadados.json`: configuração, protocolo e hash do coletor utilizado.
- `ram.zlib`: RAM em todos os quadros, sem omissões.
- `dma.zlib`: conteúdo de sprites em cada DMA efetivo.
- `inputs.bin`: comandos aplicados em todos os quadros.
- `eventos.csv`: energia, armas, estados dos atores, possíveis itens e contatos.
- `f*.png`: início das fases e novos gráficos candidatos a item, até500 porcampanha.
  Nas capturas posteriores à primeira, a imagem de item é deduplicada por
  gráfico/paleta/tipo, reservando espaço para fases e gatinho; todos os encontros
  continuam noCSV e naRAM, mesmo quando o desenho já foi fotografado.
- `fase_*.sta`, `checkpoint.sta`, `continuar.sta`: estados para investigação posterior.
- `analise.json`, `energia.json`, `itens.json`: resultados da análise pós-campanha.
- `condicoes_segredos.json`: nas análises posteriores à descoberta do Mobi,
  reúne os testes nativos do gatinho e do robô e as criações identificadas do
  Mobi. `available_taps` informa se cada teste estava instrumentado no coletor
  efetivamente utilizado. Não interpretar ausência de instrumentação como
  ausência do segredo. Teste favorável, criação e abate são evidências distintas.
  As próximas capturas registram `E009` anterior/novo, elegibilidade e slots
  livres no teste do Mobi; o caso já em execução mantém seu coletor original.
- `itens_ram.json`: candidatos reconstruídos de todos os quadros, incluindo os
  não classificados durante a primeira captura; `coletas_confirmadas.json`:
  efeitos confirmados nas rotinas nativas de energia/arma e ator anterior.
- `atores_por_segundo.jsonl`: índice dos atores. Os movimentos completos continuam
  disponíveis nos registros de cada quadro; o índice de um segundo não os substitui.
- `atores_instancias.json`: início, fim, construtor, referência ao catálogo antigo,
  rank na criação e evolução bruta de+0B de cada instância. A referência ao catálogo
  só é aplicada se os programas das duas ROMs tiverem o mesmo hash; os rótulos
  visuais antigos usavam arte cruzada e não são confirmados pela igualdade do código.
- `projeteis_inimigos.json`: instâncias e duração dos projéteis inimigos. Nas
  capturas posteriores à primeira, o tap de criação também registra o emissor;
  a primeira mantém a trajetória na RAM, sem afirmar a origem individual.

`pilot_02` e `pilot_03` são verificações curtas de configuração. O `pilot_01`
falhou e não serve como campanha. `pilot_02/.../P2` começou com dois jogadores e
também não serve como teste de 2P sozinho. Os casos válidos constam da memória.

Após cada campanha analisada, [comparacao_campanhas.csv](comparacao_campanhas.csv)
reúne os resultados válidos de energia, drenagem e contagens;
[comparacao_modelos.csv](comparacao_modelos.csv) compara as instâncias por fase e
modelo. Os arquivos podem ser abertos no Excel. O campo+0B continua rotulado como
bruto: só deve ser chamado deHP nas famílias já qualificadas por suas rotinas.
O valor inicial dessa tabela é o primeiro snapshot e pode já incluir um impacto
no quadro de criação; as escritas nativas de+0B noCSV preservam o detalhe para
qualificar a resistência original. Mínimo0 ou desaparecimento não provam morte:
a limpeza de uma transição também remove atores.
`nascimentos_sem_snapshot.json` preserva os nascimentos doCSV que não chegaram
ativos ao snapshot seguinte, inclusive ocupações muito curtas. As contagens de
instâncias com snapshot não substituem a contagem desses eventos nativos.

## Preservação do comportamento

Convenção dos quadros: RAMn é a leitura no aviso de quadro; comandosn são
aplicados depois dessa leitura para a execução seguinte. Um tap nativo rotulado
n ocorre entre essa leitura e a RAMn+1. O analisador mantém o número original do
evento e informa `ram_frame_after_effect=n+1` nas coletas. Comparar quadros pela
mesma convenção, sem confundir o contador do evento com o snapshot seguinte.

Sem frameskip, sem áudio, sem cheats externos. Invencibilidade aplicada apenas
aos jogadores solicitados. Energia continua diminuindo naturalmente; ao ficar
abaixo de9, recebe reposição de emergência registrada separadamente. Não se
forçam armas, temporizadores de armas, itens, HP de inimigos, fase ou rank.

Start2 inicia os dois aviões no jogo. Para preparar 2P sozinho, uma única vez,
antes da decolagem, apaga-se o registro do1P. A intervenção fica no CSV e nos
metadados. É uma preparação instrumental, não uma partida 2P nativa sem ajustes;
não afirmar que todos os efeitos globais são idênticos sem conferir as rotinas.

O controle automático tenta recolher os itens por aproximação normal. Prioriza
alvos atingíveis sem gráfico e registra candidatos a segredo; isso não garante
achar todos os segredos de uma passagem. O primeiro intervalo de1800 quadros
após assumir o controle fica sem tiro, salvo movimento para buscar item.
Depois usa tiro pulsado e mira nos alvos; não altera a resistência deles.

Gatinho conhecido: códigos `5C4/5C5/5CC/5CD`, paleta 9. As identidades e
condições de morango, barril, vaca, broto, libélula e Mobi-chan estão no
[levantamento dos segredos](../segredos_01/CONDICOES.md). Código visual, som ou
desaparecimento isolados não provam coleta: cruzar contato, rotina e efeito em
energia/arma/pontuação. Mobi e libélula são alvos de tiro, não itens recolhidos
por contato.

Invencibilidade mascara dano recebido. Reposição de energia altera a sobrevivência
e deve ser excluída do cálculo da drenagem. O campo+0B não é HP universal.

## Disassembly

`disassembly/<rom>/fixed.asm` e `bank0.asm` até `bank7.asm`: listagens exploratórias
Z80 por banco, com binários e hashes. Dados também podem aparecer decodificados
como instruções; isso não é o código-fonte original recuperado ou uma desmontagem
integralmente anotada. A execução ajuda a identificar entradas de rotinas reais.

`parametros_dificuldade.csv`: 16 linhas por engine da tabela nativa de inicialização.
Os nomes das colunas indicam os endereços de destino, não significados ainda não
comprovados. `rotinas_energia.json`: assinatura do desconto de energia e PC do tap.
Na verificação inicial do1943 mais fácil: energia inicial64 e intervalo observado
de160 quadros por ponto. Isso não foi generalizado a todos os níveis.

## CPU e continuidade

[Monitor da captura](monitor.html) e [diagnóstico atual](monitor.json): vigia
leve verifica os quadros a cada 10 segundos e alerta após 60 segundos sem
avanço. O horário em que a fila ou o HTML foi regravado não comprova avanço.
Clique em Atualizar para obter uma leitura nova. Paradas e recuperações ficam
em `monitor_eventos.jsonl`. O vigia não reinicia campanhas incompletas e só
ajusta afinidade dos nossos processos ociosos quando detecta disputa de núcleo,
preservando a cota de CPU e a execução de uma única tarefa pesada.

Se o coordenador encerrar inesperadamente, o vigia pode retomá-lo quando não
houver outro trabalhador limitado ativo e a última captura estiver concluída,
para analisar os dados já gravados. Pausas solicitadas e capturas parciais não
são reiniciadas. Bloqueios temporários ao publicar o HTML são registrados em
`painel_erros.jsonl` e não encerram a fila; a publicação será tentada novamente.

Somente um emulador ou analisador pesado por vez. Cada trabalhador e seus filhos
ficam no mesmo limite Windows: 25% de um núcleo lógico, equivalente a2,08% do
total neste notebook de12 processadores lógicos, afinidade em um processador e
prioridade ociosa. O limite é agregado, não por filho.

`capture_scripts/dificuldades_fila.py` coordena a fila e atualiza o índice a cada
10 segundos. Para pausar entre campanhas, criar `PAUSAR.txt` nesta pasta; remover
para continuar. Uma captura em andamento termina normalmente antes da pausa.
A fila para em erro ou com menos de15GiB livres. Os estados permitem investigação,
mas não existe retomada automática no meio de uma campanha interrompida.

O total atual está em `fila.json`. Os fechamentos históricos com denominador 96
registram o plano anterior.
Nenhum commit/push desta etapa foi solicitado.
