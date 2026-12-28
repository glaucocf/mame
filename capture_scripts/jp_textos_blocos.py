from jp_textos_pce import *
guard()
out=D/'laboratorio'
def bat(v):
    tiles=struct.unpack_from('<1024H',v)
    common=Counter(tiles).most_common(1)[0][0]
    for y in range(32):
        row=[f'{x:04x}' if x!=common else '    ' for x in tiles[y*32:y*32+32]]
        if any(x.strip() for x in row):print(y,' '.join(row).strip()[:92])
for i,n in [(1,600),(1,900),(2,12000)]:
    s=state(i,n)
    print(i,n)
    bat(field(s,'VRAM'))
    print('sat',field(s,'SAT')[:96].hex(' '))
p=PCE(ROM,out)
ptr=p.lib.retro_get_memory_data(2)
def put(a,v):ct.c_ubyte.from_address(ptr+a).value=v
def save(tag):
    p.snapshot(out/f'{tag}.png')
    r=p.state()
    for k in ['VRAM','SAT','color_table']:(out/f'{tag}.{k}').write_bytes(field(r,k))
try:
    for stage in range(1,12):
        p.restore(state(stage,600))
        for f in range(601,901):
            p.step()
            if f==700:save(f'alvo_{stage:02}')
            if f==800:save(f'alvoB_{stage:02}')
    p.restore(state(2,11400))
    for f in range(11401,11595):
        put(0x1560,10)
        p.step({8})
    anchor=p.state()
    assert p.ram()[0x80]==4
    for stage in range(1,13):
        p.restore(anchor)
        for f in range(11595,11911):
            put(0x83,stage);put(0x1560,10);p.step({8})
        save(f'selecao_{stage:02}')
    p.restore(state(2,11400))
    for f in range(11401,12011):
        p.step({8})
        if f==11910:save('falha_02')
finally:p.close()

