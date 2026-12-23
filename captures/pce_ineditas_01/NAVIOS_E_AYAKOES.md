# PCE — TOTAKU, TOTAKU KAI e as Ayakoes

Resultados de 23/12/2026. Abra **navios_ayakos.html** para ver as pranchas. Fontes e resultados desta etapa estão em `navios_lab/`; os estados e ROMs antigos foram preservados. Todos os novos trabalhadores rodaram um de cada vez sob `tarefa_limitada.py`, com afinidade em um núcleo lógico e teto nominal de 2,08% do CPU total deste notebook. Não há medição de temperatura.

## TOTAKU × TOTAKU KAI

O casco é reaproveitado. Nas duas amostras alinhadas, os 704 tiles da faixa examinada têm exatamente os mesmos dados de desenho. As cores de casco — verdes, laranjas, cinzas e preto — coincidem. A paleta7 dos sprites de armamento também coincide nas16 entradas. As diferenças de cor encontradas nessa faixa eram tons de água presentes nos tiles de borda, sujeitos à animação. Isso não equivale a afirmar que todos os quadros do cenário tenham a mesma paleta.

A diferença funcional está na distribuição de partes: **17 na TOTAKU e28 na Kai**, com as17 posições originais preservadas e11 acrescentadas. Há **6 canhões pequenos,4 médios e1 grande adicionais**. A planilha CSV `partes_totaku.csv` contém as28 posições, IDs TK01–TK28, HP, caixas, slots de origem e presença em cada navio. As contagens são de partes lógicas, não peças SAT.

| Grupo | Quantidade TOTAKU | Quantidade Kai | HP bruto TOTAKU | HP bruto Kai | Dano mínimo para esgotar TOTAKU / Kai |
|---|---:|---:|---:|---:|---:|
| Bateria principal |3|3|1535|1535|1536 /1536|
| Canhão pequeno |6|12|255|127|256 /128|
| Canhão médio |6|10|383|191|384 /192|
| Canhão grande |1|2|767|255|768 /256|
| Alvo central final |1|1|255|255|256 /256|

Estes são os valores nativos dos contextos registrados: índice7/subestado0084=2 e índice12/subestado0084=1. O programa compartilhado escolhe HP conforme missão/subestado. **0084 não foi tratado como contador de tentativas.** Assim, a Kai tem mais posições de armamento, mas pequenos/médios/grande têm menos resistência individual nesses combates. Não concluir dificuldade total apenas pela soma de HP.

O alvo central começa com máscara de colisão0, enquanto16/27 outras partes aceitam tiro. Ele testa o contador global **RAM1566**: quando resta1, habilita máscara0C e passa a ser atingível. Isso foi confirmado no código e num teste artificial separado que alterou somente esse contador; não foi apresentado como derrota nativa. Com todas as partes acessíveis e sem excesso no golpe final, os limiares somam9472 na original e8832 na Kai. Excesso de dano, posicionamento, cadência e projéteis impedem converter essa soma diretamente em tempo de combate.

Pequenos/médios usam caixa observada8×8; grandes/principais,16×16. O central,8×8 quando habilitado. Essas dimensões vêm dos offsets usados pela rotina de colisão, em coordenadas divididas por dois.

### Programas de ataque identificados

Os dois navios reutilizam os mesmos programas por família. O banco de scripts é0F. Pequenos/médios têm programa principal em AD2F/AD5E, paralelo iniciado em7C6C, com recarga15: uma oportunidade a cada16 quadros. O script tenta criar entidade05 com parâmetro0010 e gate10 hexadecimal. O gate passa pelo teste nativo de aleatoriedade e pelo parâmetro globalE0; não são tiros garantidos em toda chamada.

O grande, AD8D, usa paralelo ADE3, também com recarga15. Ele tenta criar entidade10/parâmetro0005 com gate30. A bateria principal, AE99, chama a rotina AE9F: há três tentativas de emissão de entidade06 por chamada, deslocadas em X por+6,0,-6, com gate40 cada. Os grupos de direção/parâmetro são07/08/09,08/09/0A ou06/07/08, selecionados conforme a relação com o jogador. Não significa que todas as três tentativas sempre produzam projéteis.

Esses IDs são do PCE e não os IDs Mxxx do catálogo arcade. Ainda falta fechar uma tabela completa de velocidade/colisão/desenho para cada projétil. O programa paralelo avança mesmo quando encontra FF; o timer sozinho não determina quantos tiros efetivamente nasceram. Os campos `attack_*` nos primeiros JSONs são nomes provisórios do VM paralelo, não confirmação de disparo em todos os casos. A configuração CA, que também possui timer, controla orientação/seguimento; não foi confundida com cadência de tiro.

## Ayako I, III e Kai do PCE

As I e III aparecem nas missões2 e5. A Kai aparece na9. Foram concluídos os três combates: há três esgotamentos de HP por chefe, contador de ciclo validado e passagem para a missão seguinte.

| Modelo PCE | Barras vivas | HP bruto por barra | Dano mínimo por barra | Dano mínimo total |
|---|---:|---|---|---:|
| Ayako I |3|2047,2047,2047|2048,2048,2048|6144|
| Ayako III |3|2047,2047,2047|2048,2048,2048|6144|
| Ayako Kai |3|1535,2047,2047|1536,2048,2048|5632|

O HP é de16 bits e o esgotamento ocorre quando fica negativo, não ao chegar a zero. O programa escreve novamente2047 até no encerramento final, antes de saltar para a animação de morte: **essa escrita não é uma quarta barra viva**. As timelines verificadas estão em `navios_lab/consolidado/*_hp.csv`; os três limiares foram seguidos até as fases3,6 e10. A I/III foram finalizadas com laser de cheat nível2 para encurtar o teste; posição/energia/arma do jogador foram preparadas e registradas, sem escrever HP inimigo. Na Kai, o tiro normal produziu decrementos16. Não comparar unidades brutas PCE/arcade como medida direta de dificuldade.

### Gráfico, hélices e canhões

O corpo da I e da III tem exatamente o mesmo contorno e encaixe192×128, com o mesmo descritor de nove entradas SAT. A pintura interna não é byte a byte igual: a camuflagem dourada/verde e a versão cinza usam padrões de índices diferentes, além de suas cores. Portanto preservar ambos os conjuntos no port, compartilhando geometria quando útil.

Ambas têm quatro hélices auxiliares nas mesmas posições relativas: X=-47,-23,+24,+48 e Y=-32 em relação ao corpo na amostra. A Kai tem duas hélices auxiliares. Os auxiliares isolados são os traços animados das hélices, **não quatro canhões com HP independente**; máscara de colisão0 e HPFFFF não foram interpretados como65535 pontos de vida. Os três canhões representados na fuselagem integram o gráfico do corpo; não foram encontrados registros lógicos separados de HP desses canhões nos estados examinados. A emissão é dirigida pelo programa do controlador, e não pelo desenho da hélice.

O corpo da Kai também ocupa192×128, mas usa dez entradas SAT e inclui os volumes longitudinais/turbinas e a ligação das caudas que lembram a P-38. Os três corpos grandes são desenhados **com sprites no PCE**, não como BG. A extração por metasprite isolou os atores sem cenário, tiros ou aviões sobrepostos; PNGs, índices e descritores estão em `navios_lab/ayako_modelos/metasprites`.

O controlador tem caixa64×64 nos retratos ao final de todos os quadros nativos examinados. Isso não substitui uma instrumentação de todos os acessos de colisão dentro de cada quadro. Um teste adicional mirando a asa foi preservado, mas não usado como prova de HP próprio da asa: o alvo e os tiros continuam se movendo, e uma bala disparada numa coluna lateral pode depois encontrar a caixa central.

As entidades1D emitidas pela Kai são mísseis móveis, identificados visualmente nas imagens isoladas, e têm HP bruto31 em suas formas ativas (limiar32). Gráficos ativos observados3E4/3E6, paleta8. Não foram contadas como canhões. A Kai tem somente três barras vivas; esgotar a primeira não é derrotar o chefe.

### Comparação com o arcade

O levantamento arcade existente continua válido para HP e funções: na engine1943,64 por ciclo; na engineKai,72. Ayako I tem3 ciclos, II4 e III5. Canhões disparam, mas não têm colisão direta própria confirmada; as regiões de hélices transferem dano ao controlador. O controlador alterna regiões de asas/fuselagem. Não transferir automaticamente a simplificação de colisão do PCE para o port arcade.

Foram reutilizadas imagens do conjunto1943h10111, que tem **engine1943 com arte/paletaKai**, para a comparação visual. Os canhões das I e III têm três registros nos mesmos lugares nas duas observações desse conjunto. Coordenadas absolutas não foram comparadas diretamente entre arcade e PCE sem alinhar rolagem/âncora do avião. A disposição mais traseira dos canhões no PCE foi mantida como referência visual indicada pelo usuário, junto das pranchas. Não igualar quantidade de registros amostrados à quantidade de hélices desenhadas ou concluir que uma peça gráfica possui HP independente.

## Busca da Ayako II no PCE

O despachante da entidade13, ROM01C5A7, usa a instrução A2 com ponteiro de tabela85B2. As quatro entradas válidas são:

| Índice | Destino | Resultado |
|---:|---|---|
|0|85BA|Corpo usado pela Ayako I, HP2047/máscara0F|
|1|881F|Corpo usado pela Ayako III, HP2047/máscara0F|
|2|88F0|Componente auxiliar, HPFFFF/máscara0|
|3|8919|Componente auxiliar, HPFFFF/máscara0|

As quatro entradas foram validadas em cópias de estado, sob limite de CPU. O contexto gráfico da fase2 foi mantido: forçar o seletor1 troca a rota de comportamento, mas não carrega sozinho a arte cinza da fase5. O primeiro ensaio experimental incluiu índice4 por erro de leitura do operando A2; ele acessava dados fora da tabela e foi excluído das conclusões. A validação correta está em `seletor_13_validado`, com índices0–3.

**Não foi identificada uma Ayako II funcional nesse despachante**, e as campanhas coletadas mostram I e III. Isso apoia a hipótese de que o PCE omitiu a II e acrescentou a Kai, mas não prova ausência de algum tile/gráfico avulso e sem referência em outro ponto da ROM. Nenhum remanescente desse tipo foi anunciado como chefe escondido.

## Fontes, limites e continuação

### Identificações visuais posteriores fornecidas pelo usuário

O usuário localizou no arcade o canhão grande entre a segunda bateria gigante e o centro de controle. Ele corresponde à posição **TK07** do catálogo PCE, **número 1** na prancha, deslocamento relativo X=0/Y=-40. Existe na TOTAKU KAI e foi omitido na TOTAKU normal do PCE. Sua presença no arcade foi identificada visualmente pelo usuário, sem nova execução desta frente.

O usuário também identificou quatro canhões na popa do arcade ausentes no PCE. A contagem visual dele chegou a31 após encontrar o canhão central, compatível com os31 registros de partes do cadastro arcade existente. A associação completa, posição por posição, entre esses registros e o PCE ainda precisa ser fechada; contagens brutas de registros não substituem essa associação.

**As11 posições adicionais publicadas são adicionais em relação à TOTAKU reduzida do PCE. Não foram classificadas como11 armamentos inéditos em relação à YAMATO do arcade.** O TK07 já é um exemplo identificado de restauração. A hipótese sobre o par ao lado da segunda bateria deve ser conferida no confronto completo, separando omissões do port e possíveis adições.

- `validacao_batalhas.json`: invariantes conferidas desta entrega.
- `navios_lab/relacoes`: partes, posições, cores e pranchas dos navios.
- `navios_lab/porta_central`: controle e teste artificial do contador de vulnerabilidade.
- `navios_lab/consolidado`: três mortes de barra e fase seguinte para cada Ayako.
- `navios_lab/ayako_modelos`: modelos nativos, seletor, corpos/hélices/projéteis isolados e referências arcade.
- `trechos`: fluxos de estado completos, áudio e amostras dos testes. Quadros de cada trecho têm origem e parâmetros no `run.json`; não são uma campanha contínua sem intervenções.
- `execucoes`: limites, consumo de CPU e saída de cada tarefa.

A fortaleza e o trem permanecem catalogados como conteúdo próprio do PCE, sem equivalência arcade inventada. Falta fechar a associação de todos os tipos de projétil a gráficos/velocidades e os padrões de tiro ao longo de todas as poses. Músicas isoladas/loops completos continuam pendentes; os WAVs são mistura nativa com efeitos. A ausência de Ayako II funcional foi verificada no despachante estudado, não por extração exaustiva de todos os dados sem referência.


## TOTAKUs lado a lado, com as posições de armamento

**Comparação mais recente:** [YAMATO arcade, TOTAKU e TOTAKU KAI lado a lado](comparacao_yamato_totakus/index.html), com [prancha marcada](comparacao_yamato_totakus/tres_navios_marcados.png), [limpa](comparacao_yamato_totakus/tres_navios_limpos.png) e [notas/fontes](comparacao_yamato_totakus/COMPARACAO.md). Aproveita outros estados antigos para completar a proa PCE e a popa KAI. Marca os quatro canhões da popa, as11 diferenças entre as TOTAKUs e o par dianteiro PCE. A faixa lateral4pares→3permanece indicada como grupo, sem inventar a identidade de uma fila removida. Nenhuma nova execução dos jogos. As contagens PCE17/28incluem o alvo AF2D: são16/27armamentos, enquanto o cadastro arcade reúne31armamentos.

Veja [comparação limpa](comparacao_totaku/totakus_lado_a_lado.png) e [11 posições extras marcadas](comparacao_totaku/totakus_11_extras.png). As peças adicionais têm gráficos visíveis: 6 canhões pequenos, 4 médios e 1 grande. A prancha combina o trecho do casco conservado na BAT com os sprites dos armamentos, incluindo todas as posições catalogadas, mesmo as que estavam fora da tela. É uma reconstrução dos dados já coletados, não um novo quadro de jogo nem uma prova de que toda a extremidade do casco está conservada nessa BAT. Os números amarelos correspondem às posições em `comparacao_totaku/prancha_fontes.json`.
