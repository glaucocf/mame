from jp_textos_pce import *
guard()
out=D/'laboratorio'
core=PCE(ROM,out)
ptr=core.lib.retro_get_memory_data(2)
def set8(a,v):ct.c_ubyte.from_address(ptr+a).value=v
try:
    for phase in [1,4,6,7]:
        core.restore(state(phase,18000))
        for n in range(18001,21001):
            set8(0x1548,112)
            set8(0x1560,10)
            core.step({8})
            r=core.ram()
            if n%60==0:core.snapshot(out/f'navio{phase}_{n}.png')
            if r[0x83]!=phase:
                print('troca',phase,n,r[0x83]);break
    # Inspeção separada do índice de resultado. Sem alterar o seletor no jogo salvo.
    for phase in (8,11):
        core.restore(state(2,11400))
        for n in range(11401,12200):
            set8(0x1560,10)
            if n>=11500:set8(0x83,phase)
            core.step({8})
            if n in (11750,11850,11950,12050):core.snapshot(out/f'tabela{phase}_{n}.png')
    for phase in (1,4,6,7,8,10,11):
        for f in range(3600,9901,300):
            r=state(phase,f)
            if phase!=1:continue
            core.restore(r)
            if f!=6900:continue
            for k in range(1,255):
                core.step({8})
                if k>=145 and k%10==0:core.snapshot(out/f'rota{phase}_{f+k}.png')
    print('OK')
finally:core.close()

