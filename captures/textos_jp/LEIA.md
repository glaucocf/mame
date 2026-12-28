# Mensagens japonesas de 1943 e de 1943 Kai

[Abrir o painel](index.html) · [Mensagens brancas](textos_brancos.csv) · [Dados em japonês](mensagens.json) · [PNG](png/)

## Uso na engine

A apresentação usa três linhas. A do meio contém o nome do alvo. A vitória usa quatro linhas, com nome na segunda, verbo na terceira e taxa na quarta. Na derrota a taxa passa à segunda linha e o nome some. A ordem de repetir o ataque é condicional. Em 1943 e Kai, AYAKO I, II e III exibem 亜也虎 e os dois DAIHIRYUs exibem 大飛龍. Manter o identificador do encontro separado do texto.

- A linha de preparação termina em ル no arcade e ル！ no PCE. A aparição é progressiva. F600, F700 e F900 no PCE mostram momentos diferentes. Em F700 os três elementos aparecem juntos.
- A primeira frase de mergulho usa ワレ e 発見セリ. A segunda usa コレヨリ e 攻撃ニウツル. O arcade reparte as frases em quatro linhas. A tomada do PCE do índice 1 mostra duas linhas. Na amostra direta de índice 4 só foi observada a primeira linha completa. A ordem de desenho pode causar lacunas.
- Na vitória, reproduzir 撃沈 para os navios. Usar 撃墜 para AYAKO e DAIHIRYU no arcade. O PCE usa 撃破 para aviões, fortaleza, trem e bateria terrestre. Em todos esses casos 破壊率 acompanha o número. A taxa é uma variável. Na derrota, 残念 e o sinal de exclamação após 作戦失敗 são próprios das versões arcade observadas.
- RIKAKU e RIJU vêm da pesquisa histórica do usuário em C:/Users/glauc/OneDrive/Imagens/Games/194x/Bosses/z-index.html. O PCE confirmou GANRYO (ガンリョウ), entre outros. A coluna de alternativas de [nomes.csv](nomes.csv) não atribui todas as grafias ao HuCard. II e III históricos distinguem a série. O sinal Ⅲ da tela do PCE é uma peça gráfica. Espaços, sinais e quebras foram transcritos em Unicode para consulta, sem pressupor uma codificação textual da ROM.
- Para o índice 11, manter separados o texto mostrado na abertura do PCE (トウタク改), o texto existente em sua rotina de resultado (地上砲台) e a apresentação recuperada na engine. A entrada 12 exibe トウタク改 na consulta de resultado e o trecho gravado a partir de 12 inicia diretamente o combate.

## Evidência do arcade

Conjuntos existentes no disco, de cinco dígitos, 1943h00000 e 1943h01111. A coleta de 1943 é mapa_inv_01 e a do Kai usa jp_kai_dip_f00 e jp_kai_ok_f01 até f15. Cada captura Kai é independente, devido à releitura do DIP na transição. Uma repetição do nome em novo encontro não equivale a uma fase inédita. Foram lidos os 170.331 quadros de 1943 e 520.000 quadros de Kai, preservando as janelas em que os códigos altos da camada de caracteres da área visível mudam.

[arcade.csv](arcade.csv) contém as telas estáveis de 40 ou mais quadros, sem duplicar o título. As colunas início e fim delimitam o quadro completo e estável, sem contar a montagem. Fase 0 indica o título. Cada PNG é cópia do registro original, escolhido dentro dessa janela. O identificador VRAM seleciona o arquivo de 2.048 bytes na pasta vram, no começo da janela. As duas metades correspondem a D000 e D400. A captura contínua anterior forneceu resultados naturais com assistência do jogador. Não foi forçada vitória nas 16 fases de cada arcade. Ausência de um resultado numa fase específica não demonstra ausência do texto no programa.

[arcade_tiles.csv](arcade_tiles.csv) relaciona posição da célula na tela rotacionada, código, paleta e endereço. [glifos_arcade.csv](glifos_arcade.csv) guarda as grades por glifo da esquerda para a direita, de cima para baixo. Os caracteres brancos usam 3 × 3 células e os nomes vermelhos, 4 × 4. A coluna paletas registra as linhas vistas. Os espaços não são glifos. O título é arte composta e está no arquivo de células. Um mesmo kana pode ser desenhado por grades distintas em frases diferentes.

## Evidência do PC Engine

HuCard 1943_Kai_(J).pce. Releituras de coleta_01 de cada um dos 12 índices e trechos selecionados de invenc_laser_01. O coletor anterior selecionava a fase e podia proteger energia. Os estados foram retomados em memória com o mesmo núcleo Beetle PCE Fast. O HuCard e os estados de origem permaneceram intactos. As datas de quadro indicam a coleta específica.

1. Foram conferidos os nomes em F600 e a mensagem completa em F700 dos índices 1 a 11. A tabela de sprites de F700 do trecho retomado coincide com a do registro anterior. O índice 12 não teve uma segunda apresentação no trecho.
2. Os resultados incompletos incluem derrotas com e sem ordem de repetir. O título de derrota sozinho não permite deduzir que a ordem aparecerá. No índice 1, F13216–13275 já tem a taxa. A ordem surge em F13276.
3. Para observar vitórias sem destruir artificialmente alvos, a dezena em RAM de trabalho 1560, endereço da CPU 3560, foi modificada em sessões isoladas. Na imagem local do programa, em 075C, a leitura é seguida de comparação com 07. O mesmo estado de AYAKO deu derrota com 64% e vitória com 74%. O valor 0A seleciona 100%. Os exemplos com 100% são testes de apresentação. Não medem o dano do jogador.
4. Uma vez alcançado o estado de resultado 04 em RAM 0080 de AYAKO, F11594, foram consultados os índices 01 a 0C por 0083 mantendo a taxa em 100%. A tabela do jogo desenhou cada nome e verbo em F11910. Os resultados locais de 1–7, 9, 10 e 12 também foram consultados com a taxa controlada durante a fase correspondente. Em 8 e 11 a vitória documentada provém só da seleção da tabela. [Fortaleza](png/pce/08_sucesso_11910.png) · [CHIJO HODAI](png/pce/11_sucesso_11910.png) · [TOTAKU KAI](png/pce/12_sucesso_11910.png).
5. [pce.csv](pce.csv) indica o procedimento por PNG. [pce_sat.csv](pce_sat.csv) e [glifos_pce.csv](glifos_pce.csv) registram entradas SAT de texto em ordem de leitura, atributos e offsets de VRAM em bytes, diferentes dos endereços do HuCard. O padrão depende da carga de VRAM daquela cena. Por exemplo, 0180 pode representar キ ou 地. Comparar a assinatura e o campo fonte, que indica os arquivos de memória em laboratorio. [pce_janelas.csv](pce_janelas.csv) agrega por composição SAT. Primeiro e último podem abranger ocorrências descontínuas. O total mede quadros e não garante visibilidade durante fades.

A pesquisa cobre as telas da campanha, o título, a aproximação e os resultados encontrados, inclusive frases brancas. Não é uma prova de inexistência de mensagens em rotas não visitadas, modos de serviço, partidas 2P, sequências de derrota total ou conteúdo sem chamada. O encerramento amostrado usa inglês. Menus e créditos em inglês ficam fora do catálogo japonês. Nenhuma alteração foi feita na engine.

## Reprodução

Os programas jp_textos_*.py ficam em F:/mame-src/capture_scripts. Usar o limitador tarefa_limitada.py com uma tarefa por vez. A extração de VRAM do arcade é jp_textos_arcade.py. Os trechos de resultado, navios, índices de tabela e estados auxiliares do PCE foram obtidos por jp_textos_resultados.py, jp_textos_navios.py, jp_textos_tabela.py, jp_textos_blocos.py, jp_textos_janelas.py e jp_textos_extra.py. Os últimos passos para regenerar o painel com os registros presentes são os seguintes.

```powershell
python capture_scripts/console_refs/tarefa_limitada.py --seconds 400 capture_scripts/jp_textos_entrega.py
python capture_scripts/console_refs/tarefa_limitada.py --seconds 400 capture_scripts/jp_textos_glifos.py
```

