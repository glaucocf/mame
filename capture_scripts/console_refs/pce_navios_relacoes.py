"""Relate ship entities and compare artwork/palettes using existing states."""
from collections import Counter
import hashlib
import json
import struct
from PIL import Image, ImageDraw
from pce_inventario_final import SOURCE, DEST, section
from pce_navios_inventario import enemy
from pce_catalogo import bg_pixels, rgb

FAMILIES = {'AD2F': 'canhao_pequeno', 'AD5E': 'canhao_medio',
            'AD8D': 'canhao_grande', 'AE99': 'bateria_principal', 'AF2D': 'estrutura_central'}


def signed(value):
    return (value + 32768) % 65536 - 32768


def ship_parts(state):
    ram = section(state, 'BaseRAM')
    entities = [enemy(ram, slot) for slot in range(48)]
    anchors = [e for e in entities if e['type'] == 16 and e['script'] == 0xaf2d]
    if not anchors:
        return []
    anchor = anchors[0]
    result = []
    for item in entities:
        family = FAMILIES.get(f'{item["script"]:04X}')
        if item['type'] == 16 and family and item['hp'] < 32768:
            result.append(dict(**item, family=family, dx=signed(item['x']-anchor['x']),
                               dy=signed(item['y']-anchor['y'])))
    return sorted(result, key=lambda i: (i['dy'], i['dx'], i['family']))


def graphic_colors(a, b):
    va, vb = section(a, 'VRAM'), section(b, 'VRAM')
    ca, cb = (struct.unpack('<512H', section(s, 'color_table')) for s in (a,b))
    bats = [struct.unpack('<4096H', v[:8192]) for v in (va,vb)]
    water_patterns = {va[(bats[0][y*64+x]&4095)*32:((bats[0][y*64+x]&4095)*32)+32]
                      for y in range(64) for x in range(10)}
    pairs = Counter()
    tile_count = 0
    for y in range(64):
        for x in range(11, 22):
            ea, eb = bats[0][y*64+x], bats[1][((y+16)%64)*64+x]
            aa, ab = (ea&4095)*32, (eb&4095)*32
            raw = va[aa:aa+32]
            if raw in water_patterns or raw != vb[ab:ab+32]:
                continue
            tile_count += 1
            for idx in bg_pixels(raw):
                acol = ca[(ea>>12)*16+idx] if idx else ca[0]
                bcol = cb[(eb>>12)*16+idx] if idx else cb[0]
                pairs[(acol&511, bcol&511)] += 1
    # Palette 7 is the ship-weapon palette in the two inspected states, as SAT
    # attributes show. Keep all entries, then distinguish used-color comparisons.
    weapon_palette = [dict(index=i, totaku=f'{ca[368+i]&511:03X}', kai=f'{cb[368+i]&511:03X}',
                          totaku_rgb=rgb(ca[368+i]), kai_rgb=rgb(cb[368+i])) for i in range(16)]
    return dict(non_water_tiles=tile_count, pixel_color_pairs=[dict(totaku=f'{x:03X}', kai=f'{y:03X}',
                    pixels=n, totaku_rgb=rgb(x), kai_rgb=rgb(y)) for (x,y),n in pairs.most_common()],
                weapon_palette_7=weapon_palette,
                warning='partial hull-edge tiles still include some water pixels; palette RGB comparisons are exact 9-bit VCE values')


def main():
    out = DEST / 'navios_lab/relacoes'
    out.mkdir(parents=True, exist_ok=False)
    choices = {}
    for stage in (7,12):
        candidates = []
        for path in sorted((SOURCE / f'fase_{stage:02d}/coleta_01').glob('f*.state')):
            state = path.read_bytes()
            parts = ship_parts(state)
            if parts:
                candidates.append((len(parts), -int(path.stem[1:]), path, parts))
        count, _, path, parts = max(candidates, key=lambda i:i[:2])
        ram = section(path.read_bytes(), 'BaseRAM')
        choices[stage] = dict(path=str(path), phase=ram[0x83], substate_84=ram[0x84], parts=parts)
        print(f'Stage {stage}: selected {path.name}, RAM84={ram[0x84]}, {count} parts; '
              f'families {dict(Counter(p["family"] for p in parts))}', flush=True)
    maps = {s: {(p['family'],p['dx'],p['dy']):p for p in c['parts']} for s,c in choices.items()}
    matched = []
    for key in sorted(maps[7].keys() | maps[12].keys()):
        matched.append(dict(family=key[0], dx=key[1], dy=key[2],
                            totaku=maps[7].get(key), kai=maps[12].get(key)))
    (out / 'partes.json').write_text(json.dumps(dict(selected=choices, matches=matched), indent=2))
    a = (SOURCE / 'fase_07/coleta_01/f018000.state').read_bytes()
    b = (SOURCE / 'fase_12/coleta_01/f006000.state').read_bytes()
    colors = graphic_colors(a,b)
    (out / 'cores.json').write_text(json.dumps(colors, indent=2))
    print('Hull color pairs:', [(p['totaku'],p['kai'],p['pixels']) for p in colors['pixel_color_pairs']], flush=True)
    print('Weapon palette changes:', [p for p in colors['weapon_palette_7'] if p['totaku']!=p['kai']], flush=True)
    # Full logical placement diagram; crosses are anchors, not collision boxes.
    canvas = Image.new('RGB',(1040,1000),'#17212b')
    draw = ImageDraw.Draw(canvas)
    for col, stage in enumerate((7,12)):
        draw.text((col*520+16,16),f'{"TOTAKU" if stage==7 else "TOTAKU KAI"} - logical parts / HP raw',fill='white')
        for number, part in enumerate(choices[stage]['parts'],1):
            x, y = col*520+250+part['dx']*3, 440+part['dy']*3
            color = {'canhao_pequeno':'#c6ed82','canhao_medio':'#ffa94d','canhao_grande':'#ff7474',
                     'bateria_principal':'#6cc4ff','estrutura_central':'#d6baff'}[part['family']]
            draw.rectangle((x-6,y-6,x+6,y+6),outline=color,width=2)
            draw.text((x+9,y-4),f'{number}: {part["hp"]}',fill=color)
        draw.text((col*520+16,950),'Anchors, not hitboxes. Offscreen pieces included.',fill='white')
    canvas.save(out / 'distribuicao_partes.png')
    # Ayako Kai: log actual logical types and HP, without assuming a ship type.
    ayako = (SOURCE / 'fase_09/coleta_01/f006000.state').read_bytes()
    ram = section(ayako,'BaseRAM')
    rows = [enemy(ram,i) for i in range(48) if ram[0x8c9+i]]
    (out / 'ayako_kai_6000.json').write_text(json.dumps(rows,indent=2))
    print('AYAKO KAI active type/HP/script:', [(e['slot'],e['type'],e['hp'],f'{e["script"]:04X}',f'{e["attack_script"]:04X}') for e in rows],flush=True)


if __name__ == '__main__':
    main()
