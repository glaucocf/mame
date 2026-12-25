"""Consolidação offline, sem iniciar o emulador. Executar com tarefa_limitada.py."""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import json
import os

ROOT = Path(__file__).resolve().parents[1] / 'captures' / 'dificuldades_01'
OUT = ROOT / 'consolidacao_58'
GAMES = ['1943h10000','1943h11111']
MODES = {1:'1P',2:'2P',3:'Dupla'}
SHARED = [1,2,3,4,13,14,15,16]
EXTRA = [6,8,9,10,11]
# PC após o LDIR nas duas ROMs, referência +1C, códigos pares, paleta e subtipo
ITEM = {
 'morango': ('75DE','779F','7606','77C7',['02E'],9,[13]),
 'barril': ('6F88','70DA','6FB0','7102',['258','25A','25C'],15,[2]),
 'vaca': ('734E','750F','7376','7537',['09E'],0,[11]),
 'broto': ('764C','780D','7674','7835',['0F8','0EC','0EE'],15,[14]),
 'simbolo': ('73BC','757D','74AB','766C',['09C'],0,[12]),
 'gato': ('726F','73D1','731C','74AD',['5C4','5CC'],9,[10,15]),
 'libelula': ('7730','78FF','5A59','5B6A',['096'],13,[]),
}
def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def write(name, rows):
    with (OUT/name).open('w',encoding='utf-8-sig',newline='') as stream:
        writer = csv.DictWriter(stream,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

def visual(x,k):
    *_,codes,pal,sub = ITEM[k]
    return x.get('code_pair') in codes and x['palette']==pal and (not sub or x['subtype'] in sub)

def collect(rom,d,m):
    side = GAMES.index(rom)
    p = ROOT / 'campaign' / rom / f'D{d:02}' / f'P{m}'
    def data(name):
        return read(p / (name+'.json'))
    a = data('analise')
    assert a['complete'] and a['stream_integrity'] and not a['unexpected_masks']
    assert (a['metadata']['rom'],a['metadata']['difficulty'],a['metadata']['players'])==(rom,d,m)
    assert [x['stage_raw'] for x in a['stages']]==list(range(17))+[0]
    starts = [x['frame'] for x in a['stages']]
    key = dict(jogo=['1943','Kai'][side],rom=rom,d=d,modo=MODES[m])
    phases = [dict(**key,fase=i+1,inicio=t,quadros=starts[i+1]-t,tiros=0,pico=0,atores=0,
                   fragmentos_4_8383=0,apoios=0,quedas_1P=0,quedas_2P=0,
                   **dict.fromkeys([*ITEM,'mobi'],0)) for i,t in enumerate(starts[:16])]
    projectiles=data('projeteis_inimigos')
    assert len(projectiles)==a['enemy_projectile_instances']
    edges=Counter({f:0 for f in starts[:17]})
    shots=Counter()
    for x in projectiles:
        edges[x['first_frame']]+=1
        edges[x['last_frame']+1]-=1
        if starts[0]<=x['first_frame']<starts[16]:
            phases[x['stage_raw']]['tiros']+=1
            src=x.get('source') or {}
            shots[x['stage_raw']+1,x['first_frame'],src.get('ix',''),src.get('pc','')]+=1
    current=i=0
    for f,n in sorted(edges.items()):
        current+=n
        while i<16 and f>=starts[i+1]:
            i+=1
        if i<16:
            phases[i]['pico']=max(phases[i]['pico'],current)
    for x in data('energia'):
        if starts[0]<=x['frame']<starts[16]:
            phase=phases[x['stage_raw']]
            if x['classification']=='decay':
                phase[f"quedas_{x['player']}P"]+=1
            if x['classification']=='energy_assistance':
                phase['apoios']+=1
    intervals=Counter()
    for x in a['natural_energy_intervals']:
        intervals[x['frames']]+=x['count']
    bypc = {v[side]:k for k,v in ITEM.items()}
    actors=defaultdict(list)
    instances=defaultdict(list)
    secrets=[]
    for v in data('atores_instancias'):
        c=v.get('constructor') or {}
        pc=c.get('pc')
        f=v['first_frame']
        if not starts[0]<=f<starts[16]:
            continue
        phase=phases[v['stage_raw']]
        phase['atores']+=1
        instances[v['slot']].append((f,v['last_frame'],c.get('bank',''),pc or '',(v.get('catalog') or {}).get('model','')))
        if c.get('bank')==4 and pc=='8383':
            phase['fragmentos_4_8383']+=1
        k=bypc.get(pc)
        if k:
            refs=[int(ITEM[k][side+2],16)]
            if k=='simbolo' and m==3:
                refs.append([0x751E,0x76DF][side])
            assert int.from_bytes(bytes.fromhex(v['first_actor'])[28:30],'little') in refs,(key,k,v)
        elif c.get('bank')==4 and pc=='8364' and bytes.fromhex(v['first_actor'])[23]==0x8F:
            k='mobi'
        else:
            continue
        phase[k]+=1
        row=dict(**key,fase=v['stage_raw']+1,item=k,slot=v['slot'],inicio=f,fim=v['last_frame'],
                 pc=pc,visivel='',baixa_pc='',contato_provavel='',efeito_laser='',abate='',quadro_efeito='',arma_anterior='')
        actors[v['slot']].append(row)
        secrets.append(row)
    positions=Counter()
    shoot=defaultdict(Counter)
    for (stage,f,slot,pc),n in sorted(shots.items()):
        group=instances[slot]
        while positions[slot]<len(group) and group[positions[slot]][1]<f-1:
            positions[slot]+=1
        i=positions[slot]
        bank,ctor,model='','',''
        if i<len(group) and group[i][0]<=f-1:
            bank,ctor,model=group[i][2:]
        h=shoot[stage,pc,bank,ctor,model]
        h['tiros']+=n
        h['grupos']+=1
        h['triplos']+=int(n==3)
        h['maximo']=max(h['maximo'],n)
    origins=[dict(**key,fase=stage,pc_tiro=pc,banco_ix=bank,pc_ix=ctor,modelo_ix=model,**h)
             for (stage,pc,bank,ctor,model),h in shoot.items()]
    def find(slot,f):
        return next((v for v in actors.get(slot,[]) if v['inicio']<=f<=v['fim']),None)
    for x in data('itens_ram'):
        v=find(x['slot'],x['first_frame'])
        if v and v['item'] in ITEM and not v['visivel'] and visual(x,v['item']):
            v['visivel']=x['first_frame']
    weapons=Counter()
    effects=defaultdict(list)
    for e in data('coletas_confirmadas'):
        f=e['frame']
        if e['effect']=='weapon':
            weapons[e['player'],e['value']]+=1
            if visual(e.get('prior_actor') or {},'gato'):
                v=find(e['actor'],f)
                assert v and v['item']=='gato' and e['value']==[16,80][side],(key,e)
                v['efeito_laser']=e['player']
                v['quadro_efeito']=f
        elif e['effect']=='energy':
            effects[f,e['player'],e['actor']].append(e)
    gains=[lst[-1]['value']-lst[0]['before'] for lst in effects.values()]
    lua=(p/'coletor_utilizado.lua').read_text(encoding='utf-8-sig')
    taps={k:'difficulty_'+name+'_condition' in lua for k,name in [('gato','cat'),('mobi','mobi')]}
    rolls=[]
    ends={(str(v['fim']),v['slot']):v for v in secrets}
    endframes={f for f,slot in ends}
    weapon={1:0,2:0}
    bots={v['slot'] for v in secrets if v['item']=='mobi'}
    with (p/'eventos.csv').open(encoding='utf-8-sig') as file:
        assert file.readline().startswith('frame,event,phase,player,address,before,value,pc,bank,ix,iy,')
        for line in file:
            f,typ,rest=line.split(',',2)
            if typ=='object_state':
                if f not in endframes:
                    continue
                ph,pl,addr,old,new,pc,bank,ix,iy,*_=rest.split(',')
                v=ends.get((f,addr[:3]+'0'))
                if v and new=='0':
                    v['baixa_pc']=pc
                    if v['visivel'] and pc==['59C6','5AD7'][side] and iy in ('F200','F280'):
                        v['contato_provavel']=1 if iy=='F200' else 2
                        if v['item']=='gato' and not v['efeito_laser']:
                            v['arma_anterior']=weapon[v['contato_provavel']]
            elif typ=='weapon_native':
                ph,pl,addr,old,new,*_=rest.split(',')
                if addr in ('F251','F2D1'):
                    weapon[int(pl)]=int(new)
            elif typ=='object_field0B':
                ph,pl,addr,old,new,pc,bank,ix,iy,*_=rest.split(',')
                if new=='0' and ix in bots and int(old)>0 and int(addr,16)-11==int(ix,16) and 0xf380<=int(iy,16)<0xf5c0:
                    v=find(ix,int(f)+1) or find(ix,int(f))
                    if v and v['item']=='mobi':
                        v['abate']=1 if int(iy,16)<0xf4a0 else 2
                        v['quadro_efeito']=int(f)
            elif typ in ('cat_spawn_roll','mobi_spawn_roll'):
                ph,pl,addr,old,new,pc,bank,ix,iy,upper,lower,detail=rest.strip().split(',',11)
                k='gato' if typ=='cat_spawn_roll' else 'mobi'
                assert taps[k]
                ok=int((int(old)&15)==(0 if k=='gato' else 9))
                created=sum(v['item']==k and v['inicio']==int(f)+1 for v in secrets)
                rolls.append(dict(**key,fase=int(ph)+1,item=k,quadro=int(f),endereco=addr,
                                  antes=old,depois=new,favoravel=ok,criados_no_quadro_seguinte=created,observacao=detail))
    out=dict(**key,quadros=a['frames'],energia1=a['initial_energy']['1'],energia2=a['initial_energy']['2'],
             capacidade_max=max(map(int,a['capacity_samples'])),intervalos=sum(intervals.values()),
             dreno160=intervals[160],dreno161=intervals[161],dreno162=intervals[162],dreno163=intervals[163],
             apoios=a['event_counts'].get('energy_assistance',0),recargas=sum(g>0 for g in gains),
             ganho=sum(gains),armas1=sum(n for (j,w),n in weapons.items() if j==1),
             armas2=sum(n for (j,w),n in weapons.items() if j==2),atores=a['actor_instances'],
             tiros=len(projectiles),q2=starts[2]-starts[1],q316=starts[16]-starts[2],
             t316=sum(x['tiros'] for x in phases[2:]),pico=max(x['pico'] for x in phases[2:]),
             fragmentos=sum(x['fragmentos_4_8383'] for x in phases))
    out['por_mil']=round(out['t316']*1000/out['q316'],4)
    for k in [*ITEM,'mobi']:
        subset=[v for v in secrets if v['item']==k]
        out[k]=len(subset)
        if k in ITEM:
            out[k+'_vis']=sum(bool(v['visivel']) for v in subset)
            out[k+'_contato']=sum(bool(v['contato_provavel']) for v in subset)
        if k in taps:
            tests=[v for v in rolls if v['item']==k]
            out[k+'_testes']=len(tests) if taps[k] else None
            out[k+'_ok']=sum(x['favoravel'] for x in tests) if taps[k] else None
    out['laser']=sum(bool(v['efeito_laser']) for v in secrets)
    out['mobi_abate']=sum(bool(v['abate']) for v in secrets)
    out['coletor']=a['metadata']['collector_sha256']
    assert sum(intervals.values())==sum(intervals[i] for i in range(160,164)),intervals
    assert all(g>=0 for g in gains),gains
    return out,phases,secrets,rolls,[dict(**key,jogador=j,arma=f'0x{w:02X}',escritas=n) for (j,w),n in sorted(weapons.items())],origins

if __name__=='__main__':
    if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':
        raise SystemExit('Execute via capture_scripts/console_refs/tarefa_limitada.py')
    queue=read(ROOT/'fila.json')['queue']
    assert len(queue)==58 and all(x['state']=='complete' for x in queue)
    cases=sorted((x['rom'],x['difficulty'],x['players']) for x in queue)
    assert cases==sorted((rom,d,m) for rom in GAMES for d in SHARED+EXTRA for m in ([1,2,3] if d in SHARED else [1]))
    tables=[[] for _ in range(6)]
    for i,key in enumerate(cases):
        print(i+1,*key,flush=True)
        for t,rows in zip(tables,collect(*key)):
            t.extend(rows if isinstance(rows,list) else [rows])
    OUT.mkdir(exist_ok=True)
    assert sum(x['tiros'] for x in tables[0])==sum(x['tiros'] for x in tables[1])==sum(x['tiros'] for x in tables[5])
    for name,table in zip(['campanhas','fases','segredos','sorteios','armas','origens'],tables):
        write(name+'.csv',table)
