# Teste de mesa — 1943 e 1943 Kai

Abra `Teste_de_mesa_1943_e_Kai.xlsx` no Excel. Não há macros nem conexões externas. Se o Excel abrir em modo de exibição protegida, habilite a edição para experimentar os campos.

## Começar

1. Na aba **Simulador**, escolha o alvo no campo amarelo **B3**. Há 32 opções: as 16 fases de cada engine, incluindo as fases estendidas do Kai.
2. Edite somente os campos amarelos. O resultado aparece à direita: percentual, missão cumprida/abortada, Special Bonus, recarga, energia final e pontos por energia excedente.
3. **Tentativa = 0** representa a primeira passagem pelo combate. **Tentativa = 1** usa os bônus e a recarga da repetição.

### Navios

Na aba **Partes**, use a seta do cabeçalho **Identificação** para filtrar o alvo escolhido.

- **HP inicial:** referência extraída do arcade.
- **HP restante:** campo amarelo. Use 0 para peça destruída; o HP inicial para intacta; um valor intermediário para dano parcial.
- **Participa:** mantenha 1 para a peça entrar no total. Use 0 para excluir uma peça que já não existe nessa tentativa, por exemplo após a primeira passagem pelo navio.

Os dados começam com todas as peças presentes e destruídas: HP restante = 0, Participa = 1. Isso produz 100%. Para simular um combate incompleto, aumente o HP restante de algumas peças.

O campo **Conclusão integral E152**, no Simulador, reproduz o sinal interno que força o resultado para 100%. Mantenha 0 para experimentar a conta por componentes.

### Ayako I, II e III

- **Ayako abatida = 1:** informe os quadros transcorridos desde o início da contagem de combate. O último ciclo de HP foi removido; a rapidez determina o percentual.
- **Ayako abatida = 0:** informe os ciclos restantes quando escapou. O campo de quadros até abater é ignorado nesse caso.
- Ciclos iniciais: 3, 4 e 5. HP por ciclo: 64 no 1943, 72 no Kai.

Exemplos de destruição completa: 659 quadros = 100%; 660 = 90%; 1320 = 80%; 2640 = 60%. Aos 3060 quadros o caminho nativo já é de escape; a planilha rejeita esse número se você marcar abatida.

### Daihiryu I e II

Informe **total gerado** e **abatidos**. Se deixar ambos vazios, a planilha usa o total observado na campanha com tiros e considera todos abatidos. O total é uma referência de execução, pois a geração depende das condições da partida.

Exemplo: 19 gerados e 17 abatidos = **94%**, conforme a tabela de conversão original. Não substituímos a conversão do arcade por uma porcentagem matemática comum.

## Bônus e porta-aviões

O percentual seleciona a faixa do **Special Bonus**. A tabela é igual nas duas engines:

| Percentual | Primeira tentativa | Nova tentativa |
|---|---:|---:|
| 60–69% | 2.000 | 100 |
| 70–79% | 3.000 | 1.000 |
| 80–89% | 5.000 | 2.000 |
| 90–99% | 10.000 | 5.000 |
| 100% | 50.000 | 20.000 |

Esses pontos são concedidos quando a missão é aprovada. Nos estados de referência, navios/Daihiryus exigem 70%; a Ayako completamente abatida é aprovada por seu caminho próprio, mesmo que o resultado seja 60%.

A **recarga de energia** vem da tabela da fase e da tentativa. Ela depende do sucesso, mas não cresce diretamente com o percentual. Ao atingir a capacidade máxima, cada unidade de recuperação restante é convertida em **10 pontos**. Informe a energia com a qual o jogador pousa para ver essa conversão.

Exemplo inicial: TONE a 100%, primeira tentativa, energia 32. Special Bonus = 50.000; recarga prevista = 48; recupera 32 até o máximo de 64; sobram 16 unidades × 10 = 160 pontos. Total desses bônus = **50.160**.

YAMATO está incluída no teste de dano e percentual. Após a conclusão final não há outra fase com retorno ao porta-aviões; por isso o cálculo de recarga/bônus de retorno fica zerado. Outros bônus do jogo, como os calculados separadamente a partir de recursos restantes, não entram no total apresentado aqui.

## Abas e validação

- **Simulador:** escolha e controles do teste.
- **Alvos:** referência das 32 combinações, HP, ciclos, capacidade e recarga.
- **Partes:** 488 registros de componentes, 244 por engine.
- **Regras:** tabelas nativas e instruções resumidas.

O cálculo foi comparado com as campanhas capturadas e com os ensaios controlados de percentual. A planilha foi recalculada no Excel 16.0, conferindo os 32 alvos e casos de fronteira, dano parcial, exclusão de peças, repetição de combate e energia cheia.

## Opção Python

O equivalente em Python fica em `F:/mame-src/capture_scripts/mesa_percentual.py`. Exemplos, executados na pasta do projeto:

```powershell
python F:/mame-src/capture_scripts/mesa_percentual.py --jogo 1943 --fase 6 --dano 17 --total 19
python F:/mame-src/capture_scripts/mesa_percentual.py --jogo kai --fase 3 --quadros 1320
python F:/mame-src/capture_scripts/mesa_percentual.py --jogo 1943 --fase 1 --dano 91 --energia 32
```

Esses comandos retornam os resultados numéricos e não abrem nem alteram o jogo.
