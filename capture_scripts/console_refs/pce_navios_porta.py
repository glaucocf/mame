"""Validate the central ship target's collision gate; artificial counter test."""
import ctypes as C
import json
from pathlib import Path
from pce_core import PCE
from pce_inventario_final import DEST
from pce_navios_inventario import enemy


def main():
    parts=json.loads((DEST/'navios_lab/relacoes/partes.json').read_text())
    out=DEST/'navios_lab/porta_central'
    out.mkdir(parents=True,exist_ok=False)
    core=PCE('E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce',out)
    results=[]
    try:
        for stage in ('7','12'):
            source=Path(parts['selected'][stage]['path'])
            slot=next(p['slot'] for p in parts['selected'][stage]['parts'] if p['family']=='estrutura_central')
            for force in (False,True):
                core.restore(source.read_bytes())
                ptr=core.lib.retro_get_memory_data(2)
                ram=core.ram();initial=enemy(ram,slot)
                before=ram[0x1566]
                if force:C.c_ubyte.from_address(ptr+0x1566).value=1
                transitions=[];last=None
                for frame in range(1,33):
                    core.step()
                    ram=core.ram();item=enemy(ram,slot)
                    key=item['collision_mask'],ram[0x1566]
                    if key!=last:
                        transitions.append(dict(frame=frame,mask=key[0],counter=key[1]))
                        last=key
                rec=dict(stage=int(stage),slot=slot,source=str(source),forced_counter=force,
                         before_counter=before,initial=initial,transitions=transitions,final=item,
                         warning='counter forced only in this artificial branch; not a native defeat or damage test')
                results.append(rec)
                print(f'Phase {stage} force={force}: collision {initial["collision_mask"]}->{item["collision_mask"]}',flush=True)
                (out/f'fase_{stage}_forca_{int(force)}.state').write_bytes(core.state())
    finally:core.close()
    assert [r['final']['collision_mask'] for r in results]==[0,12,0,12]
    (out/'resultado.json').write_text(json.dumps(results,indent=2))


if __name__=='__main__':main()
