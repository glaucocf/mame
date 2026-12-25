"""Focused local-ROM evidence for secret items, after the serial campaign stops."""
from pathlib import Path
import csv,json,os,struct,subprocess,zipfile
from PIL import Image,ImageDraw

BASE=Path(__file__).resolve().parents[1]
SOURCE=BASE/'captures/dificuldades_01'
OUT=BASE/'captures/segredos_01'
UNIDASM=Path('E:/laragon/megazord/mame0288b_x64/unidasm.exe')
NAMES=('TONE','KAGA','AYAKO I','FUSO','AKAGI','DAIHIRYU I','ISE','HIRYU','AYAKO II','MUTSU','DAIHIRYU II','YAMASHIRO','SORYU','AYAKO III','NAGATO','YAMATO')


def csvout(path,rows):
    with path.open('w',encoding='utf-8-sig',newline='') as f:
        if rows:
            w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)


def graphics(rom, choices=None, filename='graficos_secretos.png'):
    with zipfile.ZipFile(BASE/'roms'/f'{rom}.zip') as z:
        gfx=b''.join(z.read(n) for n in ('06.10a','07.11a','08.12a','09.14a','10.10c','11.11c','12.12c','13.14c'))
        def member(name):
            for key in (name,'bm'+name,'bmk'+name):
                if key in z.namelist():return z.read(key)
            raise KeyError(name)
        proms=b''.join(member(n) for n in ('1.12a','2.13a','3.14a','5.7f','10.7l','9.6l','12.12m','11.12l','8.8c','7.7c','4.12c','6.4b'))
    planes=(len(gfx)*4+4,len(gfx)*4,4,0)
    xoffsets=(*range(4),*range(8,12),*range(256,260),*range(264,268))
    def tile(code,palette):
        pixels=[]
        for y in range(16):
            for x in range(16):
                value=0
                for p,offset in enumerate(planes):
                    bit=code*512+offset+xoffsets[x]+y*16
                    value|=((gfx[bit//8]>>(7-bit%8))&1)<<(3-p)
                i=palette*16+value
                hw=0x80|((proms[0x900+i]&7)<<4)|(proms[0x800+i]&15)
                rgb=tuple(sum(w*((proms[c*256+hw]>>b)&1) for b,w in enumerate((14,31,67,143))) for c in range(3))
                pixels.append(rgb+(255 if value else 0,))
        result=Image.new('RGBA',(16,16));result.putdata(pixels)
        return result.transpose(Image.Transpose.ROTATE_90)
    # Native ROM pixels and native PROM colours, decoded without redrawing.
    choices=choices or [(0x02F,9),(0x09E,0),(0x09F,0),(0x0F8,15),(0x0ED,15),(0x0EE,15),(0x0EF,15),
             (0x258,15),(0x259,15),(0x25A,15),(0x25B,15),(0x25C,15),(0x25D,15),
             (0x5C4,9),(0x5C5,9),(0x5CC,9),(0x5CD,9),(0x09C,0),(0x09D,0),(0x240,13),(0x24D,13),(0x097,13)]
    sheet=Image.new('RGB',(7*128,((len(choices)+6)//7)*142),(28,31,36));d=ImageDraw.Draw(sheet)
    for i,(code,pal) in enumerate(choices):
        x=(i%7)*128;y=(i//7)*142
        t=tile(code,pal).resize((112,112),Image.Resampling.NEAREST)
        sheet.paste(t,(x,y),t);d.text((x+8,y+116),f'{code:03X} / p{pal:X}',fill='white')
    sheet.save(OUT/rom/filename)


def main():
    if os.environ.get('CODEX_CPU_LIMITED_WORKER')!='1':raise RuntimeError('Use tarefa_limitada.py')
    OUT.mkdir(parents=True,exist_ok=True)
    events=[];templates=[];refs=[];natural=[];samples=[];scores=[]
    for rom,table,rare,helper_ranges in [
        ('1943h10000',0x11AB,0x7254,[(0x6F13,0x77AC)]),
        ('1943h11111',0x10F6,0x73B6,[(0x7065,0x7982)])]:
        dest=OUT/rom;dest.mkdir(exist_ok=True)
        fixed=(SOURCE/'disassembly'/rom/'fixed.bin').read_bytes()
        score_base=0x239B if rom=='1943h10000' else 0x2337
        for code in (0x37,0x4F,0x5F,0x67,0x6F):
            digits=fixed[score_base+code-7:score_base+code+1]
            scores.append(dict(rom=rom,code=f'{code:02X}',table=f'{score_base:04X}',bytes=digits.hex(),
                               points=int(''.join(map(str,digits))) if all(v<=9 for v in digits) else 'unqualified'))
        banks=[(SOURCE/'disassembly'/rom/f'bank{i}.bin').read_bytes() for i in range(8)]
        starts=struct.unpack_from('<16H',fixed,table)
        for stage,start in enumerate(starts):
            bank=2 if stage<8 else 5 if stage<15 else 7
            end=min([v for i,v in enumerate(starts) if (2 if i<8 else 5 if i<15 else 7)==bank and v>start]+[0xC000])
            for address in range(start,end-5,6):
                trigger,func=struct.unpack_from('<HH',banks[bank],address-0x8000)
                target_bank=banks[bank][address-0x8000+4]
                if trigger==0xFFFF:break
                if any(a<=func<b for a,b in helper_ranges):
                    events.append(dict(rom=rom,stage=stage+1,boss=NAMES[stage],bank=bank,record=f'{address:04X}',
                        cursor_E411=f'{trigger:04X}',function=f'{func:04X}',function_bank_value=f'{target_bank:02X}',
                        rare_cat=func==rare,qualification='Scheduled cursor, not screen coordinate or video frame.'))
        # Template copies in the item helper area. No speculative instruction decoding.
        needle=bytes.fromhex('012000EDB0')
        for low,high in helper_ranges:
            pos=fixed.find(needle,low,high)
            while pos>=0:
                if fixed[pos-3]==0x21:
                    template=struct.unpack_from('<H',fixed,pos-2)[0]
                    if template+32<=len(fixed):
                        b=fixed[template:template+32]
                        templates.append(dict(rom=rom,ldir=f'{pos+3:04X}',template=f'{template:04X}',
                            state=b[8],flags=f'{b[9]:02X}',contact=f'{b[10]&15:02X}',field0B=b[11],
                            group=f'{b[7]:02X}',drop_marker=f'{b[21]:02X}',score_code=f'{b[23]:02X}',
                            after_damage_ref=f'{int.from_bytes(b[28:30],"little"):04X}',initial_cursor=f'{int.from_bytes(b[30:32],"little"):04X}',
                            bytes=b.hex()))
                pos=fixed.find(needle,pos+1,high)
        for i,data in enumerate([fixed,*banks]):
            base=0 if i==0 else 0x8000
            offset=data.find(struct.pack('<H',rare))
            while offset>=0:
                refs.append(dict(rom=rom,bank='fixed' if i==0 else i-1,address=f'{base+offset:04X}',bytes=data[max(0,offset-4):offset+8].hex()))
                offset=data.find(struct.pack('<H',rare),offset+1)
        chunks=[('event_dispatch',0x1144,0x11AB),('pickup_dispatch',0x57CD,0x5947),('hidden_objects',0x7323,0x7726),('cat',0x7254,0x7270),
                ('bonus_dispatch',0x5973,0x5A51),('score',0x22FD,0x2380),
                ('barrel_reveal',0x6FCF,0x6FE1),('cow_reveal',0x7380,0x7392),('strawberry_reveal',0x7610,0x7622),
                ('contact_secret_reveal',0x769A,0x76A8),('both_players_gate',0x739C,0x73BD),('credits_gate',0x771C,0x7731),
                ('invisible_strawberry',0x75B4,0x75E3),('invisible_cow',0x7323,0x7353)] if rom=='1943h10000' else [
                ('event_dispatch',0x108F,0x10F6),('cat',0x73B6,0x73E1),('pickup_dispatch',0x58CE,0x5A57),
                ('bonus_dispatch',0x5A83,0x5B62),('score',0x2299,0x231C),
                ('barrel_reveal',0x7121,0x7133),('cow_reveal',0x7541,0x7553),('strawberry_reveal',0x77D1,0x77E3),
                ('contact_secret_reveal',0x785B,0x7869),('both_players_gate',0x755D,0x757E),('credits_gate',0x78EB,0x7900)]
        for name,start,end in chunks:
            binary=dest/f'{name}_{start:04X}.bin';binary.write_bytes(fixed[start:end])
            with binary.with_suffix('.asm').open('wb') as f:
                subprocess.run([str(UNIDASM),str(binary),'-arch','z80','-basepc',hex(start)],stdout=f,check=True)
        start,end=(0xB6BF,0xB6E0) if rom=='1943h10000' else (0xB7C2,0xB7E3)
        binary=dest/f'enemy_shots_bank0_{start:04X}.bin';binary.write_bytes(banks[0][start-0x8000:end-0x8000])
        with binary.with_suffix('.asm').open('wb') as f:
            subprocess.run([str(UNIDASM),str(binary),'-arch','z80','-basepc',hex(start)],stdout=f,check=True)
        graphics(rom)
        for case in sorted((SOURCE/'campaign'/rom).glob('D01/P*')):
            path=case/'analise.json'
            if not path.exists():continue
            result=json.loads(path.read_text())
            if not result['complete']:continue
            samples.append(dict(rom=rom,players=result['metadata']['players'],difficulty=1,frames=result['frames'],complete=True))
            for c in json.loads((case/'coletas_confirmadas.json').read_text()):
                if c.get('prior_actor',{}).get('code_pair') in ('5C4','5CC') and c['prior_actor']['palette']==9:
                    natural.append(dict(rom=rom,mode=result['metadata']['players'],**c))
    csvout(OUT/'eventos_programados.csv',events);csvout(OUT/'templates.csv',templates);csvout(OUT/'campanhas.csv',samples);csvout(OUT/'pontos.csv',scores)
    (OUT/'referencias_gatinho.json').write_text(json.dumps(refs,indent=2))
    (OUT/'coletas_gatinho.json').write_text(json.dumps(natural,indent=2))
    print('Events',len(events),'templates',len(templates),'natural cat pickups',len(natural),flush=True)


if __name__=='__main__':main()
