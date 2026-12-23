# Passagem de trabalho — 1943 híbrido, arcade, NES e PC Engine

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
- O usuário informou 16 fases mais 10 extras no NES, com as três Ayakoes na penúltima e os navios únicos na última. **Há divergência a investigar:** os cheats locais enumeram 24 missões, e o código tem término especial para índice 0x2F. Ainda não encerrar a questão com base somente no relato ou nos rótulos de cheats.

## Migração para F

Antes de o usuário avisar que a cópia estava incompleta, esta frente já tinha copiado seus novos coletores e a coleta para F. Após esse aviso, parou de executar/gravar em F e produziu a listagem solicitada em C. Depois da autorização de retomada, trabalhou somente em F.

- Os **1.726 arquivos / 360.006.182 bytes** da coleta anterior foram encontrados em F. Os registros principais das 12 fases PCE estão presentes.
- Ao retomar, foram atualizados caminhos absolutos antigos em **474 arquivos**, incluindo configurações e relatórios gerados de capturas antigas. Registro: `capture_scripts/retomada_20261223.json`.
- Gerador e verificador da planilha agora usam `captures/mesa_percentual_01/entrega` dentro de F, em vez de procurar uma pasta de outputs no pai da antiga raiz.
- `capture_scripts/atualiza_raiz_20261223.py` é um registro histórico da primeira migração e lê C. **Não o executar na continuação.**
- O colega da cópia mencionou aproximadamente 170 arquivos faltantes no projeto geral. A conferência acima cobre esta coleta, não a integridade do repositório inteiro. Não restaurar arquivos de outras frentes em massa.

## Próxima ação

Continuar por [capture_scripts/console_refs/MEMORIA.md](capture_scripts/console_refs/MEMORIA.md). O PCE já tem a coleta bruta de 12 fases; falta extrair/catalogar os recursos. O NES já sai do menu, mas a última correção de seleção de fase na versão U precisa ser revalidada. Não há análise completa das campanhas NES nem catálogo completo de tiros/inimigos destes consoles.
