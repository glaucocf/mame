"""Check every recorded DMA for sprite09F and retain small binary reference candidates."""
from pathlib import Path
import csv,json,os,struct
from dificuldades_analise import records

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/'captures/dificuldades_01';OUT=BASE/'captures/segredos_01'


def main():
    if os.environ.get('CODEX_CPU_LIMITED_WORKER')!='1':raise RuntimeError('Use tarefa_limitada.py')
    rows=[];references=[]
    for case in sorted((ROOT/'campaign').glob('*/D01/P*')):
        if not (case/'analise.json').exists():continue
        summary=json.loads((case/'analise.json').read_text())
        if not summary['complete']:continue
        count=0;hits=[];hit_frames=0
        for data in records(case/'dma.zlib',4102):
            count+=1;pos=data.find(b'\x9f',6);found=False
            while pos>=0:
                if (pos-6)%32==0 and data[pos+1]&224==0:
                    found=True
                    if len(hits)<20:hits.append(dict(frame=struct.unpack_from('<I',data)[0],slot=(pos-6)//32,attribute=f'{data[pos+1]:02X}'))
                pos=data.find(b'\x9f',pos+1)
            if found:hit_frames+=1
        meta=summary['metadata']
        rows.append(dict(rom=meta['rom'],players=meta['players'],difficulty=meta['difficulty'],dma_records=count,
                         records_with_09F=hit_frames,examples=json.dumps(hits),qualification='No occurrence does not prove absence in unplayed branches.'))
        print(meta['rom'],meta['players'],count,'DMA; sprite09F records:',hit_frames,flush=True)
    for rom in ('1943h10000','1943h11111'):
        for path in sorted((ROOT/'disassembly'/rom).glob('*.bin')):
            blob=path.read_bytes();base=0 if path.stem=='fixed' else 0x8000
            pos=blob.find(b'\x9f')
            while pos>=0:
                if pos+1<len(blob) and blob[pos+1]&224==0:
                    references.append(dict(rom=rom,bank=path.stem,address=f'{base+pos:04X}',
                        bytes=blob[max(0,pos-5):pos+11].hex(),qualification='Raw byte candidate; may be opcode, operand or data, not a proven graphic reference.'))
                pos=blob.find(b'\x9f',pos+1)
    with (OUT/'cobertura_robo_09F.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,rows[0].keys());w.writeheader();w.writerows(rows)
    (OUT/'candidatos_bytes_09F.json').write_text(json.dumps(references,indent=2))


if __name__=='__main__':main()
