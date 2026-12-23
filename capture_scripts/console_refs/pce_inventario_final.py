"""Offline index of existing late-stage states/images. No emulator is imported."""
from pathlib import Path
import csv
import json
import struct
from PIL import Image, ImageDraw

BASE = Path(__file__).resolve().parents[2]
SOURCE = BASE / 'captures/referencias_consoles_01/pce'
DEST = BASE / 'captures/pce_ineditas_01'


def section(state, name):
    marker = bytes([len(name)]) + name.encode('ascii')
    start = state.find(marker)
    if start < 0:
        raise ValueError(f'Missing state section {name}')
    size = struct.unpack_from('<I', state, start + len(marker))[0]
    start += len(marker) + 4
    if start + size > len(state):
        raise ValueError(f'Truncated state section {name}')
    return state[start:start + size]


def main():
    DEST.mkdir(parents=True, exist_ok=True)
    frames = (900, 1200, 3000, 6000, 9000, 12000, 18000)
    sheet = Image.new('RGB', (7 * 268, 5 * 264), '#202020')
    draw = ImageDraw.Draw(sheet)
    rows = []
    for row, stage in enumerate(range(8, 13)):
        run = SOURCE / f'fase_{stage:02d}' / 'coleta_01'
        for col, frame in enumerate(frames):
            image_path = run / f'f{frame:06d}.png'
            state_path = image_path.with_suffix('.state')
            state = state_path.read_bytes()
            ram = section(state, 'BaseRAM')
            image = Image.open(image_path).convert('RGB')
            image.thumbnail((256, 236), Image.Resampling.NEAREST)
            x, y = col * 268, row * 264
            sheet.paste(image, (x, y + 24))
            draw.text((x + 3, y + 3), f'pedido {stage} / f{frame} / RAM {ram[0x83]}', fill='white')
            rows.append(dict(stage_requested=stage, frame=frame, phase=ram[0x83],
                             weapon=ram[0x153f], weapon_level=ram[0x1557],
                             energy=ram[0x1548], state=str(state_path.relative_to(BASE)),
                             image=str(image_path.relative_to(BASE))))
        print(f'Indexed existing phase {stage}.', flush=True)
    sheet.save(DEST / 'visao_fases_08_12.png')
    with (DEST / 'amostras.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    (DEST / 'origem.json').write_text(json.dumps(dict(
        source=str(SOURCE), mode='offline; no emulation; original files unchanged',
        samples=rows), indent=2), encoding='utf-8')
    print(DEST, flush=True)


if __name__ == '__main__':
    main()
