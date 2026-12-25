"""Bank-aware exploratory main-Z80 listings and targeted local references."""
from pathlib import Path
import hashlib,json,re,subprocess,zipfile,xml.etree.ElementTree as ET
BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'captures/dificuldades_01/disassembly'
TOOL=Path('E:/laragon/megazord/mame0288b_x64/unidasm.exe')

def main():
    report=[]
    for rom in ('1943h10000','1943h11111'):
        dest=OUT/rom;dest.mkdir(parents=True,exist_ok=True)
        with zipfile.ZipFile(BASE/'roms'/f'{rom}.zip') as z:
            fixed=z.read('01.12d');banks=z.read('02.13d')+z.read('03.14d')
        chunks=[('fixed',0,fixed)]+[(f'bank{i}',0x8000,banks[i*0x4000:(i+1)*0x4000]) for i in range(len(banks)//0x4000)]
        for name,address,data in chunks:
            blob=dest/f'{name}.bin';blob.write_bytes(data)
            with (dest/f'{name}.asm').open('wb') as f:
                subprocess.run([str(TOOL),str(blob),'-arch','z80','-basepc',hex(address)],stdout=f,check=True)
        references=[]
        for name,address,blob in chunks:
            lines=(dest/f'{name}.asm').read_text(errors='replace').splitlines()
            for i,line in enumerate(lines):
                if re.search(r'\b(?:F206|F286|E12F|E130|E14F|E150|E133|C003|C004)\b',line,re.I):
                    references.append(dict(bank=name,line=i+1,text=line,context=lines[max(0,i-3):i+4]))
        (dest/'references.json').write_text(json.dumps(references,indent=2))
        report.append(dict(rom=rom,fixed_sha256=hashlib.sha256(fixed).hexdigest(),bank_sha256=hashlib.sha256(banks).hexdigest(),banks=len(chunks)-1,references=len(references),
            caveat='Linear exploratory listing includes data interpreted as instructions; not recovered original source'))
        print(rom,len(chunks),'listings;',len(references),'direct references',flush=True)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/'inventory.json').write_text(json.dumps(report,indent=2))
    cheats=[]
    root=ET.parse(BASE/'cheat/1943.xml').getroot()
    for c in root.findall('cheat'):
        desc=c.get('desc','')
        if re.search('invinc|energy|tank|item|cat|yash|butter|robot|hidden|dragon',desc,re.I) and len(desc)<85:
            actions=[a.text for a in c.findall('.//action')]
            if len(actions)<=6:cheats.append(dict(name=desc,actions=actions))
    (OUT/'cheat_references.json').write_text(json.dumps(cheats,indent=2))
    print(json.dumps(cheats,indent=2)[:5000],flush=True)

if __name__=='__main__':main()
