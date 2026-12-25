"""Readable index and named static event table, using existing extracted evidence."""
from pathlib import Path
import csv,html,os

BASE=Path(__file__).resolve().parents[1];OUT=BASE/'captures/segredos_01'


def main():
    if os.environ.get('CODEX_CPU_LIMITED_WORKER')!='1':raise RuntimeError('Use tarefa_limitada.py')
    common={0x7254:'Gatinho',0x771C:'Libélula',0x739C:'Símbolo09C/09D — primeiro avião',0x73A2:'Símbolo09C/09D — segundo avião (ambos ativos)'}
    for value in (0x6F72,0x6F77):common[value]='Barril'
    for value in (0x7323,0x7329,0x732E,0x7333,0x7338,0x733D):common[value]='Vaca'
    for value in (0x75B4,0x75B9,0x75BE,0x75C3,0x75C8,0x75CD):common[value]='Morango'
    for value in (0x762C,0x7631,0x7636,0x763B):common[value]='Broto/planta — contato'
    kai={}
    for address,label in common.items():
        if address==0x7254:kai[0x73B6]=label
        elif address==0x771C:kai[0x78EB]=label
        elif address in (0x6F72,0x6F77):kai[address+0x152]=label
        else:kai[address+0x1C1]=label
    rows=[]
    with (OUT/'eventos_programados.csv').open(encoding='utf-8-sig') as f:
        for row in csv.DictReader(f):
            names=common if row['rom']=='1943h10000' else kai
            name=names.get(int(row['function'],16))
            if name:rows.append(dict(item=name,**row))
    with (OUT/'eventos_segredos.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)
    cases=list(csv.DictReader((OUT/'campanhas.csv').open(encoding='utf-8-sig')))
    table=''.join('<tr>'+''.join('<td>'+html.escape(str(r[c]))+'</td>' for c in ('rom','players','frames'))+'</tr>' for r in cases)
    page='''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>1943 — condições dos itens secretos</title><style>
body{font:17px/1.55 system-ui;background:#111923;color:#e6ecf2;max-width:1100px;margin:32px auto;padding:0 18px}a{color:#92d7ff}h1,h2{line-height:1.2}table{border-collapse:collapse;width:100%;margin:24px 0}td,th{padding:10px;border-bottom:1px solid #3a4858;text-align:left}img{max-width:100%;height:auto;image-rendering:pixelated}.note{background:#203142;padding:16px}
</style><h1>Condições dos itens secretos</h1>
<p>1943 e Kai híbridos, em inglês, com as16 fases. Dificuldade1:1P,2P e ambos concluídos nas duas engines.</p>
<p><a href="CONDICOES.md">Levantamento completo e endereços</a> · <a href="eventos_segredos.csv">Eventos por item e fase</a> · <a href="templates.csv">Templates</a> · <a href="pontos.csv">Pontos programados</a> · <a href="../dificuldades_01/index.html">Fila das dificuldades</a></p>
<table><tr><th>Item</th><th>Condição</th></tr>
<tr><td>Gatinho</td><td>Evento programado; nibble baixo anterior deE00E igual a0; espaço no pool. Concede10 no1943 e50 noKai.</td></tr>
<tr><td>Morango</td><td>Esgotar10HP do alvo invisível; depois coletar.10000pontos.</td></tr>
<tr><td>Barril</td><td>Esgotar11HP do alvo invisível; depois coletar.10000pontos.</td></tr>
<tr><td>Vaca</td><td>Esgotar11HP do alvo invisível; depois coletar.20000pontos.</td></tr>
<tr><td>Broto/planta</td><td>Contato com ponto invisível:500pontos; após crescer, novo contato:2000pontos.</td></tr>
<tr><td>Libélula</td><td>E312 com pelo menos8créditos no evento. Alvo de1HP: destruir com tiro,10000pontos.</td></tr>
<tr><td>Símbolo09C/09D</td><td>Derrotar o avião especial; coletar o símbolo resultante.5000pontos e temporizador de arma40hex. A segunda criação exige ambos ativos.</td></tr>
<tr><td>Mobi-chan, robô com arma</td><td>Explosão do navio com conclusão integral; nibble baixo anterior deE009 igual a9; espaço no pool. Animação0C6/0C7/0CE/0CF,1HP,100000pontos ao destruir.</td></tr></table>
<p class="note">HP não equivale a número fixo de tiros. As condições foram lidas no código local. O robô foi localizado depois de corrigir a busca, que estava restrita à pose09F. A criação real usa a sequência0C6. <a href="MOBI.md">Evidências do Mobi-chan</a>.</p>
<h2>Animação do Mobi-chan</h2><img src="1943h10000/mobi_animacao.png" alt="Quatro poses nativas da animação do Mobi e pose09F de referência">
<h2>Gráficos do1943</h2><img src="1943h10000/graficos_secretos.png" alt="Pixels e paletas do1943:morango,vaca,robô,broto,barril,gato,símbolos e libélula">
<h2>Gráficos doKai</h2><img src="1943h11111/graficos_secretos.png" alt="Mesmos códigos noKai:09F agora tem desenho de laser">
<p>Estas pranchas extraem os dados gráficos daROM. Não significam que todos os desenhos tenham sido coletados na campanha. Os rótulos mostram código/paleta usados para identificar a arte.</p>
<h2>Campanhas conferidas</h2><p>Modo1=1P;2=2P sozinho;3=ambos.</p><table><tr><th>ROM</th><th>Modo</th><th>Quadros</th></tr>'''+table+'''</table><p><a href="coletas_gatinho.json">Duas coletas naturais do gatinho</a> · <a href="cobertura_robo_09F.csv">Conferência de todos osDMA para09F</a> · <a href="referencias_gatinho.json">Referências da rotina rara</a></p>
<p>Uma tarefa pesada por vez, sob limite agregado de2,08% deCPU neste notebook. Nenhuma nova partida foi executada durante a investigação estática.</p></html>'''
    (OUT/'index.html').write_text(page,encoding='utf-8')
    print(len(rows),'named scheduled secret events;',len(cases),'complete campaigns',flush=True)


if __name__=='__main__':main()
