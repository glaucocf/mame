from jp_textos_pce import *
import re
guard()
for i,n in [(2,12000),(3,10200),(5,11700),(9,10500),(10,10500),(12,17700)]:
    ram=field(state(i,n),'BaseRAM')
    print(i,ram[0x1550:0x157c].hex(' '),ram[0x1fc0:0x2000].hex())
rom=ROM.read_bytes()
for a in [0x3560,0x3567]:
    for x in re.finditer(a.to_bytes(2,'little'),rom):
        i=x.start()
        if rom[i-1] in (0xad,0x8d,0x9c,0x9d,0xbd,0xee,0xce,0xae):print(hex(i-1),rom[i-8:i+21].hex(' '))
def play(stage,start,duration,snaps):
    base=D/'laboratorio'
    core=PCE(ROM,base)
    try:
        core.restore(state(stage,start));last=None
        for f in range(start+1,start+duration+1):
            core.step({8})
            r=core.ram();temp=r[0x1560:0x1569]
            if temp!=last and stage==2:
                print(f,temp.hex(),r[0x80:0x90].hex())
                last=temp
            if f in snaps:core.snapshot(base/f'p{stage}_{f}.png')
    finally:core.close()
play(2,11400,700,[11650,11850,12010])
play(1,6900,320,[6930,6980,7030,7090,7150])

