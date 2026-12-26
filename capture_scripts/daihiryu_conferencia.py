"""Confere os campos de nascimento das famílias grandes em 58 registros existentes."""
from daihiryu_contato import ROOT,BASE
from collections import Counter
import csv,json,os
if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('Usar tarefa_limitada.py')
src=BASE/'captures/dificuldades_01'
out=[]
for q in json.loads((src/'fila.json').read_text(encoding='utf8'))['queue']:
    rom,d,mode=q['rom'],q['difficulty'],q['players']
    actors=json.loads((src/f'campaign/{rom}/D{d:02}/P{mode}/atores_instancias.json').read_bytes())
    stats=Counter()
    for a in actors:
        stage=a['stage_raw']+1
        if stage not in (6,11):continue
        b=bytes.fromhex(a['first_actor'])
        ref=b[28:30][::-1].hex().upper()
        if ref in ('A42A','A6DE','A492','A7A7') and b[8]==64:
            stats[stage,ref,b[11],b[12],b[13]]+=1
    for (s,ref,hp,x,y),n in sorted(stats.items()):
        out.append(dict(rom=rom,dificuldade=d,modo=mode,fase=s,ref=ref,hp=hp,rx=x,ry=y,instancias=n))
with (ROOT/'conferencia_58.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(out[0]));w.writeheader();w.writerows(out)
print('Campanhas',len({(x['rom'],x['dificuldade'],x['modo']) for x in out}))
print('Resumo',[(k,sum(x['instancias'] for x in out if (x['ref'],x['hp'],x['rx'],x['ry'])==k)) for k in sorted(set((x['ref'],x['hp'],x['rx'],x['ry']) for x in out))])
