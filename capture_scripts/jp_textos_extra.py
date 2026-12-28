from jp_textos_sat import *
import ctypes as ct
from jp_textos_pce import PCE
guard()
core=PCE(ROM,lab)
ptr=core.lib.retro_get_memory_data(2)
def put(a,v):ct.c_ubyte.from_address(ptr+a).value=v
try:
    for f in range(1,2301):
        core.step()
        if f in (30,75,100,125,150,180,195,220,250,300,450,600,900,1200,1500,1800,2100,2300):core.snapshot(lab/f'boot_{f}.png')
    core.restore(state(1,300))
    for f in range(301,570):
        core.step({5} if f in (324,325,355,356) else {3} if 400<=f<=404 else set())
        if f in (385,490,560):core.snapshot(lab/f'option_{f}.png')
    core.restore(state(1,13200))
    for f in range(13201,13401):core.step({8})
    for name in ('SAT','VRAM','color_table'):(lab/('repetir_01.'+name)).write_bytes(field(core.state(),name))
    core.snapshot(lab/'repetir_01.png')
    # Conservar exemplos intermediários fora da seleção de quadros completos.
    for f in (1,4,6,7,8,9,10,11):
        shutil.copyfile(P/f'fase_{f:02}/coleta_01/f000600.png',lab/f'abertura_{f:02}.png')
    core.restore(state(12,18000))
    for f in range(18001,24001):
        core.step()
        if f%300==0:core.snapshot(lab/f'fim_{f}.png')
finally:core.close()

