# Paletas do cenário de 1943 e 1943 Kai

[Abrir painel](index.html) · [Todos os trechos](fases.csv) · [Linhas, posições e quadros](uso_bg.csv) · [Tabelas de consulta](ordem_hardware.csv) · [Cores físicas](indices_rgb.csv)

As ROMs 1943h10000 e 1943h11111 usam a mesma sequência de 64 índices de fundo nas PROMs RGB. Há 60 cores RGB distintas. Mudam 38 posições da tabela de UPPER (linhas 7, A, B, C) e 85 de LOWER (0, 3, 6, 8, 9, A, B). Dentro da campanha as tabelas permanecem fixas. Cada tile escolhe sua linha.

## Ordem no hardware

- Todos os índices de cor, linhas, colunas e endereços desta tabela e dos arquivos de consulta são hexadecimais. Fases, contagens e quadros são decimais. Os arquivos de diagnóstico com sufixo _cores.csv ou _codigos.csv usam o número da linha em decimal.
- As primeiras 64 entradas das PROMs em 000, 100 e 200 fornecem R, G e B. Cada canal combina os pesos 14, 31, 67 e 143, em decimal, conforme o driver local. Os arquivos BG.rgb têm 192 bytes na ordem R, G, B por índice de 00 a 3F.
- UPPER usa gfx2 e a primeira metade de tilerom. LOWER usa gfx3 e a segunda metade. Os bits 2 a 5 do atributo do tile escolhem a linha de 0 a F. A coluna corresponde ao pixel de 4 bits. A posição é linha × 16 + coluna.
- Em UPPER, combine o nibble baixo da PROM 400 com os dois bits baixos da PROM 500 deslocados quatro posições à esquerda. Em LOWER, use 600 e 700. Os endereços são relativos ao bloco proms da ROM. As bases na tabela de canetas do MAME são 080 e 180.
- Os arquivos LUT guardam os 256 índices resultantes por plano na ordem 00 a FF. Os GIFs de 16 × 16 preservam esses mesmos bytes como índices e a paleta física de 64 RGB, sem compactar cores iguais. Coordenada X é coluna e Y é linha. O índice 0F é transparente apenas na composição de UPPER. Os GIFs mantêm o RGB original, sem canal alfa. 00, 1F, 2F e 3F também são pretos.
- Em ordem_hardware.csv, a transparência vale 1 para o índice 0F em UPPER. Em uso_bg.csv, colunas_lidas inclui pixels transparentes e colunas_opacas os exclui. indices_opacos segue a ordem das colunas correspondentes, inclusive repetições. Um índice opaco do LOWER permanece na lista mesmo quando o UPPER cobre o local.

## Fases de combate

Cada célula mostra as linhas com pelo menos uma posição opaca no trecho. Os mergulhos, resultados, espera no porta-aviões e decolagens têm registros próprios no painel. SORYU e YAMATO tiveram segunda passagem na superfície do Kai com as mesmas linhas.

| Fase | Trecho | 1943 UPPER | 1943 LOWER | Kai UPPER | Kai LOWER |
|---|---|---|---|---|---|
| 1 TONE | Céu | 0 3 | 3 | 0 A | 0 |
| 1 TONE | Superfície | 0 | 0 | 0 | 8 |
| 2 KAGA | Céu | 0 3 | 3 B | 0 3 | 0 A |
| 2 KAGA | Superfície | 0 | 0 | 0 | 8 |
| 3 AYAKO I | Céu | 0 3 8 | 3 B C D E | 0 3 8 C | 0 8 C |
| 4 FUSO | Céu | 0 3 | 3 | 0 A | 0 |
| 4 FUSO | Superfície | 0 | 0 | 0 | 8 |
| 5 AKAGI | Céu | 0 3 | 3 B | 0 3 | 0 A |
| 5 AKAGI | Superfície | 0 | 0 | 0 | 8 |
| 6 DAIHIRYU I | Céu | 0 3 | 3 B C D | 0 B | 0 3 C |
| 7 ISE | Céu | 0 3 | 3 B | 0 3 | 0 A |
| 7 ISE | Superfície | 0 | 0 | 0 | 8 |
| 8 HIRYU | Céu | 0 3 | 3 | 0 A | 0 |
| 8 HIRYU | Superfície | 0 | 0 | 0 | 8 |
| 9 AYAKO II | Céu | 0 1 3 | 3 B | 0 1 3 | 0 A C |
| 10 MUTSU | Céu | 0 3 | 3 | 0 A | 0 |
| 10 MUTSU | Superfície | 0 | 0 | 0 | 8 |
| 11 DAIHIRYU II | Céu | 0 3 | 3 B C D E | 0 C | 0 8 C |
| 12 YAMASHIRO | Céu | 0 3 | 3 B C D | 0 B | 0 3 C |
| 12 YAMASHIRO | Superfície | 0 | 0 | 0 | 8 |
| 13 SORYU | Céu | 0 3 | 3 | 0 A | 0 |
| 13 SORYU | Superfície | 0 | 0 | 0 | 8 |
| 14 AYAKO III | Céu | 0 3 9 | 3 B D | 0 3 9 | 0 A C |
| 15 NAGATO | Céu | 0 3 | 3 B C D E | 0 C | 0 8 C |
| 15 NAGATO | Superfície | 0 | 0 | 0 | 8 |
| 16 YAMATO | Céu | 0 3 | 3 B C D | 0 B | 0 3 C |
| 16 YAMATO | Superfície | 0 | 0 | 0 | 8 |
|  FINAL | Final | 7 | 1 4 5 6 F | 7 | 1 6 F |

## Alcance e método

As duas campanhas já gravadas de D08, 1P, têm 16 fases cada. O intervalo da entrada da fase 1 até o último quadro anterior ao retorno à fase 1 abrange 163.075 quadros de 1943 e 303.147 de Kai, incluindo o final e a espera inicial longa do Kai. Não há nova partida. O foco são os bancos de cenário. Outros modos, rotas e durações podem mudar as posições efetivamente utilizadas.

As fronteiras seguem E450 e o estado de 1P em F208. O estado 10 identifica a decolagem. A passagem para 02 inicia o céu sob controle. 08 inicia o mergulho e o retorno a 02 inicia a superfície. O estado 0C inicia a seção de resultado. As fases de AYAKO e DAIHIRYU permanecem no céu inclusive durante o combate contra o chefe. O trecho de resultado também inclui o retorno ao porta-aviões antes da próxima fase.

Para cada quadro de RAM, o cálculo usa D800–D804 e a última transferência de sprites anterior ao registro, com as flags de camada amostradas naquele instante. Reconstitui a janela 256 × 224 antes de ROT270, com recorte e inversões dos tiles de 32 × 32. Cada plano é medido separadamente, antes de coberturas por outro plano, texto ou objetos. Duas leituras independentes do recorte foram confrontadas para as máscaras de linhas. A flag de camada é uma amostra por transferência, sem resolução de mudanças dentro de uma linha de varredura.

As informações auxiliares de sprites consideram os pixels não transparentes, prioridade entre objetos, PROM de prioridade sobre UPPER e caracteres. A tabela de caracteres inclui entradas com desenho ativo. Os dois GIFs originais fornecidos para os objetos coincidiram em todas as 256 posições de cada ROM e ficaram intactos.

Fontes locais no projeto MAME incluem src/mame/capcom/1943.cpp, 1943_v.cpp, os dois XML de configuração e os arquivos de RAM e DMA em captures/dificuldades_01/campaign. Os scripts paletas_fases.py e paletas_fases.c fazem a leitura. paletas_relatorio.py e paletas_fases.html geram o relatório sob o limitador de CPU.
