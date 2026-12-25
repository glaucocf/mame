# Passagem — Mobi-chan localizado no programa

Esta nota corrige a pendência sobre o robô em `SEGREDOS_MEMORIA.md`.
O usuário pediu prosseguir com as campanhas e com o estudo dos segredos.
Consultar `captures/dificuldades_01/fila.json` para o andamento presente.

## Resultado confirmado

**O robô existe nativamente nas duas engines.** A busca anterior por `09F`
era insuficiente: sua animação usa `0C6/0C7/0CE/0CF`. A ausência de `09F`
nos DMA clássicos não demonstra ausência do personagem.

No banco 4, `832E` cria quatro destroços pelo template `8392` e consulta
`E009` em `8346`. Soma `77` hexadecimal e exige nibble baixo novo zero,
equivalente ao nibble anterior igual a `9`. Se houver slot permitido livre,
copia o template `83B2` (LDIR em `8362`, tap com PC `8364`).

Template: 1 HP, flags `03`, subtipo baixo zero, código de pontos `8F`.
As tabelas de oito dígitos decimais em `239B` (1943) e `2337` (Kai)
confirmam **100.000 pontos**. É alvo de tiro, não bônus recolhido por contato;
suas flags também permitem colisão contra o jogador.

O caminho da ponte no primeiro navio clássico, `8654–8703`, compara
`E552/E553`, ativa `E152` e inicia a explosão. A morte direta da ponte
também chega à conclusão, que pode forçar os acumuladores. Não resumir
isso a uma exigência comprovada de destruir cada canhão individual.

Exemplos naturais já localizados nos registros existentes:

- Kai/D01/1P: slot `F640`, primeiro snapshot RAM 8126, fase 1, HP 1.
- Kai/D01/1P: slot `F760`, primeiro snapshot RAM 282125, fase 16.
- Clássico/D02/ambos: intervalo 119703, fase 13.
- Clássico/D16/ambos: intervalo 110686, fase 12.

A pista veio da [nota técnica do Wayder](https://wayder.blog.fc2.com/blog-entry-3122.html),
que descreve `E009` com nibble baixo `9`, e da
[descrição dos itens](https://strategywiki.org/wiki/1943%3A_The_Battle_of_Midway/Items).
O mecanismo foi confirmado na ROM local. Não assumir probabilidade independente
de 1/16 sem estudar a distribuição e as demais atualizações de `E009`.

## Auditoria automática e retomada da fila

**Concluída em 24/12/2026, por volta de 06h21.** As primeiras 16 campanhas
completas continham 26 criações naturais e 21 abates com vínculo a projétil.
O delta exato de 100.000 foi confirmado nas duas engines: clássico D02/ambos,
fase 13, intervalo 119738 (1.659.380 → 1.759.380 para 1P); Kai D01/1P,
fase 1, intervalo 8182. Esses taps afetam os snapshots seguintes.

O trabalhador usou 5,41 s de CPU em 22,64 s de parede, média de 1,99% da CPU
total. Exportações e relatório foram concluídos; as imagens das duas engines
foram inspecionadas. O coordenador removeu sua pausa e a fila retomou
Kai/D02/2P sem erro. O texto abaixo documenta o mecanismo usado, não uma
auditoria ainda pendente. `MOBI.md` é uma fotografia dos primeiros 16 casos;
para incluir campanhas posteriores, executar novamente o levantamento sob o
limitador, sempre entre campanhas e sem outro trabalhador pesado.

Ao preparar esta nota, havia 15/96 campanhas completas e Kai/D02/1P em curso.
O coordenador oculto `mobi_apos_campanha.py` (PID 47512 naquele momento)
aguarda `fila.json.current == "Pausado entre campanhas."`, com a pausa de
propriedade identificada pelo prefixo `Pausa Mobi:` em `PAUSAR.txt`.

Só então executa `mobi_levantamento.py` sob `tarefa_limitada.py --seconds 600
--build-processes 8`. O trabalhador cruza atores e impactos dos casos completos,
confere pontuação de exemplos representativos usando RAM já gravada, exporta
trechos de código e poses nativas e atualiza o relatório HTML.

Se concluir, remove apenas sua própria pausa e a fila original continua.
Se falhar, mantém a pausa. Ler `mobi_coordenador_erro.log`, `mobi_auditoria.log`
e os resultados em `captures/dificuldades_01` e `captures/segredos_01`.
**Nunca iniciar outro trabalhador pesado enquanto campanha ou análise estiver ativa.**

Saídas em `captures/segredos_01`: `MOBI.md`, `mobi_ocorrencias.csv/.json`,
`mobi_pontos_verificados.json` e `<rom>/mobi_animacao.png`.
Nenhuma partida adicional de teste foi iniciada. Nenhum commit/push novo pedido.

## Continuação autorizada após a entrega

Usuário pediu manter as campanhas, uma tarefa por vez e o limite de CPU, e
continuar registrando itens secretos. A fila original permaneceu ativa no
Kai/D02/2P; não foi reiniciada nem interrompida. Mantidos prioridade Idle,
afinidade em um processador lógico e Job com limite agregado de 2,08%.

`dificuldades_coleta.lua` recebeu um tap somente de observação em `E009`,
banco 4, PC `834E`, que produz `mobi_spawn_roll`: valor anterior/novo,
elegibilidade, quantidade de slots livres no pool, créditos, cursor e pilha.
Não altera a escrita nem força itens. Vale para as próximas campanhas; o
Kai/D02/2P já em curso usa sua cópia original. Os hashes e cópias por caso
preservam essa diferença.

`dificuldades_analise.py` passou a gerar `condicoes_segredos.json` no término
de cada caso: testes nativos de gatinho/Mobi, criações reconhecidas do Mobi e
indicador explícito dos taps disponíveis naquele coletor. Não qualifica um
teste favorável como criação nem HP mínimo zero como abate. Não reanalisar
as 16 campanhas antigas em paralelo; seus dados brutos permanecem disponíveis.
`dificuldades_run.py` registra a nova observação nos metadados. Sintaxe Python
conferida sem iniciar outro emulador; execução nativa nova ainda não observada.

## Incidente de agendamento — 24/12/2026, aproximadamente 15h38

Usuário perguntou se a coleta havia parado ou se era apenas o HTML. Havia
33/96 campanhas completas, Kai/D14/1P ativo, HTML/fila.json sendo regravados,
mas status e CPU do MAME parados no quadro 266040, fase 12. O núcleo lógico 11
(afinidade 2048) estava em 100% com outros processos; thread principal do MAME
estava Ready e seu tempo de CPU não aumentava. Não era progresso de captura.

Transferidos somente o trabalhador Python 42484 e seu MAME 57972 para o núcleo
lógico 0 (máscara 1), mantendo prioridade Idle e o mesmo Job de 2,08% total.
O MAME imediatamente avançou ao quadro 266100. Nenhum outro processo foi
alterado e nenhuma captura foi reiniciada. `tarefa_limitada.py` passou a
preferir o menor bit permitido em vez do maior para os próximos trabalhadores;
mantidos um núcleo, cota de CPU, mutex e limite de subprocessos.

O lançamento atual tem timeout de parede de 7200 s desde aproximadamente
13h53; se alcançar esse limite, a fila para preservando a captura. Consultar
o estado real antes de afirmar continuidade. O HTML tem atualização de fila,
mas esse carimbo sozinho não comprova avanço do quadro do emulador.
