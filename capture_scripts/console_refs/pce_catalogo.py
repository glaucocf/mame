"""Extract indexed PCE graphics from existing states, one stage at a time.

Does not import/load an emulator. Palette entries, SAT, BAT and source-state
references survive extraction. Sparse snapshots do not prove full animations.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import struct
from PIL import Image, ImageDraw, ImageOps
from pce_inventario_final import BASE, SOURCE, DEST, section


def rgb(value):
    return tuple(((value >> shift) & 7) * 255 // 7 for shift in (3, 6, 0))


def bg_pixels(raw):
    return bytes(sum(((raw[y * 2 + p % 2 + (16 if p >= 2 else 0)] >> (7 - x)) & 1) << p
                     for p in range(4)) for y in range(8) for x in range(8))


def sprite_pixels(raw):
    words = struct.unpack('<64H', raw)
    return bytes(sum(((words[p * 16 + y] >> (15 - x)) & 1) << p
                     for p in range(4)) for y in range(16) for x in range(16))


class Patterns:
    def __init__(self, folder, name, size, decode):
        self.folder, self.name, self.size, self.decode = folder, name, size, decode
        self.items, self.lookup, self.variants, self.variant_lookup = [], {}, [], {}
        self.image_cache = {}

    def get(self, raw, number, palette, palette_number, frame):
        index = self.lookup.get(raw)
        if index is None:
            index = len(self.items)
            self.lookup[raw] = index
            self.items.append(dict(raw=raw, pixels=self.decode(raw), numbers=set(),
                                   first=frame, last=frame))
        item = self.items[index]
        item['numbers'].add(number)
        item['last'] = frame
        key = index, tuple(palette)
        variant = self.variant_lookup.get(key)
        if variant is None:
            variant = len(self.variants)
            self.variant_lookup[key] = variant
            self.variants.append(dict(pattern_id=index, colors=list(palette),
                                      palettes=set(), first=frame, last=frame))
        entry = self.variants[variant]
        entry['palettes'].add(palette_number)
        entry['last'] = frame
        return index, variant

    def image(self, variant):
        if variant not in self.image_cache:
            entry = self.variants[variant]
            colors = [rgb(v) for v in entry['colors']]
            # BG color zero is global backdrop, sprites keep index zero transparent.
            pixels = self.items[entry['pattern_id']]['pixels']
            raw = bytes(c for idx in pixels for c in
                        (*colors[idx], 0 if self.name == 'sprites' and idx == 0 else 255))
            self.image_cache[variant] = Image.frombytes('RGBA', (self.size, self.size), raw)
        return self.image_cache[variant]

    def save(self):
        # Planar native bytes plus unpacked index bytes; no palette merging.
        (self.folder / f'{self.name}_planar.bin').write_bytes(b''.join(i['raw'] for i in self.items))
        (self.folder / f'{self.name}_indices.bin').write_bytes(b''.join(i['pixels'] for i in self.items))
        records = []
        for i, item in enumerate(self.items):
            records.append(dict(id=i, vram_patterns=sorted(item['numbers']),
                                first_frame=item['first'], last_frame=item['last'],
                                sha256=hashlib.sha256(item['raw']).hexdigest()))
        (self.folder / f'{self.name}_padroes.json').write_text(json.dumps(records, indent=2))
        variants = [dict(id=i, pattern_id=item['pattern_id'], vce=item['colors'],
                         palette_numbers=sorted(item['palettes']), first_frame=item['first'],
                         last_frame=item['last']) for i, item in enumerate(self.variants)]
        (self.folder / f'{self.name}_paletas.json').write_text(json.dumps(variants, indent=2))
        # Labelled color atlas links each cell to its palette-variant ID.
        cell = max(40, self.size * 2 + 8)
        columns = 20
        rows_per_page = 32
        for page, start in enumerate(range(0, len(variants), columns * rows_per_page)):
            stop = min(start + columns * rows_per_page, len(variants))
            rows = (stop - start + columns - 1) // columns
            atlas = Image.new('RGB', (columns * cell, rows * (cell + 14)), '#303030')
            draw = ImageDraw.Draw(atlas)
            for v in range(start, stop):
                col, row = (v - start) % columns, (v - start) // columns
                img = self.image(v).resize((self.size * 2, self.size * 2), Image.Resampling.NEAREST)
                x, y = col * cell, row * (cell + 14)
                atlas.paste(img, (x, y), img)
                draw.text((x, y + cell), str(v), fill='white')
            atlas.save(self.folder / f'{self.name}_atlas_{page:02d}.png')


def extract(stage, run):
    source = SOURCE / f'fase_{stage:02d}' / run
    dest = DEST / f'fase_{stage:02d}' / run
    dest.mkdir(parents=True, exist_ok=False)
    bg = Patterns(dest, 'bg', 8, bg_pixels)
    sprites = Patterns(dest, 'sprites', 16, sprite_pixels)
    frames = []
    for path in sorted(source.glob('f*.state')):
        frame = int(path.stem[1:])
        state = path.read_bytes()
        ram, vram, sat, pal = (section(state, name) for name in
                               ('BaseRAM', 'VRAM', 'SAT', 'color_table'))
        assert (len(ram), len(vram), len(sat), len(pal)) == (8192, 65536, 512, 1024)
        colors = struct.unpack('<512H', pal)
        mwr, bxr, byr, cr = (int.from_bytes(section(state, name), 'little')
                             for name in ('MWR', 'BXR', 'BYR', 'CR'))
        width = (32, 64, 128, 128)[(mwr >> 4) & 3]
        height = 64 if mwr & 0x40 else 32
        bat = vram[:width * height * 2]
        (dest / f'{path.stem}.bat.bin').write_bytes(bat)
        (dest / f'{path.stem}.sat.bin').write_bytes(sat)
        (dest / f'{path.stem}.pal.bin').write_bytes(pal)
        bg_map = Image.new('RGBA', (width * 8, height * 8))
        bg_entries = []
        for i, entry in enumerate(struct.unpack(f'<{width * height}H', bat)):
            number, palette_number = entry & 0xfff, entry >> 12
            # 32K-word VRAM wraps; preserve the unmasked BAT number as a reference.
            at = (number * 32) & 0xffff
            palette = list(colors[palette_number * 16:palette_number * 16 + 16])
            palette[0] = colors[0]
            index, variant = bg.get(vram[at:at + 32], number, palette, palette_number, frame)
            bg_entries.append((index, variant, palette_number, number))
            bg_map.paste(bg.image(variant), ((i % width) * 8, (i // width) * 8))
        bg_map.convert('RGB').save(dest / f'{path.stem}.bg.png')
        # SAT coordinates are retained in hardware coordinates. Canvas has no
        # emulator-specific overscan crop and is not claimed as native rendering.
        objects = []
        sprite_plane = Image.new('RGBA', (512, 512))
        for slot, (y_raw, x_raw, pattern, attr) in enumerate(struct.iter_unpack('<4H', sat)):
            x, y = (x_raw & 1023) - 32, (y_raw & 1023) - 64
            w, h = 1 + ((attr >> 8) & 1), (1, 2, 4, 4)[(attr >> 12) & 3]
            palette_number = attr & 15
            base = ((pattern >> 1) & 511) & ~((w - 1) | ((h - 1) * 2))
            palette = colors[256 + palette_number * 16:272 + palette_number * 16]
            # Preserve all SAT entries; extract patterns for objects in the VDC
            # plane only, avoiding unused/offscreen garbage as certified assets.
            visible = x < 512 and x + w * 16 > 0 and y < 512 and y + h * 16 > 0
            cells = []
            obj = Image.new('RGBA', (w * 16, h * 16))
            if visible:
                for cy in range(h):
                    for cx in range(w):
                        number = (base + cx + 2 * cy) & 511
                        at = number * 128
                        index, variant = sprites.get(vram[at:at + 128], number, palette,
                                                     palette_number, frame)
                        cells.append(dict(x=cx, y=cy, pattern_id=index, variant=variant,
                                          vram_pattern=number))
                        obj.paste(sprites.image(variant), (cx * 16, cy * 16))
                if attr & 0x0800:
                    obj = ImageOps.mirror(obj)
                if attr & 0x8000:
                    obj = ImageOps.flip(obj)
                # SAT index 0 wins priority; compose in reverse below.
            objects.append(dict(slot=slot, x=x, y=y, pattern=pattern, attr=attr,
                                width_cells=w, height_cells=h, palette=palette_number,
                                in_plane=visible, cells=cells, image=obj))
        for obj in reversed(objects):
            if obj['in_plane']:
                sprite_plane.alpha_composite(obj['image'], (obj['x'], obj['y']))
        sprite_plane.save(dest / f'{path.stem}.sprites.png')
        for obj in objects:
            del obj['image']
        record = dict(frame=frame, phase=ram[0x83], source=str(path.relative_to(BASE)),
                      source_sha256=hashlib.sha256(state).hexdigest(),
                      weapon_1p=ram[0x153f], level_1p=ram[0x1557],
                      mwr=mwr, bxr=bxr, byr=byr, cr=cr,
                      bat_width_tiles=width, bat_height_tiles=height,
                      bg_entries=bg_entries, sprites=objects)
        (dest / f'{path.stem}.json').write_text(json.dumps(record, separators=(',', ':')))
        frames.append({k: record[k] for k in ('frame', 'phase', 'source', 'weapon_1p', 'level_1p',
                                             'mwr', 'bxr', 'byr', 'cr')})
    bg.save()
    sprites.save()
    if not frames:
        raise ValueError('No source states found')
    with (dest / 'quadros.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=frames[0])
        writer.writeheader()
        writer.writerows(frames)
    summary = dict(stage_requested=stage, source=str(source.relative_to(BASE)),
                   states=len(frames), frames_first=frames[0]['frame'], frames_last=frames[-1]['frame'],
                   native_phases=sorted({f['phase'] for f in frames}),
                   bg_patterns=len(bg.items), bg_palette_variants=len(bg.variants),
                   sprite_patterns=len(sprites.items), sprite_palette_variants=len(sprites.variants),
                   emulated_frames=0, sampling='existing snapshots, usually every 300 frames',
                   limitations=['not a complete animation census', 'BG map is full BAT, without raster effects',
                                'sprite plane uses hardware coordinates, not native overscan crop',
                                'SAT entries are graphic pieces, not identified logical enemies'])
    (dest / 'catalogo.json').write_text(json.dumps(summary, indent=2))
    print(json.dumps(summary), flush=True)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--stage', type=int, required=True)
    p.add_argument('--run', default='coleta_01')
    a = p.parse_args()
    extract(a.stage, a.run)
