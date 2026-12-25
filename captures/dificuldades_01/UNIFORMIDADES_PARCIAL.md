# Uniformidades e diferenças — fechamento parcial de 43 campanhas

Consulta em 24/12/2026, aproximadamente 21h27. Base: os 42 casos completos das
dificuldades 1, 2, 3, 4, 14, 15 e 16 nas duas engines/três modos, mais
clássico/D13/1P. As campanhas posteriores não estão incluídas neste fechamento.
Foram lidos apenas resumos existentes; nenhuma partida extra foi executada.

## Regularidades observadas

- As 43 campanhas passaram pelas mesmas 16 fases previstas para cada engine.
- Todos os jogadores ativos começaram com energia 64.
- Drenagem: 36.872 intervalos qualificados de 160 quadros; 68 de 161, oito de
  162 e seis de 163. O intervalo predominante permanece 160 em todos os níveis
  comparados. Não interpretar as exceções como quadros omitidos.
- As 27 campanhas com `condicoes_segredos.json` e observação do gatinho
  registraram exatamente sete consultas à condição rara, nas fases
  **2, 3, 4, 4, 7, 10 e 14**. Consultar a condição não garante criar o item.
- Morango, vaca e barril tiveram episódios visíveis identificados em todas as
  43 campanhas. Episódios de animação não equivalem a contagem de itens únicos
  ou de coletas. O primeiro coletor teve diferenças de mira já documentadas.

## Repetições exatas de coleta do gatinho

Quadros abaixo são os intervalos dos taps nativos; efeito no snapshot seguinte.

| Engine | Modo | Dificuldades | Fase | Jogador que recolheu | Quadro | Arma recebida |
|---|---|---|---:|---|---:|---|
| 1943 | 1P | 2, 3 e 4 | 3 | 1P | 20958 | 10 hex |
| 1943 | Ambos | 3 e 4 | 4 | 2P | 32392 | 10 hex |
| Kai | 2P sozinho | 1, 2, 3 e 4 | 2 | 2P | 141304 | 50 hex |
| Kai | Ambos | 1, 2, 3 e 4 | 4 | 1P | 161608 | 50 hex |

São repetições nas execuções observadas com o controle automático; não são
promessas de que qualquer jogador humano obtenha a mesma coleta nesses quadros.
Nas dificuldades 14–16 do Kai, 1P também repetiu uma coleta na fase 4, quadro
163762; 2P sozinho repetiu outra na fase 4, quadro 167770.

## Aparições variáveis e condições

Exemplo do Mobi no clássico:

- Dificuldade 3: nenhuma criação reconhecida nos três modos; todos os testes
  instrumentados de `E009` foram desfavoráveis.
- Dificuldade 4: nenhuma criação reconhecida nos modos solo; com ambos houve
  uma criação na fase 13. O teste correspondente teve `E009` anterior `89` hex
  (nibble baixo 9), enquanto na dificuldade 3/ambos, na mesma fase, foi `32` hex.

Isso documenta uma diferença entre partidas, não uma regra de exclusividade
do robô na dificuldade 4 ou no cooperativo. As regras nativas de memória e
alocação continuam necessárias. Gatinho também varia com `E00E`; criação,
aparição no quadro, contato e recebimento de arma são evidências distintas.

A libélula exige pelo menos oito créditos disponíveis no evento. O protocolo
da matriz insere três no início; sua ausência não demonstra exclusão por
dificuldade. Ver [condições estáticas](../segredos_01/CONDICOES.md).

## 1P, 2P e ambos

Existe regra de código que só libera a segunda criação do avião especial que
vira símbolo se ambos os jogadores estiverem ativos. As campanhas cooperativas
também terminaram mais cedo e tiveram menos projéteis inimigos que os dois
casos solo correspondentes em cada uma das sete dificuldades completas.

No clássico, os sete casos cooperativos variaram de 154445 a 155032 quadros;
1P variou de 163112 a 210362. No Kai: cooperativo 284397–294127, 1P
290667–346934. São durações totais, incluindo a transição inicial longa do Kai.
Armas, trajetórias, destruição de inimigos e itens influenciam os resultados;
essas contagens não isolam um fator de multiplicação de HP ou de disparos.

Não foi demonstrada superioridade intrínseca de 1P/2P, preferência de mira
inimiga nem prioridade na colisão simultânea. O modo 2P sozinho usa a preparação
instrumental documentada: Start2 inicia ambos, depois 1P é desativado antes da
decolagem. Não atribuir toda diferença ao número do jogador.

Fontes por caso: `analise.json`, `itens_resumo.csv`, `condicoes_segredos.json`
quando disponível e `coletas_confirmadas.json`; agregação em
[comparacao_campanhas.csv](comparacao_campanhas.csv). A descrição de uma família
como exclusiva de uma dificuldade ainda requer comprovação.
