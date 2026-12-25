"""Gera a página local a partir da análise revisada e das tabelas da coleta."""
from pathlib import Path
import csv
import html
import json
import re

root = Path(__file__).resolve().parents[1] / 'captures/dificuldades_01'
out = root / 'consolidacao_58'

def rows(name):
    with (out / (name+'.csv')).open(encoding='utf-8-sig',newline='') as file:
        return list(csv.DictReader(file))

games=rows('campanhas')
stages=rows('fases')
items=rows('segredos')
def total(data,k):
    return sum(int(x[k] or 0) for x in data)

assert (len(games),len(stages),len(items))==(58,928,2599)
assert total(games,'quadros')==13933788
assert total(games,'tiros')==total(stages,'tiros')==total(rows('origens'),'tiros')==254778
assert total(games,'armas1')+total(games,'armas2')==total(rows('armas'),'escritas')==2766
assert total(games,'gato')==29 and total(games,'laser')==26
assert total(games,'mobi')==117 and total(games,'mobi_abate')==99
assert total(rows('sorteios'),'favoravel')==132
def key(x):
    return (x['jogo'],x['d'],x['modo'])

ids={key(x):i for i,x in enumerate(games)}
def payload():
    result=[]
    for data,fields in [(games,'jogo d modo quadros tiros t316 q316 pico apoios fragmentos gato laser mobi mobi_abate'),
                       (stages,'fase quadros tiros pico apoios fragmentos_4_8383 gato mobi'),
                       (items,'fase item inicio fim visivel contato_provavel efeito_laser abate arma_anterior slot')]:
        result.append([[ids[key(x)],*[int(x[k]) if k!='jogo' and x[k].isdigit() else x[k] for k in fields.split()]] for x in data])
    return json.dumps(result,ensure_ascii=False,separators=(',',':')).replace('<',r'\u003c')

def inline(s):
    s=html.escape(s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',s)
    s=re.sub(r'\x60([^\x60]+)\x60',r'<code>\1</code>',s)
    return re.sub(r'\[([^]]+)\]\(([^)]+)\)',r'<a href="\2">\1</a>',s)

def markup():
    lines=(root/'CONSOLIDACAO_58.md').read_text(encoding='utf8').splitlines()
    result=[]
    anchors=['port','niveis','jogadores','energia','familias','itens','validar','fontes']
    group=''
    for line in lines:
        s=line.strip()
        typ='table' if s.startswith('|') else 'ul' if s.startswith('- ') else 'ol' if re.match(r'^\d+\. ',s) else ''
        if group!=typ:
            if group:
                result.append('</table></div>' if group=='table' else f'</{group}>')
            if typ:
                result.append('<div class="wrap"><table>' if typ=='table' else f'<{typ}>')
            first=True
            group=typ
        if not s or s.startswith(('# ','[Explorar')):
            continue
        if typ=='table':
            if s.startswith('|---'):
                continue
            tag='th' if first else 'td'
            result.append('<tr>'+''.join(f'<{tag}>{inline(c.strip())}</{tag}>' for c in s.strip('|').split('|'))+'</tr>')
            first=False
        elif typ:
            result.append('<li>'+inline(s.split(' ',1)[1])+'</li>')
        elif s.startswith('## '):
            result.append('<h2 id="'+anchors.pop(0)+'">'+inline(s[3:])+'</h2>')
        elif s.startswith('### '):
            result.append('<h3>'+inline(s[4:])+'</h3>')
        else:
            result.append('<p>'+inline(s)+'</p>')
    assert not anchors
    return '\n'.join(result)

page="""<!doctype html>
<html lang="pt-BR"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>1943 e Kai · Análise de 58 campanhas</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f4ef;color:#142f39;font:16px/1.58 "Segoe UI",sans-serif}header{background:#10303b;color:white;padding:35px 0}main,header>div,nav>div{width:min(1110px,93%);margin:auto}header small{font-weight:700;letter-spacing:.12em;color:#9ee4cb}h1,h2,h3{line-height:1.15;letter-spacing:-.025em}h1{font-size:clamp(29px,5vw,50px);margin:12px 0}h2{font-size:29px;margin:44px 0 16px;padding-top:20px;border-top:2px solid #b2c8c4;scroll-margin-top:48px}h3{font-size:23px;margin-top:35px}a{color:#03685c;text-underline-offset:3px}nav{position:sticky;z-index:1;top:0;background:#fff;border-bottom:1px solid #bdceca}nav div{display:flex;gap:21px;overflow:auto;white-space:nowrap;padding:11px 0}nav a{font-size:14px;text-decoration:none;font-weight:650}a:hover{text-decoration:underline}p,li{max-width:91ch}li{margin-bottom:9px}main{padding-bottom:60px}#explorar{margin-top:15px;border:0}label{font-size:13px;font-weight:bold}select,button{display:block;font:inherit;border:1px solid #99b4b0;border-radius:5px;padding:7px 11px;background:white;color:inherit;cursor:pointer}button{font-size:13px;background:#08685c;color:white}#controls{display:flex;flex-wrap:wrap;gap:10px;align-items:end}.wrap{overflow:auto;background:white;border-radius:6px;border:1px solid #cbdad7;margin:14px 0}table{border-collapse:collapse;width:100%;font-size:14px;font-variant-numeric:tabular-nums}td,th{padding:8px 11px;text-align:left;vertical-align:top;border-bottom:1px solid #dfe9e8}th{background:#194453;color:#fff}tr:nth-child(odd){background:#f3f7f6}tr:hover td{background:#e6f5ee}#grid{max-height:410px}#grid th{position:sticky;top:0;white-space:nowrap}#grid td{white-space:nowrap;padding:6px 10px}#status{font-weight:600;color:#066657;margin:13px 0 5px}#hint{font-size:14px;color:#405c65;max-width:none;margin:0}code{overflow-wrap:anywhere}small a{color:inherit}
</style>
<header><div><small>ARCADE &nbsp; / &nbsp; REFERÊNCIA PARA O PORT SEGA</small>
<h1>1943 e Kai em 58 campanhas</h1>928 passagens de fase &nbsp; · &nbsp; 13.933.788 quadros &nbsp; · &nbsp; 254.778 projéteis inimigos</div></header>
<nav><div><a href="#explorar">Consulta</a><a href="#port">Port</a><a href="#niveis">Dificuldade</a><a href="#jogadores">Jogadores</a><a href="#energia">Energia e armas</a><a href="#familias">Inimigos</a><a href="#itens">Segredos</a><a href="#validar">Validação</a><a href="#fontes">Dados</a></div></nav>
<main><h2 id="explorar">Consulta das partidas</h2>
<div id="controls"><label>Jogo<select id="game"><option value="">Ambos</option><option>1943</option><option>Kai</option></select></label>
<label>Dificuldade<select id="level"><option value="">Todas</option></select></label>
<label>Jogadores<select id="mode"><option value="">Todos</option><option>1P</option><option>2P</option><option>Dupla</option></select></label>
<label>Fase<select id="stage"><option value="">Campanha completa</option></select></label>
<label>Segredo<select id="item"><option value="">Resumo</option></select></label>
<button type="button" id="reset">Limpar filtros</button></div>
<div id="status" role="status"></div><p id="hint"></p><div class="wrap" id="grid"></div>
<small>As escolhas acima filtram somente a consulta. <a href="CONSOLIDACAO_58.md">Ler em Markdown</a> · <a href="index.html">Abrir fila original</a></small>
@REPORT@
</main><script>
"use strict";
const [games,stages,items]=@DATA@;
const $=id=>document.getElementById(id),fmt=n=>Number(n).toLocaleString('pt-BR'),rate=(n,t)=>(1000*n/t).toFixed(2).replace('.',',');
const names={gato:'Gatinho',mobi:'Mobi-chan',simbolo:'Símbolo',broto:'Broto',morango:'Morango',vaca:'Vaca',barril:'Barril',libelula:'Libélula'};
for(let i=1;i<=16;i++){if(![5,7,12].includes(i))$('level').add(new Option('D'+i,i));$('stage').add(new Option('Fase '+i,i))}
for(const [key,val] of Object.entries(names))$('item').add(new Option(val,key));
function draw(){
 const val=k=>$(k).value, f=val('stage'),k=val('item');
 const chosen=games.filter(([,g,d,m])=>(!val('game')||val('game')===g)&&(!val('level')||+val('level')===d)&&(!val('mode')||val('mode')===m));
 const ids=new Set(chosen.map(x=>x[0])),ok=([id,s])=>ids.has(id)&&(!f||+f===s);
 let heads=['Jogo','D','Modo'],lines=[],summary='',hint='';
 const label=id=>games[id].slice(1,4),player=x=>x?x+'P':'—';
 if(k){
  heads.push('Fase','RAM','Criação','Visível','Fim','Contato provável','Efeito');
  const sel=items.filter(x=>ok(x)&&x[2]===k);
  for(const [id,s,,a,b,v,c,l,h,w,slot] of sel){
   const effect=l?'Laser '+(games[id][1]==='Kai'?'0x50':'0x10')+' · '+player(l):h?'Abate · '+player(h):w===80?'Já tinha 0x50':'—';
   lines.push([...label(id),s,slot,fmt(a),v?fmt(v):'—',fmt(b),player(c),effect]);
  }
  summary=names[k]+' · '+sel.length+' instâncias em '+new Set(sel.map(x=>x[0])).size+' campanhas';
  hint=k==='mobi'?'O robô é alvo de tiro. A identificação vem do ator e o abate exige impacto comprovado.':k==='libelula'?'O teste exige oito créditos disponíveis. A coleta partiu de três.':'Os quadros são relativos à campanha. O traço indica ausência de evidência na coluna.';
 }else{
  heads.push('Quadros','Projéteis',f?'Por mil':'Por mil F3–16',f?'Pico':'Pico F3–16','Apoios','Destroços','Gatos','Robôs');
  let n=0,q=0;
  if(f){
   for(const [id,,t,b,p,a,z,g,m] of stages.filter(ok)){n+=b;q+=t;lines.push([...label(id),fmt(t),fmt(b),rate(b,t),p,a,z,g,m])}
   hint='A duração inclui as transições. A fase 2 do Kai inclui a longa espera inicial. Gatos e robôs contam criações.';
  }else{
   for(const [id,,,,t,b,y,x,p,a,z,g,,m] of chosen){n+=y;q+=x;lines.push([...label(id),fmt(t),fmt(b),rate(y,x),p,a,z,g,m])}
   hint='A taxa e o pico usam as fases 3 a 16. As outras colunas cobrem a campanha inteira. Selecione um segredo para consultar os quadros.';
  }
  summary=(q?rate(n,q):'—')+' projéteis por mil quadros'+(f?' na fase '+f:' nas fases 3 a 16');
 }
 $('status').textContent=chosen.length?chosen.length+' campanhas selecionadas · '+summary:'Sem campanha nessa combinação.';
 $('hint').textContent=chosen.length?hint:'D6, D8, D9, D10 e D11 foram coletadas somente com 1P.';
 const row=(l,t)=>'<tr>'+l.map(x=>'<'+t+'>'+x+'</'+t+'>').join('')+'</tr>';
 $('grid').innerHTML=lines.length?'<table><thead>'+row(heads,'th')+'</thead><tbody>'+lines.map(l=>row(l,'td')).join('')+'</tbody></table>':'';
 $('grid').scrollTop=0;
}
$('controls').onchange=draw;
$('reset').onclick=()=>{for(const id of ['game','level','mode','stage','item'])$(id).value='';draw()};
draw();
</script></html>"""
page=page.replace('@REPORT@',markup()).replace('@DATA@',payload())
for link in re.findall(r'href="([^"#]+)"',page):
    assert (root/link).exists(),link
(root/'comparativo_58.html').write_text(page,encoding='utf-8')
print('Painel e tabelas conferidos.')
