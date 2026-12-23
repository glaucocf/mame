# Revisão da continuidade NES/PCE

Revisão solicitada pelo usuário, em 23/12/2026. Base de comparação: commit `a95d9002`, última atualização das duas memórias antes da passagem. Foram lidos os fontes, o diff Git, metadados, CSVs e os últimos registros de RAM de execuções específicas. Nenhum coletor, emulador ou teste de jogo foi executado nesta revisão. Os arquivos de trabalho foram preservados.

## Conclusão

Há continuidade técnica comprovável: os novos trabalhos importam os coletores existentes, usam a raiz F, aplicam o hook corrigido da versão U e preservam pastas novas para os ensaios. Isso não sustenta afirmar que o colega desconhecia todo o trabalho anterior.

O problema observado é a falta de consolidação e o afunilamento em um bloqueio específico. Surgiram muitos ensaios, especialmente da fortaleza do PCE, mas as memórias permanecem no estado da passagem e não há novo extrator/catálogo de recursos concluído entre os arquivos examinados. Parte das coletas novas prioriza RAM, estados e progresso, sem os registros gráficos por quadro do oráculo original. Esses dados têm utilidade, mas a retomada precisa distinguir investigação de jogabilidade, mapeamento de fases e extração para o port.

Não foi localizado, pelos índices de chats consultados, o diálogo específico da sessão do colega. Esta revisão avalia os artefatos; não atribui intenção, não afirma que ele deixou de ler a memória e não julga autorizações que possam ter sido dadas em outra conversa.

## O que avançou

### NES

- Há 45 pastas novas de execução/mapeamento em `nes_u` e 46 em `nes_j`, contando os nomes `mapa_*` e a revalidação U. As missões de início nomeadas abrangem 1–24 nas duas regiões. Isso representa cobertura de pontos de partida, não conclusão de todas as missões.
- `nes_u/fase_23_reval_01/eventos.csv` registra seleção de 0715=2C no quadro 937. O retrato final de RAM dessa execução, no quadro 2400, mantém 2C e estado 0400=FF. A pendência de confirmar que o seletor U funciona foi atacada com resultado observável.
- O resumo existente `nes_999_resumo.csv` reúne 46 execuções `_999`, com 1.872.000 quadros registrados no total. É uma fonte útil para o mapa de progressão. Não representa 46 campanhas completas.
- Nos casos longos `nes_j/mapa_m23_vivo_02` e `nes_u/mapa_m24_vivo_01`, o índice chega a 2F e continua nele ao fim de 180.000 quadros. O primeiro registra 2C → 2E → 2F; o segundo 2E → 2F. Isso não comprova o encerramento dos chefes/créditos.
- O resumo `_999` tem 16 finais com 0400=00. Esse valor isolado não foi classificado aqui como vitória ou morte: precisa de interpretação do estado e de evidência visual. Da mesma forma, sair de FF também pode ocorrer numa transição normal.

Fontes: [nes_mapa.py](nes_mapa.py:12), [nes_restantes.py](nes_restantes.py:8), [nes_analisa_999.py](nes_analisa_999.py:12), [nes_vivo_longo.py](nes_vivo_longo.py:9), [resumo das execuções](../../captures/referencias_consoles_01/nes_999_resumo.csv).

### PCE

- `pce_core.py` passou a aceitar comandos do segundo controle, contar consultas de cada porta e configurar os dois dispositivos. É uma extensão real do wrapper entregue.
- Novas execuções registram avanço de fase: 1→2 (`invenc_laser_01`), 4→5, 6→7 e 11→12 (`invenc_mega_k12_01`). Há também novos ensaios de armas, posição, SAT, pontuação e candidatos a HP.
- A maioria usa novas pastas com `exist_ok=False`, preservando os nomes da coleta anterior.

Fontes: [wrapper PCE](pce_core.py:38), `pce/fase_01/invenc_laser_01/run.json`, `pce/fase_04/invenc_laser_01/run.json`, `pce/fase_06/invenc_laser_01/run.json` e `pce/fase_11/invenc_mega_k12_01/run.json`, sob `captures/referencias_consoles_01/`.

## Onde o trabalho perdeu organização

### Memórias não acompanharam os resultados

As duas memórias ainda estão como no commit de passagem. A memória técnica continua dizendo que o seletor U precisa ser revalidado, embora já haja a execução `fase_23_reval_01`. Também não incorpora a ampliação do wrapper para 2P, o resumo NES nem os novos ensaios da fortaleza.

Fontes: [memória geral](../../MEMORIA.md:76), [memória técnica](MEMORIA.md:164) e [ordem de continuação antiga](MEMORIA.md:207).

### Muitos experimentos, pouco resultado consolidado

Antes de criar este relatório, havia **116 novos fontes** na pasta `console_refs` em comparação com `a95d9002`: **101 PCE e 15 NES**. A pasta contém apenas a memória antiga como documentação Markdown anterior a esta revisão. Os novos fontes e a alteração de `pce_core.py` permanecem fora de novos commits.

Não se trata de 116 funcionalidades entregues: muitos são variações de comando, arma, posição, duração ou estado de partida. Preservá-los é útil como histórico experimental, mas é necessário registrar qual hipótese cada grupo confirmou ou descartou e qual versão usar.

### A fortaleza consumiu quase toda a expansão PCE

Nas pastas de fase do PCE surgiram **118 diretórios de ensaio adicionais**, excluindo `coleta_01` e `ensaio_01`. **98 estão na fase 8**. A contagem é de diretórios, não de tempo gasto ou de testes independentes.

Entre os `run.json` diretamente nessas novas pastas da fase 8, **55 objetos registram `phase` ou `phase_at_end`; todos indicam 8**. Existem execuções de até 360.000 quadros ainda nessa fase, como `invenc_mega_baixo_02`. Isso não resolve a causa do bloqueio nem comprova derrota da fortaleza.

Fontes: metadados sob `captures/referencias_consoles_01/pce/fase_08/`, incluindo `invenc_limpo_01/run.json`, `invenc_mega_baixo_02/run.json` e `invenc_nucleo_core_01/run.json`; [variante de mira/núcleo](pce_collect_nucleo_core.py:12).

### Parte da nova captura não guarda os gráficos necessários por quadro

- `nes_mapa_leve.lua` e `nes_mapa_vivo.lua` guardam RAM e estados periódicos; não guardam os blocos PPU do coletor original. Por exemplo, `mapa_m23_vivo_02` U contém RAM, CSV e 301 estados, mas não `ppu.bin`/`ppu_idx.csv`. Os estados podem ser reaproveitados; não equivalem a uma animação gráfica registrada por quadro.
- `pce/fase_08/invenc_limpo_01` contém dois CSVs, 601 PNGs e metadados; não contém `quadros.zlib`, `vram.zlib` ou estados. Esse caso ajuda a analisar trajetória/progresso, mas não fornece sozinho a extração de padrões/paletas.
- Há variantes melhores para retomada gráfica: `coleta_2p_laser_01`, por exemplo, mantém 63 estados. A coleta original das 12 fases continua sendo a fonte de RAM/SAT/paleta por quadro e VRAM periódica mais estruturada já entregue.

Fontes: [coletor NES leve](nes_mapa_leve.lua:39), [variante NES vivo](nes_mapa_vivo.lua:43), [coletor PCE limpo](pce_collect_limpo.py:34), [formato da coleta original](MEMORIA.md:99).

### Assistências precisam permanecer identificadas

Os novos roteiros incluem energia 999 no NES, trava de 040E e cancelamento de estados associados à morte; no PCE há energia 112, seleção de armas, níveis, mira e comando de Mega Crash. Essas intervenções podem ajudar a alcançar e visualizar conteúdo, mas os ensaios não devem ser apresentados como medição irrestrita do comportamento nativo.

Fontes: [assistência NES](nes_mapa_vivo.lua:22), [cancelamento de estados](nes_mapa_morte.lua:22), [preparação PCE](pce_collect_nucleo_core.py:31).

## Como aproveitar o que existe

1. Atualizar as duas memórias com os resultados confirmados acima, mantendo as pendências reais e ligando cada afirmação ao arquivo de evidência.
2. Criar um índice de execuções que diga plataforma, região, fase pedida, estado de partida, assistências, resultado e dados disponíveis. Separar os ensaios inconclusivos dos casos recomendados para reprodução.
3. Retomar a extração de padrões, paletas, SAT/BAT e mapas a partir da coleta original e dos novos estados que agregam conteúdo. O objetivo é o material do port; não é obrigatório solucionar todas as condições de vitória antes disso.
4. Para a fase 8, reduzir o problema a um estado reproduzível e a uma hipótese por vez. Procurar na lógica do jogo a condição que impede o avanço antes de acrescentar outra longa variação de movimento/arma.
5. No NES, fechar as sequências finais e a contagem de missões pela execução/código, individualizando os chefes. Não confundir cobertura dos 24 pontos de partida com jogo inteiro concluído.
6. Consolidar os experimentos úteis num coletor parametrizado, preservando os originais e seus resultados. Nenhum deles foi removido ou alterado nesta revisão.

## Limites desta revisão

Não foram reproduzidos os ensaios, conferidos todos os pixels, provados os candidatos a HP ou examinados todos os diálogos da outra sessão. Não houve alteração dos coletores, das memórias anteriores ou das capturas. Esta revisão não conclui que o trabalho anterior foi perdido e não considera todo o material novo descartável.
