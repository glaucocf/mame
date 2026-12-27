# 1942 • Atlas do arcade para o 1943 Hybrid

[Abrir painel local](index.html) · [Fases](fases.csv) · [Ponteiros](ponteiros.csv) · [Inimigos](inimigos.csv) · [DE → PARA](de_para.csv) · [Roteiro por fase](previstos.csv)

A numeração aqui começa em 1. O contador na tela começa em 32. Cada grupo de quatro fases corresponde a uma região. Os nomes e a contagem regressiva também constam no [guia de fases do Arcade Quartermaster](https://arcadequartermaster.com/1942_bosses.html). As tabelas de endereços, impactos e recompensas vêm da 1942.zip local, revisão B, com dificuldade Normal.

## Resultado desta campanha

- A passagem terminou no quadro 235.859. Foram gravadas 1.017 telas de fundo, 32 mapas e quatro recortes do ciclo da Ayako. A leitura independente da ROM reproduziu todos os pixels visíveis. Não houve diferenças nos 30 bytes copiados por faixa durante a rolagem. A comparação com 66 telas completas do MAME inclui a sobreposição dos objetos e do texto.
- Há 13 panoramas visíveis distintos nesta rota. São oito mapas regionais comuns, quatro extensões de chefe e um mapa marítimo compartilhado. A tabela fases.csv dá a primeira ocorrência idêntica em grupo_visivel. As etapas 1 e 2 coincidem nas oito regiões. A etapa 3 também coincide nas regiões ímpares. A etapa 4 inclui o porta-aviões nas pontas.
- As fases comuns percorrem 3.584 pixels. Nas quatro batalhas foram percorridos 4.352 pixels nesta execução. A Ayako apareceu no deslocamento 3.586, quadros 50.425, 109.329, 168.249 e 227.153. Os primeiros três atores entram pelo topo. Em Okinawa a entrada é inferior. Foram registrados exatamente 40, 45, 50 e 55 impactos, de acordo com a tabela da ROM.
- O contador de entradas E165h coincidiu com os registros em todas as fases. Total de 6.676 entradas, incluindo o avião especial e excluindo os quatro controladores das Ayakoes. Foram 297 médios e 58 grandes. Um pedido de médio na tabela pode produzir várias aeronaves. A contagem de comandos não representa o total em voo.
- A média de projéteis inimigos por etapa do bloco foi 113,1 / 114,4 / 129,3 / 24,8. A segunda nem sempre supera a primeira. Os 198 disparos das etapas marítimas vieram durante a presença dos grandes. A rotina regular 5109h consulta E16Bh, mas a de 56F2h usa controles próprios. O total de 3.052 considera a entrada em estado 01h. O estado 19h, usado em efeitos da batalha da Ayako, ficou fora.
- Houve 52 grupos de cinco e 30 de dez. Foram registrados 69 POWs recolhidos, dos quais 32 de pontos, 14 de escoltas, 12 de varredura, 8 de loop, 2 de bloqueio e 1 de tiro quádruplo. Os pedidos de vida extra constam nas fases 6, 13, 18, 25 e 29. Nenhum gerou um POW de vida nesta partida. Vidas por pontuação são outro mecanismo. Os 28 aviões especiais passaram sem se transformar em Yashichi. A vida e a transformação foram identificadas no Z80.

## Como consultar

Abra index.html, selecione uma fase e mova a régua. A tela de 224 × 256 é uma reconstrução da VRAM do fundo, sem HUD nem objetos. Os PNGs levam o deslocamento em hexadecimal desde a decolagem, em passos de 0080, com telas adicionais nas trocas de banco. O [índice de telas](telas.csv) relaciona quadro, distância, endereço de rolagem, banco e arquivo. A distância continua crescente mesmo quando o contador físico de 16 bits volta a zero.

Dentro de fases/NN_Região, mapa.png contém a faixa visível de 224 pixels e completo.png inclui as colunas laterais ocultas tal como ficaram na VRAM, totalizando 256. **Para aproveitar a largura integral no port, prefira original.png e original.vram.** Esses dois arquivos trazem os 32 bytes por faixa diretamente do banco 2. Em 01CBh–01D9h, o Z80 atualiza apenas 1Eh bytes a partir de EBE1h. O código da primeira coluna e o atributo da última podem ficar desatualizados na VRAM. Isso explica as diferenças de borda em ponteiros.csv. Nenhuma delas alcança a área de 224 pixels. O início está embaixo. A altura inclui a tela inicial de 256 pixels e a distância percorrida. A faixa contínua usa o banco do momento em que cada linha passa pelo centro. Nas pontas vale o primeiro ou o último banco. Para reproduzir a troca da tela inteira, aplique o banco de [bancos.csv](bancos.csv) a toda a janela. Os arquivos em telas/ já aplicam essa regra.

### Ordem física das cores

1942 tem um plano de cenário, uma camada de caracteres e sprites. Os quatro bancos de cenário selecionam cores para o mesmo plano. Não há dois mapas independentes como UPPER e LOWER de 1943.

- [Paleta física](paletas/fisica.gif) e [CSV](paletas/fisica.csv) preservam 00–3F, quatro linhas de 16 posições. Existem 23 RGB distintos. Mantenha as repetições. O GIF é uma referência visual. Para importação, use os binários ou o CSV.
- [bg_proms.bin](paletas/bg_proms.bin) separa R, G e B, 64 bytes por canal na ordem das PROMs sb-5.e8, sb-6.e9 e sb-7.e10. Cada componente ocupa o nibble inferior. [bg.rgb](paletas/bg.rgb) intercala RGB888, 192 bytes. Os pesos dos bits 0 a 3 são 14, 31, 67 e 143, conforme o driver local src/mame/capcom/1942_v.cpp.
- [bg.lut](paletas/bg.lut) contém os 256 bytes de sb-4.d6. São 32 linhas de 8 pixels por banco. [Tabela expandida](paletas/linhas.csv) e [prancha](paletas/linhas.png) mostram a mesma tradução nos bancos 0–3. [Uso por fase](paletas/uso.csv) lista as linhas e os índices visíveis no panorama.
- Para um tile, use linha = atributo & 1Fh e pixel = valor de 3 bits da arte. O índice físico é 16 × (C805h & 3) + LUT[8 × linha + pixel]. O índice 0 é válido no fundo. O PNG indexado preserva o endereço físico. Para trocar o banco de uma janela, conserve os quatro bits baixos de cada pixel e substitua os dois bits de banco.
- O Z80 seleciona o banco em 19CCh–19E7h. A tabela em 1AE0h vale 00 00 03 00 00 00 00 01. Assim, Attu usa banco 3 e Okinawa usa 1 nas três primeiras etapas. Os demais miolos e a quarta etapa de cada região usam 0. A partida e o pouso usam 2. A rotina 0CE7h–0D0Ch atualiza E0D5h e escreve C805h. O seletor de ROM C806h tem outra função.

### Formato e validação dos mapas

Em retrato, cada registro de mapa.vram cobre uma linha de 16 pixels de altura, com os 16 códigos baixos seguidos de seus 16 atributos. A primeira linha está na base, na ordem crescente da rolagem. Bit 7 do atributo fornece o bit 8 do código. Bits 5 e 6 invertem X e Y antes da rotação de 270°. tiles.csv detalha os 16 tiles. bancos.bin traz um byte por linha de pixel no mesmo sentido da rolagem.

O programa monta o cenário do banco 2, srb-07.m7. Em 1968h–19C9h seleciona os ponteiros de entrada, miolo e saída das tabelas 8010h, 8020h e 8000h. Na quarta etapa usa 98DCh, 975Ch e 98DCh. A rotina 0E93h expande quatro referências de 16 bits em 16 tiles usando o dicionário em 995Eh. [Segmentos](segmentos.csv) compara essa expansão com a VRAM gravada por trecho de 256 pixels. [Validação visual](validacao.csv) compara RGB com as telas completas do MAME, que incluem aviões, tiros, placar e textos.

A Ayako tem um trecho de espera. O código 0CECh faz o setor 10h voltar a 0Eh. Enquanto a Ayako vive, a rotina em 0D98h retorna a 985Ch. Os arquivos ciclo.png e ciclo.vram registram uma volta de 512 pixels. O abate permite a saída para o porta-aviões. Não se deve usar a altura de um panorama de combate como limite fixo do port. Na amostra sem disparos, a primeira Ayako continuava ativa quando a coleta foi encerrada.

## Inimigos e disparos

[Comandos](roteiro.csv) descreve o banco 1, srb-06.m6. O Z80 busca o ponteiro da fase em 8000h, mantém a posição em E9A0h e interpreta os comandos em 2B8Ah. A ordem conta separadores FEh, o setor conta FDh e FFh encerra. Os comandos de seleção de leves alimentam um gerador. Não conte uma aeronave por comando. Os médios, grandes e Ayakoes são pedidos explícitos. Há 89 pedidos de médios, 58 de grandes, 4 de Ayako e 82 de esquadrilhas. A execução depende da disponibilidade de registros e das condições de jogo.

[Registros](atores.csv) acompanha os 16 slots de E400h com passo 30h. As classes são as do despachante 2EF3h. Para os leves, os dois bits altos de +01 separam A, B e C. A quarta combinação é o médio. A classe 40h em +00 usa o bit 6 de +01 para separar o grande da Ayako. A classe 80h é recompensa e C0h é a aeronave especial. Os pares +0E/+0F são âncoras de desenho, que podem sair do quadro. [Trajetos](trajetos.csv) resume os limites da âncora da peça de referência. Não equivale à caixa de colisão. Dois médios não chegaram a ter a âncora dentro do recorte. Os campos de referência de gráfico e cor mostram uma peça, sem substituir a composição inteira. [Ícones](icones.csv) identifica o quadro escolhido para cada amostra.

- Leves levam um impacto de tiro. A classe A inclui caças avulsos e formações. Entre os 5.018 avulsos A, 3.351 começaram com a âncora no topo ou até Y=12. B e C entraram pelas laterais. Os B atravessaram uma extensão vertical mediana de 59 pixels e os C de 91. Os grupos de cinco fizeram muitas passagens horizontais. Os de dez misturaram as entradas superiores, inferiores e laterais. Há variantes de entrada, retorno, perseguição e voo em grupo. Para as variantes use o registro e a trajetória, sem supor um nome próprio para cada cor.
- Médios usam 352Bh e a tabela 3814h. O subtipo de +08 e a variante +1D selecionam o limiar de impactos. Em Normal, as duplas são 4/6, 5/7 e 6/8. A composição usa duas peças. Entre 295 âncoras visíveis de médios, 274 chegaram por baixo e 21 por cima. Predominaram trajetos verticais.
- Grandes usam 3486h e 3764h, com 15 ou 20 impactos em Normal. Os 58 vieram por baixo. A extensão horizontal mediana da âncora foi de 128 pixels. O valor em EC07h escolhe o prêmio progressivo da tabela 7E8Ch. Começa em 2.000, sobe 500 por crédito até 9.000 e satura em 0Eh na rotina 568Ah. A pontuação de abate é separada do POW. Aplique 4/5 de 1943 como sugestão visual para o grande premiado, sem associar ao prêmio uma formação inexistente. Compare com o [estudo de DAIHIRYU](../daihiryu_contato/LEIA.md) e as [AYAKOes de 1943](../ayako_contato/LEIA.md). Os termos Daihiryu e Ayako usados na comparação descrevem funções no port.
- Ayako usa duas regiões de acerto para o mesmo contador em +0A. Em 359Bh–35E6h o jogo seleciona a tabela por DIP e pelo grupo de oito fases. Em Normal, os limiares em 37E4h são 40, 45, 50 e 55. O placar de abate da tabela 37F4h vale 20, 30, 40 e 50 mil pontos. Não transportar diretamente para os ciclos de HP de 1943.
- [Tiros](tiros.csv) conta entradas ativas nos 15 registros de E300h, passo 10h. [Previsão](previstos.csv) mostra o maior limite programado em E16Bh. Em 2BD4h a dificuldade pode acrescentar dois ao limite conforme o DIP. As contagens valem para a partida observada.

## Brindes

[Esquadrilhas](esquadrilhas.csv) mostra as formações observadas. [Brindes](brindes.csv) registra os itens efetivamente liberados e a coleta quando aconteceu. Em 056Fh, o grupo normal pede 5 membros e o de tipo 60h pede 10. O último abate elegível dispara a decisão em 6462h. Com tiro reforçado ou escoltas já ativos, os seletores 1 e 2 podem resultar em 6. Na formação de dez, só o seletor 5 conserva o efeito de loop. Os demais dão pontos. A elegibilidade da vida extra usa E113h, inclusive antes da criação da formação em 2C45h.

|ID|Código gráfico de hardware|Efeito ao recolher|Rotina Z80|
|---|---|---|---|
|00|00F|Varredura de inimigos elegíveis e projéteis. Não elimina indiscriminadamente todos os alvos.|60B7|
|01|03F|Passa de dois para quatro disparos, ampliando a largura. Ativa E164h bit 7.|60A5|
|02|02F|Chama os dois aviões laterais, os Side Fighters. E118h recebe 03.|6178|
|03|03B|Suspende novos tiros nas rotinas que consultam E0C2h bit 1. Contador inicial de 15 × 60 atualizações.|615C|
|04 ou 84|01F|Incrementa as vidas em E101h. O bit alto registra a condição especial em E113h.|6096|
|05|146|Acrescenta um loop em E09Bh.|60B0|
|06|147|Bônus de 1.000 pontos, sem mudança de equipamento.|6177|

A tabela de códigos está em 652Bh. O despacho usa os três bits baixos em 5FF6h. A rotina comum de coleta também credita 1.000 pontos antes do efeito específico. Não misture o desenho de pontuação mostrado durante a queda com o gráfico definitivo do POW.

O [avião especial](yashichi.csv) depende de outro contador. O trecho 6275h exclui a primeira fase e desconta os abates elegíveis em E104h. Ao zerar, recarrega C8h (200), incrementa E109h e liga E107h. A rotina 0B01h solicita o ator. Ele sobe pela borda inferior, pode ser atingido e se transformar no **Yashichi**, código 13Eh, que vale 5.000 pontos ao recolher. Ver 51FEh–52F0h e 6344h. O [guia japonês de 1942](https://greendeepforest.com/?p=1184) também identifica esse item e descreve as famílias de caças.

## Reprodução

A pasta voo contém a captura com disparo pulsado, dois quadros pressionados e dois soltos, piloto parado após a decolagem e invencibilidade em E0A5h. A pasta mapa conserva o controle sem disparos até a espera da primeira Ayako. A gravação usa MAME sem áudio nem descarte de quadros. Os quadros são numerados pelo coletor a partir do início da máquina, incluindo crédito e Start.

Os scripts ficam em F:/mame-src/capture_scripts/m42*. A partir de F:/mame-src, execute um comando por vez. A reconstrução pode usar a captura existente. O coletor exige uma pasta nova para não sobrescrever os dados.

```powershell
python capture_scripts/console_refs/tarefa_limitada.py --campaign --seconds 3500 --build-processes 3 capture_scripts/m42_run.py nova_coleta 310000 1 1
python capture_scripts/console_refs/tarefa_limitada.py --campaign --seconds 3500 capture_scripts/m42_gerar.py
```

O gerador lê voo por padrão. O limite mantém uma tarefa por vez e 25% de um processador lógico. video.z é um fluxo zlib de registros de 5.256 bytes com cabeçalho little-endian de quadro, scroll, banco e fase, seguido de CC00–CC7F, D800–DBFF e E000–EFFF. O estudo é local e não altera as ROMs ou os ports.
