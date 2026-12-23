# YAMATO, TOTAKU e TOTAKU KAI lado a lado

[Abrir comparação com alternância de marcações](index.html) · [Imagem marcada](tres_navios_marcados.png) · [Imagem limpa](tres_navios_limpos.png) · [Fontes e coordenadas](marcacoes.json)

Montagem exclusivamente do material já coletado, sem executar os jogos ou fazer novos testes. Processamento sequencial por `tarefa_limitada.py`, com limite nominal de 2,08% da CPU total neste notebook.

## Marcações

- **Vermelho F1–F4:** quatro canhões da popa do arcade ausentes nas duas TOTAKUs PCE. A identificação visual do usuário foi localizada nos registros 1–4 da tabela arcade.
- **Amarelo 1–11:** posições sem armamento na TOTAKU e com armamento na TOTAKU KAI. São 6 pequenos, 4 médios e 1 grande. Números com traço no painel central indicam ausência. A numeração mantém a ordem da prancha anterior.
- **Amarelo 1 / TK07:** canhão grande entre a segunda bateria dianteira e o centro de controle; presente no arcade e na KAI, omitido na TOTAKU. O arcade recebeu também o número 1 para evidenciar a restauração.
- **Ciano N1/N2:** par dianteiro nas duas TOTAKUs, entre as duas baterias grandes da proa. Não há par na mesma região da YAMATO mostrada. Isto identifica uma diferença de disposição; não prova que o port criou novos tipos de entidades ou que não deslocou canhões de outra região.
- **Vermelho L:** faixa externa com quatro pares no arcade, nenhum na TOTAKU e três na KAI. A distribuição e o espaçamento mudam; não foi atribuída arbitrariamente uma das quatro filas como a que falta na KAI.

As onze posições adicionais são relativas à **TOTAKU reduzida do PCE**, não onze novidades frente ao arcade. Há restaurações, mudanças de distribuição e regiões ainda sem associação individual segura.

## Contagens que precisam permanecer distintas

| Referência | Armamentos | Alvo central condicional adicional | Registros contados |
|---|---:|---:|---:|
| YAMATO arcade usada nesta montagem | 31 | Não incluído como um 32º registro | 31 |
| TOTAKU PCE | 16 | 1 | 17 |
| TOTAKU KAI PCE | 27 | 1 | 28 |

O AF2D central do PCE começa sem colisão e é habilitado no fim do combate. Não foi desenhado como um canhão adicional na prancha. Comparar somente 31, 17 e 28 sem essa distinção mistura armamentos e um alvo lógico condicional.

## Construção e fontes

Arcade: `1943h10111` (**engine 1943, arte/paletas Kai**), cadastro antigo `captures/mesa_percentual_01/dados.json` e fluxo antigo `catalogacao_01/ram.zlib`. As posições foram registradas com UPPER scroll D800/D801 e deslocamento lateral D802, respeitando ROT270. As 31 armas foram compostas a partir de amostras nativas em que suas posições já estavam visíveis; imagens 16×16 ou grupos de quatro células conforme os registros existentes. Intervalo mundial reconstruído: 31968–32512.

PCE: casco TOTAKU em `fase_07/coleta_01/f012000.state`; casco KAI em `fase_12/coleta_01/f006600.state`, com a extremidade da popa completada de `f006000.state` a partir da linha 480 da montagem. O estado f006600 conserva a proa que faltava na prancha anterior. Na faixa de 704 tiles comparada, ele coincide em 689 índices planares com a referência normal; as 15 diferenças restantes motivaram completar a popa pelo outro estado. Não interpretar esse resultado como comparação exaustiva de toda animação ou de todas as cores.

Armamentos PCE: estados catalogados f010500 (normal) e f005100 (KAI), descritores de metasprite e posições relativas ao AF2D. Registro do casco medido por Y do objeto + BYR: 408 na normal e 24 na KAI. A estimativa visual 414/30 usada no desenho anterior foi substituída nesta nova montagem; diferença de seis pixels, sem alterar coordenadas relativas ou contagem dos canhões.

Pixels ampliados exatamente 2×, sem igualar artificialmente o tamanho dos navios. As cores azuis do mar foram substituídas por azul escuro uniforme para facilitar a leitura; casco, canhões e sombra preta permanecem. Orientações das armas são de momentos diferentes, conforme os estados reutilizados. Não é um quadro nativo único.
