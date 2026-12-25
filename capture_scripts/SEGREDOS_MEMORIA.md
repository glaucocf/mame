# Passagem — segredos após as campanhas1P/2P

## Correção posterior: Mobi-chan localizado

Ler [MOBI_MEMORIA.md](MOBI_MEMORIA.md) para o avanço mais recente. A antiga
busca por `09F` era insuficiente: o robô usa a animação `0C6/0C7/0CE/0CF`.
Sua criação nativa foi encontrada nas campanhas de ambas as engines. Banco 4,
rotina `832E`: exige nibble baixo anterior de `E009` igual a `9` e slot livre;
template `83B2`, 1 HP, código de pontos `8F` = 100.000. Ele deve ser atingido
por tiro; não é bônus recolhido por contato. A seção histórica sobre `09F`
abaixo descreve apenas aquela pose, não a existência do personagem.

O total atual de campanhas deve ser lido em `captures/dificuldades_01/fila.json`;
os seis casos mencionados abaixo são o fechamento histórico da dificuldade 1.

Pedido posterior do usuário: esclarecer se1P era1943 ouambos; concluir2Pnos
mesmos jogos; depois priorizar condições de segredos pelo disassembly. Na resposta
anterior havia1caso concluído; a fila avançou em segundo plano e no novo pedido
já havia5. A informação inicial foi corrigida após ler o estado real.

Agora os seis casosD01 passaram por16fases+encerramento e análise:
1943P1/P2/P3=164687/162340/154559quadros;
KaiP1/P2/P3=290667/289822/284743. P3 significaambos. Restam90das96 campanhas.
Os casesP2 mantêm a preparação instrumental do1P desativado antes da decolagem.

Depois da entrega estática, a fila original foi retomada: D16/1943/1P entrou
normalmente, com `first_players=1`; seis campanhas validadas. A pesquisa offline
já havia terminado antes de iniciar esse emulador. Continuar consultando o estado
real e manter apenas um trabalhador pesado. O arquivoPAUSAR criado nesta etapa
foi removido; não presumir que a fila ficou pausada.

A fila foi pausada entre campanhas enquanto se investigavam os segredos.
Todo trabalho pesado foi sequencial sob `tarefa_limitada.py`:2,08%totalCPU,
afinidade1,prioridadeociosa,Jobagrupadoparafilhos. Nenhuma nova partida durante
o disassembly desta etapa. Para o estado presente, ler `fila.json`; não supor
que a pausa permanece apenas porque esta nota descreve o procedimento.

Entrega: `F:\mame-src\captures\segredos_01\index.html` e `CONDICOES.md`.
Scripts: `segredos_levantamento.py`, `segredos_cobertura.py`, `segredos_relatorio.py`.
São guardados por `CODEX_CPU_LIMITED_WORKER`; usar o limitador. O primeiro usa
unidasm local com `--build-processes8`, demais podemusar padrão1. Nenhum commit
ou push solicitado nesta etapa; não incluir arquivos alheios na futura publicação.

## Identidades e condições corrigidas

- **Morango02F/p9**:template75E3classic/77A4Kai,10HPinvisível; ao esgotar,
  função7610/77D1 torna coletável, tipo0D, pontos10000.
- **Barril258–25D/pF**:template6F8D/70DF,11HPinvisível; função6FCF/7121;
  tipo02 após revelar;10000pontos na coleta.
- **Vaca09E/p0**:template7353/7514,11HPinvisível; função7380/7541;
  tipo0B após revelar;20000pontos. **Não é o robô.** Nomes provisórios dos
  primeiros arquivosASM foram corrigidos de`robot`para`cow`.
- **Broto/plantaF8/ED/EE/EF/pF**:template7651/7812;flags05,type0E,
  só contato, não tiro. Primeiro contato handler590B/5A1B marca+10FF, pontua500,
  toca animação4×20atualizações e habilita novo contato; segundo pontua2000 e
  remove. Não atribuirHP1como resistência, poisnãohácollisioncomtirosnesseestado.
- **Libélula097/pD**:template7731/7900;func771C/78EB exigeE312>=8créditos
  disponíveis no momento doevento. Usa alocador06EC/064C,poolpermitidolivre.
  Flags02:atingível,semcoletaporcontato;HP1,pontos10000aodestruir. Trêscréditos
  depositadosnapreparaçãodamatriznãosatisfazemrequisitoapósStart.
- **Símbolo09C/09D**:aviãoespecial1HPprogramadofases3,6,11,14;ao derrotar,
  sequência transforma emsímbolocoletável;5000pontos e+57 do jogador recebe40hex.
  Não chamar40de40ou64segundossemqualificartemporizador. Primeira criação739C/
  755D;segunda73A2/7563 exigeF208eF288nãozero. Templates73BD/73DD e757E/759E.
- **Robôcomarma09F**:artepresente1943;Kaiusamesmocódigocomartedelaser.
  Não foi encontrado como bônus nos caminhos investigados. Conferência de todos
  osDMA dos três casos1943:zero09F. Nos trêsKai:15147/13225/26427registros com
  09F, nos slots de tiros, coerentes comlaser. Em1943h11000(engineKai/artclassic),
  isso pode mostrar o robô no lugar do segmento laser. Não confundir evidência
  gráfica com item nativo; ausência na campanha invencível não prova ausência
  em todo ramo(GameOver/Continue e outras escolhas não estão cobertos).

## Gatinho

Rarehelper7254classic/73B6Kai usaE00Eanterior&0F==0, soma99hex(153) e tenta
alocar livre entreF5C0 eF7A0,paso20hex,+08zero. Item7270/73E1;tipo0A/0F;
arma10/50. **Condição favorável não garante alocação se o pool estiver cheio.**
E00E também éincrementado77hexporrotinadedisparos de inimigos,banco0:B6C6classic/
B7C9Kai. Não dar probabilidade independente1/16apenaspela máscara: histórico
de disparos e duração dos atores interfere noestado.

Tabela de eventos fica em11ABclassic/10F6Kai,16ponteiros. Banco2 parafases1–8,
5para9–15,7para16. Registros6bytes:limiarE411:uint16,função:uint16,banco:uint8,
bytefinal. Despachante exigeE423==0,bytealtoigual,bytebaixo>=limiar eavançaE413
em6. Cursor podevoltar16bits; não tratarcomo posição ordenada linear semwrap.

Setechamadasraras nasduasengines:fase2/A300;3/B201;4/9481e1807;7/A101;
10/9203;14/A181. E411é cursorlógico,nãoquadro nem coordenada de tela. No1943,
há também bônus de inimigo+15=08quando nibblealtozerado;grupoE200+índice pode
reter esse nibble até último membro. NoKai08→73D2→7401éLasercomum,nãoo raro.

**Duas coletas naturais comprovadas**:KaiP2,fase2,condição141186E0→79,
itemRAM141187,coleta141304→RAM141305,F6A0,F2D1=50,PC59B9. KaiP3,fase4,
coleta161608→RAM161609,1P,F620,F25108→50,PC59B9. JSONcom atorantes doefeito
em `coletas_gatinho.json`. Imagensiniciais podemteritemaindasobHUD; não afirmar
que são fotografias grandes limpas doitem. Arte nativa na prancha permite vê-lo.

## Artefatos e limites

`eventos_programados.csv`:150chamadas da regiãoitens/segredos.
`eventos_segredos.csv`:132chamadas nomeadas, comfase,cursor,banco,endereçoefunção.
Repetiçõespreservadas(cowfases10/12possuemduascriaçõesnomesmocursor).
`templates.csv`:31templates candidatosdaárea;`pontos.csv`:decodifica valores
pelatabelabase239B/2337,offset+17 apontaúltimodígito;oitodígitosdecimaisumbytecada,
nãoBCDcompactado. Códigos37/4F/5F/67/6F=500/2000/5000/10000/20000.

`graficos_secretos.png` emcadaROM extraiROM+PROM, não redesenhaimagens.
09F doKai na pranchatemdesenhodelaser; nãoestávazio. Os gráficos não provam
que todos os desenhos foram coletados. `cobertura_robo_09F.csv` conferencia
1346806DMA nosseiscasos;`candidatos_bytes_09F.json` guarda referências brutas,
quepodemserendereços/opcodes enãoinstrucõesdedesenharrobô.

ASMmenorespartemdeentradasconhecidas. +1C éreferência de sequência aousar
nodano/morte; +1E cursorativo. Interpretadoravança7parapróximoquadro;
marcador00chamarotinaZ80,FFmudaoponteirodasequência,FEremoveator. Nãochamar
+1Cdefunçãodecolisãouniversal. Hááreasdedadosdecodificadascomocódigonas
listagensmaiores;evitarconclusõesdeopcodesnessasáreas.

O coletor daspróximascampanhasteveajustesódePNG:esperaitemsairdoHUD(y>=40)
antesdemarcargráfico/paleta/tipocomofotografado,semalterarRAM/input/bot.
Nada foi alterado nasROMs ouXMLs.
