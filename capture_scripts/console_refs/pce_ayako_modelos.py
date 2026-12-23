"""Locate native PCE Ayako encounters in the existing frame-by-frame recordings."""
from collections import Counter
import json
import struct
from PIL import Image, ImageDraw
from pce_inventario_final import SOURCE, DEST, section
from pce_navios_inventario import records, enemy


def main():
    dest = DEST / 'navios_lab/ayako_modelos'
    dest.mkdir(parents=True,exist_ok=False)
    reports = []
    for stage, kind in ((2,19),(5,19),(9,28)):
        body = []
        boxes = Counter()
        for raw in records(SOURCE/f'fase_{stage:02d}/coleta_01/quadros.zlib'):
            frame=struct.unpack_from('<I',raw)[0]
            ram=raw[4:8196]
            if ram[0x83]!=stage:
                continue
            e=enemy(ram,47)
            if e['type']!=kind or e['hp']>=32768:
                continue
            boxes[tuple(e['collision_offsets'])]+=1
            body.append(dict(frame=frame,ram84=ram[0x84],**e))
        first=next(e for e in body if e['collision_mask'])
        frame=min(18000,((first['frame']+599)//300)*300)
        path=SOURCE/f'fase_{stage:02d}/coleta_01/f{frame:06d}.state'
        state=path.read_bytes()
        ram=section(state,'BaseRAM')
        entities=[]
        for slot in range(48):
            e=enemy(ram,slot)
            if e['type']:
                e.update(var_3b0b=ram[0x1b0b+slot],parent_3b6b=ram[0x1b6b+slot],
                         sprite_state=ram[0x9d9+slot])
                entities.append(e)
        rec=dict(stage=stage,body_type=kind,first_active=first,
                 max_observed_hp=max(e['hp'] for e in body),
                 box_histogram=[dict(raw_offsets=list(k),frames=n) for k,n in boxes.items()],
                 sample=str(path),sample_frame=frame,entities=entities)
        reports.append(rec)
        print(f'Stage {stage}: body type {kind:02X}, active from {first["frame"]}, '
              f'initial HP {first["hp"]}, max {rec["max_observed_hp"]}; sample {path.name}',flush=True)
        print('Sample entities type 12/13/1C/1D:',
              [(e['slot'],f'{e["type"]:02X}',e['hp'],e['collision_mask'],e['parent_3b6b'],f'{e["script"]:04X}')
               for e in entities if e['type'] in (18,19,28,29)],flush=True)
    (dest/'modelos.json').write_text(json.dumps(reports,indent=2))
    sheet=Image.new('RGB',(3*540,560),'#202020')
    draw=ImageDraw.Draw(sheet)
    for col,rec in enumerate(reports):
        path=SOURCE/f'fase_{rec["stage"]:02d}/coleta_01/f{rec["sample_frame"]:06d}.png'
        image=Image.open(path).convert('RGB')
        image=image.resize((image.width*2,image.height*2),Image.Resampling.NEAREST)
        sheet.paste(image,(col*540+8,42))
        draw.text((col*540+8,10),f'PCE phase {rec["stage"]} / frame {rec["sample_frame"]}',fill='white')
    sheet.save(dest/'tres_modelos.png')


if __name__=='__main__':
    main()
