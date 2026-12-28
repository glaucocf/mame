from pathlib import Path
import os,struct,zlib,sys
from collections import Counter
BASE=Path(__file__).resolve().parents[1]
C=BASE/'captures'
D=C/'textos_jp'
J=C/'1943h00000/campanha/mapa_inv_01'
K=C/'1943h01111/campanha'
P=C/'referencias_consoles_01/pce'
def stream(f,size):
    z=zlib.decompressobj()
    tail=b''
    with open(f,'rb') as r:
        while chunk:=r.read(32768):
            raw=tail+z.decompress(chunk)
            end=len(raw)//size*size
            for off in range(0,end,size):
                yield raw[off:off+size]
            tail=raw[end:]
    assert z.eof and not tail
def grid(r):
    for y in range(32):
        print(f'{y:02} '+' '.join(f'{r[t]+((r[t+1024]&224)<<3):03X}' if r[t]!=0x24 or r[t+1024]&224 else '   ' for t in range(32+31-y,992,32) if 64<=t<960).rstrip())
def guard():
    if os.environ.get('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('Use tarefa_limitada.py')
if __name__=='__main__':
    guard()
    for i,r in enumerate(stream(J/'ram.zlib',10251),1):
        if i in [840,9700,10050]:
            print(i,Counter(r[4:1028]).most_common(4))
            grid(r[4:2052])
        if i>=10050:break

