# Disassembly e confirmação dos itens

Atualização posterior: [condições consolidadas e pranchas](../segredos_01/index.html).
Os seis casos da dificuldade1 estão concluídos. Há duas coletas naturais de
gatinho noKai; libélula exige8créditos; morango/barril/vaca e broto tiveram
suas rotinas identificadas. O robô09F permanece sem geração nativa confirmada
no1943 e é componente do laser noKai. As notas iniciais abaixo preservam o
histórico da investigação e foram ampliadas pelo levantamento consolidado.

O disassembly ajuda a explicar as regras; a gravação mostra quando elas são
executadas e como aparecem na tela. Os dois trabalhos se complementam.
Não é necessário esperar terminar as96 campanhas para consultar o código.

## O que já foi extraído

Para cada ROM há uma área fixa de32KiB e oito bancos de16KiB:

- [1943, área fixa](disassembly/1943h10000/fixed.asm)
- [Kai, área fixa](disassembly/1943h11111/fixed.asm)
- Bancos0–7 nas mesmas pastas; a janela dos bancos começa em8000.
- [Hashes e inventário](disassembly/inventory.json)

As listagens são exploratórias. Uma tabela de animação ou de ponteiros também
pode aparecer como instruções: é preciso delimitar dados e rotinas antes de
chamar isso de disassembly anotado completo. Endereço sem banco é ambíguo na
janela8000–BFFF. Não são os fontes originais recuperados.

## Regras já localizadas

| Regra | 1943 | Kai | Evidência |
|---|---|---|---|
| Inicialização dos16 níveis | Tabela096A | Tabela08CA | Quatro bytes por nível; índiceE1D7; DIP usa quatro bits |
| Desconto natural de energia | Banco1, escrita89A1 | Banco1, escrita89A5 | Subtrai1 e grava emIX+06; registro dinâmico informa o PC seguinte |
| Seleção do efeito de contato | 57CD, tabela57E5 | 58CE, tabela58E6 | Usa o nibble baixo deIX+0A e o jogador emIY |
| Energia+8 | 5803 | 5906 | Soma8, limita pela capacidadeE12F |
| Tanque cheio | 5824 | 5927 | CopiaE12F para a energia do jogador |
| Energia+24 | 5836 | 5939 | Soma24, limita pela capacidadeE12F |
| Shot Gun | 586C | 596F | 1943 muda02→03; Kai precisa ser tratado pela própria rotina |
| Laser | 58BE | 59BC | 1943 escreve10; Kai verifica a arma atual e pode passar10→30 |

No1943, os tipos de contato1,3,4 correspondem às três rotinas de energia acima;
6 é Shot Gun;7 grava arma04;8 grava08;9 grava01;10 grava10.
Isso identifica efeitos, não os nomes de todos os desenhos.

O contador da drenagem também está explícito: banco1,8711 no1943 e8715 noKai
incrementamIX+0D; ao chegar aA0(160), chamam a rotina que desconta1 e zera o
contador. O trecho anterior pode desviar conforme o estado do jogador, por isso
o analisador separa intervalos que atravessam trechos sem controle. O fato de
essa constante estar no código não substitui conferir as condições de chamada.

No1943, capacidade começa em40hex(64), escrita fixa0F33. Ao calcular o resultado,
4C4E–4C5C usaE450 para buscar uma linha de3bytes em4DD3 e atualizarE12F.
O primeiro byte dessas linhas é40,40,48,48,48,50,50,50,58,58,58,60,60,60,68,68.
Essa atualização ocorre no resultado e não deve ser confundida com a capacidade
de entrada da mesma fase. NoKai, a consulta equivalente está em4A73–4A81,
tabela4C15. Os outros dois bytes dessas linhas dependem do fluxo de resultado;
não foram rotulados apenas por parecerem quantidades de energia.

O campo+1C é referência de sequência/animação em diversos atores observados;
não deve ser usado como filtro universal de colisão. Um item coletado na fase2
usou referência723C, fora da família dos aviões pequenos. A captura inicial
o preservou na RAM mesmo sem gerar o aviso de item em tempo real.

Flags+09 bit1 habilitam a verificação contra os tiros na rotina comum;
bit0 habilita contato com o jogador. O nibble baixo de+0A seleciona o efeito.
Um objeto invisível pode depender de contato, de disparo ou de uma transição de
flags: não presumir que todo gráfico000 seja um alvo secreto atingível.
O controlador das Ayakoes também pode ter gráfico000.

## Confirmações na primeira campanha em andamento

1943, dificuldade1,1P:

- Quadro12950: arma00→01 emF251; PC58B5; atorF600, jogadorF200.
- Quadro13642: energia47→55 emF206; PC580F; atorF600, jogadorF200.

Essas escritas ocorrem nas rotinas nativas de coleta. Não foram injetadas pelo
coletor. O desenho e o nome exato de cada objeto ainda precisam ser cruzados.

O gatinho tem referência gráfica conhecida5C4/5C5/5CC/5CD, paleta9. O usuário
já o reconheceu em material anterior. Borboleta/libélula, robô armado, morango e
barril permanecem objetivos desta investigação; não estão confirmados por este
documento. Há também uma rotina771C condicionada aE312≥8 e que chama o alocador
de atores. E312 é usado pelo fluxo de créditos; falta associar esse evento a um
objeto e delimitar o contexto antes de atribuir-lhe um nome.

O levantamento anterior [GATINHO_DA_SORTE.md](../GATINHO_DA_SORTE.md) já confirmou
o efeito do gatinho em ensaios com o template nativo:10 no1943 e50 noKai.
Também localizou a condição de geração: rotina7254 no1943 e73B6 noKai consultam
o valor anterior deE00E e somam0x99(153); só criam o item quando o nibble baixo
do valor anterior é0. No1943, o caminho de bônus+15=08 leva à rotina; noKai,
esse marcador tem outro destino, explicado abaixo. Isso não equivale a uma coleta natural
do gatinho nesta nova campanha.

A leitura desta rodada já esclareceu uma diferença da tabela: noKai, o marcador08
aponta para73D2, que copia o template7401; não para a rotina rara73B6 que usa73E1.
As referências à rotina rara existem em sete posições dos bancos de eventos2 e5:
8724,8FE8,94CE,9792,AA28 no banco2;875E,A828 no banco5. No1943, há referências
equivalentes em875A,8FDC,943E,971A,A998 no banco2;8734,A864 no banco5, além da
tabela de bônus. Essas posições são **locais dos ponteiros no programa**, não
coordenadas da tela nem quadros de aparição. Falta associá-las às fases/rolagem.

O coletor posterior à primeira campanha também registra as consultas deE00E
feitas por essas rotinas (`cat_spawn_roll`), distinguindo condição favorável,
criação efetiva e coleta. A primeira campanha conservaE00E na RAM a cada quadro.

Primeira consulta observada pelo novo tap:D01/2P, fase2, intervalo11351,
UPPER41727/LOWER12747. E00E foi de0x4D para0xE6; como o nibble baixo anterior
eraD, o programa não criou o gatinho. É uma tentativa nativa de geração,
**não uma aparição**. Registro em
`campaign/1943h10000/D01/P2/eventos.csv`, evento `cat_spawn_roll`.

## Como conferir a coleta

Cruzar o ator antes do contato, a rotina executada e a mudança de arma, energia,
pontuação ou estado. Som07 isolado não basta. Desaparecimento isolado também não.
O analisador grava `coletas_confirmadas.json` para efeitos de energia/arma e
`itens_ram.json` para os candidatos reconstruídos de todos os quadros. Os demais
efeitos continuam para qualificação; o arquivo não é uma lista completa de todos
os itens coletados.

Captura e análise pesadas são sequenciais, sob o mesmo limite de CPU. A fila e
seu progresso ficam em [index.html](index.html). Nenhuma campanha foi declarada
concluída apenas por alcançar uma fase.
