from jp_textos_pce import *
guard()
out=D/'laboratorio'
p=PCE(ROM,out)
ptr=p.lib.retro_get_memory_data(2)
def force(a,v):ct.c_ubyte.from_address(ptr+a).value=v
def dump(frame,tag):
    p.snapshot(out/(tag+'.png'))
    st=p.state()
    for name in ('SAT','VRAM','color_table'):
        (out/(tag+'.'+name)).write_bytes(field(st,name))
    print(tag,p.ram()[0x80:0x88].hex(),field(st,'SAT')[:32].hex(),field(st,'VRAM')[:16].hex(),flush=True)
try:
    p.restore(state(2,11400))
    prev=b'';states={}
    for f in range(11401,12200):
        force(0x1560,10)
        p.step({8});r=p.ram()
        if prev!=r[0x80:0x84]:
            print('frame',f,r[0x80:0x84].hex())
            prev=r[0x80:0x84]
            if f<=11750:states[f]=p.state()
        if f==11850:dump(f,'ref_02')
    for f,st in states.items():
        p.restore(st)
        for t in range(f+1,11911):
            force(0x83,8);force(0x1560,10)
            p.step({8})
        dump(t,'teste08_'+str(f))
    p.restore(state(1,6900))
    for f in range(6901,7121):
        p.step({8})
        if f==7098:dump(f,'mergulho')
    p.restore(state(1,300))
    for f in range(301,1000):
        p.step({3} if 400<=f<406 else set())
        if f in (460,500,560,600,650,700,770,800,850,900):p.snapshot(out/f'inicio_{f}.png')
finally:p.close()

