# Retomada PCE — caderno de evidências em curso

## Comparação tripla posterior, sem novos testes

`captures/pce_ineditas_01/comparacao_yamato_totakus/` contém `index.html`, duas pranchas, fontes/posições e `COMPARACAO.md`. Script offline `pce_yamato_totakus.py`: amostras antigas de RAM arcade localizam31armamentos; F1–F4 são os quatro da popa; 1/TK07 encontra equivalente arcade. Proa PCE recuperada dos estados7/f012000 e12/f006600, popaKai de12/f006000; registro por Y+BYR=408/24, seis pixels diferente da estimativa anterior414/30. Faixa externa4pares arcade/3Kai sem associação individual de uma fila omitida. N1/N2 identifica diferença de disposição, não prova novos tipos de entidades. PCE17/28 inclui AF2D não desenhado:16/27armamentos. Nenhum jogo/teste executado. Gerador sob tarefa_limitada, sequencial.

**Correção do usuário: NES24fases, não26; segunda parte é seleção parcial do Kai.** Tabela e pesquisa histórica em [NES_PCE_MAPA_FASES.md](NES_PCE_MAPA_FASES.md). Também registradas AKAGI na fase1PCE e música não tocada do arcade na superfície da ISE, como referência fornecida pelo usuário, sem nova medição de áudio.

Atualização de trabalho em 23/12/2026. Esta nota complementa as duas memórias e deve ser lida antes de continuar. Usuário ampliou o pedido: comparar TOTAKU/TOTAKU KAI; Ayako I/III PCE contra arcade; procurar Ayako II funcional/escondida e colher HP/canhões/ataques. **Uma tarefa por vez, sempre `tarefa_limitada.py`, nominal 2,08% CPU total/um núcleo/prioridade ociosa.** Nunca lançar lotes paralelos. Trabalho só F. Originais E e capturas antigas preservados.

## Resultados consolidados desta etapa

Entrega: `captures/pce_ineditas_01/NAVIOS_E_AYAKOES.md`, `navios_ayakos.html`, `partes_totaku.csv` e `validacao_batalhas.json`. O índiceHTML inicial foi ligado à atualização. **A2 recebe um ponteiro de tabela; não confundir esse ponteiro com a entrada zero.** Essa leitura foi corrigida antes das conclusões: Ayakoes PCE têm **três barras vivas**, e o seletor13 válido é **0–3**. O ensaio inicial com índice4 fica preservado como inválido, não como chefe adicional.

- I/III: 3×2048 de dano mínimo =6144, três esgotamentos reais seguidos até fases3/6. Kai:1536+2048+2048=5632, seguida atéfase10. Prova completa em `navios_lab/consolidado/ciclos.json` e CSVs. A recarga terminal2047 não constitui quarta barra.
- Alvo central dos navios: é **condicionalmente atingível**, não imune para sempre. Máscara0 até contador RAM1566=1; então0C. Teste artificial32quadros confirmou0→12 nas duas ROMs, sem alterar HP inimigo. Contagem17/28 inclui o próprio central; soma mínima de todos os limiares9472/8832.
- Corpos PCE I/III:192×128, mesmo contorno transparente e descritorB07A de9entradas SAT; índices internos/pintura diferem. Kai:192×128,10entradas. **São sprites, não BG.** Extração por metasprite em `pce_metasprites.py` isolou o ator, sem cenário/tiros.
- I/III: quatro hélices auxiliares, sem colisão própria; Kai:duas. As imagens isoladas dos auxiliares são linhas das hélices, não canhões. Os três canhões visuais da fuselagem integram o desenho do corpo; não têm registros de HP individuais identificados na amostra.
- Seletor13 validado:0→I(85BA),1→III(881F),2→auxiliar(88F0),3→auxiliar(8919). Nenhuma II funcional encontrada nesse despachante. A busca não prova ausência de todo gráfico sem referência na ROM.
- Mísseis da Kai: entidades1D, HP31 (limiar32), gráficos ativos observados3E4/3E6, paleta8; imagens em `metasprites/kai_tipo_1D_slot_*.png`. Entradas em explosão/máscara0 podem conservar HP31; não tratá-las como mísseis ativos.
- Reutilizado arcade:3canhões nas I/III, mesmas coordenadas nas observações de1943h10111. **Não usar o subconjunto de hélices reconhecido no primeiro quadro como quantidade visual definitiva**; outras entidades e agrupamentos exigem conferência. Não alterar a conclusão antiga de HP3/4/5ciclos por essa contagem visual parcial.

Sem emulador/coletor deixado ativo ao encerrar esta etapa. **Publicado no commit `3c10015a`, com push na branch `1943hybrid`**, a pedido do usuário e sem novos testes. Inclui só nossos fontes, memórias e resultados selecionados; coletas brutas e experimentos do colega continuam locais. A prancha nova `totakus_11_extras.png` marca as 11 peças adicionais. Pendências restritas: mapear todas as velocidades/origens e formas de projétil, finalizar músicas isoladas e eventual procura de gráficos não referenciados; não refazer campanhas em lote.

## Correção de entrada que muda a interpretação dos dados

`pce_navios_lab.py`, ensaio `captures/pce_ineditas_01/navios_lab/botoes_totaku_01`: mesmos estados, 30 quadros soltos + 180 por variante. **Libretro joypad id 0 dispara; id 8 aciona especial/limpeza de tela.** O coletor antigo dizia que id 8 era tiro e estava errado. Os metadados históricos não foram reescritos. Material gráfico continua útil, mas essas execuções não são testes de tiro normal. `pce_trecho_curto.py --fire` agora usa 0 e registra o id. Os seis clipes anteriores eram sem botões, não afetados. Scripts históricos do colega continuam intactos e podem conter a mesma identificação errada: não os executar automaticamente.

Posição 1P: **BaseRAM 1089 é X baixo, 10F9 X alto; 11D9 Y**. C99/D09 são variáveis de movimento/bancagem, **não a posição X**. Duas tentativas iniciais `tiro_centro_totaku_01/02` usaram essa hipótese errada e foram preservadas como inconclusivas para alinhamento. O ensaio correto é `tiro_centro_totaku_03` (X=128, Y=200, 600 sem tiro + 600 com tiro), e `tiro_centro_totaku_kai_01`. Alterações apenas na posição inicial do jogador; nenhum HP inimigo forçado.

## Estruturas e prova de dano

48 entidades lógicas, slot i=0..47:

- Tipo: RAM 08C9+i; flags 09A9+i; máscara de colisão 0A89+i.
- HP de 16 bits: baixo **159B+i**, alto **15CB+i**.
- X mundial: 10A9+i + 256*1119+i; Y: 11F9+i + 256*1269+i. X pode ter bits altos de rolagem; a projeção visível usa sua parte cíclica. Não interpretar valor mundial grande como corrupção.
- PC do programa principal: 0CB9+i + 256*0D29+i.
- Programa VM paralelo: 1BFB+i + 256*1C2B+i; recarga 1B9B+i, timer 1BCB+i. **Campos chamados `attack_script/reload/timer` nos primeiros JSONs são nomes provisórios; não provam que todo programa paralelo dispara.**
- Offsets de caixa: 13B9+i/1429+i/1499+i/1509+i. Rotina faz comparação em coordenadas divididas por dois. [-4,4] resulta em 16 pixels de extensão; [-2,2], 8. Estados ao fim do quadro não excluem mudanças temporárias dentro do quadro.

Prova estática: ROM **01A5FC–01A631**, código mapeado 65FC–6631, lê 359B,X/35CB,X, subtrai dano 38/39 e seta bit 04 nas flags quando o alto fica negativo. **HP zero ainda não é morte; precisa ficar negativo**. Valor FFFF é -1 nesse campo, não automaticamente 65535 HP. VM **8C** (handler 6A7C, ROM 01AA7C) inicializa HP; 8D soma HP. Código e tabela de opcodes lidos do fonte local MAME por `pce_rom_probe.py`, sem alterar ROM.

`pce_rom_probe.py` consulta a tabela HuC6280 do MAME. Endereços `pc?` são hipóteses de mapeamento. Código C/D fica em ROM 018000–01BFFF, CPU 4000–7FFF. Para handlers VM, ROM=14000+handler. O primeiro ensaio de F2 como opcode era inválido: **F2 em cabeçalhos CA é operando, não opcode VM**. Não usar aquela desmontagem como evidência. Evitar `--count` duplicado: argparse toma o último e pode gerar saída excessiva.

## TOTAKU × TOTAKU KAI: resultados fortes

Dados `navios_lab/relacoes/partes.json`, `cores.json`, `distribuicao_partes.png` e `inventario_original/`.

- Estados recomendados: original índice7/f10500, Kai índice12/f5100.
- **17 partes na original, 28 na Kai**. O central AF2D começa com máscara0; há **16 e27 outras partes diretamente atingíveis**. Quando RAM1566 chega a1, o central habilita máscara0C e também deve ser destruído.
- Família / contagem original→Kai / HP bruto original→Kai:
  - bateria principal AE99: 3→3, 1535→1535 (1536 de dano para esgotar).
  - pequeno AD2F: 6→12, 255→127 (256→128).
  - médio AD5E: 6→10, 383→191 (384→192).
  - grande AD8D: 1→2, 767→255 (768→256).
  - estrutura central AF2D: 1→1,255→255, **colisão habilitada apenas ao restar uma parte**; limiar256 no final.
- As 17 posições originais coincidem com parte das 28 posições Kai, relativas ao elemento AF2D. A Kai acrescenta 6 pequenos, 4 médios e 1 grande.
- Esses valores são dos contextos nativos observados. RAM **0084 é subestado/trecho da missão, não um contador de tentativas confirmado**. Original7: 0→1 em7368, 1→2 em9804; Kai12: 0→1 em4237. Scripts compartilhados escolhem HP maior quando 84==2; não forçar 84 para “igualar dificuldade”, porque mudaria o contexto real do jogo.
- Scripts principais dos canhões estão no banco ROM **0F**, CPU ADxx/AE99/AF2D. Exemplo pequeno ROM01ED00: inicializa127, se missão!=1 e RAM84==2 muda para255. Médios191/383; grande255/767; principais1535.
- **Desenho do casco reaproveitado**: 704 tiles planares iguais na faixa antes medida. Cores efetivas do casco (preto, verde, laranja, cinza etc.) coincidem; diferenças eram tons de água em tiles de borda. **Paleta 7 de sprites de armamento igual em todas as16 entradas** nas duas amostras. Não afirmar “mesmo jogo, só paleta”: há mais partes.
- Pequenos/médios: caixa observada8×8, máscara0C. Grandes/principais:16×16, máscara0C. Estrutura central máscara0.

Ataques ainda em análise. Cuidado: VM **CA** (ROM01B0E6) configura **orientação/seguimento** (3D7B/3DDB/3E0B), não rotular como disparo sem prova. Rotina66E0 aponta para jogador e muda389B (ângulo). VM paralelo AB recarrega timer e avança PC mesmo em FF; por isso PC7C6D após primeiro tick pode executar disparo na próxima chamada. Script7C6C começaFF, próximo7C6D começa9A. VM9A tem teste probabilístico e cria entidade com coordenadas relativas; intervalos de recarga não são garantia de tiro a cada chamada. Não classificar tipos5/6 como aviões só pelo número.

## AYAKO KAI: coleta controlada já revelou ciclos

- Índice9. Corpo: entidade **tipo1C**, slot47; dois auxiliares1C têm máscara0/HPFFFF nos estados examinados.
- Entidades **1D com HP31 são móveis e emitidas**, não tratá-las como seis canhões. Posições acompanham leque/projéteis; falta fechar identificação gráfica.
- Corpo inicia **HP1535** na captura original, desde quadro5717; controle sem tiro600 conserva1535. Tiro normal: decrementos16; termina15 no quadro595.
- `navios_lab/ayako_kai_centro_01`:600 sem/com tiro, jogador128/210, HP inimigo não alterado.
- Continuação `trechos/ayako_kai_destruicao_01` (nome histórico da tentativa; **não morreu nessa primeira barra**): quadro7 HPFFFF/flags85; quadro8 recarga2047/flags81.
- `ayako_kai_ciclo_02_01`:900 quadros; novo esgotamento599, recarga2047 no600.
- `ayako_kai_ciclo_03_01`:900 quadros; outra recarga; fimHP2047/flags01 (intervalo do programa).
- `ayako_kai_ciclo_04_01`:900 quadros; **termina na fase10**. Falta consolidar o quadro exato do quarto esgotamento/morte e transição.
- ROM020554: `8C FF07; D8; A2 <tabela>`. D8 incrementa **RAM1B0B+slot**; A2 usa esse contador como índice. Entradas1/2 C563,3 C56F,4 C586. A quarta dirige ao encerramento; a recarga escrita antes do salto final não deve ser contada como quinta barra viva.
- Consolidação confirmou **3 barras**, primeira1536 de dano e outras2×2048 =5632. A leitura preliminar de4 contava o ponteiro da tabelaA2 como uma entrada e foi descartada. Não comparar unidades brutas com arcade sem considerar força das armas.
- Caixa observada no fim de4985 quadros nativos: offsetsF0/10/F0/10,64×64. Não afirmar ausência de testes adicionais dentro do quadro sem analisar código.
- `navios_lab/ayako_kai/comparacao_visual.png` inclui PCE e AyakoI/II/III arcade com **arteKai**, usando1943h10111 (engine1943, gfx/paletaKai). Nenhum arcade executado de novo. Similaridade visual mais clara com I dourada, acrescentando estrutura de duas caudas/P38.

## Novo pedido: I/III PCE e busca da II

`pce_ayako_modelos.py` leu dados antigos, sem emular:

- PCE índice2: controlador tipo13, slot47, HP2047, ativo desde7127; amostra **fase02/f7500**.
- PCE índice5: mesmo tipo13, HP2047, ativo desde7094; **fase05/f7500**.
- Ambos têm quatro auxiliares tipo13 sem colisão direta/HPFFFF na amostra; **não chamar de canhões ou hélices sem correlacionar com imagem/emissão**.
- Prancha `navios_lab/ayako_modelos/tres_modelos.png` mostra I dourada, III cinza e Kai. São visualmente correspondentes às I/III da arteKai do arcade.
- Tabela de construtores ROM01B68C, entidade tipo13 ->85A7. A2 recebe **ponteiro85B2**, cujas quatro entradas são **0→85BA(I),1→881F(III),2→88F0(aux),3→8919(aux)**. As quatro foram executadas em `seletor_13_validado`. O índice4 fora da tabela no piloto não é uma definição válida. Isso **não prova que não exista gráfico avulso da II em outra parte da ROM**.
- Cuidado: **VM C6 escreve36BB, ID de som de impacto**, não modelo gráfico. Os valores0C/13 nos cabeçalhos não são prova de “modelo0C/13”.
- I/III foram concluídas com laser de cheat nível2, sem escrever HP inimigo. Três barras de2048 em ambas, fases seguintes3/6. Seletor0–3 validado em cópias, com escritas registradas; não reclassificar esse ensaio como campanha nativa.

## Scripts e saídas novos

`pce_navios_lab.py`, `pce_rom_probe.py`, `pce_navios_inventario.py`, `pce_navios_relacoes.py`, `pce_ayako_analise.py`, `pce_ayako_modelos.py`. Todos em `capture_scripts/console_refs`; todos os trabalhos de emulação/análise executados via tarefa_limitada. Dados sob `captures/pce_ineditas_01/navios_lab` e `trechos`. Não enviados em commit/push nesta etapa.

ÍndiceHTML/LEIA-ME ligados à entrega por `pce_resultados_batalhas.py`. As duas memórias recebem o resumo desta etapa. `pce_fecha_entrega.py` antigo **assume todo clipe com900 quadros**, portanto não reexecutar sem adaptar: agora há trechos de180,300,537 e561, além dos900. Para validar os combates usar `pce_batalhas_consolidar.py`.
