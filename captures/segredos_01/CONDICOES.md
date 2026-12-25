# Itens secretos — 1943 e Kai híbridos

## Atualização: rotina do Mobi-chan encontrada

A investigação posterior localizou o robô no banco 4, rotina `832E–8372`,
template `83B2`. A animação começa em `857A` e usa `0C6/0C7/0CE/0CF`.
A busca anterior por `09F` examinava outra pose e **não servia para concluir
ausência do robô**. O teste anterior continua válido apenas para aquele código gráfico.

Na explosão do navio, o programa cria quatro destroços e consulta `E009`.
Soma `77` hexadecimal e só continua para a criação adicional quando o nibble
baixo novo é zero, equivalente ao nibble baixo anterior ser `9`.
Exige espaço no pool de atores. O robô tem 1 HP, colisão de inimigo e código
de pontos `8F`, que corresponde a 100.000 na tabela.
É um alvo para atirar, não um item de coleta por contato.

A auditoria das primeiras 16 campanhas completas encontrou **26 criações
naturais e 21 abates ligados a projéteis dos jogadores**. Dois exemplos,
um de cada engine, tiveram aumento exato de **100.000 pontos no quadro do
impacto**. No clássico D02/ambos, fase 13, intervalo 119738; no Kai D01/1P,
fase 1, intervalo 8182. As mudanças aparecem nos snapshots seguintes.
Ver [ocorrências e pontuação](MOBI.md), com dados e imagens extraídos dos
registros existentes, sem nova emulação.

A pista externa veio da [nota técnica do Wayder](https://wayder.blog.fc2.com/blog-entry-3122.html)
e da [descrição dos itens no StrategyWiki](https://strategywiki.org/wiki/1943%3A_The_Battle_of_Midway/Items).
As condições acima foram conferidas no programa local; o relato público de
chance de 1/16 não foi adotado como prova estatística de independência.

## Campanhas já disponíveis

Todas as linhas abaixo passaram pelas16 fases, encerramento e conferência dos
fluxos. Dificuldade1; ROMs1943h10000 e1943h11111, com arte da própria engine.

| Engine | 1P sozinho | 2P sozinho | Ambos |
|---|---:|---:|---:|
| 1943 | 164687 quadros | 162340 | 154559 |
| Kai | 290667 quadros | 289822 | 284743 |

O2P sozinho usa a preparação já documentada:Start2 nativo inicia ambos, então
o registro do1P é desativado uma vez antes da decolagem. Sem escrita em HP de
inimigos, itens, armas, fases ou rank. Invencibilidade e reposição emergencial
de energia permanecem documentadas. Os seis casos não equivalem às96 campanhas.

## Condições encontradas no programa

Os pontos são valores programados na tabela da rotina de pontuação. A imagem
foi extraída dos gráficos e PROMs da ROM, preservando pixels e cores nativos.

| Objeto | Como é revelado/criado | Depois de aparecer | Valor programado |
|---|---|---|---:|
| Gatinho | Chamada programada ou caminho de bônus; valor anterior deE00E com nibble baixo0; registro livre no pool | Contato com jogador em controle: arma10 no1943,50 noKai | Efeito de arma |
| Morango, gráfico02F/p9 | Alvo inicialmente sem desenho, com10HP; esgotar o HP | Fica coletável; tiros deixam de atingi-lo | 10000 na coleta |
| Barril, gráficos258–25D/pF | Alvo inicialmente sem desenho, com11HP; esgotar o HP | Anima a abertura e fica coletável | 10000 na coleta |
| Vaca, gráfico09E/p0 | Alvo inicialmente sem desenho, com11HP; esgotar o HP | Fica coletável | 20000 na coleta |
| Broto/planta, gráficos0F8/0ED/0EE/0EF/pF | Encostar no ponto invisível; tiros não o ativam | Anima quatro etapas de20 atualizações; fica coletável para um segundo contato | 500 no primeiro contato;2000 no segundo |
| Libélula, gráfico097/pD | Ter pelo menos8 créditos disponíveis emE312 quando seu evento é chamado, e haver registro permitido livre | Não tem flag de coleta por contato; é alvo de1HP para destruir com tiro | 10000 ao destruir |
| Símbolo09C/09D, semelhante a um catavento/estrela | Encontro programado com um avião especial de1HP; derrotá-lo inicia a trajetória de transformação | Fica coletável; o temporizador da arma do jogador recebe40hex em+57 | 5000 na coleta |
| Mobi-chan, robô com arma | Explosão do navio; nibble baixo anterior deE009 igual a9; pool permitido com espaço | Alvo de1HP, com colisão de inimigo; animação0C6/0C7/0CE/0CF | 100000 ao destruir |

HP não é número fixo de tiros: a força da munição altera quantos impactos são
necessários. As rotinas desses alvos usam os valores dos templates listados,
sem leitura própria doDIP de dificuldade nesses construtores.

O símbolo09C/09D tem encontros nas fases3,6,11,14. O primeiro avião é criado
pelo caminho normal; a segunda criação verifica seF208 eF288 estão ambos
ativos. Não confundir esse requisito com2P sozinho.

O robô tem uma pose09F no conjunto1943, mas a criação real usa outra sequência:
0C6/0C7/0CE/0CF. A conferência de09F não cobria essas animações. A rotina e os
registros de criação estão descritos no [levantamento do Mobi](MOBI.md).

Nas combinações cruzadas, como1943h11000(engineKai com sprites1943), um segmento
do laser pode mostrar o desenho do robô: a engine pede09F e recebe a arte do
outro conjunto. Esse reaproveitamento é distinto da criação nativa do Mobi.
NosDMA doKai,09F aparece no pool de tiros,
inclusive logo depois da coleta do gatinho pelo2P. O desenho no conjuntoKai
é o de laser, como mostra a prancha.

## Gatinho: ponto programado mais condição interna

O teste usa o valor **anterior** deE00E. A rotina soma99hex(153) e grava o novo
valor, mas só aloca o item se `(valor_anterior & 0x0F) == 0`. O alocador precisa
encontrar um registro livre entreF5C0 eF7A0, passo20hex, verificando+08==0.

E00E também é usado por uma rotina de disparos de inimigos, que o incrementa em
77hex. Portanto, o histórico da partida interfere no resultado; a máscara de
quatro bits sozinha não demonstra uma probabilidade estatística independente
de1/16. O trecho de tiros está exportado como `enemy_shots_bank0_*.asm`.

| Fase | Alvo | Cursor lógicoE411 da chamada |
|---:|---|---|
| 2 | KAGA | A300 |
| 3 | AYAKO I | B201 |
| 4 | FUSO | 9481 e1807 |
| 7 | ISE | A101 |
| 10 | MUTSU | 9203 |
| 14 | AYAKO III | A181 |

Os sete pontos são iguais nas duas engines desta pesquisa. E411 é o cursor
lógico usado pelo despachante; esses números não são coordenadas de tela nem
quadros. O despachante exige o mesmo byte alto e byte baixo igual ou superior
ao limiar, comE423==0, e avança seis bytes na tabela depois de chamar o evento.
Há valores menores depois de maiores porque o cursor atravessa o retorno de16bits.

No1943, existe ainda o caminho de bônus: o marcador+15 do ator precisa ser08,
com nibble alto zerado. Em formações, o contador de grupo emE200+índice pode
reter esse nibble alto até a destruição do último membro. A rotina de bônus
então chega a7254 e faz o mesmo teste deE00E. NoKai, o marcador08 vai a73D2 e
template7401, que é o item de Laser comum; a rotina rara73B6 usa o template73E1.

## Aparições e coletas naturais confirmadas do gatinho

| Caso | Fase | Criação/condição | Coleta |
|---|---:|---|---|
| Kai,2P sozinho | 2 | Intervalo141186:E00EE0→79, condição favorável; item naRAM141187 | Intervalo141304:2P recebe50; visível naRAM141305 |
| Kai,ambos | 4 | Item registrado antes da coleta; ver CSV eJSON do caso | Intervalo161608:1P muda08→50; visível naRAM161609 |

São ocorrências durante a campanha, sem copiar template ou forçar arma/condição.
O registro em `coletas_gatinho.json` conserva ator, gráfico, paleta, rotina e
jogador. A primeira ocorrência usouF6A0; a segundaF620. Não são endereços
exclusivos do gatinho e não devem ser travados como um slot fixo.

Convenção temporal: o tap rotuladoN ocorre entre os snapshotsRAMN eRAMN+1.
Não deslocar também os eventos produzidos pelo notifier, como início de fase.

## Onde encontrar cada alvo

`eventos_programados.csv` contém150 chamadas da região de itens/segredos, com
fase, alvo, banco, endereço da linha, cursorE411 e função. Mantém as repetições
programadas; duas linhas iguais podem representar duas criações reais.

Exemplos do1943:

- Morango: fases2/AE50,4/9E00,7/ADF8,10/9CC8,12/CE92.
- Vaca:1/9B48,5/248B,10/4D39 duas vezes,12/5CB8 duas vezes.
- Barril:1/0261,2/0A30,4/1B10,5/21C0,7/3420,8/3871,10/4A70,12/5BF0,13/62C1.
- Libélula:1/9D00,2/AD00,4/9D00,5/AD00,6/C901,7/A901 eAD01,8/9D00,
  9/AD02,10/9D01,11/BD05,12/CD00.

O CSV também traz os endereços equivalentes doKai. Nas campanhas comuns foram
inseridos três créditos; depois dosStarts restaram menos de8. A libélula,
portanto, não satisfazia o requisito, mesmo com invencibilidade.

## Referências de código

| Regra | 1943 | Kai |
|---|---|---|
| Gatinho raro | 7254; template7270 | 73B6; template73E1 |
| Revelar barril | 6FCF; template6F8D | 7121; template70DF |
| Revelar vaca | 7380; template7353 | 7541; template7514 |
| Revelar morango | 7610; template75E3 | 77D1; template77A4 |
| Ativação por contato do broto | Handler590B; template7651 | Handler5A1B; template7812 |
| Exigir8 créditos/libélula | 771C; template7731 | 78EB; template7900 |
| Segundo avião condicionado a dois jogadores | 73A2 | 7563 |

Os arquivosASM menores começam em entradas conhecidas para evitar o desalinhamento
das listagens lineares em áreas de dados. Regiões maiores ainda misturam código
e tabelas e não representam os fontes originais recuperados.

Esta etapa usou as ROMs locais e registros já coletados, sem nova partida durante
a análise dos segredos. Extração e conferência foram sequenciais, sob a mesma
cota deCPU de2,08% do total neste notebook. NenhumXML foi alterado e nenhum
commit/push foi solicitado nesta etapa.
