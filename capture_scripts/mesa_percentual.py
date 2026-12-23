"""Arcade destruction/return-to-carrier model, independent of Excel."""
import argparse,json
from pathlib import Path
TABLE=(0,1,1,2,3,4,4,5,5,6,6,7,8,8,9,9)
ROOT=Path(__file__).resolve().parents[1]/'captures/mesa_percentual_01'
def ratio(damage,total,complete=False):
    if not(0<=damage<=total):raise ValueError('Dano/abates deve ficar entre zero e o total.')
    if complete:return 100
    if damage==0:return 0
    if damage==total:return 100
    q=damage*256//total
    return 10*TABLE[q//16]+TABLE[q%16]
def calculate(engine,stage,damage=0,total=0,complete=False,frames=600,remaining=0,killed=True,retry=0,energy=32,minimum=70):
    if not(1<=stage<=16 and retry in(0,1)and energy>=0):raise ValueError('Fase, tentativa ou energia invalida.')
    target=engine['stages'][stage-1];family=target['family'];constants=engine['constants']
    if family=='Ayako':
        if not(0<=remaining<=target['cycles']and frames>=0):raise ValueError('Ciclos/quadros invalidos.')
        if killed and frames>=3060:raise ValueError('A Ayako escapa no incremento 51 (3060 quadros).')
        percent=100-10*((frames//60)//11)if killed else 10*(target['cycles']-remaining)
        success=bool(killed)
    else:
        percent=ratio(damage,total,complete);success=percent>=minimum
    capacity,first,later=constants['energy'][stage-1]
    carrier=stage!=16
    refill=(later if retry else first)if success and carrier else 0
    recovered=min(refill,max(0,capacity-energy));overflow=(refill-recovered)*constants['overflow_points']
    band=0 if percent<60 else 1+(percent-60)//10
    bonus=constants['bonus'][retry][band]if success and carrier else 0
    return dict(engine=engine['engine'],stage=stage,target=target['name'],family=family,percent=percent,success=success,
                carrier=carrier,bonus=bonus,refill=refill,recovered=recovered,energy_after=energy+recovered,
                overflow_points=overflow,points_from_percent_and_energy=bonus+overflow,capacity=capacity)
def verify(data):
    assert [ratio(d,t)for d,t in[(17,19),(8,14),(57,91),(48,91),(0,91),(91,91)]]==[94,61,60,55,0,100]
    for engine in data:
        for target in engine['stages']:
            if target['family']=='Navio':assert sum(p['hp']for p in target['parts'])==target['total_hp']==target['native_total']
            if target['family']!='Ayako':
                for result in target['campaign_results']:
                    assert ratio(result['damage'],result['total'],bool(result['complete']))==result['percent'],(engine['engine'],target['name'],result)
            for r in target.get('campaign_carrier',[]):
                cap,first,later=engine['constants']['energy'][target['stage']-1]
                assert r['capacity']==cap and r['refill']==(0 if r['status']else later if r['retry']else first),(target,r)
        assert calculate(engine,3,frames=659)['percent']==100
        assert calculate(engine,3,frames=660)['percent']==90
        assert calculate(engine,3,frames=1320)['percent']==80
        assert calculate(engine,3,killed=False,remaining=2,frames=3060)['percent']==10
        assert calculate(engine,1,damage=91,total=91,energy=64)['overflow_points']==480
        assert calculate(engine,1,damage=91,total=91,retry=1)['bonus']==20000
        assert calculate(engine,16,damage=1,total=1)['bonus']==0
    print('Validacao: partes de 22 navios, resultados nativos das campanhas e limites das formulas conferidos.')
if __name__=='__main__':
    p=argparse.ArgumentParser(description='Teste de mesa do percentual, bonus e energia no porta-avioes.')
    p.add_argument('--verificar',action='store_true');p.add_argument('--jogo',choices=('1943','kai'),default='1943');p.add_argument('--fase',type=int,default=1)
    p.add_argument('--dano',type=int,default=0);p.add_argument('--total',type=int);p.add_argument('--completo',action='store_true');p.add_argument('--quadros',type=int,default=600)
    p.add_argument('--escapou',action='store_true');p.add_argument('--ciclos-restantes',type=int,default=0);p.add_argument('--nova-tentativa',action='store_true');p.add_argument('--energia',type=int,default=32)
    a=p.parse_args();data=json.loads((ROOT/'dados.json').read_text(encoding='utf-8'))
    if a.verificar:verify(data)
    else:
        engine=data[a.jogo=='kai'];target=engine['stages'][a.fase-1]
        total=a.total if a.total is not None else target.get('total_hp',target.get('wave_total_firing',0))
        result=calculate(engine,a.fase,a.dano,total,a.completo,a.quadros,a.ciclos_restantes,not a.escapou,int(a.nova_tentativa),a.energia)
        print(json.dumps(result,indent=2,ensure_ascii=False))
