"""Offline AYAKO KAI evidence: logical body, visual helpers, boxes and HP."""
from collections import Counter
import json
import struct
from PIL import Image, ImageDraw
from pce_inventario_final import BASE, SOURCE, DEST, section
from pce_navios_inventario import records, enemy
from pce_fecha_entrega import state_records


def transitions(values):
    return [(f, v) for (f,v), prev in zip(values, [None]+[v for _,v in values[:-1]]) if v != prev]


def main():
    out = DEST / 'navios_lab/ayako_kai'
    out.mkdir(parents=True, exist_ok=True)
    boxes = Counter()
    body_values = []
    samples = []
    for record in records(SOURCE / 'fase_09/coleta_01/quadros.zlib'):
        frame = struct.unpack_from('<I',record)[0]
        ram = record[4:8196]
        if ram[0x83] == 9 and ram[0x8c9+47] == 28:
            item = enemy(ram,47)
            boxes[tuple(item['collision_offsets'])] += 1
            body_values.append((frame,(item['hp'],item['flags'])))
            if 5996 <= frame <= 6010:
                samples.append(dict(frame=frame,**item))
    comparisons = []
    for key in ('released','button_0'):
        folder = DEST / f'navios_lab/ayako_kai_centro_01/{key}'
        raw = (folder / 'ram.bin').read_bytes()
        values = []
        for f in range(len(raw)//8192):
            ram = raw[f*8192:(f+1)*8192]
            values.append((f+1, enemy(ram,47)['hp']))
        comparisons.append(dict(mode=key,hp_transitions=transitions(values)))
    continued = []
    for frame,state in state_records(DEST / 'trechos/ayako_kai_destruicao_01/estados.zlib'):
        ram = section(state,'BaseRAM')
        item = enemy(ram,47)
        continued.append((frame,(ram[0x83],item['type'],item['hp'],item['flags'])))
    report = dict(body_slot=47,body_type='1C',
        box_histogram=[dict(raw_offsets=list(k),frames=n) for k,n in boxes.items()],
        native_hp_flag_transitions=transitions(body_values), around_frame_6000=samples,
        controlled=comparisons, continued_transitions=transitions(continued),
        limitations=['auxiliary type 1C entries have no direct collision mask in inspected state',
                    'type 1D moving entities are not counted as cannons merely because they have HP',
                    'arcade comparison is visual and architectural, not byte identity'])
    cycles = []
    for folder in sorted((DEST/'trechos').glob('ayako_kai_ciclo_*')):
        values = []
        for frame,state in state_records(folder/'estados.zlib'):
            ram = section(state,'BaseRAM')
            item = enemy(ram,47)
            values.append((frame,(ram[0x83],item['type'],item['hp'],item['flags'])))
        changes = transitions(values)
        cycles.append(dict(run=folder.name, changes=changes))
        print(folder.name, 'resets / phase changes:',
              [(f,v) for (f,v),previous in zip(changes,[None]+[v for _,v in changes[:-1]])
               if previous is None or v[0:2]!=previous[0:2] or v[2]>previous[2]],
              'last',changes[-1],flush=True)
    report['cycles'] = cycles
    (out/'resultado.json').write_text(json.dumps(report,indent=2))
    images = [
        ('PCE AYAKO KAI',SOURCE/'fase_09/coleta_01/f006000.png'),
        ('Arcade: arte Kai, Ayako I',BASE/'captures/ayako_02/1943h10111/observe/f0001.png'),
        ('Arcade: arte Kai, Ayako II',BASE/'captures/ayako_02/1943h10111/fase_09/observe/f0001.png'),
        ('Arcade: arte Kai, Ayako III',BASE/'captures/ayako_02/1943h10111/fase_14/observe/f0001.png')]
    sheet=Image.new('RGB',(1120,1150),'#202020')
    draw=ImageDraw.Draw(sheet)
    for i,(title,path) in enumerate(images):
        image=Image.open(path).convert('RGB')
        image=image.resize((image.width*2,image.height*2),Image.Resampling.NEAREST)
        x,y=(i%2)*560,(i//2)*560
        sheet.paste(image,(x+12,y+36))
        draw.text((x+12,y+10),title,fill='white')
    draw.text((12,1128),'Arcade: 1943h10111 = engine 1943, graphics/palettes Kai. Existing captures; no arcade re-execution.',fill='white')
    sheet.save(out/'comparacao_visual.png')
    print('Body box histogram:',report['box_histogram'],flush=True)
    for item in comparisons:
        print(item['mode'],'HP changes:',item['hp_transitions'][:12],
              '... last',item['hp_transitions'][-4:],flush=True)
    print('Continuation:',report['continued_transitions'],flush=True)


if __name__ == '__main__':
    main()
