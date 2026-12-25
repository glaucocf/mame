# Passagem — dificuldades e segredos do arcade

## Pedido e estado

Glauco revisou o plano em 24/12/2026. A meta é de 58 campanhas. Completar
1, 16, 2, 15, 3, 14, 4, 13 com 1P, 2P e ambos nas duas engines. Depois seguir
6, 8, 9, 10 e 11 com 1P somente, cada vez primeiro 1943 e depois Kai.
Todas as campanhas usam as 16 fases, inclusive no Kai híbrido. A coleta de
96 campanhas foi substituída por esse plano.
Também pediu procurar e tentar pegar gatinho, borboleta/libélula, robô armado,
morango, barril e outros itens revelados por alvos invisíveis. Perguntou se
disassembly ajudaria: estamos combinando código e execução, sem cancelar a fila.

**Novas partidas estão autorizadas neste pedido.** A proibição anterior de novos
testes era da tarefa Level Select. Não há pedido atual de commit/push.

Tudo desta frente está em `F:\mame-src\captures\dificuldades_01`. Ler `fila.json`
e `campaign/.../status.json` para saber o estado real. Contar somente campanhas
com análise aprovada.

**Primeiro resultado válido:**1943h10000,D01,P1 concluído e analisado:164687
quadrosRAM consecutivos,164685DMA, programa principal igual ao catálogo antigo,
30efeitos confirmados de energia/arma,6807 instâncias comsnapshot e3530 projéteis
inimigos. Os30efeitos não são30itens diferentes. Drenagem qualificada160quadros
em todas as16fases, somente neste caso. Sem gatinho natural confirmado. As duas
imagens marcadas comoitem foram do encerramento, sem contato/efeito de coleta.
A fila foi retomada após conferência e iniciouD01/P2 com `first_players=2`.
Continuar consultando o estado real;95campanhas ainda não estavam concluídas
quando esta nota foi escrita. A primeira análise levou53,75s sob a cota e passou
na integridade dos fluxos. CSVs comparativos já existem; atualizam a cada caso.

A fila foi iniciada em processo oculto, PID38536. O primeiro trabalhador Python
foi24180; emulador13744. PIDs são históricos, conferir atividade antes de agir.
O índiceHTML se atualiza e distingue `running`, `analysing`, `complete`, falha.

## CPU e execução

Uma tarefa pesada por vez. `console_refs/tarefa_limitada.py` usa Job Windows com
cota agregada para trabalhador e filhos:25% de um núcleo lógico,2,08% do total
neste notebook de12 processadores lógicos; afinidade em um processador e
prioridade ociosa. `--build-processes8` abre espaço aos subprocessos doMAME;
não autoriza oito emuladores. `--campaign --seconds7200` só estende o prazo,
sem aumentar CPU. O relatório de CPU do trabalhador Python não inclui o filho
MAME, embora ambos estejam dentro do mesmo limite doJob.

`dificuldades_fila.py` é o coordenador leve. Inicia um MAME limitado, espera sair,
inicia análise limitada, depois passa à próxima campanha. Para em erro ou com
menos de15GiB livres. `PAUSAR.txt` pausa entre campanhas. Não há retomada
automática no meio de uma campanha interrompida, mesmo com os estados salvos.
Se o processo for reiniciado, campanhas completas são preservadas; uma pasta
incompleta faz a fila parar para revisão. Não excluir ou sobrepor capturas.

## Configuração e pilotos

ROMs canônicas:1943h10000, inglês/classic/arteclassic, e1943h11111,
inglês/Kai/arteKai. MAME-listxml confirmou16 dificuldades, DSWA mask15,
valor16−nível;8 éNormal. Começar pela fase0. A associação ao catálogo antigo
1943h10111/1943h11000 só é aplicada após igualdade de hash do programa principal;
aqueles catálogos tinham arte cruzada, portanto o nome visual ainda pode mudar.

Pilotos de3000 quadros válidos:classic1P `pilot_02/.../P1`; classic2P/ambos
eKai1P/2P/ambos em `pilot_03`. `pilot_01` teve erro de zlib e é inválido;
`pilot_02/P2` iniciou os dois e não vale como2P sozinho. Fluxos do pilotoKaiambos
foram conferidos:3000RAM/2998DMA, sem lacunas. `complete:false` é esperado nele.

Start2 nativo inicia os dois aviões. A preparação2P sozinho limpa uma única vez
F200..F27F antes da decolagem, posicionando as células fora da tela. Mantém
inimigos e rank. Intervenção documentada; não chamar isso de partida nativa
intocada. Os possíveis efeitos globais dessa preparação merecem qualificação.
Há guardas para jogador inesperado ou perda do jogador solicitado.

## Coletor e evidências

`dificuldades_coleta.lua`: RAM todos os quadros, DMA efetivo, comandos todos os
quadros, CSV de eventos, imagens por fase/item até500 e estados. Formatos:
RAM10251bytes(frame+D000..D806+E000..FFFF), DMA4102bytes e comandos6bytes.
Sem frameskip; áudio de saída desativado.

Convenção temporal: RAMn é lida no notifier; inputsn são aplicados depois para
o próximo quadro. Taps nativos rotuladosn ocorrem entreRAMn eRAMn+1. No analisador,
construtores/projéteis usam o evento do intervalo anterior e efeitos de coleta
expõem `ram_frame_after_effect=n+1`. Não deslocar stages/samples, que já são
eventos do próprio notifier. Isso preserva comparação rigorosa dos quadros.

Invencibilidade F214/F294=02. Energia F206/F286 diminui naturalmente; abaixo9
recebe reposição emergencial registrada como `energy_assistance`. Capacidade
E12F. Não se forçam arma, duração, HP inimigo, fase, rank ou item. O bot fica
1800 quadros sem disparar após assumir controle, exceto aproximação a itens;
depois dispara pulsos3on/3off e mira. Tenta recolher por controles normais.

A primeira campanha foi iniciada antes de ampliar a classificação de itens e
a mira nos alvos invisíveis. Seu coletor original foi recuperado em
`coletor_utilizado.lua`, com hash igual aos metadados. O contador ao vivo de itens
pode mostrar0 mesmo com coletas: arma00→01 noquadro12950, PC58B5, eenergia47→55
no13642, PC580F, atorF600/jogadorF200, já confirmam rotinas nativas. O pós-processo
reconstrói todos os candidatos da RAM, incluindo famílias que o filtro não viu.

As campanhas seguintes copiam o coletor utilizado para a própria pasta antes
de iniciar. Têm filtro pelo contato+0A, mira em gráficos000 atingíveis sem exigir
família, tap dos projéteis inimigos e tap da condição de geração do gatinho.
Mudanças de código não alteram o Lua que já está carregado no emulador.

`dificuldades_analise.py`: confere fluxos e modos; separa drenagem de energia de
coleta/assistência; cria instâncias de atores/projéteis, índice por segundo,
episódios de itens de cada quadro e coletas de energia/arma confirmadas peloPC.
`+0B` é campo bruto, não HP universal; nomes gráficos antigos são provisórios.
Som/contacto ou desaparecimento isolados não provam coleta. Coletas que não
mudam energia/arma ainda não estão todas qualificadas automaticamente.

## Disassembly e segredos

`dificuldades_disasm.py` gerou18 listagens Z80:fixo32KiB+8bancos16KiB porROM.
Há arquivosASM/BIN e hashes. Listagem linear inclui dados tratados como código,
portanto não é fonte original recuperado nem disassembly completo anotado.
`DISASSEMBLY_E_ITENS.md` na pasta de resultados reúne as evidências.

Tabela de dificuldade096Aclassic/08CAKai:quatro bytes por nível, copiados para
E1D0/E1D4,E1D1,E1D2/E1D6,E1D3; índice0..15 emE1D7. Não dar significados ainda
não comprovados aos quatro parâmetros. CSVextraído e assinatura de energia
estão em `parametros_dificuldade.csv` e `rotinas_energia.json`.

Desconto de1energia:banco1,classic escrita89A1/tapPC89A4;Kai89A5/89A8.
Nos intervalos iniciais medidos do nível1, energia inicial64 e160quadros/ponto.
Não generalizar às16 dificuldades. Rotinas de pickup são fixas e funcionam com
qualquer banco selecionado; não filtrar oPC580F/58B5 etc. pelo banco0.

Contato comum:classic57CD/tabela57E5,Kai58CE/tabela58E6; nibblebaixo+0A seleciona
efeito. +09bit1 habilita colisão contra tiros, bit0 contato com jogador. +1C é
referência de animação em vários atores, não função de colisão universal. Itens
normais podem ter referência723C, fora das famílias dos aviões pequenos.

Gatinho conhecido e testado anteriormente:template7270classic/73E1Kai;
tipos0A/0F; concede10/50 sem escrever diretamente na arma. Gráficos5C4/5C5/5CC/5CD,
paleta9. Ver `captures/GATINHO_DA_SORTE.md`. Geração rara:7254classic/73B6Kai,
valor anterior deE00E precisa ter nibblebaixo0; soma0x99(153). No clássico,
marcador de bônus+15=08 entra nessa rotina. **NoKai08 aponta para73D2/template7401,
não para73B6/73E1**; manter essa distinção. As referências das tabelas de eventos
à rotina rara estão em sete posições porengine, relacionadas no documento novo.

Já houve consulta real emD01/2P:intervalo11351,fase2,UPPER41727/LOWER12747,
E00E4D→E6,eligible0. Não houve aparição: a condição nativa falhou.

O tap novo emE00E identificaPC725D/73BF e grava `cat_spawn_roll` com elegibilidade,
stack, fase e rolagens. Ele não cria o item e não torna a condição favorável.
Borboleta/libélula, robô, morango e barril ainda não foram identificados neste lote.
Há um evento771C condicionado aE312≥8 (créditos); ainda sem nome visual associado.

Na primeira campanha, um alvo invisível real apareceu na fase7:slotF5C0,
template75E3, referência7606,10pontos brutos; recebeu danos nos quadros62060–62276.
Foi removido com a limpeza de transição no62412 ainda com4, portanto **não foi
destruído nem confirmou um item nesse encontro**. A mira nova prioriza esses alvos.

## Próximos passos

Conferir a primeira análise completa e o progresso da fila. Não iniciar outra
tarefa pesada enquanto o MAME estiver ativo. Se houver erro, corrigir preservando
a captura e registrar nova versão/protocolo. A passagem completa doKai pode
demorar por causa da rolagem inicial conhecida; não pular fase nem corrigir ROM.
Depois consolidar comparações entre dificuldades e identificar os itens pelos
gráficos e rotinas. Não declarar cobertura exaustiva de todos os caminhos de jogo
apenas por96 campanhas observadas com o mesmo bot.
