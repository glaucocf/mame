"""Local HuC6280 operand/reference inspection; no emulator, no ROM edits.

Opcode names/addressing modes are read from MAME's BSD-3-Clause table by
Bryan McPhail, src/devices/cpu/h6280/6280dasm.cpp, rather than copied here.
Disassembly at unproved entry points is only a research aid.
"""
from pathlib import Path
import argparse
import re
import struct
from pce_inventario_final import BASE, section

ROM = Path('E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce').read_bytes()
TABLE_SOURCE = BASE / 'src/devices/cpu/h6280/6280dasm.cpp'
table = TABLE_SOURCE.read_text().split('op6280[512]=')[1].split('};')[0]
tokens = re.findall(r'_([a-z0-9]+)', table)
OPS = list(zip(tokens[::2], tokens[1::2]))
assert len(OPS) == 256
SIZES = dict(imp=1, acc=1, non=1, imm=2, zpg=2, zpx=2, zpy=2,
             idx=2, idy=2, zpi=2, rel=2, abs=3, abx=3, aby=3,
             ind=3, iax=3, zrl=3, imz=3, izx=3, ima=4, imx=4, blk=7)


def disasm(at, count=24, base=0x4000):
    lines = []
    for _ in range(count):
        name, mode = OPS[ROM[at]]
        size = SIZES[mode]
        raw = ROM[at:at+size]
        pc = base + (at & 8191)
        operand = ''
        if size == 2:
            operand = f'${raw[1]:02X}'
            if mode == 'imm': operand = '#' + operand
            if mode == 'rel': operand = f'${(pc+2+int.from_bytes(raw[1:2], "little", signed=True))&65535:04X}'
        elif size >= 3:
            operand = f'${int.from_bytes(raw[1:3], "little"):04X}'
        if mode in ('abx', 'zpx'): operand += ',X'
        if mode in ('aby', 'zpy'): operand += ',Y'
        if mode == 'idy': operand = '(' + operand + '),Y'
        if mode == 'idx': operand = '(' + operand + ',X)'
        if mode in ('ind', 'zpi', 'iax'): operand = '(' + operand + ')'
        lines.append(f'ROM {at:06X} bank {at//8192:02X} pc?{pc:04X}  {raw.hex(" "):20} {name.upper():5} {operand}')
        at += size
    return '\n'.join(lines)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--refs', nargs='*', default=[])
    p.add_argument('--at')
    p.add_argument('--count', type=int, default=40)
    p.add_argument('--base', type=lambda s: int(s, 16), default=0x4000)
    p.add_argument('--scan-damage', action='store_true')
    p.add_argument('--state', type=Path)
    p.add_argument('--vm-banks', action='store_true')
    p.add_argument('--vm-opcode', nargs='*', default=[])
    p.add_argument('--dump')
    p.add_argument('--find', nargs='*', default=[])
    args = p.parse_args()
    for signature in args.find:
        needle = bytes.fromhex(signature)
        start = 0
        while (at := ROM.find(needle, start)) >= 0:
            print(f'Pattern {signature} ROM {at:06X}: {ROM[max(0,at-16):at+32].hex(" ")}')
            start = at + 1
    if args.dump:
        at = int(args.dump, 16)
        for off in range(at, at + args.count, 16):
            print(f'{off:06X}: {ROM[off:off+16].hex(" ")}')
    for token in args.vm_opcode:
        opcode = int(token, 16)
        if not 0x80 <= opcode <= 0xe7:
            p.error('VM command outside the validated 80..E7 table; an operand is not an opcode.')
        handler = struct.unpack_from('<H', ROM, 0x1a904 + ((opcode & 127) * 2))[0]
        physical = 0x14000 + handler  # code banks 0C/0D mapped at 4000..7FFF
        print(f'VM opcode {opcode:02X} handler {handler:04X}')
        print(disasm(physical, args.count, handler & 0xe000))
    if args.vm_banks:
        for bank in range(64):
            at = bank*8192 + (0xae99 & 8191)
            window = ROM[at-100:at]
            if b'\x8c\xff\x05' in window:
                print(f'Candidate VM bank {bank:02X}: AE99 {ROM[at-70:at+12].hex(" ")}')
                q = bank*8192 + (0xad2f & 8191)
                print(f'  AD2F {ROM[q-55:q+20].hex(" ")}')
    if args.state:
        state = args.state.read_bytes()
        mpr = section(state, 'MPR')
        print('MPR:', mpr.hex(' '))
        for address in (0xad2f, 0xad5e, 0xad8d, 0xae99, 0xaf2d):
            at = mpr[address >> 13] * 8192 + (address & 8191)
            print(f'Script pc {address:04X} -> ROM {at:06X}: {ROM[at-48:at+32].hex(" ")}')
    if args.at:
        print(disasm(int(args.at, 16), args.count, args.base))
    if args.scan_damage:
        for at in range(min(len(ROM), 0x20000)-16):
            op, mode = OPS[ROM[at]]
            address = int.from_bytes(ROM[at+1:at+3], 'little')
            if op == 'dec' and mode in ('abs', 'abx') and 0x2000 <= address < 0x4000:
                print(f'DEC candidate {at:06X}: {ROM[max(0,at-8):at+12].hex(" ")}')
            if op == 'sbc' and ROM[at+2:at+3] in (b'\x9d', b'\x99'):
                target = int.from_bytes(ROM[at+3:at+5], 'little')
                if 0x2000 <= target < 0x4000:
                    print(f'SUB/STORE candidate {at:06X}: {ROM[max(0,at-8):at+12].hex(" ")}')
    for value in args.refs:
        addr = int(value, 16)
        found = []
        for at in range(len(ROM)-3):
            op, mode = OPS[ROM[at]]
            if mode in ('abs', 'abx', 'aby') and ROM[at+1] == addr & 255 and ROM[at+2] == addr >> 8:
                found.append((at, op, mode))
        print(f'Address {addr:04X}: {len(found)} candidate instruction references')
        for at, op, mode in found[:60]:
            print(f'  {at:06X} {op} {mode} context {ROM[max(0,at-6):at+12].hex(" ")}')
