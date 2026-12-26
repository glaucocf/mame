"""Tabula os casos e confere os efeitos por endereço do ator avaliado."""
import sys,os,csv,base64,json
from collections import Counter
from pathlib import Path
from daihiryu_contato import ROOT,BASE,STAGES,ROMS
if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('Usar tarefa_limitada.py')
def rows(path):
    with path.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def dump(name,values):
    with (ROOT/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(values[0]))
        w.writeheader()
        w.writerows(values)
def check(x):
    state=x['estado']
    large=state=='64'
    case=x['caso']
    val=lambda k:int(x[k])
    assert val('e131')%2==int(large),x
    shot=val('forca0')>0
    collide='fora' not in case
    hp=val('hp0')
    assert (x['pc_dano']!='-')==collide,x
    assert (x['iy']==('F380' if shot else 'F280' if case=='2p' else 'F200')) if collide else x['iy']=='-',x
    after=hp if not collide else max(0,hp-val('forca0')) if shot else 0
    assert val('hp1')==after,x
    assert val('contagem1')-val('contagem0')==int(large and after==0),x
    if after==0:
        assert val('dono')==(2 if case=='2p' else 1),x
    en=val('energia0')
    damage=0 if not collide or shot or val('escolta0') else hp*(4 if large else 8)
    assert val('energia1')==max(0,en-damage),x
    assert val('estado_p')==(4 if damage>en else 2),x
    if case.startswith('escolta'):
        assert val('escolta1')==(3 if case=='escolta1' and (large or x['jogo']=='1943') else 8),x
    if case=='residuo':assert val('forca1')==3 and val('estado_tiro')==2,x
    if shot and collide and val('forca0')<=hp:assert val('estado_tiro')==4,x
    if shot and not collide:assert val('estado_tiro')==2,x
    if 'limite' in case or 'fora' in case or case.startswith(('lateral','vertical')):
        ax=val('rx')+(8 if shot else 7)
        ay=val('ry')+(8 if shot else 5)
        assert (abs(val('dx'))<=ax and abs(val('dy'))<=ay)==collide,x

raw=[];images=[];summary=[];wave=[];other=[]
for i,rom in enumerate(ROMS):
    game=['1943','Kai'][i]
    catalogue=BASE/'captures'/['1943h10111','1943h11000'][i]/'catalogacao_01/analise/modelos.csv'
    models={x['modelo_ROM']:x['modelo'] for x in rows(catalogue)}
    for stage in STAGES:
        folder=ROOT/rom/f'fase_{stage:02}'
        q=dict(jogo=game,rom=rom,fase=stage,chefe='DAIHIRYU I' if stage==6 else 'DAIHIRYU II')
        samples=rows(folder/'amostras.csv')
        visits=rows(folder/'passagens.csv')
        births=rows(folder/'nascimentos.csv')
        trials=rows(folder/'impactos.csv')+rows(folder/'extras.csv')
        poses=rows(folder/'poses.csv')
        for k in ['testes','extras']:
            for x in rows(folder/(k+'_outras_escritas.csv')):
                other.append(dict(**q,**x))
        assert set(x['hl'] for x in visits)==set(x['id'] for x in samples)
        nb=Counter(x['hl'] for x in births)
        cc=Counter(x['estado'] for x in births)
        assert cc['64']==max(int(x['total']) for x in visits)
        wave.append(dict(**q,grandes=cc['64'],pequenos=cc['16'],medio=cc['32'],registros_de_teste=len(trials)))
        for x in samples:
            ident=x['id']
            tpl=f'{int(ident,16)-8:04X}'
            kind={'16':'Pequeno','32':'Médio','64':'Grande'}[x['estado']]
            key=dict(**q,modelo=models[tpl],template=tpl,tipo=kind,estado=x['estado'])
            sel=[v for v in visits if v['hl']==ident]
            assert {(v['hp'],v['rx'],v['ry']) for v in sel}=={(x['hp'],x['rx'],x['ry'])}
            cases={v['caso']:v for v in trials if v['id']==ident}
            assert len(cases)==22,(q,ident,len(cases))
            for v in cases.values():
                entry=dict(**key,**v)
                check(entry)
                raw.append(entry)
            cap=cases['capacidade']
            hp=int(x['hp'])
            card=dict(**key,ref=x['ref'],hp=hp,rx=int(x['rx']),ry=int(x['ry']),dano=hp*(4 if kind=='Grande' else 8),
                      capacidade=int(cap['energia0']),saldo=int(cap['energia1']),destruido=int(cap['estado_p']=='4'),
                      entra_no_percentual=int(cap['contagem0']!=cap['contagem1']),nascidos_na_onda=nb[ident],
                      afericoes=len(sel),quadros_inicial_final=f"{sel[0]['tick']}–{sel[-1]['tick']}")
            summary.append(card)
            selected=[p for p in poses if p['id']==ident and p['estado']==x['estado']]
            if selected:
                snap=min(selected,key=lambda p:abs(int(p['tick'])-24))
                path=folder/f"pose_{ident}_{snap['tick']}.png"
            else:
                snap=x;path=folder/f'amostra_{ident}.png'
            data=base64.b64encode(path.read_bytes()).decode('ascii')
            images.append(dict(**card,cx=int(snap['x'])-(8 if kind=='Pequeno' else 16),
                               cy=(247 if kind=='Pequeno' else 255)-int(snap['y']),png=data))
print(len(raw),'casos em',len(images),'amostras,',len(other),'escritas de outros registros')
dump('resumo.csv',summary);dump('ensaios.csv',raw);dump('ondas.csv',wave);dump('outros_impactos.csv',other)
arms=rows(BASE/'captures/ayako_contato/armas.csv')
radii=[]
for w in arms:
    for name,r in [('Grande',16),('Médio',10),('Pequeno',7)]:
        radii.append(dict(jogo=w['jogo'],arma=w['arma'],tipo=name,tiro_rx=w['rx'],tiro_ry=w['ry'],
                          max_dx=r+int(w['rx']),max_dy=r+int(w['ry']),
                          offset_x=8 if r==16 else 0,offset_y=-8 if r==16 else 0))
dump('armas.csv',radii)
page=Path(__file__).with_name('daihiryu_contato.html').read_text(encoding='utf8')
for mark,obj in [('CARDS',images),('WAVES',wave),('ARMS',arms)]:
    page=page.replace('@'+mark+'@',json.dumps(obj,ensure_ascii=False,separators=(',',':')))
(ROOT/'index.html').write_text(page,encoding='utf8')
assert len(raw)==594 and len(summary)==27
assert sum(int(x['instancias']) for x in rows(ROOT/'conferencia_58.csv'))==3262
