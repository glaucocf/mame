**Atualização posterior:** consulte [NAVIOS_E_AYAKOES.md](NAVIOS_E_AYAKOES.md) e [navios_ayakos.html](navios_ayakos.html). Corrigida a entrada de tiro: id0 dispara, id8 aciona especial. Os seis trechos sem botões deste primeiro lote não foram afetados. Os números abaixo descrevem a entrega inicial.

# PCE — recursos inéditos e comparação dos navios

Abra **index.html** nesta pasta para ver as imagens, mapas e ouvir os seis trechos.
Raiz: `F:\mame-src\captures\pce_ineditas_01`.

## Entrega desta retomada

| Índice interno | Conteúdo | Estados antigos extraídos | BG 8×8 | Sprite 16×16 |
|---:|---|---:|---:|---:|
| 7 | TOTAKU original | 61 | 885 | 357 |
| 8 | SUIJO YOSAI | 61 | 320 | 267 |
| 9 | AYAKO KAI | 61 | 463 | 393 |
| 10 | SENTO RESSHA | 61 | 559 | 356 |
| 11 | TOTAKU KAI — aproximação | 61 | 480 | 255 |
| 12 | TOTAKU KAI — combate final | 61 | 821 | 254 |

São 366 estados existentes extraídos, preservando os originais. As contagens são por execução, com repetições entre fases, menus e transições. Os 61 estados de cada execução não representam todas as animações: normalmente estão separados por 300 quadros. Consulte `quadros.csv` e o campo `phase` em cada JSON para separar a fase pedida da fase efetivamente exibida. A seleção foi direta, não uma campanha contínua.

Os cartões de alvo mostram SUIJO YOSAI no índice 8, AYAKO KAI no 9, SENTO RESSHA no 10 e TOTAKU KAI no 11. O combate final ocupa o índice 12; a execução já existente `fase_11/invenc_mega_k12_01/eventos.csv` registra a transição nativa 11→12 no quadro 19770. TOTAKU original foi identificada pelo cartão do índice 7. Isso explica os cinco índices usados para as quatro missões inéditas; não confundir índice interno com missão nomeada.

## Arquivos gráficos

Em cada `fase_NN/coleta_01`:

- `bg_indices.bin`: 64 bytes por padrão 8×8, um índice 0–15 por pixel; ordem do `id` em `bg_padroes.json`.
- `sprites_indices.bin`: 256 bytes por padrão 16×16, um índice por pixel; ordem de `sprites_padroes.json`.
- `*_planar.bin`: bytes nativos concatenados, 32 por tile BG ou 128 por padrão sprite.
- `*_paletas.json`: variantes de cor; cada uma conserva o padrão, os 16 valores VCE e números de paleta observados. Não foram fundidas entradas iguais nem convertidas para Sega.
- `*_atlas_XX.png`: folhas numeradas; os números apontam para as variantes em `*_paletas.json`.
- `fNNNNNN.json`: referência e SHA-256 do estado de origem; fase nativa, arma/nível, registradores, BAT e SAT com slots, coordenadas, atributos, paletas e peças.
- `fNNNNNN.bat.bin`, `.sat.bin`, `.pal.bin`: tabelas brutas de cada amostra. `.bg.png` mostra a BAT inteira; `.sprites.png` mostra as peças na área de coordenadas do VDC.

As reconstruções não aplicam todos os efeitos de raster, recorte do core ou mistura de prioridade do hardware. A imagem nativa continua na coleta original e aparece no índice HTML. Uma entrada SAT é uma peça gráfica, não necessariamente um inimigo/canhão lógico. Sprites extraídos abrangem a área 512×512 considerada pelo extrator; entradas fora dela permanecem descritas na SAT bruta/JSON.

## Novos trechos e áudio

Seis diretórios em `trechos`: fortaleza, AYAKO KAI, trem, aproximação da TOTAKU KAI, combate da TOTAKU KAI e combate da TOTAKU original. Cada um registra **900 quadros consecutivos**, total de **5400 quadros novos**, sem frameskip. O áudio tem aproximadamente 15,04 segundos, estéreo PCM 16 bits/44,1 kHz.

`estados.zlib` contém todos os quadros, não apenas as imagens de amostra: registros uint32 quadro local + uint32 tamanho + estado serializado completo, little endian. PNG/`.state` a cada 60 quadros, além do primeiro e último. Os quadros locais reiniciam em 1; o estado inicial e seu hash ficam em `run.json`. `eventos.csv` registra o resgate condicional de energia positiva abaixo de 24 para 64. Nenhuma arma ou HP inimigo foi forçado nestes trechos e nenhum botão foi pressionado. As assistências herdadas da coleta original devem ser consideradas.

**WAV é referência do áudio misturado do jogo, com efeitos. Não é faixa musical isolada nem loop completo.** O estado completo de cada quadro preserva também o material do PSG para pesquisa posterior. Identificar e isolar as músicas exclusivas continua pendente.

`validacao.json` confirma numeração contínua, quantidade de estados, seções RAM/SAT/VRAM/paleta, identidade dos estados inicial/final gravados e duração PCM compatível com os quadros em margem inferior a um quadro. Isso valida o registro, não conclui a lógica do jogo.

## Comparação TOTAKU × TOTAKU KAI

Veja `comparacao_totaku/`. Os estados examinados foram índice 7/quadro 18000 e índice 12/quadro 6000. Após alinhamento cíclico de 16 linhas da BAT, **704/704 tiles das colunas 11–21 possuem os mesmos bytes de desenho**. A faixa inclui casco e água. Cores efetivamente desenhadas coincidem em 459/704 tiles; diferenças de paleta/água não significam casco redesenhado. O painel alinhado permite conferir a reutilização visual.

Isso **não prova igualdade de armamento, HP, colisão, scripts ou condição de vitória**. A matriz de partes atingíveis e padrões de ataque ainda precisa ser fechada por testes controlados, mantendo separados avião antigo e avião com upgrade. Não deduzir HP de meros bytes decrescentes.

`e75_antes_depois.png` mostra seis amostras de cada avião. Cada imagem foi montada somente com as células do slot SAT observado do jogador, sem projéteis/inimigos sobrepostos do plano completo. Os JSONs conservam a origem, padrões e paletas.

## Limite de carga e continuação

Toda execução nova deve passar por `capture_scripts/console_refs/tarefa_limitada.py`: um único trabalhador, afinidade em um núcleo lógico, prioridade ociosa, Job Object com limite de CPU, bloqueio de segunda tarefa e encerramento automático. Neste notebook de 12 processadores lógicos, o teto nominal é 2,08% do total, aproximadamente 25% de um núcleo. Os registros em `execucoes` guardam parâmetros, uso de CPU, duração e resultado. O controle é de escalonamento; não mede nem garante temperatura. Não iniciar lotes antigos paralelos ou execuções sem limite.

Exemplo de continuação curta, usando nome **novo**:

```powershell
Set-Location F:\mame-src
python capture_scripts/console_refs/tarefa_limitada.py --seconds 120 capture_scripts/console_refs/pce_trecho_curto.py --state captures/referencias_consoles_01/pce/fase_12/coleta_01/f006000.state --name totaku_kai_tiro_02 --frames 900 --fire
```

Primeiro fechar a comparação de armamento e resistência dos dois navios; completar animações/tiros do E75 com upgrade e músicas exclusivas. A campanha completa está autorizada pelo usuário se necessária, mas não é preciso repetir fases já cobertas para destravar a fortaleza. NES fica em segundo plano nesta retomada. Não apagar os ensaios anteriores.
