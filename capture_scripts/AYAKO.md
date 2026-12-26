# Ayako: partes visuais, tiros e dano compartilhado

Complemento com o [painel de áreas de colisão](../captures/ayako_contato/index.html)
e a [análise do choque entre o jogador e a AYAKO](../captures/ayako_contato/LEIA.md).
O contato aceito consome o restante de um ciclo. A partir de 32 HP nesse ciclo
o avião vulnerável sem escolta é destruído diretamente. Abaixo de 32 HP, perde
oito vezes o HP restante e só entra em destruição nesse teste se o dano superar
a energia. A escolta ativa absorve o impacto, com comportamento distinto por engine.

Pesquisa de 17/11/2026 nas engines inglesas 1943h10111 (clássica, arte Kai) e 1943h11000 (Kai, arte clássica). Foram observadas Ayako I, II e III nas fases3,9,14.

## Conclusão

| Elemento | Dispara? | Como recebe dano? |
|---|---|---|
| Hélices visuais | Nenhuma emissão própria observada | O dano na região é registrado no controlador de colisão do avião; não há HP individual confirmado no registro visual |
| Canhões | Sim, emissão nativa confirmada nos seis contextos | Sem colisão direta própria; um tiro sobre a imagem pode atingir uma caixa do avião que passe por aquela região |
| Controlador do Ayako | Também emite padrões próprios | Mantém as caixas de colisão e o HP por ciclo |

Os registros visuais de hélices e canhões têm flags04 em+09 e valor1 em+0B. Esse1 não foi tratado como HP: permaneceu constante durante os ensaios de dano. O controlador tem flags07, gráfico000 e referência própria. Separar essas funções evita atribuir às hélices os tiros emitidos pelo controlador.

## HP por ciclo

| Chefe | Ciclos do contador+10 | Engine1943: HP/ciclo | EngineKai: HP/ciclo |
|---|---:|---:|---:|
| AyakoI | 3 | 64 | 72 |
| AyakoII | 4 | 64 | 72 |
| AyakoIII | 5 | 64 | 72 |

O campo+0B chega a zero por colisão nativa; em seguida o contador+10 é reduzido e+0B é recarregado, até concluir o último ciclo. Preservar o quadro de impacto, o decremento, a recarga e a continuidade dos componentes é necessário para reproduzir o arcade. O primeiro zero não representa a destruição completa.

Nos ensaios com laser, as sequências de ciclos zerados foram3/2/1,4/3/2/1 e5/4/3/2/1 em ambas as engines. As seis Ayakoes foram destruídas. O dano residual de um segmento de laser pode continuar atuando após um ciclo; os eventos preservam a identidade do projétil.

## Caixas e quadros

O controlador alterna uma região larga das asas e uma região estreita/comprida da fuselagem. Os parâmetros+0C/+0D observados são50/10 e10/40 em hexadecimal, com ajuste de posição do mesmo controlador. O padrão predominante da amostragem é uma troca a cada dois quadros; também ocorreram permanências de três nos registros longos. Essas ocorrências foram mantidas em `resultados.json`, sem converter a sequência para um padrão idealizado.

A coleta registra cada quadro do MAME, sem frameskip. Para o port, a comparação deve considerar a sequência nativa observada e distinguir o quadro de vídeo do instante de atualização da lógica. O resultado não autoriza manter as duas caixas permanentemente ativas.

## Identificadores

| Engine | Canhão | Hélice visual | Controlador |
|---|---|---|---|
|1943|M049, construtor0:BC95, referência5A59|M050,4:81C6,5A59|M051,0:AA74,ABA5|
|Kai|M051,0:BD98,5B6A|M052,4:81C6,5B6A|M053,0:AB3D,AC71|

Esses IDs são locais a cada engine. Os rótulos foram corrigidos nos catálogos das duas ROMs, sem alterar os códigos, referências ou outras medidas nativas. As gravações de impacto mostram a rotina nativa, o alvo emIX e o projétil emIY.

## Reproduzir

Abra os `.cmd` em `captures/ayako_02/`: há um para cada chefe/engine e uma variante `_SEM_BG`. Os controles normais ficam ativos; N troca arma, R restaura o checkpoint e ESC encerra. O jogador está protegido e a arma não expira. O painel mostra HP por ciclo, ciclos restantes e a região de colisão.

Os `.cmd` antigos de M051/clássico e M053/Kai agora abrem esse laboratório completo. Os outros modelos continuam no laboratório isolado. O ensaio automático histórico do catálogo é preservado como referência; sua classificação de primeiro HP zero não deve ser usada como morte completa das Ayakoes.

## Evidências

- 60 ensaios funcionais: seis observações,42 trajetórias de tiro normal, seis destruições e seis rastreamentos de geometria.
- 28.152 quadros de execução registrados, sem lacunas na numeração dos registros.
- Nenhuma emissão própria das hélices; emissões dos canhões e do controlador registradas separadamente pela rotina nativa de criação de projéteis.
- Nenhuma colisão direta nos registros visuais de hélices ou canhões; os impactos confirmados atuaram no controlador.
- Checkpoints completos das fases; não foram escritos HP, flags, posição ou raios de inimigos. Apenas jogador, proteção e seleção de arma foram controlados.

Dados em `captures/ayako_02/resultados.json` e `resumo.csv`. Cada ensaio conserva `ram.zlib`, com quadro:uint32 seguido de4096bytes F000–FFFF, eventos comPC/IX/IY e capturas do MAME. `ayako_01` é um piloto de instrumentação descartado das conclusões porque os handles dos taps não estavam retidos; o problema foi corrigido antes dos ensaios finais.

Scripts: `ayako_probe.py`/`.lua` coletam os dados e abrem os laboratórios; `analisa_ayako.py` verifica continuidade, funções das peças, ciclos e sequência de geometria. Não foram modificadas ROMs ou a engine do jogo.
