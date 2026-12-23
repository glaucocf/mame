# Memória de trabalho — 1943 híbrido, arcade, NES e PC Engine

## Atualização posterior: três navios e correção das fases NES

Observação adicional do usuário sobre armas NES: **Shot Gun da P38 com gráfico do Kai, mas identificada como Shot Gun de 1943; disparos simultâneos de armas diferentes**, exemplo Laser1943 + Shot Gun1943 com arteKai. Registrado em `capture_scripts/console_refs/NES_PCE_MAPA_FASES.md`. Não presumir seleção exclusiva de arma no NES, nem deduzir HP/dano/cadência/limites apenas da aparência. Informação fornecida pelo usuário, sem novos testes.

Prancha nova: [YAMATO, TOTAKU e TOTAKU KAI](captures/pce_ineditas_01/comparacao_yamato_totakus/index.html), PNGs marcados/limpos e fontes na mesma pasta. **Somente material existente, nenhum emulador ou teste novo**, uma tarefa limitada por vez. Arcade com arte Kai (`1943h10111`), 31 armamentos. PCE 16/27 armamentos + alvo AF2D = 17/28 registros. F1–F4 marcam os quatro canhões da popa omitidos; amarelo 1–11 compara as duas TOTAKUs; 1 é TK07 e aparece também no arcade. Faixa externa tem quatro pares no arcade e três na KAI; a fila equivalente omitida continua incerta. N1/N2 marcam o par entre baterias dianteiras no PCE, diferença de disposição sem prova de entidade inédita. Proa PCE recuperada de estados antigos, popa KAI completada de outro; registro medido do casco 408/24 substitui a estimativa anterior 414/30.

**Correção expressa do usuário: NES tem 24 fases, não 26; não cobre toda a campanha Kai depois das primeiras 16.** Pesquisa histórica recuperada em `C:\Users\glauc\OneDrive\Imagens\Games\194x\Bosses\z-index.html`, lida sem alterar os originais. Tabela completa e objetivos: [NES_PCE_MAPA_FASES.md](capture_scripts/console_refs/NES_PCE_MAPA_FASES.md). NES17–24 → Kai1,2,5,6,7,9,similar8,similar10; →1943 2,3,7,9,12,15,similar14,similar16. NES23 reúne Ayako I/II/III; NES24 reúne oito modelos de navio em série. NES é referência de limitações para SMS/GG; PCE prioritário pelo conteúdo inédito. Usuário identifica AKAGI na primeira fase PCE, substituindo KAGA, e a música não tocada do arcade na batalha de superfície da ISE; associação exata de IDs de áudio ainda pendente. Estas notas são posteriores aos commits publicados.

## Continuação concluída — navios e Ayakoes PCE

Identificação posterior do usuário: o canhão grande central **TK07/número1 da prancha**, entre a segunda bateria gigante e o centro de controle, existe no arcade; foi omitido na TOTAKU PCE e restaurado na Kai. Ele encontrou também quatro canhões da popa do arcade ausentes no PCE e fechou a contagem visual em31, compatível com o cadastro de31registros arcade. **As11 adições da prancha são em relação à TOTAKU reduzida do PCE, não11 inovações frente ao arcade.** A correspondência completa de posições ainda está em aberto. Anotação posterior aos commits de publicação, sem nova captura/teste.

Pranchas acrescentadas a pedido do usuário: `captures/pce_ineditas_01/comparacao_totaku/totakus_lado_a_lado.png` e `totakus_11_extras.png`, com as 11 peças extras numeradas. Reconstrução a partir da BAT e metasprites existentes; nenhum novo teste/emulação. O trecho de casco disponível não deve ser descrito como uma captura integral nativa. **Publicado no commit `3c10015a`, branch `1943hybrid`, com push concluído.** Foram enviados apenas nossos fontes, memórias e resultados selecionados; os experimentos do colega, a alteração dele em `pce_core.py` e as coletas brutas ficam fora.

Entrega atual: [navios_ayakos.html](captures/pce_ineditas_01/navios_ayakos.html), [levantamento completo](captures/pce_ineditas_01/NAVIOS_E_AYAKOES.md), [CSV das28partes](captures/pce_ineditas_01/partes_totaku.csv). Evidências, condições e pendências em [PCE_PESQUISA_EM_CURSO.md](capture_scripts/console_refs/PCE_PESQUISA_EM_CURSO.md). Esta atualização prevalece sobre as pendências do primeiro lote abaixo.

- TOTAKU/TOTAKU KAI reutilizam casco, suas cores principais e paleta7 de armamento nas amostras. Original17partes, Kai28, com11posições extras. Alvo central só ganha colisão quando contadorRAM1566==1. CSV conserva HP/posições/caixas e diferencia os contextos nativos0084=2/1.
- Ayako PCE I/III: contorno192×128 idêntico, mesmo descritor de9entradas SAT, quatro hélices auxiliares. Pintura interna/índices não são idênticos: preservar os dois conjuntos. Kai tem10entradas e duas hélices. Corpos grandes são sprites no PCE. Canhões visuais integram o corpo, sem HP lógico individual identificado.
- Três combates concluídos: I eIII **3 barras de2048**, totalmínimo6144; Kai **1536+2048+2048**, totalmínimo5632. Não comparar unidade bruta com arcade. Contador3 e passagem para fases3/6/10 validados; recarga terminal não é quarta barra. Arcade continua3/4/5ciclos com64ou72porciclo conformeengine.
- Nenhuma AyakoII funcional encontrada no construtor13: seletorvalidado0=I,1=III,2/3=auxiliares. Não alegar ausência de qualquer gráfico avulso na ROM. A hipótese do usuário de omissão daII é compatível com as rotas encontradas.
- **Correção importante:** libretro id0 dispara; id8 aciona especial. Coletor antigo chamava id8 de tiro. `pce_trecho_curto.py --fire` corrigido. Dados históricos preservados com ressalva. Posição1P X éRAM1089/10F9, nãoC99/D09.

Todos os novos trabalhadores passaram pelo limite de CPU e execução sequencial. Nenhum processo foi deixado ativo. Ainda falta catalogar exaustivamente gráficos/velocidades de todos os projéteis e músicas isoladas; não reiniciar lotes longos para isso. O envio acima foi feito sem novos testes de jogo.

## Retomada atual — 23/12/2026, após revisão da continuidade

O usuário autorizou retomar o material do colega, **uma tarefa por vez, limitando CPU**, pois as execuções anteriores saturaram e superaqueceram o notebook. Prioridade atual: **quatro missões inéditas do PCE**, E75 com jatos, cenários e músicas próprias. Autorizou a campanha PCE inteira se necessária e pediu comparar **TOTAKU/Yamato com TOTAKU KAI**. NES fica em segundo plano. Não repetir longas tentativas da fortaleza só para chegar às fases seguintes: já existem seleções diretas e estados posteriores.

Resultado desta retomada: [índice local](captures/pce_ineditas_01/index.html), [instruções e limites](captures/pce_ineditas_01/LEIA-ME.md), [validação](captures/pce_ineditas_01/validacao.json). Foram extraídos **366 estados existentes**, dos índices 7–12, em mapas BAT, padrões BG 8×8, padrões sprite 16×16, paletas, SAT e relações por quadro. Seis trechos novos de 900 quadros somam **5400 quadros consecutivos**, com estado completo por quadro e áudio estéreo. Áudio é a mistura nativa com efeitos, não música isolada/loop completo. Fontes antigos preservados.

- Índice 7: cartão TOTAKU original. 8: SUIJO YOSAI. 9: AYAKO KAI. 10: SENTO RESSHA. 11: cartão TOTAKU KAI/aproximação. 12: combate final. A execução antiga `fase_11/invenc_mega_k12_01` registra 11→12 no quadro 19770. Quatro missões inéditas não equivalem a quatro valores internos; esta seleção direta não comprova uma campanha contínua.
- E75 com upgrade confirmado visualmente: [prancha antes/depois](captures/pce_ineditas_01/comparacao_totaku/e75_antes_depois.png), peças isoladas com origem SAT/paleta.
- Comparação preliminar TOTAKU × TOTAKU KAI: nos estados 7/f18000 e 12/f6000, alinhando a BAT em 16 linhas, **704/704 tiles das colunas 11–21 têm bytes de desenho idênticos**. A faixa inclui água e casco. Cores desenhadas coincidem em 459/704 tiles. Isso confirma reaproveitamento nessa amostra, **não igualdade de ataques, HP ou colisões**. [Resultado](captures/pce_ineditas_01/comparacao_totaku/resultado.json).
- Novos scripts: `tarefa_limitada.py`, `pce_inventario_final.py`, `pce_catalogo.py`, `pce_trecho_curto.py`, `pce_comparacao_totaku.py`, `pce_fecha_entrega.py`, em `capture_scripts/console_refs`.

**Execução obrigatória nesta frente:** usar `tarefa_limitada.py`, que prepara o trabalhador suspenso, aplica Job Object antes de retomá-lo, limita a um núcleo lógico, prioridade ociosa, teto nominal de 25% de um núcleo (2,08% do CPU total neste notebook de 12 lógicos), rejeita segunda tarefa e encerra no prazo. Não mede temperatura nem garante condição térmica. Logs e consumo medido em `captures/pce_ineditas_01/execucoes`. Os trechos novos têm teto de 120 segundos por execução. Nenhum emulador/coletor ficou em execução ao encerrar esta etapa.

Pendências: comparar partes atingíveis, armas, resistência e condição de término dos dois navios; completar animações e tiros do E75 com upgrade; identificar/isolar músicas e loops exclusivos; expandir coleta apenas para lacunas demonstradas. Os fontes novos desta retomada e do colega ainda não foram enviados em novo commit/push.

A revisão anterior está em [REVISAO_CONTINUIDADE.md](capture_scripts/console_refs/REVISAO_CONTINUIDADE.md). Houve continuidade real, mas memórias antigas não acompanharam os experimentos. O seletor U do NES **já foi revalidado** pelo colega em `nes_u/fase_23_reval_01`: 0715=2C no quadro 937 e estado FF no 2400. Há partidas iniciadas nas missões 1–24 U/J; não há comprovação de todas concluídas. O wrapper PCE já aceita 2P. Não voltar a tratar essas etapas como nunca realizadas.

## Histórico da passagem anterior

Atualizado em 23/12/2026, America/Sao_Paulo. O usuário pediu esta passagem para outro colega continuar a análise. As duas capturas curtas que estavam em andamento terminaram. Não há captura deixada em execução por esta frente.

As memórias, os coletores NES/PCE e os ajustes de caminho foram publicados no commit **`7c7c0edc`**, branch `1943hybrid`, em 23/12/2026. Não foram executados novos testes para esse envio. As capturas brutas NES/PCE continuam locais e não acompanham esse commit; os limites de validação descritos nesta passagem permanecem válidos.

## Ler primeiro

- **Raiz atual e única de trabalho: `F:\mame-src`.** Não voltar a gravar ou executar a cópia antiga em C. A cópia manual para F terminou e o usuário autorizou a retomada.
- ROMs originais permanecem em E, somente como entradas. Não foram alteradas. As outras frentes de Contra, B-Wings, Days of Thunder e Rondo/Bloodlines são referências de método; não modificar seus fontes ou resultados.
- O usuário prefere continuidade sem confirmações rotineiras. Em commit/push, enviar apenas nossas mudanças, sem repetir análises ou testes. Houve um pedido explícito anterior nesse sentido.
- Detalhe da frente atual: [capture_scripts/console_refs/MEMORIA.md](capture_scripts/console_refs/MEMORIA.md). Esse documento contém os comandos, os formatos e as pendências reais.

## O projeto

O arcade unifica características de 1943 e 1943 Kai. Há 32 combinações nomeadas `1943h` mais cinco bits: idioma, engine/áudio, gfx2+gfx3, gfx4 e paleta. Idioma 0 japonês/1 inglês; nas demais posições 0 é 1943 e 1 é Kai.

Referências de engine em inglês usadas até aqui:

- `1943h10111`: engine clássica, arte e paletas Kai.
- `1943h11000`: engine Kai, arte e paletas clássicas.

**Nome do conjunto gráfico não prova comportamento da engine.** As variantes inglesas mantêm as 16 fases estendidas. O usuário excluiu da coleta de campanha a engine Kai japonesa, que prende o avanço à fase selecionada no DIP. Outra frente corrigirá esse problema.

O destino é `E:\Users\glauc\Emulador\SEGADEV\1943hybrid`, com referências de infraestrutura em AlineAlice. Áudio e gráfico têm demos separadas. Não substituir as ROMs exclusivas de áudio. O objetivo é preservar a sequência de quadros do arcade; velocidade de execução em tempo real é uma questão separada.

Nos 8 bits SMS/GG compartilham lógica, controles e recursos do ambiente do usuário. A paleta difere. Na torre existem alternativas de renderização pelo VDP do Mega Drive e framebuffer do 32X. A pesquisa atual de NES/PCE coleta referências e materiais; ainda não os importou no port Sega.

## Levantamento do arcade já entregue

Commit e push feitos: **`0b34d673`**, branch `1943hybrid`, remoto `https://github.com/glaucocf/mame.git`. Inclui pesquisa das Ayakoes, percentual e planilha.

- [capture_scripts/AYAKO.md](capture_scripts/AYAKO.md): controladores, hélices, canhões, caixas de colisão e HP por ciclo.
- [capture_scripts/PERCENTUAL_DESTRUICAO.md](capture_scripts/PERCENTUAL_DESTRUICAO.md): cálculo e impressão do destruction rate.
- Planilha: `captures/mesa_percentual_01/entrega/Teste_de_mesa_1943_e_Kai.xlsx`.
- Instruções: `captures/mesa_percentual_01/entrega/COMO_USAR.md`.
- Modelo Python: `capture_scripts/mesa_percentual.py`.

### Fatos confirmados

- Ayako I/II/III: 3/4/5 ciclos. Cada ciclo tem 64 HP na clássica e 72 no Kai. Os retângulos no alto representam os ciclos restantes.
- O controlador invisível é quem recebe dano nas regiões das hélices/corpo. Hélices e canhões visuais não têm HP próprio confirmado; os canhões disparam e o controlador também emite padrões.
- O resultado percentual é o byte **E454**, em binário. E455–E457 são os dígitos para impressão.
- Navios: crédito de dano nas partes cadastradas em relação ao HP inicial dessas partes. Dano parcial pode ser creditado.
- Daihiryus: aviões contabilizados que surgiram e foram abatidos no trecho final.
- A conversão da razão usa a tabela peculiar do jogo: `q=floor(256*D/T)`; `t=[0,1,1,2,3,4,4,5,5,6,6,7,8,8,9,9]`; resultado `10*t[q>>4]+t[q&15]`, com casos próprios de zero e 100. **17/19 dá 94**, não 89.
- Ayako totalmente abatida: `100-10*floor(E1A2/11)`. E1A2 avança a cada 60 quadros observados; degrau de 660 quadros. Aos 51 incrementos ocorre escape. No escape: 10 pontos percentuais por ciclo inteiro removido; dano parcial no ciclo aberto não entra.
- Percentual escolhe **Special Bonus**. 100% dá 50.000 na primeira tentativa e 20.000 na repetição. A recarga vem de tabela por fase/tentativa e depende do sucesso. Cada unidade excedente com energia cheia rende 10 pontos.
- No modelo clássico E552/E553 são acumuladores de 8 bits. No Kai E552–E553 é total de 16 bits e E554–E555 é crédito de 16 bits.
- A planilha inclui as 32 combinações de alvo/engine, 488 partes de navio e controle para excluir peças ausentes na repetição. Foi calculada no Excel 16.0, com conferência dos 32 alvos e casos de fronteira.

## Referências novas solicitadas pelo usuário

- PCE: `E:\Users\glauc\Emulador\PCE\HuCard\1943_Kai_(J).pce`.
- NES: `E:\Users\glauc\Emulador\NES\Roms\1943 (U).nes` e `1943 (J).nes`.
- O usuário informou extras no PCE: E75 com jatos sob as asas e tiros diferentes; SUIJO YOSAI, AYAKO KAI, SENTO RESSHA e TOTAKU KAI. Incluir essas identidades no catálogo, não apenas os equivalentes do arcade.
- O usuário corrigiu o relato anterior: **24 fases NES, 16 iniciais + 8**, com reaproveitamento parcial de Kai e chefes em série nas duas últimas. Ver `capture_scripts/console_refs/NES_PCE_MAPA_FASES.md`. A correção é compatível com os cheats de 24 missões e o término especial em 0x2F; não confundir isso com uma campanha inteira já concluída na coleta.

## Migração para F

Antes de o usuário avisar que a cópia estava incompleta, esta frente já tinha copiado seus novos coletores e a coleta para F. Após esse aviso, parou de executar/gravar em F e produziu a listagem solicitada em C. Depois da autorização de retomada, trabalhou somente em F.

- Os **1.726 arquivos / 360.006.182 bytes** da coleta anterior foram encontrados em F. Os registros principais das 12 fases PCE estão presentes.
- Ao retomar, foram atualizados caminhos absolutos antigos em **474 arquivos**, incluindo configurações e relatórios gerados de capturas antigas. Registro: `capture_scripts/retomada_20261223.json`.
- Gerador e verificador da planilha agora usam `captures/mesa_percentual_01/entrega` dentro de F, em vez de procurar uma pasta de outputs no pai da antiga raiz.
- `capture_scripts/atualiza_raiz_20261223.py` é um registro histórico da primeira migração e lê C. **Não o executar na continuação.**
- O colega da cópia mencionou aproximadamente 170 arquivos faltantes no projeto geral. A conferência acima cobre esta coleta, não a integridade do repositório inteiro. Não restaurar arquivos de outras frentes em massa.

## Próxima ação

Seguir a retomada atual no início deste documento e [capture_scripts/console_refs/MEMORIA.md](capture_scripts/console_refs/MEMORIA.md). O PCE tem agora a primeira extração/catalogação dos índices 7–12. Priorizar comparação TOTAKU/TOTAKU KAI e os recursos inéditos, sempre sob limite de CPU. Ainda não há análise completa de HP/ataques, músicas isoladas ou todas as animações; não reiniciar campanhas em lote. A validação do seletor NES U foi realizada pelo colega, conforme registrado acima.
