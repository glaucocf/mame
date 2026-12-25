# Mobi-chan — criação nativa encontrada

A busca inicial por `09F` era insuficiente: a criação real usa a sequência `0C6/0C7/0CE/0CF`. A pose `09F` continua no conjunto 1943 e foi reutilizada por laser no Kai.

No banco 4, `832E` cria quatro destroços; `8346` soma `77` hexadecimal a `E009` e testa o nibble baixo novo. Só tenta criar o robô se ele for zero, equivalente ao valor anterior terminar em `9`. O pool permitido precisa ter um slot livre. Template `83B2`, 1 HP, flags `03`, subtipo baixo zero e código de pontos `8F` = 100.000. É alvo de tiro e a colisão pode causar dano, não um bônus de contato.

O caminho do navio atinge conclusão integral: na clássica, `8654–8703` compara `E552/E553`, ativa `E152` e chama a explosão. As entradas podem vir também da destruição direta da ponte; não interpretar a mera comparação final como prova de cada canhão individual destruído.

Foram reconhecidas 26 criações nos casos completos, com 21 esgotamentos de HP ligados a projétil do jogador. Isso inclui todas as dificuldades completas presentes ao executar a análise.

|Engine|Dificuldade|Modo|Fase|Primeiro snapshot|Impacto|
|---|---:|---:|---:|---:|---:|
|1943h10000|2|3|13|119704|119738|
|1943h10000|16|2|2|18269|não qualificado|
|1943h10000|16|3|12|110687|110718|
|1943h11111|1|1|1|8126|8182|
|1943h11111|1|1|16|282125|282189|
|1943h11111|1|2|1|8126|8180|
|1943h11111|1|2|16|281447|281483|
|1943h11111|1|3|1|8750|não qualificado|
|1943h11111|1|3|7|192622|192656|
|1943h11111|1|3|12|239259|239295|
|1943h11111|2|1|1|8126|8182|
|1943h11111|2|1|15|275410|não qualificado|
|1943h11111|16|1|4|170098|170134|
|1943h11111|16|1|7|213950|214024|
|1943h11111|16|1|16|324292|não qualificado|
|1943h11111|16|1|16|329542|329588|
|1943h11111|16|1|16|334068|não qualificado|
|1943h11111|16|1|16|339016|339030|
|1943h11111|16|2|1|8260|8290|
|1943h11111|16|2|4|170474|170498|
|1943h11111|16|2|5|179837|179882|
|1943h11111|16|2|10|235338|235354|
|1943h11111|16|3|4|164484|164528|
|1943h11111|16|3|12|239786|239836|
|1943h11111|16|3|12|240040|240098|
|1943h11111|16|3|15|272227|272261|

## Pontuação observada

- 1943h10000, D02/modo 3, fase 13: delta de pontuação no quadro do impacto {'p1': 100000, 'p2': 0}; incremento exato de 100.000: True.
- 1943h11111, D01/modo 1, fase 1: delta de pontuação no quadro do impacto {'p1': 100000, 'p2': 0}; incremento exato de 100.000: True.

Outros acontecimentos no mesmo quadro podem somar pontos. O valor programado foi verificado separadamente pela tabela de oito dígitos decimais. Taps rotulados N afetam o snapshot RAM N+1. Modo 1 = 1P; modo 2 = 2P sozinho; modo 3 = ambos. Os resultados usam arquivos existentes, sem novas partidas.

[Ocorrências](mobi_ocorrencias.csv) · [Detalhes dos impactos e pontuação](mobi_pontos_verificados.json).

A pista externa veio da [nota do Wayder](https://wayder.blog.fc2.com/blog-entry-3122.html). A condição, o template e a sequência foram conferidos na ROM local. Não interpretar automaticamente a máscara como probabilidade independente de 1/16.
