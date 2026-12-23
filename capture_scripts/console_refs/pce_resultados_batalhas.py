"""Publish the measured PCE ship/Ayako findings as local Markdown/HTML/CSV."""
import csv
import html
import json
from pathlib import Path
from pce_inventario_final import BASE, DEST


def main():
    root=DEST/'navios_lab'
    parts=json.loads((root/'relacoes/partes.json').read_text())
    cycles=json.loads((root/'consolidado/ciclos.json').read_text())
    selector=json.loads((root/'ayako_modelos/seletor_13_validado/resultado.json').read_text())
    gates=json.loads((root/'porta_central/resultado.json').read_text())
    meta=json.loads((root/'ayako_modelos/metasprites/comparacao_I_III.json').read_text())
    assert [len(parts['selected'][str(s)]['parts']) for s in (7,12)]==[17,28]
    assert sum(bool(m['totaku']) and bool(m['kai']) for m in parts['matches'])==17
    assert all(len(c['death_threshold_events'])==3 for c in cycles)
    assert [r['final']['collision_mask'] for r in gates]==[0,12,0,12]
    assert [r['size'] for r in selector['results']][:2]==[[192,128],[192,128]]
    assert all(r['entity']['collision_mask']==0 for r in selector['results'][2:])
    labels={'bateria_principal':'Bateria principal','canhao_pequeno':'Canhão pequeno',
            'canhao_medio':'Canhão médio','canhao_grande':'Canhão grande','estrutura_central':'Alvo central final'}
    rows=[]
    for index,m in enumerate(sorted(parts['matches'],key=lambda m:(m['dy'],m['dx'],m['family'])),1):
        a,b=m['totaku'],m['kai']
        raw=(a or b)['collision_offsets']
        signed=lambda v:v if v<128 else v-256
        width=(signed(raw[1])-signed(raw[0]))*2
        height=(signed(raw[3])-signed(raw[2]))*2
        rows.append(dict(id=f'TK{index:02d}',family=labels[m['family']],dx=m['dx'],dy=m['dy'],
                         original_present=bool(a),kai_present=bool(b),
                         original_raw_hp=a['hp'] if a else '',kai_raw_hp=b['hp'] if b else '',
                         original_minimum_damage=a['hp']+1 if a else '',kai_minimum_damage=b['hp']+1 if b else '',
                         collision_width=width,collision_height=height,
                         collision_condition='only when RAM1566 == 1' if m['family']=='estrutura_central' else 'native mask0C',
                         source_original_slot=a['slot'] if a else '',source_kai_slot=b['slot'] if b else ''))
    with (DEST/'partes_totaku.csv').open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
    validation=dict(ship_original_parts=17,ship_kai_parts=28,shared_positions=17,additional_kai_positions=11,
        initial_direct_collision_targets=[16,27],central_gate='unlocks at remaining-part counter1; artificial counter test confirmed',
        body_I_III_same_transparency_outline=meta['alpha'],body_I_III_same_size=meta['size'],
        body_I_III_identical_indexed_paint=meta['indices'],
        functional_body_selectors=[0,1],auxiliary_selectors=[2,3],
        ayako_cycles=[dict(model=c['label'],bars=len(c['death_threshold_events']),minimum_damage=c['minimum_damage_to_exhaust'],
                          phase_end=c['final']['phase']) for c in cycles],
        cpu='all new workers launched through tarefa_limitada.py, one at a time; nominal total cap2.08% on this notebook',
        limits=['no exhaustive extraction of unreferenced ROM graphics',
                'not every projectile pattern/velocity has been mapped to a named weapon',
                'ship shot intervals are opportunities with native probability gates, not guaranteed emissions',
                'artificial constructor and counter tests are separated from native HP observations'])
    (DEST/'validacao_batalhas.json').write_text(json.dumps(validation,indent=2))
    md='''# PCE — TOTAKU, TOTAKU KAI e as Ayakoes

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
'''
    (DEST/'NAVIOS_E_AYAKOES.md').write_text(md,encoding='utf-8')
    # A small offline viewer; full technical text remains in the Markdown file.
    page='''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>PCE — navios e Ayakoes</title>
<style>body{background:#19212a;color:#eee;font:17px/1.6 system-ui;max-width:1450px;margin:30px auto;padding:0 24px}a{color:#9ed4ff}img{max-width:100%;image-rendering:pixelated}table{border-collapse:collapse}td,th{padding:8px;border:1px solid #607080}section{border-top:1px solid #607080;margin-top:32px;padding-top:20px}</style>
<h1>PCE — navios e Ayakoes</h1><p><a href="NAVIOS_E_AYAKOES.md">Levantamento completo e como usar</a> · <a href="partes_totaku.csv">28 posições dos navios — abrir no Excel</a> · <a href="validacao_batalhas.json">Validação</a></p>
<p>Retomada sequencial sob limite de CPU. Originais preservados. Os testes de seletor/contador são identificados como artificiais; os testes de HP não escreveram HP inimigo.</p>
<section><h2>TOTAKU e TOTAKU KAI</h2><p>Mesmo casco e mesmas cores principais nas amostras.17 partes na original,28 na Kai. O alvo central só aceita tiro quando resta apenas ele.</p>
<img src="comparacao_totaku/bg_alinhado.png" alt="Cascos alinhados">
<p><a href="navios_lab/relacoes/distribuicao_partes.png">Distribuição e HP</a> · <a href="navios_lab/porta_central/resultado.json">Condição de vulnerabilidade</a></p></section>
<section><h2>Corpos isolados: I, III e Kai</h2><img src="navios_lab/ayako_modelos/metasprites/corpos_isolados.png" alt="Corpos isolados das Ayakoes do PCE">
<p>I/III: mesmo contorno192×128; pintura interna diferente. Quatro hélices auxiliares em ambas; duas na Kai. O corpo usa nove/nove/dez entradas SAT, respectivamente.</p>
<table><tr><th>PCE</th><th>Barras</th><th>Dano mínimo por barra</th><th>Total mínimo</th></tr><tr><td>I</td><td>3</td><td>2048 +2048 +2048</td><td>6144</td></tr><tr><td>III</td><td>3</td><td>2048 +2048 +2048</td><td>6144</td></tr><tr><td>Kai</td><td>3</td><td>1536 +2048 +2048</td><td>5632</td></tr></table>
<p>Unidades internas do PCE, não comparáveis diretamente às do arcade. <a href="navios_lab/consolidado/ciclos.json">Mortes de barra e fases seguintes</a>.</p></section>
<section><h2>Busca da Ayako II</h2><p>Seletor validado: duas rotas de corpo e duas de auxiliares. Nenhuma II funcional identificada nesse despachante. Não é prova de ausência de todo gráfico avulso.</p>
<img src="navios_lab/ayako_modelos/seletor_13_validado/quatro_entradas.png" alt="Duas rotas de corpo e duas auxiliares">
<p>A arte da fase2 foi mantida no teste artificial; o seletor não troca sozinho a VRAM da fase. <a href="navios_lab/ayako_modelos/seletor_13_validado/resultado.json">Parâmetros</a>.</p></section>
<section><h2>Referência arcade</h2><img src="navios_lab/ayako_kai/comparacao_visual.png" alt="PCE Kai e as três Ayakoes com arte Kai do arcade"><p>Imagens antigas reutilizadas; nenhum arcade foi executado novamente. O documento completo diferencia arte, engine, HP e colisão.</p></section></html>'''
    (DEST/'navios_ayakos.html').write_text(page,encoding='utf-8')
    index=DEST/'index.html'
    text=index.read_text(encoding='utf-8')
    if 'navios_ayakos.html' not in text:
        text=text.replace('<h1>1943 Kai — PC Engine</h1>',
            '<h1>1943 Kai — PC Engine</h1><p><strong>Atualização:</strong> <a href="navios_ayakos.html">Comparação de navios e Ayakoes: gráficos, partes, HP e busca da II</a>.</p><h2>Primeiro lote de recursos</h2>')
        index.write_text(text,encoding='utf-8')
    readme=DEST/'LEIA-ME.md'
    text=readme.read_text(encoding='utf-8')
    if 'NAVIOS_E_AYAKOES.md' not in text:
        text='**Atualização posterior:** consulte [NAVIOS_E_AYAKOES.md](NAVIOS_E_AYAKOES.md) e [navios_ayakos.html](navios_ayakos.html). Corrigida a entrada de tiro: id0 dispara, id8 aciona especial. Os seis trechos sem botões deste primeiro lote não foram afetados. Os números abaixo descrevem a entrega inicial.\n\n'+text
        readme.write_text(text,encoding='utf-8')
    print('Published NAVIOS_E_AYAKOES.md, navios_ayakos.html, partes_totaku.csv, validacao_batalhas.json.',flush=True)


if __name__=='__main__':main()
