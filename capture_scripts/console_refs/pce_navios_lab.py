"""One short controlled PCE experiment at a time; launch via tarefa_limitada.py."""
import argparse
import ctypes as C
import csv
import hashlib
import json
from pathlib import Path
import struct
from PIL import Image, ImageDraw
from pce_core import PCE
from pce_inventario_final import BASE, DEST, section

ROOT = DEST / 'navios_lab'
ROM = 'E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce'


def sat_rows(state):
    return [dict(slot=i, x=(x & 1023)-32, y=(y & 1023)-64, pattern=pat,
                 attr=attr, palette=attr & 15)
            for i, (y, x, pat, attr) in enumerate(struct.iter_unpack('<4H', section(state, 'SAT')))]


def context(ram):
    return dict(phase=ram[0x83], weapon=ram[0x153f], level=ram[0x1557],
                time=ram[0x1551], energy=ram[0x1548],
                x=ram[0x1089], y=ram[0x11d9], bank_variable=ram[0xc99],
                enemies=[dict(slot=i, type=ram[0x8c9+i], flags=ram[0x9a9+i],
                              hp=ram[0x159b+i] | (ram[0x15cb+i]<<8),
                              x=ram[0x10a9+i] | (ram[0x1119+i]<<8),
                              y=ram[0x11f9+i] | (ram[0x1269+i]<<8),
                              pc=ram[0xcb9+i] | (ram[0xd29+i]<<8))
                         for i in range(48) if ram[0x8c9+i]],
                score=list(ram[0x1fdb:0x1fe3:2]))


def buttons(source, name, frames, mode='buttons', x=None, y=None):
    initial = source.read_bytes()
    dest = ROOT / name
    dest.mkdir(parents=True, exist_ok=False)
    results = []
    core = PCE(ROM, dest)
    try:
        traces = {}
        for button in ((None, 0, 8) if mode == 'buttons' else (None, 0)):
            folder = dest / ('released' if button is None else f'button_{button}')
            folder.mkdir()
            core.restore(initial)
            ptr = core.lib.retro_get_memory_data(2)
            if x is not None:
                C.c_ubyte.from_address(ptr + 0x1089).value = x
                C.c_ubyte.from_address(ptr + 0x10f9).value = 0
            if y is not None:
                C.c_ubyte.from_address(ptr + 0x11d9).value = y
            for _ in range(30):
                core.step()
            start = core.ram()
            trace = [start]
            (folder / 'start.state').write_bytes(core.state())
            with (folder / 'ram.bin').open('wb') as ramfile, (folder / 'sat.jsonl').open('w') as satfile:
                for frame in range(1, frames + 1):
                    core.step(()) if button is None else core.step((button,))
                    ram = core.ram()
                    trace.append(ram)
                    state = core.state()
                    ramfile.write(ram)
                    satfile.write(json.dumps(dict(frame=frame, sprites=sat_rows(state))) + '\n')
                    if frame in (1, 16, 30, 60, 90, frames) or (mode == 'shots' and frame % 30 == 0):
                        core.snapshot(folder / f'f{frame:06d}.png')
                        (folder / f'f{frame:06d}.state').write_bytes(state)
            rec = dict(button=button, frames=frames, start=context(start), end=context(core.ram()))
            traces[button] = trace
            results.append(rec)
            print(f'button={button}: phase={rec["end"]["phase"]}, '
                  f'player=({rec["end"]["x"]},{rec["end"]["y"]}), '
                  f'active enemies={len(rec["end"]["enemies"])}', flush=True)
        (dest / 'run.json').write_text(json.dumps(dict(source=str(source.resolve()),
             sha256=hashlib.sha256(initial).hexdigest(), warmup_released=30,
             assistance=dict(player_x_initial=x, player_y_initial=y, enemy_writes=False), results=results), indent=2))
        if mode == 'shots':
            candidates = []
            for offset in range(8192):
                a = [r[offset] for r in traces[None]]
                b = [r[offset] for r in traces[0]]
                if a[0] and len(set(a)) == 1 and b[-1] < b[0]:
                    drops = [(f, old, new) for f, (old, new) in enumerate(zip(b, b[1:]), 1) if new < old]
                    rises = sum(new > old for old, new in zip(b, b[1:]))
                    candidates.append(dict(offset=f'{offset:04X}', initial=b[0], final=b[-1],
                                           drops=drops, rises=rises))
            (dest / 'damage_candidates.json').write_text(json.dumps(candidates, indent=2))
            print(f'{len(candidates)} RAM candidates saved; not automatically classified as HP.', flush=True)
        sheet = Image.new('RGB', (6*256, 3*268), '#202020')
        draw = ImageDraw.Draw(sheet)
        for row, key in enumerate(('released', 'button_0', 'button_8') if mode == 'buttons' else ('released', 'button_0')):
            for col, frame in enumerate((1, 16, 30, 60, 90, frames)):
                image = Image.open(dest / key / f'f{frame:06d}.png')
                sheet.paste(image, (col*256, row*268+24))
                draw.text((col*256+4, row*268+4), f'{key} f{frame}', fill='white')
        sheet.save(dest / 'botoes.png')
    finally:
        core.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--frames', type=int, default=180)
    parser.add_argument('--mode', choices=('buttons', 'shots'), default='buttons')
    parser.add_argument('--x', type=int)
    parser.add_argument('--y', type=int)
    args = parser.parse_args()
    if not 1 <= args.frames <= 900:
        parser.error('Use 1..900 frames per variant')
    buttons(args.source, args.name, args.frames, args.mode, args.x, args.y)
