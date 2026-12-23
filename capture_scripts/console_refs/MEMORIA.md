# NES/PCE — passagem técnica de 23/12/2026

## Atualização posterior: prancha tripla e 24 fases NES

Armas NES, observação posterior do usuário: Shot Gun da P38 já tem **gráfico de1943Kai**; pode disparar **armas diferentes simultaneamente**, exemplo Laser1943 + Shot Gun1943 com gráficoKai. Ver seção própria em `NES_PCE_MAPA_FASES.md`. Conservar a distinção gráfico/comportamento; não assumir seleção mutuamente exclusiva no NES nem transferir valores de dano/limites do arcade sem evidência. Registro documental, nenhum novo teste.

Entrega offline: `captures/pce_ineditas_01/comparacao_yamato_totakus/index.html`, `tres_navios_marcados.png`, `tres_navios_limpos.png`, `COMPARACAO.md` e `marcacoes.json`. Gerador `pce_yamato_totakus.py`. Nenhuma emulação/teste; sempre tarefa limitada sequencial. Arcade arte Kai, ROM1943h10111: 31 canhões localizados pelo scroll UPPER e RAM antiga. PCE16/27 armamentos + AF2D condicional =17/28. Vermelho F1–F4 popa omitida; amarelo1–11 diferenças PCE normal/Kai; 1/TK07 presente também no arcade. Faixa externa4pares→3, sem inventar fila individual removida. N1/N2 é diferença de disposição dianteira, sem prova de novos tipos programados. Casco PCE normal f012000, Kai f006600 com popa de f006000; âncoras medidas408/24, corrigindo estimativa414/30 da prancha anterior. Pixels2× e mar azul suprimido; dados brutos preservados.

**Usuário corrigiu: 24 fases NES, não 26, e apenas parte da sequência Kai depois das16 iniciais.** [NES_PCE_MAPA_FASES.md](NES_PCE_MAPA_FASES.md) contém as oito correspondências e a lista de chefes finais. NES17–24 →Kai1,2,5,6,7,9,similar8,similar10 →1943 2,3,7,9,12,15,similar14,similar16. NES23 Ayako I/II/III; NES24 oito modelos únicos de navio. Fonte histórica do próprio usuário lida em `C:\Users\glauc\OneDrive\Imagens\Games\194x\Bosses\z-index.html`. NES fornece referência de restrições SMS/GG; PCE prioriza quatro missões inéditas, E75 melhorado e músicas. Usuário confirma AKAGI na primeira fase PCE e música não tocada no arcade na superfície da ISE; manter a distinção entre essa referência e uma futura associação medida de IDs. Sem novos testes. Notas posteriores aos commits publicados.

## Atualização: combates PCE e procura da Ayako II

Correção de referência visual após a publicação: o usuário reconheceu no arcade o **TK07/número1 da prancha**, canhão grande central entre segunda bateria gigante e centro de controle. Presente na Kai, ausente na TOTAKU PCE: restauração, não invenção do port. Ele identificou quatro canhões de popa do arcade ausentes no PCE e chegou a31partes visuais, coerente com o cadastro arcade de31registros. As11 posições extras são relativas à TOTAKU reduzida do PCE; não chamar todas de inéditas frente ao arcade. Falta fechar toda a correspondência por posição. Sem nova emulação/teste; nota posterior aos commits já enviados.

Pedido posterior de commit/push e prancha das TOTAKUs: gerada por `pce_totaku_prancha.py`, offline, sob o mesmo limite de CPU. Imagens `comparacao_totaku/totakus_lado_a_lado.png` e `totakus_11_extras.png`; a segunda marca 6 pequenos, 4 médios e 1 grande adicionais. É montagem do trecho disponível da BAT com todos os armamentos catalogados, não um novo quadro nem garantia de casco integral. **Commit `3c10015a`, branch `1943hybrid`, enviado com push.** Inclui apenas nossos fontes, memórias e resultados selecionados; fontes do colega, `pce_core.py` modificado por ele e coletas brutas ficaram fora. Sem novos testes.

Ler primeiro [PCE_PESQUISA_EM_CURSO.md](PCE_PESQUISA_EM_CURSO.md), com estruturas/endereço/evidências, e `captures/pce_ineditas_01/NAVIOS_E_AYAKOES.md`. Página local `navios_ayakos.html`; `partes_totaku.csv` e `validacao_batalhas.json`. Esta atualização substitui as pendências de HP e comparação do primeiro lote.

- Navios: mesmo casco/cores principais e paleta7 nas amostras;17partes na TOTAKU/28naKai;11extras(6pequenos,4médios,1grande). Alvo central inicialmente sem colisão torna-se atingível ao RAM1566==1; teste artificial separado confirmou. HPraw/minimumthreshold eposições noCSV. Não chamar RAM84 de contador de tentativas: é subestado de missão que participa da escolha de HP.
- HP16bits por entidade i0..47:159B+i baixo,15CB+i alto. RotinaROM01A5FC–01A631 usa subtração e sinal negativo para esgotamento; zero ainda não basta. Flags09A9+i, tipo08C9+i, colisão0A89+i. EnemyHP não foi forçado nas medições de resistência.
- **Entrada corrigida:** joypad id0=tiro,id8=especial; scripts antigos que dizem id8=I/tiro estão errados. Material antigo útil para gráficos, não para caracterizar tiro normal. `pce_trecho_curto.py --fire` usa0. Xjogador1089/10F9;C99/D09nãoéX. Não reexecutar pilotos de alinhamento01/02como casos válidos.
- PCE I(índice2)/III(5) usam tipo13/slot47:3barras de2048,totalmínimo6144. Kai(9) tipo1C/slot47:3barras,1536+2048+2048,total5632. As três chegaram à fase seguinte3/6/10. `pce_batalhas_consolidar.py` validou fluxos e3esgotamentos. Descartada hipótese preliminar de4barras: operandoA2éponteiro de tabela, e a recarga terminal não é barra viva.
- `pce_metasprites.py` extrai ator lógico pelo descritor nativo: corposI/III192×128, mesmo contorno e9entradasSAT; índices/pintura diferem. Kai192×128/10entradas. São sprites, nãoBG. Auxiliares isolados sãohélices:4emI/III,2naKai, máscara0/HPFFFF. Os3canhões visuais integram o desenho do corpo; não atribuirHPauma peçaSAT.
- Construtortipo13ROM01C5A7:A2aponta85B2;seletoresválidos0→85BA(I),1→881F(III),2→88F0(aux),3→8919(aux), testados. O piloto que incluiu4era fora da tabela e foi excluído. **NenhumaII funcional identificada nesse despachante**, sem alegar ausência de todo gráfico avulso. PCEI/III são as duas rotasde corpo.
- MísseisKai tipo1D:HP31, limiar32; gráficosativosobservados3E4/3E6,paleta8. Formasdeexplosãomáscara0podemconservarHP31. Não contá-loscomo canhões.

Coletores limitados e uma tarefa por vez mantidos. `pce_fecha_entrega.py` antigo assume900quadros por clipe: não rodá-lo sem adaptar, pois os novos fluxos incluem180/300/537/561. Usar o consolidado atual. Índice inicial ligado à nova entrega; fontes e capturas antigos preservados. Sem processos ativos; publicação registrada acima. Próximo: fechar todos os tipos/velocidades/origens de projétil e músicas exclusivas; evitar nova captura de campanha inteira sem lacuna demonstrada.

## Estado atual: retomada PCE, com limite de CPU

**Esta seção substitui a ordem de continuação da passagem histórica abaixo.** O usuário relatou superaquecimento causado pelas coletas do colega. Autorização atual: reaproveitar os dados, trabalhar uma tarefa por vez, limitar processador; priorizar as quatro missões inéditas PCE, o E75 com upgrade, cenários e músicas. Campanha PCE inteira autorizada se necessária. Comparar TOTAKU/Yamato e TOTAKU KAI. NES secundário nesta etapa.

Entrega em **`F:\mame-src\captures\pce_ineditas_01`**: abrir `index.html`; detalhes em `LEIA-ME.md` e `validacao.json`. Extração offline de **366 estados já existentes** dos índices 7–12: padrões nativos e índices por pixel BG 8×8/sprites 16×16, variantes de paleta, folhas numeradas, mapas BAT, SAT, coordenadas e hashes das fontes. Seis novos trechos de 900 quadros = **5400 quadros novos**, sem frameskip, estado completo a cada quadro e WAV estéreo. Não apagar fontes nem os ensaios do colega.

### Entradas e identidade dos alvos

| Índice interno | Identidade observada |
|---:|---|
| 7 | TOTAKU original, cartão no quadro 900 |
| 8 | SUIJO YOSAI |
| 9 | AYAKO KAI |
| 10 | SENTO RESSHA |
| 11 | Cartão TOTAKU KAI, aproximação com mar/rochas/vulcão |
| 12 | Combate final TOTAKU KAI e término 13 |

As quatro missões inéditas ocupam os índices 8–12, incluindo divisão de trechos. `fase_11/invenc_mega_k12_01/eventos.csv` registra transição 11→12 no quadro 19770. A coleção foi preparada por seleção direta; não afirmar campanha contínua ou condição de acesso nativa já esclarecida.

Upgrade E75 confirmado na prancha `comparacao_totaku/e75_antes_depois.png`, seis amostras anteriores e seis posteriores com células do jogador isoladas. As referências SAT e paletas estão em `e75_amostras.json`. Não presumir que slot 6 seja jogador em todo estado/rotina só porque foi identificado nessas amostras.

Comparação gráfica preliminar: 7/f18000 × 12/f6000; deslocamento cíclico de 16 linhas na BAT; **704/704 tiles das colunas 11–21 têm bytes planares iguais**. Faixa contém casco e água; cores visíveis iguais em 459/704. Paletas completas diferem até em entradas não usadas no tile, por isso igualdade de paleta inteira não equivale a igualdade visual. Resultado em `comparacao_totaku/resultado.json`; **HP, partes atingíveis, ataques e condição de vitória continuam pendentes**.

### Como executar agora

Não usar os lançadores antigos sem limite nem `collect_all.py --pce` em paralelo. Toda nova tarefa deve passar por **`tarefa_limitada.py`**. Ele usa Job Object Windows com hard cap antes de retomar o processo suspenso, afinidade em um núcleo lógico, prioridade ociosa, mutex contra uma segunda tarefa, limite de um processo trabalhador e timeout. Orçamento padrão: 25% de um núcleo, no máximo 5% do CPU total; neste notebook, 12 lógicos -> 2,08% nominal total. Contabilidade em `execucoes/*.json`; janelas curtas de medição podem oscilar em relação ao teto nominal. Não mede temperatura nem garante resfriamento. O limite de um trabalhador também rejeita coletores que tentem criar outros processos: adaptar antes de retomar NES/MAME.

```powershell
Set-Location F:\mame-src
python capture_scripts/console_refs/tarefa_limitada.py --seconds 120 capture_scripts/console_refs/pce_trecho_curto.py --state captures/referencias_consoles_01/pce/fase_12/coleta_01/f006000.state --name totaku_kai_tiro_02 --frames 900 --fire
```

Usar nomes novos. `pce_trecho_curto.py` aceita até 1800 quadros; executar em trechos de 900 inicialmente. Mantém entradas nativas, resgate condicional de energia positiva <24 para 64 e registra intervenções. Não trava HP inimigo. Sem `--fire`, nenhum botão é pressionado; projéteis que já existiam no estado inicial ainda podem acertar o alvo.

O novo `estados.zlib` tem registros **uint32 quadro local + uint32 tamanho + estado serializado completo**, little endian. Não confundir com `quadros.zlib` antigo de registro fixo 9732. PNG/estado solto a cada 60, primeiro e último; fonte/hash e parâmetros em `run.json`. WAV é áudio nativo misturado com efeitos, **não música isolada nem loop completo**. Nenhum PSG foi silenciado. Próxima análise musical deve identificar faixas e loops.

Novos extratores não carregam emulador: `pce_inventario_final.py`, `pce_catalogo.py --stage N`, `pce_comparacao_totaku.py`, `pce_fecha_entrega.py`. `pce_catalogo.py` cria pasta nova e recusa sobrescrever; suas imagens são BAT inteira e plano SAT, sem emular todos os efeitos raster/prioridades. Arquivos `indices.bin` usam 1 byte/pixel 0–15, `planar.bin` guarda formato nativo, JSONs mantêm padrão/paleta/quadro. BG índice 0 é mostrado na cor global de fundo; os valores originais completos permanecem em `.pal.bin`. Contagens incluem menus e transições: filtrar `phase` para catálogo por fase. O material novo ainda não foi importado no port Sega.

Validação desta etapa: seis fluxos com 900 estados consecutivos, seções RAM/SAT/VRAM/paleta completas; primeiro/último iguais aos arquivos avulsos; WAV estéreo 44100 Hz/16 bits e duração compatível com quadros em margem inferior a um quadro. Isso valida a gravação, não as regras de combate. Nenhum processo de coleta ficou ativo ao encerrar esta etapa.

### Pendências e continuidade do colega já aproveitada

1. Fechar matriz de partes/armas/dano/ataques TOTAKU × TOTAKU KAI, com controles sem tiro e com tiro e inicialização documentada; separar upgrade do jogador da força do inimigo. Não chamar bytes decrescentes de HP sem validação causal.
2. Completar animações, armas e movimentos E75 com upgrade e inimigos exclusivos; os 366 estados antigos têm intervalo usual de 300 quadros e não cobrem toda animação. Novos fluxos são quadro a quadro.
3. Identificar e isolar músicas exclusivas/loops. Os seis WAVs são referências curtas de execução.
4. Expandir a captura só onde houver lacuna; não depender de derrotar SUIJO YOSAI para alcançar os outros alvos. Preservar seus 98 ensaios, sem repetir varreduras longas por tentativa.

O seletor NES U já foi confirmado em `nes_u/fase_23_reval_01` (quadro 937, 0715=2C; no 2400, fase 2C/estado FF). O colega iniciou partidas nas missões 1–24 U/J e estendeu `pce_core.py` para 2P. Isso foi continuidade real, não partida do zero. Consulte `REVISAO_CONTINUIDADE.md` para distinguir o que avançou de campanha concluída. Fontes novos do colega e desta retomada ainda não têm novo commit/push.

## Passagem histórica — conservar como referência, não como fila atual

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

### Contagem de missões NES: relato corrigido para 24

O usuário corrigiu expressamente a descrição anterior de 26: são **24 fases**, com chefes múltiplos nas duas últimas, conforme a pesquisa histórica recuperada. As oito fases finais reaproveitam parte do Kai, não todas as suas fases. Ver `NES_PCE_MAPA_FASES.md`. Os cheats enumeram 24, com valores iniciais pares 00–2E e dois trechos por missão; o bit baixo distingue os trechos. A ROM contém tratamento de término para **2F**, e o piloto J aceita 2F.

A divergência do relato está resolvida pela correção do autor e é compatível com os dados já lidos. A progressão completa, o caminho de créditos e todos os combates ainda não foram medidos integralmente; não afirmar que a coleta já concluiu as 24 fases.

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
6. Completar coleta NES U/J por missão/trecho, com os chefes múltiplos finais individualizados, usando o catálogo corrigido de 24 fases em `NES_PCE_MAPA_FASES.md`.
7. Só depois importar dados no port Sega, em demos de gráfico separadas das de áudio, conforme decisões do usuário.

O pacote atual é uma base de oráculo e coleta. Não foi concluído um catálogo de todos os movimentos, tiros, inimigos, HP ou mapas dos três jogos de console.
