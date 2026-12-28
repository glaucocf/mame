from jp_textos_sonda import *
import ctypes as ct,json
sys.path.insert(0,str(BASE/'capture_scripts/console_refs'))
from pce_collect import field
from pce_core import PCE
ROM=Path('E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce')
def state(i,n,path='coleta_01'):
    return (P/f'fase_{i:02}'/path/f'f{n:06}.state').read_bytes()
def probe():
    vals=[(2,12000,44),(3,10200,3),(5,11700,46),(9,10500,49),(10,10500,18),(12,17700,4)]
    ram=[field(state(i,n),'BaseRAM') for i,n,v in vals]
    print(len(ram[0]))
    for cv in (lambda x:x,lambda x:int(str(x),16),lambda x:x//10,lambda x:x%10):
        print([hex(j) for j in range(8192) if sum(r[j]==cv(v) for r,(_,_,v) in zip(ram,vals))>=4][:15])
    for i,n,v in vals:print(i,field(state(i,n),'BaseRAM')[:144].hex())
    for tag in ['1943']+[f'kai{i:02}' for i in range(1,17)]:
        pages=json.loads((D/(tag+'.json')).read_text())
        groups=[(s,p,n,c[0][:22] if c else '-',l) for s,p,n,d,c,l in pages if n and l>=45]
        print(tag,[(s,p,n,t[:5],l) for s,p,n,t,l in groups] if tag=='1943' else [(s,n) for s,p,n,t,l in groups])
if __name__=='__main__':
    guard()
    probe()

