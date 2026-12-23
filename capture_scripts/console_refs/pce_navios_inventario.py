"""Offline census of original RAM recordings for PCE bosses. No emulation."""
from collections import Counter
import csv
import json
import struct
import zlib
from pce_inventario_final import SOURCE, DEST, section


def records(path, size=9732):
    decoder = zlib.decompressobj()
    pending = b''
    with path.open('rb') as f:
        while chunk := f.read(4096):
            pending += decoder.decompress(chunk)
            length = len(pending) // size * size
            for offset in range(0, length, size):
                yield pending[offset:offset + size]
            pending = pending[length:]
    if pending or not decoder.eof:
        raise ValueError(f'Truncated stream {path}')


def enemy(ram, slot):
    return dict(slot=slot, type=ram[0x8c9+slot], flags=ram[0x9a9+slot],
                hp=ram[0x159b+slot] | ram[0x15cb+slot] << 8,
                x=ram[0x10a9+slot] | ram[0x1119+slot] << 8,
                y=ram[0x11f9+slot] | ram[0x1269+slot] << 8,
                script=ram[0xcb9+slot] | ram[0xd29+slot] << 8,
                attack_script=ram[0x1bfb+slot] | ram[0x1c2b+slot] << 8,
                attack_reload=ram[0x1b9b+slot], attack_timer=ram[0x1bcb+slot],
                collision_mask=ram[0xa89+slot],
                collision_offsets=list(ram[base+slot] for base in (0x13b9,0x1429,0x1499,0x1509)))


def main():
    dest = DEST / 'navios_lab/inventario_original'
    dest.mkdir(parents=True, exist_ok=False)
    all_results = []
    snapshots = []
    for stage in (7, 9, 12):
        source = SOURCE / f'fase_{stage:02d}/coleta_01'
        lifetimes, active, transitions = [], {}, []
        previous = None
        for record in records(source / 'quadros.zlib'):
            frame = struct.unpack_from('<I', record)[0]
            ram = record[4:8196]
            key = ram[0x83], ram[0x84]
            if key != previous:
                transitions.append(dict(frame=frame, phase=key[0], ram84=key[1]))
                previous = key
            for slot in range(48):
                item = enemy(ram, slot)
                if item['type'] != 16 or ram[0x83] != stage:
                    if slot in active:
                        lifetimes.append(active.pop(slot))
                    continue
                if slot in active and active[slot]['ram84'] != ram[0x84]:
                    lifetimes.append(active.pop(slot))
                if slot not in active:
                    active[slot] = dict(stage=stage, slot=slot, ram84=ram[0x84],
                        first_frame=frame, last_frame=frame, scripts=Counter(),
                        max_hp=-1, max_hp_frame=None, hp_samples=[], first=item, last=item)
                life = active[slot]
                life['last_frame'] = frame
                life['last'] = item
                life['scripts'][item['script']] += 1
                if item['flags'] & 1 and item['hp'] < 32768 and item['hp'] > life['max_hp']:
                    life['max_hp'] = item['hp']
                    life['max_hp_frame'] = frame
                    life['hp_samples'].append((frame, item['hp']))
                if frame % 300 == 0:
                    snapshots.append(dict(stage=stage, frame=frame, ram84=ram[0x84], **item))
        lifetimes.extend(active.values())
        for life in lifetimes:
            common = life.pop('scripts')
            life['dominant_script'] = f'{common.most_common(1)[0][0]:04X}'
            life['scripts_seen'] = {f'{p:04X}': n for p, n in common.items()}
        result = dict(stage=stage, transitions=transitions, lifetimes=lifetimes)
        all_results.append(result)
        (dest / f'fase_{stage:02d}.json').write_text(json.dumps(result, indent=2))
        print(f'Stage {stage}: transitions {transitions}', flush=True)
        counts = Counter((l['ram84'], l['dominant_script'], l['max_hp']) for l in lifetimes
                         if any(0xad00 <= int(p, 16) < 0xb000 for p in l['scripts_seen']))
        print('Ship-script families:', sorted((list(k), n) for k, n in counts.items()), flush=True)
    with (dest / 'amostras_entidades.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=snapshots[0])
        writer.writeheader()
        writer.writerows(snapshots)
    (dest / 'indice.json').write_text(json.dumps(dict(stages=all_results,
        warnings=['max_hp is the largest nonnegative value actually observed, not automatically an initializer',
                  'RAM 84 must be interpreted and matched before comparing difficulty',
                  'type 16 includes ship-associated moving objects, not only cannons']), indent=2))


if __name__ == '__main__':
    main()
