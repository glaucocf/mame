"""Summarize native result writes and their inputs from percentual_probe.lua."""
from pathlib import Path
import csv,json
ROOT=Path(__file__).resolve().parents[1]/'captures/percentual_01'
# Exact nibble lookup used by both engines, not an ordinary rounded percentage.
TABLE=(0,1,1,2,3,4,4,5,5,6,6,7,8,8,9,9)
def native_ratio(damage,total,complete=False):
    if complete:return 100
    if not damage:return 0
    if damage==total:return 100
    q=(damage*256)//total
    return TABLE[(q>>4)&15]*10+TABLE[q&15]
results=[]
for path in sorted(ROOT.glob('*/fase_*/eventos.csv')):
    initial=(path.parent/'inicio.bin').read_bytes()
    ram={f'{a:04X}':initial[a-0xe000]for a in range(0xe000,0xe600)}
    writes=[];timer=[]
    for row in csv.DictReader(path.open()):
        a=row['endereco']
        if a=='E454':
            keys=('E450','E452','E454','E1A0','E1A1','E1A2','E152','E164','E165','E1D3','E552','E553','E554','E555','E560')
            writes.append(dict(frame=int(row['quadro']),pc=row['pc'],value=int(row['depois']),inputs={k:ram[k]for k in keys}))
            actual=int(row['depois'])
            if row['pc']in('920D','9228'):
                kai='1943h11000'in str(path)
                total=ram['E552']+(ram['E553']*256 if kai else 0)
                damage=ram['E554']+ram['E555']*256 if kai else ram['E553']
                assert actual==native_ratio(damage,total,bool(ram['E152'])),(path,total,damage,actual)
            elif row['pc']in('AB98','AC64'):
                assert actual==100-10*(ram['E1A2']//11),(path,actual,ram['E1A2'])
            elif row['pc']in('AABA','AB83'):
                controller=bytes.fromhex(row['alvo'])
                assert actual==10*((ram['E1A0']+2)-controller[16]),(path,actual)
        if a=='E1A2':timer.append([int(row['quadro']),int(row['depois'])])
        ram[a]=int(row['depois'])
    item=dict(run=str(path.parent.relative_to(ROOT)),results=writes,timer=timer)
    results.append(item)
    print(item['run'])
    for w in writes:print(' ',w)
    print(' timer:',timer[:4], '...',timer[-2:])
(ROOT/'resultados.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
