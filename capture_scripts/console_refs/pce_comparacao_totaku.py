"""Compare existing TOTAKU/TOTAKU KAI graphics, without emulation."""
from pathlib import Path
import hashlib
import json
import struct
from PIL import Image, ImageDraw, ImageOps
from pce_inventario_final import BASE, SOURCE, DEST, section
from pce_catalogo import bg_pixels, rgb


def tile_keys(state, columns, mode='native'):
    vram, pal = section(state, 'VRAM'), section(state, 'color_table')
    mwr = int.from_bytes(section(state, 'MWR'), 'little')
    width = (32, 64, 128, 128)[(mwr >> 4) & 3]
    height = 64 if mwr & 64 else 32
    values = struct.unpack(f'<{width * height}H', vram[:width * height * 2])
    rows = []
    for y in range(height):
        row = []
        for x in columns:
            value = values[y * width + x]
            at, pn = (value & 4095) * 32 & 65535, value >> 12
            colors = pal[pn * 32:pn * 32 + 32]
            colors = pal[:2] + colors[2:]  # transparent BG index zero -> backdrop
            raw = vram[at:at + 32]
            if mode == 'indices':
                key = raw
            elif mode == 'rgb':
                palette = struct.unpack('<16H', colors)
                key = bytes(c for idx in bg_pixels(raw) for c in rgb(palette[idx]))
            else:
                key = raw + colors
            row.append(hashlib.sha256(key).digest())
        rows.append(row)
    return rows


def match(a, b):
    assert len(a) == len(b)
    results = []
    for shift in range(len(a)):
        difference = sum(v != w for y in range(len(a))
                         for v, w in zip(a[y], b[(y + shift) % len(b)]))
        results.append((difference, shift))
    mismatches, shift = min(results)
    return dict(compared_tiles=len(a) * len(a[0]), unequal_tiles=mismatches,
                equal_tiles=len(a) * len(a[0]) - mismatches, cyclic_row_shift=shift)


def main():
    out = DEST / 'comparacao_totaku'
    out.mkdir(parents=True, exist_ok=True)
    sources = ((7, 18000, 'TOTAKU'), (12, 6000, 'TOTAKU KAI'))
    states = [(SOURCE / f'fase_{stage:02d}' / 'coleta_01' / f'f{frame:06d}.state').read_bytes()
              for stage, frame, _ in sources]
    comparison = dict(
        source_states=[str((SOURCE / f'fase_{s:02d}/coleta_01/f{f:06d}.state').relative_to(BASE))
                       for s, f, _ in sources],
        method='best cyclic BAT row alignment; compare planar indices, full palettes, and actually rendered pixel colors separately',
        left_half=match(*(tile_keys(state, range(32), 'rgb') for state in states)),
        hull_columns_11_21=match(*(tile_keys(state, range(11, 22), 'rgb') for state in states)),
        planar_indices_hull=match(*(tile_keys(state, range(11, 22), 'indices') for state in states)),
        full_palette_hull=match(*(tile_keys(state, range(11, 22), 'native') for state in states)),
        limits=['two sampled boss states, not all attacks or destruction states',
                'BG match does not establish equal HP, collision, timers or enemy scripts',
                'SAT graphical pieces must not be counted as logical cannons'])
    (out / 'resultado.json').write_text(json.dumps(comparison, indent=2), encoding='utf-8')
    sheet = Image.new('RGB', (1040, 596), '#202020')
    draw = ImageDraw.Draw(sheet)
    for col, (stage, frame, title) in enumerate(sources):
        x = col * 520
        draw.text((x + 8, 8), f'{title} - indice {stage}, quadro {frame}', fill='white')
        native = Image.open(SOURCE / f'fase_{stage:02d}/coleta_01/f{frame:06d}.png').convert('RGB')
        native = native.resize((native.width * 2, native.height * 2), Image.Resampling.NEAREST)
        sheet.paste(native, (x, 40))
        draw.text((x + 8, 540), 'Imagem nativa existente; momentos diferentes do combate.', fill='white')
    sheet.save(out / 'totaku_lado_a_lado.png')
    bg_sheet = Image.new('RGB', (520, 548), '#202020')
    draw = ImageDraw.Draw(bg_sheet)
    for col, (stage, frame, title) in enumerate(sources):
        bg = Image.open(DEST / f'fase_{stage:02d}/coleta_01/f{frame:06d}.bg.png').convert('RGB')
        if col:
            from PIL import ImageChops
            bg = ImageChops.offset(bg, 0, -comparison['left_half']['cyclic_row_shift'] * 8)
        bg_sheet.paste(bg.crop((0, 0, 256, 512)), (col * 264, 32))
        draw.text((col * 264 + 4, 8), title, fill='white')
    bg_sheet.save(out / 'bg_alinhado.png')
    # Isolate the player's own cells, rather than cropping a plane that can also
    # contain an overlapping bullet/enemy. Keep the exact SAT/sample references.
    sample_frames = (2400, 3000, 3600, 4200, 4800, 6000)
    player_sheet = Image.new('RGB', (960, 400), '#303030')
    draw = ImageDraw.Draw(player_sheet)
    player_records = []
    for row, stage in enumerate((7, 8)):
        folder = DEST / f'fase_{stage:02d}' / 'coleta_01'
        indices = (folder / 'sprites_indices.bin').read_bytes()
        variants = json.loads((folder / 'sprites_paletas.json').read_text())
        for col, frame in enumerate(sample_frames):
            data = json.loads((folder / f'f{frame:06d}.json').read_text())
            obj = data['sprites'][6]
            plane = Image.new('RGBA', (obj['width_cells'] * 16, obj['height_cells'] * 16))
            for cell in obj['cells']:
                pixels = indices[cell['pattern_id'] * 256:cell['pattern_id'] * 256 + 256]
                palette = variants[cell['variant']]['vce']
                raw = bytes(c for index in pixels for c in
                            (*rgb(palette[index]), 0 if index == 0 else 255))
                image = Image.frombytes('RGBA', (16, 16), raw)
                plane.paste(image, (cell['x'] * 16, cell['y'] * 16))
            if obj['attr'] & 0x0800:
                plane = ImageOps.mirror(plane)
            if obj['attr'] & 0x8000:
                plane = ImageOps.flip(plane)
            image = plane.resize((128, 128), Image.Resampling.NEAREST)
            player_sheet.paste(image, (col * 160 + 16, row * 200 + 40), image)
            draw.text((col * 160 + 4, row * 200 + 8), f'E75 / indice {stage} / f{frame}', fill='white')
            player_records.append(dict(stage=stage, frame=frame, sat=obj))
    player_sheet.save(out / 'e75_antes_depois.png')
    (out / 'e75_amostras.json').write_text(json.dumps(player_records, indent=2))
    print(json.dumps(comparison), flush=True)


if __name__ == '__main__':
    main()
