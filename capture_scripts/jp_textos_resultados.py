from jp_textos_pce import *
guard()
out=D/'laboratorio'
out.mkdir(exist_ok=True)
p=PCE(ROM,out)
ptr=p.lib.retro_get_memory_data(2)
def attempt(i,f,length,tens,lim=0):
    p.restore(state(i,f));last=None
    for t in range(f+1,f+length+1):
        if tens is not None and t>f+lim:
            ct.c_ubyte.from_address(ptr+0x1560).value=tens
        p.step({8})
        r=p.ram()
        if t%50==0:
            fn=out/f'placar_{i:02}_{t}_{tens}.png'
            p.snapshot(fn)
        if r[0x83]!=i:
            print(i,t,tens,r[0x83]);break
try:
    for v in [None,6,7,10]:attempt(2,11400,800,v)
    for i,n in [(1,18900),(3,9600),(5,11100),(9,9900),(10,9900),(12,17100)]:
        attempt(i,min(n,18000),1050 if i!=1 else 1950,10)
    p.restore(state(1,6900))
    for i in range(6901,7160):
        p.step({8})
        if i%5==0 and 7050<=i<=7130:p.snapshot(out/f'p1_{i}.png')
finally:p.close()

