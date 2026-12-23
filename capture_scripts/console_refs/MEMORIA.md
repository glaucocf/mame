# NES/PCE — passagem técnica de 23/12/2026

## Objetivo e limites atuais

Colher gráficos, paletas, mapas, animações, comportamento por quadro, inimigos, chefes, tiros e diferenças regionais para o port Sega do 1943 híbrido. Trabalhar em **F:\mame-src**; ler as ROMs e ferramentas existentes em E. Não baixar recursos sem autorização. Não alterar originais, saves pessoais ou as outras frentes Sega.

As sessões de captura desta frente estão encerradas. Esta passagem foi pedida pelo usuário para outro colega assumir. As memórias, os coletores NES/PCE e os ajustes de migração foram enviados no commit **`7c7c0edc`**, branch `1943hybrid`, em 23/12/2026, sem novos testes. As capturas brutas NES/PCE permanecem locais, fora desse commit; um clone precisa receber esses arquivos ou reproduzir as coletas. A correção do seletor U continua pendente de revalidação.

## Referências de método já lidas

1. `E:\Users\glauc\Emulador\SEGADEV\NINTENDO.md`.
2. O caminho antigo `E:\laragon\megazord\oraculo\NOTAS.md` não existe. As notas mudaram para `E:\Users\glauc\Emulador\SEGADEV\contra\oraculo\NOTAS.md`.
3. `E:\Users\glauc\Emulador\SEGADEV\romhacks\ContraProbotector\MEMORIA.md` e `docs\RONDO.md`.

NES: oráculo do MAME, RAM/PPU/APU por quadro, regras medidas na ROM e na execução. PCE: o wrapper libretro empregado na pesquisa Rondo fornece RAM, estado serializado, vídeo e entrada por quadro sem depender de janela.

SMS/GG na infraestrutura do usuário compartilham fonte e recursos; só a CRAM difere. A tabela oficial NES→SMS/GG do dono está em `E:\Users\glauc\Emulador\SEGADEV\tetristengen\tools\paleta_nes.py`. Não juntar entradas de cor só porque coincidem no SMS. As imagens NES produzidas nesta coleta usam a tabela RGB de referência do MAME, não constituem ainda uma conversão para SMS/GG.

## Entradas identificadas e hashes

Manifesto completo: `captures/referencias_consoles_01/manifest.json`.

| ID | Arquivo | SHA-256 |
|---|---|---|
| nes_u | `E:\Users\glauc\Emulador\NES\Roms\1943 (U).nes` | `2fd596ac4563b910a4d0a36d4a3658910fcfa822afd4f78bd62f73552e17ea00` |
| nes_j | `E:\Users\glauc\Emulador\NES\Roms\1943 (J).nes` | `36818be12617037db261832f69570dde2cb888c970ebd41f5a35b237021327e7` |
| pce | `E:\Users\glauc\Emulador\PCE\HuCard\1943_Kai_(J).pce` | `9b074eebf105e34f18735d54a5ec345ac3418e819c7833c7b0fab8f1c23b4078` |

NES U/J: 131.088 bytes incluindo cabeçalho iNES, mapper 2, 128 KiB de PRG e **CHR-RAM**, sem CHR-ROM. Os SHA-1 dos payloads batem com o software list do MAME (U `1e76a86398f069da43b25351ef419be664d630c5`, J `619c8c45c14bb26fee93d0f8646127f30e336128`). É necessário capturar a PPU em execução para obter os gráficos carregados/descomprimidos.

PCE: 524.288 bytes, CRC32 **79362389**, o mesmo do nome do cheat fornecido pelo usuário. É diferente da imagem FDE08D6D listada no hash/pce.xml do MAME. Manter a ROM fornecida como referência identificada; não transferir endereços de outra imagem supondo que sejam iguais. Não foi investigada a causa dessa diferença.

## Ferramentas locais

- MAME 0.288: `E:\laragon\megazord\mame0288b_x64\mame.exe`.
- Desmontador nativo: `E:\laragon\megazord\mame0288b_x64\unidasm.exe`.
- Core PCE Fast: `E:\Users\glauc\Emulador\SEGADEV\romhacks\ContraProbotector\captures\rondo\pce\mednafen_pce_fast_libretro.dll`.
- Python do PATH observado: Python 3.14, com Pillow. Não atualizar ferramentas compartilhadas de outras frentes.

Todos os comandos abaixo partem de `F:\mame-src`.

## Coletores e utilitários desta pasta

- `prepare.py`: inventário/hash das três ROMs e cópia das 54 imagens já existentes do usuário. Não é necessário reexecutar só para continuar.
- `pce_core.py`: wrapper ctypes/libretro, vídeo por callback, entrada por quadro, RAM e serialização.
- `pce_collect.py`: seleciona uma fase PCE no início e coleta 18.000 quadros. Resgata energia do jogador, sem alterar inimigos.
- `collect_all.py`: lança o MAME NES ou as 12 coletas PCE; no PCE são dois subprocessos independentes simultâneos.
- `nes_capture.lua`: RAM, PPU/APU/mapper e estados NES por quadro; entrada real de menu; opção de selecionar fase e resgatar energia.
- `nes_assets.py`: folhas de padrões em quatro paletas de BG e quatro de sprites, mais quatro nametables com cada seleção de pattern table.

**Nomes de saída fixos podem sobrescrever ensaios.** Usar novo `--run` em testes. `prepare.py` e a opção `--pce` integral escrevem nos nomes já usados; não os repetir sem necessidade.

## PCE: material já coletado

Raiz: `captures/referencias_consoles_01/pce/`.

- `boot_01`: 3.000 quadros sem assistência de RAM. Run nos quadros 200/400/600/900; os dois últimos podem afetar pausa. A coleta por fase usa apenas 200/400.
- `fase_01` até `fase_12`, cada uma com `coleta_01`: **18.000 quadros por execução**, 216.000 quadros no conjunto. Fases são preparadas diretamente; isso não é uma única partida contínua.
- `fase_08/ensaio_01` e `fase_12/ensaio_01`: pilotos de 1.500 quadros.
- `referencias_usuario/`: cópias de 54 imagens existentes do Magic Engine, manifesto e `indice.png` com miniaturas numeradas. Os originais em E foram preservados.

### Campos e endereços PCE

Os endereços Magic Engine usam base F82000. Nesta imagem, converter para offset de BaseRAM com `(endereço - 0xF82000) & 0x1FFF`. A correlação foi observada para fase, energia e créditos; não presumir que todo rótulo do cheat já esteja validado funcionalmente.

| Campo | Magic Engine | Offset usado na BaseRAM |
|---|---|---|
| Missão | F84083 | 0083 |
| Energia 1P/2P | F83548/F83549 | 1548/1549 |
| Arma 1P/2P | F8353F/F83540 | 153F/1540 |
| Nível do laser | F83557/F83558 | 1557/1558 |
| Tempo da arma | F83551/F83552 | 1551/1552 |

Cheat fornecido e lido: `E:\Users\glauc\Emulador\PCE\Magic-Engine 1.1.3\cheats\1943_Kai_(J)_79362389.txt`. Contém seleção 1–12, munição, opções de teste, parceiros etc. O caminho do usuário veio separado em subpastas, mas esse é o arquivo real.

Seleção de fase validada: escrever 0083 nos quadros 400–680 da partida a frio. O jogo grava 1 no quadro 400; no quadro 401 o coletor reaplica a fase pedida. A fase 8 mostrou a mensagem **水上要塞**, SUIJO YOSAI. Ao terminar a preparação, o jogo retoma o controle do valor.

Assistência atual: após quadro 850, se a energia positiva cair abaixo de 24, eleva para 64 e registra o evento. Zero não é resgatado. Botão **I** fica segurado após quadro 900, sem hack de rapid fire. Não foram alterados HP, posição ou IA de inimigos.

### Estado ao fim das 12 execuções

| Início solicitado | Fase nativa em 18.000 |
|---:|---:|
| 1 | 1 |
| 2 | 3 |
| 3 | 4 |
| 4 | 4 |
| 5 | 6 |
| 6 | 6 |
| 7 | 7 |
| 8 | 8 |
| 9 | 10 |
| 10 | 11 |
| 11 | 11 |
| 12 | 13 |

Isso prova avanço em parte das execuções, não que todos os chefes tenham sido destruídos ou todos os ataques registrados. Há cenas de créditos na execução da fase 12. As que ficaram na própria fase precisam ser examinadas: podem ser combate ainda ativo, repetição, morte ou outra condição.

### Formato dos registros PCE

Cada `coleta_01` tem:

- `quadros.zlib`: zlib de registros de **9.732 bytes**: quadro uint32 little endian + BaseRAM 8.192 + SAT 512 + color_table 1.024. Um registro por quadro, antes/depois das assistências conforme a ordem explícita do coletor (assistência antes de `step`, retrato depois).
- `vram.zlib`: zlib de registros de **65.540 bytes**: quadro uint32 + VRAM 65.536 bytes, a cada 60 quadros.
- `fNNNNNN.png`: imagem real entregue pelo core, a cada 300 quadros e no 1.
- `fNNNNNN.state`: estado serializado correspondente.
- `eventos.csv`: seleção da fase, mudanças nativas do índice e resgates de energia.
- `run.json`: parâmetros, tamanho dos registros e fase ao terminar.

`pce_collect.field(state,name)` procura `tamanho-do-nome uint8 + nome + tamanho uint32 + dados`. Usar nomes exatos **SAT**, **VRAM**, **color_table**, **BaseRAM**, **MWR**, **BXR**, **BYR**. Não procurar só a substring SAT: encontra primeiro o registrador **SATB** e confunde o tamanho.

Nesta versão observada, BaseRAM começa no byte 80; VRAM no 10671; color_table no 8781; metade de sprites da paleta no 9293. Preferir o parser de seções a offsets constantes.

### Como extrair PCE (ainda pendente)

- Cor VCE: GGGRRRBBB, 3 bits por canal; `R=(v>>3)&7`, `G=(v>>6)&7`, `B=v&7`. MD: `((v&7)<<9)|(((v>>6)&7)<<5)|(((v>>3)&7)<<1)`. Preservar índices e distinguir paletas BG 0–15 de sprites 16–31.
- SAT: 64 entradas, cada uma `y,x,padrão,atributo`, quatro uint16 little endian. Posições de referência: x−32, y−64, mas conferir o recorte do vídeo deste jogo.
- Sprite 16x16: 128 bytes, quatro planos de 16 palavras. Pixel = soma do bit `(15-x)` da palavra `[16*plano+y]`, deslocado pelo número do plano.
- Largura em células: `1+((atributo>>8)&1)`. Altura: `(1,2,4,4)[(atributo>>12)&3]`. Base de padrão em células 16x16: `(padrão>>1) & ~((largura-1)|((altura-1)*2))`. Células seguintes: `base+x+2*y`.
- Flip horizontal 0800, vertical 8000; paleta de sprite `atributo & 15`. Separar sprite de colisão/objeto lógico: o dono ainda não foi mapeado nesse jogo.
- Tile de BG 8x8: 32 bytes; planos 0/1 nos bytes pareados das primeiras 8 palavras, 2/3 nas 8 seguintes. BAT guarda padrão e paleta.
- Amostra da fase 9, quadro 3000: MWR=0050, BXR=0000, BYR=003D, CR=00C8. Derivar dimensões da BAT pelos bits do MWR, não fixar 32x32.

**Ainda não existe extrator PCE final nem catálogo de todos os assets.** Há coleta bruta suficiente para começar sem repetir os 216.000 quadros. O E75 com jatos, tiros diferenciados e os quatro alvos exclusivos devem ser identificados por fase, paleta, padrão e animação. As 54 imagens do usuário ajudam na identificação visual, mas não têm RAM/VRAM associadas.

## NES: coleta e navegação

Raiz: `captures/referencias_consoles_01/nes_u/` e `nes_j/`.

O problema inicial não era conseguir ligar o jogo: o roteiro ficava no menu de distribuir pontos. A investigação do banco 6 identificou:

- 0342–0346: atributos a distribuir.
- 0347: pontos restantes nesse menu; a variável pode ter outros usos depois. O rótulo Remainder do cheat não deve ser generalizado para vidas.
- F4: botões atuais; F8: novas pressões do jogador.
- **B**, bit 40 de F8, gasta um ponto. A não faz essa operação.
- Depois de gastar os três pontos iniciais, aparece **IS THIS OK? YES/NO**. É necessário outro toque em B para confirmar YES.
- Roteiro validado a frio: Start em 200/400; B pulsado entre 900 e 1300, 4 quadros pressionado e 8 solto. Não insistir em Start após entrar no jogo, para não pausar.
- 0400=FB foi observado no menu/entrada; **0400=FF** em jogo. A antiga condição `<FA` para tiro/resgate estava errada e foi corrigida para `==FF`.
- Energia em 0410/0411/0412, dígitos decimais individuais, unidade/dezena/centena. O resgate atual restaura 064 quando a energia positiva fica abaixo de 016, apenas no estado FF. Não protege de morte instantânea ou já consumada.

Cheats lidos: `E:\Users\glauc\Emulador\NES\fceux-2.2.3-win32\cheats\1943 (U).cht`, `1943 (J).cht` e `1943.cht`. Listam 0715 para missão, 0402 para arma e 04F6–04F8 para tempo de arma. Há diferenças de nomenclatura das armas entre os arquivos. Não tratar esses rótulos como comportamento já medido.

### Execuções existentes

- U `boot_01`, `boot_02`, `menu_01`: tentativas iniciais presas no menu. Não são campanha capturada.
- U `boot_gdi_01`: tentativa com renderizador GDI que não iniciou a captura; o processo foi encerrado. Não usar como evidência.
- U `boot_04`: gastou os pontos, mas ficou na confirmação YES/NO.
- U **boot_05**: 3.000 quadros, saiu do menu e chegou ao jogo. Energia e estado FF foram observados. Tem folhas de gráficos e nametables em `assets/f003000`.
- U **fase_23_boss_ensaio**: 6.000 quadros. **NÃO selecionou a fase 23.** RAM 0715 terminou em zero. Guardar como evidência da falha, não como material da fase 23.
- J **fase_24_boss_ensaio**: 6.000 quadros. A seleção de 2F foi aplicada e 0715 permaneceu 47. A nametable ao terminar mostrou **GAME OVER**. Não prova captura completa dos chefes finais.

### Última correção — ainda precisa de execução

O write tap do MAME 0.288 para este 6502 expõe o **PC da instrução de escrita**, e não o PC três bytes adiante.

Evidência dos CSVs dos dois últimos pilotos:

```text
U: quadro 937, fase_nativa, 0715=00, PC=F3E3
J: quadro 937, fase_nativa, 0715=00, PC=F3E6
J: quadro 937, selecao_fase, 0715=2F, PC=F3E6
```

O coletor tinha testado F3E6/F3E9: por isso J funcionava e U não. **Foi corrigido para F3E3/F3E6 no encerramento desta sessão. Não foi executado outro ensaio após essa última correção**, porque o usuário pediu a passagem. Revalidar o piloto U antes de lançar um lote.

Seleção ocorre no write tap de 0715, no reset após a distribuição dos atributos. Não forçar o valor continuamente: isso pode bloquear avanço ou carregar textos/mapas inconsistentes.

### Contagem de missões NES: questão aberta

O usuário descreveu 26 fases e explicou os chefes múltiplos das duas últimas. Os cheats fornecidos enumeram 24, com valores iniciais pares 00–2E e dois trechos por missão; o bit baixo distingue os trechos. A ROM contém tratamento de término para **2F**, e o piloto J aceita 2F.

Antes de fixar o catálogo, conferir a sequência real de progressão, o caminho de créditos e se há trechos extras que o usuário conta separadamente. Não afirmar que já foram identificadas/capturadas 24 ou 26 fases completas. Ainda não há essa coleta.

Desmontagens dos oito bancos de cada região: `captures/referencias_consoles_01/disasm_nes/`. Banco 7 mapeado em C000, demais em 8000. Ao usar unidasm, passar basepc como **hex(0x8000)** ou **hex(0xC000)**: uma string decimal nesse parâmetro foi interpretada como hexadecimal e produziu rótulos errados numa primeira tentativa, já substituída.

### Formato e imagens NES

- `ram.bin`: 2.048 bytes por quadro; primeiro registro é quadro 1.
- `eventos.csv`: quadro, tipo, endereço, valor e PC. Inclui PPU, APU/DMA, mapper, seleção e assistência.
- `ppu_idx.csv`: quadro, tipo, offset e tamanho; tipos chr 8.192, nt 4.096, pal 32.
- `ppu.bin`: somente blocos diferentes, com o estado ao fim de cada quadro.
- `.sta`: estados MAME. O uso a partir de estado ainda precisa ser validado; priorizar boot a frio na próxima seleção U.

**`-video none` produziu screenshots antigas/repetidas neste MAME.** O coletor atual deixou de salvar PNGs nativos de NES. Não usar PNGs de screenshot dos primeiros ensaios como prova quadro a quadro.

As imagens em `assets/` são **reconstruções dos dados da PPU**: folhas CHR com quatro paletas e quatro nametables desenhadas, com pattern table 0 e 1. Não aplicam rolagem fina, sprites/OAM, prioridade, cortes ou alterações no meio do quadro. Portanto não equivalem à imagem final do NES. Servem para extrair tiles, fontes, paletas e examinar o conteúdo das nametables.

DMA observado usa página 02. Para reconstruir sprites corretamente, acrescentar registro da OAM efetivamente transferida no evento 4014 (256 bytes daquele instante), em vez de presumir que a página 0200 no fim do quadro é sempre idêntica. Manter as escritas 2000–2007 para o estado da PPU e separação dos trechos de raster. Isso ainda não foi implementado.

## Comandos de continuação

Revalidar U com o hook corrigido, pasta nova:

```powershell
Set-Location F:\mame-src
python capture_scripts/console_refs/collect_all.py --nes U --frames 6000 --run fase_23_boss_validacao02 --phase 0x2d --mapping
python capture_scripts/console_refs/nes_assets.py captures/referencias_consoles_01/nes_u/fase_23_boss_validacao02 --frame 6000
```

Um ensaio PCE adicional, sem sobrescrever a coleta existente:

```powershell
python capture_scripts/console_refs/pce_collect.py --stage 8 --frames 18000 --run coleta_02
```

Melhor primeiro processar a coleta PCE já existente do que repetir tudo. Não lançar as 12 fases com `--pce` novamente: usa `coleta_01` e sobrescreve arquivos.

## Ordem sugerida para o próximo colega

1. Ler esta memória e conferir se o usuário acrescentou alguma correção.
2. Revalidar U após o ajuste F3E3 e registrar falha/sucesso por RAM 0715 e conteúdo da PPU.
3. Conferir por que o piloto J chega a GAME OVER: seleção direta do trecho final, inicialização de energia, acertos letais e condição de resgate. Não generalizar energia infinita do cheat nem prendê-la em bônus/transições.
4. Extrair PCE por seções serializadas: paletas preservadas, padrões 8x8/16x16, SAT e BAT. Fazer deduplicação sem perder referências por quadro e a identidade das paletas.
5. Relacionar o E75 com jatos e os quatro alvos exclusivos às fases e amostras. Não inferir objetos lógicos só pelo número de peças SAT.
6. Completar coleta NES U/J por missão/trecho, com os chefes múltiplos finais individualizados e a contagem de fases resolvida pela execução.
7. Só depois importar dados no port Sega, em demos de gráfico separadas das de áudio, conforme decisões do usuário.

O pacote atual é uma base de oráculo e coleta. Não foi concluído um catálogo de todos os movimentos, tiros, inimigos, HP ou mapas dos três jogos de console.
