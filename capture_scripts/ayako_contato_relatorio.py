"""Relatório dos testes controlados, sem abrir a emulação."""
from pathlib import Path
import base64,csv,os,struct,json,zlib,collections
from ayako_contato import BASE,OUT,STAGES,ROMS,CASES
if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('Use tarefa_limitada.py')
def load(p):
    with p.open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def dump(name,rows):
    with (OUT/name).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
def actor(r):return bytes.fromhex(r['ayako'])
def player(r):return bytes.fromhex(r['jogador'])
def analyze(rows):
    hit=next(x for x in rows if x['evento']=='write' and x['addr']==f"{int(x['alvo'],16)+11:04X}" and x['antes']!='00' and x['depois']=='00' and x['ix']==x['alvo'] and x['iy']=='F200')
    impact=int(hit['tick'])
    was=next(x for x in rows if x['evento']=='preparado' and x['tick']==hit['tick'])
    after=next(x for x in rows if x['evento']=='depois' and int(x['tick'])==impact+1)
    later=next(x for x in rows if x['evento']=='depois' and int(x['tick'])==impact+2)
    assert actor(after)[11]==0 and actor(later)[16]==actor(was)[16]-1
    assert actor(later)[11]==(actor(rows[0])[11] if actor(later)[16] else 0)
    dead=next((x for x in rows if x['addr']=='F208' and x['evento']=='write' and x['depois']=='04'),None)
    return dict(tick=impact,pc_hp=hit['pc'],registro=hit['alvo'],caixa='asas' if actor(hit)[12]==80 else 'fuselagem',
        hp_inicial=actor(hit)[11],energia_inicial=player(was)[6],energia_apos=player(after)[6],
        estado_apos=f'{player(after)[8]:02X}',escolta_antes=f'{player(was)[4]:02X}',escolta_apos=f'{player(after)[4]:02X}',
        hp_apos=actor(after)[11],ciclos_antes=actor(was)[16],ciclos_depois=actor(later)[16],
        hp_ciclo_seguinte=actor(later)[11],tick_destruicao=int(dead['tick']) if dead else '',origem_destruicao=dead['ix'] if dead else '')
summary=[];edges=[];pictures=[];weapons=[];geometry=[]
for i,rom in enumerate(ROMS):
    game=['1943','Kai'][i]
    for path in sorted((BASE/'captures/gifs_armas_01/registros'/rom).glob('*/dma.zlib')):
        raw=zlib.decompress(path.read_bytes())
        assert len(raw)%4101==0
        hits=collections.Counter()
        for pos in range(5,len(raw),4101):
            for j in range(pos+0x380,pos+0x5c0,32):
                if raw[j+8]==2:hits[raw[j+6],raw[j+7]]+=1
        for (rx,ry),n in sorted(hits.items()):
            weapons.append(dict(jogo=game,arma=path.parent.name,rx=rx,ry=ry,asas_x=80+rx,asas_y=16+ry,
                                fuselagem_x=16+rx,fuselagem_y=64+ry,amostras=n))
    for s,label in zip(STAGES,['I','II','III']):
        key=dict(jogo=game,rom=rom,fase=s,ayako=label)
        folder=OUT/rom/f'fase_{s:02}'
        for case in CASES:
            if s!=3 and case not in ('limites','integra','fraca'):continue
            directory=folder/case
            assert (directory/'resultado.txt').read_text()=='ok'
            entries=load(directory/'eventos.csv')
            if case!='limites':
                summary.append(dict(**key,ensaio=case,**analyze(entries)))
                continue
            assert len(entries)==14
            for e in entries:
                x,y=(80,16) if e['caixa']=='asas' else (16,64)
                kind=e['caso']
                ok=int(e['dx'])<=x+int(e['rx']) and int(e['dy'])<=y+int(e['ry'])
                assert ok==(e['pc']!='-') and int(e['E131'])%2==0
                if ok:
                    assert e['iy']==('F200' if kind=='contato_limite' else 'F380')
                    assert int(e['hp_final'])==int(e['hp_inicial'])-1
                    if kind=='simultaneo':assert e['energia_final']=='64'
                    if kind=='contato_limite':assert e['energia_final']=='56'
                else:assert e['hp_final']==e['hp_inicial']
                edges.append(dict(**key,**e))
        prev=BASE/'captures/ayako_02'/rom
        if s!=3:prev/=f'fase_{s:02}'
        shots={'asas':0,'fuselagem':0}
        for attack in prev.glob('attack_x*_w00'):
            for ev in load(attack/'eventos.csv'):
                b=bytes.fromhex(ev['parent_bytes'])
                if ev['evento']=='escrita_0B' and b[28:30] in [b'\xa5\xab',b'\x71\xac'] and 0xf380<=int(ev['iy'],16)<0xf5c0 and int(ev['depois'])<int(ev['antes']):
                    shots['asas' if b[12]==80 else 'fuselagem']+=1
        sample=prev/'hitboxes_x096_w00'
        ram=zlib.decompress((sample/'ram.zlib').read_bytes())
        off=next(j for j in range(4+0x5c0,4100,32) if ram[j+28:j+30] in [b'\xa5\xab',b'\x71\xac'] and ram[j+8])
        c=ram[off:off+32]
        assert (c[12],c[13]) in ((80,16),(16,64))
        x=c[2]-8
        y=247-c[3]-(16 if c[12]==16 else 0)
        image=base64.b64encode((sample/'f0001.png').read_bytes()).decode()
        geometry.append(dict(**key,x_asa=x,y_asa=y,x_fus=x,y_fus=y+16,ativa='asas' if c[12]==80 else 'fuselagem',
                             impactos_asas=shots['asas'],impactos_fuselagem=shots['fuselagem']))
        pictures.append(dict(**geometry[-1],png=image))
assert len(edges)==84 and len(summary)==24
dump('choques.csv',summary)
dump('limites.csv',edges)
dump('armas.csv',weapons)
dump('geometria.csv',geometry)
print('Choques',len(summary),'limites',len(edges),'geometria',len(geometry),'armas',len(weapons))
page=Path(__file__).with_name('ayako_contato.html').read_text(encoding='utf-8')
page=page.replace('@PICTURES@',json.dumps(pictures)).replace('@WEAPONS@',json.dumps(weapons))
(OUT/'index.html').write_text(page,encoding='utf-8')
