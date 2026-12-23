"""Artificially validate the four valid type-13 constructor routes.

Does not edit the ROM or source state. This is not a native campaign capture.
The A2 operand is a TABLE POINTER, not the first table entry. Valid indices 0..3.
"""
import ctypes as C
import json
from PIL import Image, ImageDraw
from pce_core import PCE
from pce_inventario_final import SOURCE, DEST, section
from pce_navios_inventario import enemy
from pce_metasprites import actor


def main():
    out=DEST/'navios_lab/ayako_modelos/seletor_13_validado'
    out.mkdir(parents=True,exist_ok=False)
    source=SOURCE/'fase_02/coleta_01/f007500.state'
    initial=source.read_bytes()
    core=PCE('E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce',out)
    results=[]
    try:
        for selector in (0,1,2,3):
            core.restore(initial)
            ptr=core.lib.retro_get_memory_data(2)
            C.c_ubyte.from_address(ptr+0x9a9+47).value=0
            C.c_ubyte.from_address(ptr+0x1b0b+47).value=selector
            C.c_ubyte.from_address(ptr+0x1548).value=112
            for _ in range(60): core.step()
            state=core.state(); ram=core.ram()
            (out/f'seletor_{selector}.state').write_bytes(state)
            core.snapshot(out/f'seletor_{selector}.native.png')
            image,_,meta=actor(state,47)
            image.save(out/f'seletor_{selector}.isolado.png')
            rec=dict(selector=selector,entity=enemy(ram,47),graphic=meta,size=image.size)
            results.append(rec)
            print(f'Selector {selector}: hp={rec["entity"]["hp"]}, '
                  f'collision={rec["entity"]["collision_mask"]}, image={image.size}',flush=True)
    finally:
        core.close()
    (out/'resultado.json').write_text(json.dumps(dict(source=str(source),
        artificial_writes='slot47 flags=0; slot47 constructor parameter=0..3; player energy112',
        frames_per_variant=60,source_graphics='stage2 VRAM retained; selector1 changes behavior, does not load stage5 artwork',
        results=results),indent=2))
    sheet=Image.new('RGB',(4*400,360),'#303030');draw=ImageDraw.Draw(sheet)
    for col,rec in enumerate(results):
        img=Image.open(out/f'seletor_{rec["selector"]}.isolado.png')
        img=img.resize((img.width*2,img.height*2),Image.Resampling.NEAREST)
        sheet.paste(img,(col*400+8,64),img)
        draw.text((col*400+8,8),f'Selector {rec["selector"]} / size {rec["size"]}',fill='white')
        draw.text((col*400+8,28),f'HP {rec["entity"]["hp"]} / collision {rec["entity"]["collision_mask"]}',fill='white')
    sheet.save(out/'quatro_entradas.png')


if __name__=='__main__': main()
