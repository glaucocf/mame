"""Reuse the already captured arcade actors; no MAME execution."""
from collections import Counter
import importlib.util
import json
from pathlib import Path
import zlib
from pce_inventario_final import BASE, DEST


def main():
    spec=importlib.util.spec_from_file_location('old_ayako_analysis',BASE/'capture_scripts/analisa_ayako.py')
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    results=[]
    for rom in ('1943h10111','1943h11000'):
        for model,extra in (('I',''),('II','fase_09'),('III','fase_14')):
            folder=BASE/'captures/ayako_02'/rom/extra/'observe'
            raw=zlib.decompress((folder/'ram.zlib').read_bytes())[4:4100]
            actors=[]
            linked=[]
            for offset in range(0,4096,32):
                b=raw[offset:offset+32];role=module.role(b)
                if b[8] and int.from_bytes(b[28:30],'little') in (0x5a59,0x5b6a):
                    linked.append(dict(address=f'{0xf000+offset:04X}',code=b[0]+((b[1]&224)<<3),
                                       x=b[2],y=b[3],flags9=b[9],flags10=b[10],palette=b[1]&15,role=role))
                if role=='outro':continue
                actors.append(dict(address=f'{0xf000+offset:04X}',role=role,x=b[2],y=b[3],
                                   field_0b=b[11],cycles=b[16],code=b[0]+((b[1]&224)<<3)))
            rec=dict(rom=rom,model=model,source=str(folder),actors=actors,linked=linked,counts=dict(Counter(a['role'] for a in actors)))
            results.append(rec)
            print(rom,model,rec['counts'],'cannons',[(a['x'],a['y']) for a in actors if a['role']=='canhao'],flush=True)
            if model=='III':print('All linked visual records:',linked,flush=True)
    out=DEST/'navios_lab/ayako_modelos/arcade_partes.json'
    out.write_text(json.dumps(results,indent=2))


if __name__=='__main__':main()
