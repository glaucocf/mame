"""Isolate a logical PCE actor from its native metasprite descriptor, offline.

Interprets the rendering path F459..F51D in this ROM. Keeps palette indices
and actor-relative positions, avoiding crops contaminated by other actors.
"""
import hashlib
import json
from pathlib import Path
import struct
from PIL import Image, ImageDraw, ImageOps
from pce_inventario_final import SOURCE, DEST, section
from pce_catalogo import sprite_pixels, rgb

ROM = Path('E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce').read_bytes()


def actor(state, slot):
    ram=section(state,'BaseRAM'); vram=section(state,'VRAM')
    colors=struct.unpack('<512H',section(state,'color_table'))
    mpr=section(state,'MPR')
    def read(address,size):
        out=bytearray()
        for i in range(size):
            addr=(address+i)&65535; bank=mpr[addr>>13]
            if bank==0xf8: out.append(ram[addr&8191])
            elif bank<64: out.append(ROM[bank*8192+(addr&8191)])
            else: raise ValueError(f'Descriptor in unsupported MPR bank {bank:02X}')
        return bytes(out)
    flags=ram[0x939+slot]
    frame=ram[0xa19+slot]
    if flags&128:
        at=0x9c if frame&128 else 0x9a
        table=ram[at] | ram[at+1]<<8
    elif flags&64:
        table=0xb1de if frame&128 else 0xb0de
    else:
        table=0x9574 if frame&128 else 0x9474
    ptr=struct.unpack('<H',read(table+((frame*2)&255),2))[0]
    count=read(ptr,1)[0]
    if count>64:
        raise ValueError(f'Unexpected metasprite count {count}, ptr {ptr:04X}')
    entries=[]
    for i in range(count):
        dy,dx,pattern,attr=struct.unpack('<4H',read(ptr+1+i*8,8))
        # Renderer applies per-object byte overrides before sending SAT data.
        if ram[0xaf9+slot]&1: attr=(attr&0xff00)|ram[0xb69+slot]
        if ram[0xaf9+slot]&2: attr=(attr&255)|(ram[0xbd9+slot]<<8)
        x=((dx+32768)%65536)-32768-32
        y=((dy+32768)%65536)-32768-64
        w=1+((attr>>8)&1); h=(1,2,4,4)[(attr>>12)&3]
        base=((pattern>>1)&511)&~((w-1)|((h-1)*2))
        image=Image.new('RGBA',(w*16,h*16))
        index_image=Image.new('L',(w*16,h*16))
        for cy in range(h):
            for cx in range(w):
                number=(base+cx+2*cy)&511
                pixels=sprite_pixels(vram[number*128:number*128+128])
                pal=256+(attr&15)*16
                raw=bytes(c for index in pixels for c in (*rgb(colors[pal+index]),255 if index else 0))
                image.paste(Image.frombytes('RGBA',(16,16),raw),(cx*16,cy*16))
                index_image.paste(Image.frombytes('L',(16,16),pixels),(cx*16,cy*16))
        if attr&0x0800: image=ImageOps.mirror(image); index_image=ImageOps.mirror(index_image)
        if attr&0x8000: image=ImageOps.flip(image); index_image=ImageOps.flip(index_image)
        entries.append(dict(x=x,y=y,pattern=pattern,attr=attr,w=w,h=h,image=image,index_image=index_image))
    if not entries:
        raise ValueError('Empty actor')
    bounds=(min(e['x'] for e in entries),min(e['y'] for e in entries),
            max(e['x']+e['w']*16 for e in entries),max(e['y']+e['h']*16 for e in entries))
    image=Image.new('RGBA',(bounds[2]-bounds[0],bounds[3]-bounds[1]))
    indices=Image.new('L',image.size)
    for e in reversed(entries):
        xy=e['x']-bounds[0],e['y']-bounds[1]
        image.alpha_composite(e['image'],xy)
        indices.paste(e['index_image'],xy,e['image'].getchannel('A'))
    serial=[{k:v for k,v in e.items() if k not in ('image','index_image')} for e in entries]
    return image,indices,dict(slot=slot,frame=frame,flags=flags,table=f'{table:04X}',
                              descriptor=f'{ptr:04X}',mpr=list(mpr),bounds=bounds,entries=serial)


def main():
    out=DEST/'navios_lab/ayako_modelos/metasprites'
    out.mkdir(parents=True,exist_ok=True)
    samples=[]
    for stage,frame in ((2,7500),(5,7500),(9,6300)):
        path=SOURCE/f'fase_{stage:02d}/coleta_01/f{frame:06d}.state'
        state=path.read_bytes()
        image,indices,meta=actor(state,47)
        image.save(out/f'fase_{stage:02d}_corpo.png')
        indices.save(out/f'fase_{stage:02d}_indices.png')
        (out/f'fase_{stage:02d}_indices.bin').write_bytes(indices.tobytes())
        meta.update(stage=stage,source=str(path),size=image.size,
                    alpha_sha256=hashlib.sha256(image.getchannel('A').tobytes()).hexdigest(),
                    indices_sha256=hashlib.sha256(indices.tobytes()).hexdigest())
        samples.append(meta)
        ram=section(state,'BaseRAM')
        auxiliary=[]
        for slot in range(47):
            if ram[0x8c9+slot] != ram[0x8c9+47] or ram[0xa89+slot]:
                continue
            aux,_,data=actor(state,slot)
            aux.save(out/f'fase_{stage:02d}_aux_{slot:02d}.png')
            auxiliary.append(data)
        meta['auxiliary']=auxiliary
        if stage==9:
            moving=[]
            for slot in range(47):
                if ram[0x8c9+slot]!=29:continue
                projectile,_,data=actor(state,slot)
                projectile.save(out/f'kai_tipo_1D_slot_{slot:02d}.png')
                data['hp_raw']=ram[0x159b+slot]|ram[0x15cb+slot]<<8
                moving.append(data)
            meta['type_1D_graphics']=moving
        print(f'Phase {stage}: {image.size}, {len(meta["entries"])} hardware SAT entries; '
              f'frame {meta["frame"]:02X}, descriptor {meta["descriptor"]}',flush=True)
    (out/'atores.json').write_text(json.dumps(samples,indent=2))
    same=dict(size=samples[0]['size']==samples[1]['size'],
              alpha=samples[0]['alpha_sha256']==samples[1]['alpha_sha256'],
              indices=samples[0]['indices_sha256']==samples[1]['indices_sha256'])
    first=(out/'fase_02_indices.bin').read_bytes(); second=(out/'fase_05_indices.bin').read_bytes()
    mapping={}
    for a,b in zip(first,second): mapping.setdefault(a,set()).add(b)
    same['index_pairs']={str(k):sorted(v) for k,v in mapping.items()}
    same['single_global_palette_remap_suffices']=all(len(v)==1 for v in mapping.values())
    (out/'comparacao_I_III.json').write_text(json.dumps(same,indent=2))
    print('Ayako I/III:',same,flush=True)
    sheet=Image.new('RGB',(3*480,430),'#303030');draw=ImageDraw.Draw(sheet)
    for col,sample in enumerate(samples):
        img=Image.open(out/f'fase_{sample["stage"]:02d}_corpo.png')
        img=img.resize((img.width*2,img.height*2),Image.Resampling.NEAREST)
        sheet.paste(img,(col*480+12,48),img)
        draw.text((col*480+12,12),f'PCE phase {sample["stage"]} / body actor only',fill='white')
    sheet.save(out/'corpos_isolados.png')


if __name__=='__main__':
    main()
