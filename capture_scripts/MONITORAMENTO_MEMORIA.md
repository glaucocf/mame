# Vigilância contínua da coleta — 24/12/2026

## Fila revisada após o nível 13

Às 22h45, o último caso do nível 13 (Kai com ambos) passou na análise com
293.775 quadros e 293.773 DMA. Os processos antigos foram substituídos durante
a pausa entre campanhas. A primeira tentativa de troca aguardou por causa de
`conhost.exe`, o console do Windows. Confirmada a ausência de trabalhadores,
a troca terminou e a pausa de transição foi removida. O coordenador 16648 e
o vigia 23304 iniciaram a etapa seguinte, com 48/58 casos validados. O 1943
na dificuldade 6 avançou com 1P sozinho. Usar os PIDs atuais dos JSON.

A fila define dez casos adicionais de 1P, em ordem 6, 8, 9, 10, 11, sempre
1943 seguido de Kai. O monitor lê o total da fila inclusive ao decidir se
deve retomar um coordenador ausente. Os totais de 96 abaixo são históricos.

## Correção posterior: saída do coordenador por bloqueio do HTML

Às 21h11 o usuário perguntou por 1P/dificuldade 13. A fila estava ausente
desde 18h56, mas seu filho terminou a captura às 18h59: clássico/D13/1P,
205002 quadros e 16 fases. Existiam 42 análises completas. O vigia havia
registrado `queue_missing`, porém não retomava o coordenador.

**Causa confirmada em `fila_stderr.log`:** `PermissionError [WinError 5]`
ao substituir `index.tmp` por `index.html`. Um bloqueio da publicação do painel
derrubava o coordenador; a coleta filha continuava normalmente. Não há evidência
de qual leitor ou serviço segurou o arquivo, nem motivo para atribuir ao usuário.

`dificuldades_fila.py` recebeu publicação com tentativas e falha não fatal:
bloqueio do HTML/JSON registra `painel_erros.jsonl` e tenta novamente na próxima
atualização. O coordenador também pode analisar uma captura existente concluída,
sem jogar outra vez: exige estado terminal, 16 fases, jogadores/metadados
corretos, hash do coletor, presença de fluxos e comprimento de inputs. A análise
completa continua responsável por verificar quadros, zlib e DMA.

O vigia agora pode reiniciar um coordenador ausente **somente** quando não
há trabalhador limitado ativo, não há pausa solicitada e a captura existente
está concluída e apta à análise. Nunca relança uma partida parcial. Mantém
mutex da fila e mutex global dos trabalhadores; no máximo três tentativas
por hora, com intervalo mínimo de dois minutos. Não retoma paradas explícitas
para revisão. A escrita dos relatórios do próprio vigia também ficou tolerante
a bloqueio temporário de arquivo.

Testes executados: arquivo HTML realmente aberto no Windows sem compartilhamento
de exclusão reproduziu WinError 5; a publicação retornou sem lançar exceção e
preservou o arquivo antigo; após fechar o leitor, publicou normalmente. Guardas
de retomada aceitaram captura completa e rejeitaram inputs truncados e pausa
solicitada. Nenhum emulador foi iniciado nesses testes.

O vigia antigo PID 17068 foi substituído pelo PID 57900; às 21h15 ele iniciou
automaticamente o coordenador PID 42600, que começou a análise limitada de
clássico/D13/1P. **Análise aprovada às 21h16: 43/96 completas**, 205002 quadros
RAM e 205000 DMA, sem falha de integridade. A fila iniciou clássico/D13/2P;
confirmados quadro 2760, `first_players=2`, `wrong_players=false`. O tamanho e
a data da RAM de 1P permaneceram inalterados, comprovando reaproveitamento.
Consultar estado real para o progresso posterior. O trace antigo
foi preservado e os novos logs do coordenador são acrescentados aos existentes.

O HTML principal agora liga ao monitor e mostra `16/16` nas campanhas concluídas,
em vez de fase 1 após o retorno final. O horário da fila continua distinto da
prova de avanço dos quadros.

O usuário questionou novamente a confiabilidade da coleta/HTML e pediu
monitoramento. Depois concordou em clicar em Atualizar manualmente. Não foi
instalado servidor web nem foi necessário interromper a fila.

Na leitura inicial havia 38/96 campanhas completas, clássico/D04/ambos ativo,
com avanço real de quadros e gravação de RAM/eventos. A recuperação de afinidade
anterior havia permitido concluir Kai/D14 e avançar para a dificuldade 4.

## Processo leve permanente

`dificuldades_vigia.py` foi iniciado oculto, PID inicial 17068. Verifica a cada
10 segundos, sem executar emulador ou analisar os grandes arquivos comprimidos.
Usa somente JSON, tamanho/data dos arquivos e consultas nativas pequenas.

- `captures/dificuldades_01/monitor.json`: diagnóstico atual.
- `monitor.html`: leitura humana; usuário pode clicar em Atualizar.
- `monitor_eventos.jsonl`: mudanças de estado, paradas e recuperações.
- `vigia_stdout.log` / `vigia_erro.log`: saída e erros do processo.

Um quadro sem avanço por 60 segundos vira alerta, mesmo que a fila e o HTML
continuem sendo regravados. O painel secundário também indica quando a leitura
exibida envelheceu. O monitor detecta coordenador ausente, pausa explícita,
análise e transição; não qualifica esses estados como captura avançando.

Se uma captura sem avanço estiver presa a um único núcleo com pelo menos 95%
de ocupação e houver outro permitido com no máximo 70%, o vigia pode mover
somente o MAME descendente da fila e seu trabalhador Python Idle para o núcleo
menos ocupado. Não muda quota do Job, prioridade, quantidade de emuladores ou
processos alheios. Limita tentativas a uma a cada 120 segundos e registra a ação;
a confirmação depende do avanço posterior dos quadros.

Não mata nem reinicia campanhas incompletas. Não interpreta regravação do
timestamp como avanço. Mutex impede dois vigias simultâneos. Não escreve no
`index.html` da fila, evitando disputa entre geradores.

Verificações executadas: cenários de quadro congelado com timestamp novo,
retomada, mudança de campanha e snapshot inicial já antigo; consulta real ao
coordenador e descendentes sem alteração de processos. Nenhum novo emulador
foi iniciado para testar o monitor. Cota pesada permanece 2,08% do total.

Para consultar estado, ler `monitor.json` e `fila.json`. Se o vigia morrer,
confirmar sua ausência antes de iniciar novamente o script oculto. A vigilância
registra e recupera a disputa de núcleo; não garante correção automática de
qualquer falha do jogo ou retomada de um arquivo comprimido interrompido.
