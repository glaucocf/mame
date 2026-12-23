"""Extract all-stage reference data and exact carrier tables from local ROM/traces."""
from pathlib import Path
import csv,json,struct,zlib,zipfile

BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'captures/mesa_percentual_01'
ROMS=('1943h10111','1943h11000')
NAMES=('TONE','KAGA','AYAKO I','FUSO','AKAGI','DAIHIRYU I','ISE','HIRYU','AYAKO II','MUTSU','DAIHIRYU II','YAMASHIRO','SORYU','AYAKO III','NAGATO','YAMATO')
ALIASES=('RIKAKU','KAKU','AYAKO I','KAKUSHI','KYOSHU','GANRYO','CHOKO','ROSHUKU','AYAKO II','KAYU','BUNSHU','CHOJIN','RIJU','AYAKO III','RYOFU','TOTAKU')
def records(path):
    decoder=zlib.decompressobj();pending=b'';size=10251
    with path.open('rb')as f:
        while chunk:=f.read(1024*1024):
            pending+=decoder.decompress(chunk)
            end=len(pending)//size*size
            data=memoryview(pending)
            for i in range(0,end,size):yield data[i:i+size]
            del data;pending=pending[end:]
    assert not pending and decoder.eof,path
def load_rom(rom):
    with zipfile.ZipFile(BASE/'roms'/f'{rom}.zip')as z:return z.read('01.12d')
def read_constants(rom):
    raw=load_rom(rom);kai=rom==ROMS[1];energy=0x4c15 if kai else 0x4dd3;bonus=0x4c53 if kai else 0x4e11
    def points(ptr):
        # 0379 adds eight decimal digits backwards from DE (units).
        digits=list(raw[ptr-7:ptr+1]);assert all(x<10 for x in digits),(hex(ptr),digits)
        return int(''.join(map(str,digits)))
    bands=[]
    for retry in (0,1):
        start=bonus+12*retry
        bands.append([points(struct.unpack_from('<H',raw,start+2*i)[0])for i in range(6)])
    return dict(energy=[list(raw[energy+3*i:energy+3*i+3])for i in range(16)],bonus=bands,
                overflow_points=points((0x4c52 if kai else 0x4e10)),
                addresses=dict(energy=f'{energy:04X}',bonus=f'{bonus:04X}'))
def scan(rom,source='catalogacao_01',collect_parts=True):
    root=BASE/'captures'/rom/source;kai=rom==ROMS[1]
    stages=[dict(stage=i+1,name=NAMES[i],alias=ALIASES[i],family='Ayako'if i in(2,8,13)else'Daihiryu'if i in(5,10)else'Navio',attempts=[],results=[])for i in range(16)]
    prev_phase=-1;attempt=None;prev_count=0;prev_total=0;prev_pct=0;prev_state=0
    for rec in records(root/'ram.zlib'):
        frame=struct.unpack_from('<I',rec)[0];ram=rec[2059:]
        phase=ram[0x450]
        if phase>=16:continue
        s=stages[phase];count=ram[0x560];total=ram[0x552]+256*ram[0x553]if kai else ram[0x552]
        damage=ram[0x554]+256*ram[0x555]if kai else ram[0x553]
        phase_changed=phase!=prev_phase
        if phase_changed:
            if prev_phase==15:break
            attempt=None;prev_count=0;prev_total=0;prev_pct=0;prev_state=0;prev_phase=phase
        if count<prev_count or (total==0 and prev_total>0):attempt=None
        if collect_parts and s['family']=='Navio'and count>0:
            if attempt is None:
                attempt=dict(frame=frame,retry=ram[0x551],parts={},max_total=0,max_count=0);s['attempts'].append(attempt)
            attempt['max_total']=max(attempt['max_total'],total);attempt['max_count']=max(attempt['max_count'],count)
            for a in range(0x15c0,0x2000,32):
                idx=ram[a+15]
                if ram[a+8]and 0<idx<=count and str(idx)not in attempt['parts']:
                    hp=ram[0x570+idx]
                    if 0<hp<255:
                        attempt['parts'][str(idx)]=dict(index=idx,hp=hp,ref=f'{ram[a+28]+ram[a+29]*256:04X}',
                          address=f'{0xe000+a:04X}',code=f'{ram[a]+((ram[a+1]&0xe0)<<3):03X}',frame=frame)
        pct=ram[0x454];state=ram[0x458]
        if not phase_changed and state in(2,3,4)and state!=prev_state:
            s['results'].append(dict(frame=frame,percent=pct,status=ram[0x452],retry=ram[0x551],total=total,damage=damage,clock=ram[0x1a2],minimum=ram[0x1d3],complete=ram[0x152]))
        if not phase_changed and state==5 and prev_state!=5:
            s.setdefault('carrier',[]).append(dict(frame=frame,percent=pct,status=ram[0x452],retry=ram[0x551],energy=ram[0x1206],capacity=ram[0x12f],refill=ram[0x12a]))
        if s['family']=='Daihiryu'and ram[0x165]:
            s['wave_total']=max(s.get('wave_total',0),total)
        s['minimum']=ram[0x1d3]
        prev_count=count;prev_total=total;prev_pct=pct;prev_state=state
    for s in stages:
        # First full target encounter; later encounters can retain destroyed-part flags.
        first=next((a for a in s['attempts']if a['retry']==0),None)
        if first:
            s['parts']=list(first['parts'].values());s['total_hp']=sum(x['hp']for x in s['parts'])
            s['native_total']=first['max_total'];s['native_count']=first['max_count']
        if s['family']=='Ayako':s.update(cycles={3:3,9:4,14:5}[s['stage']],hp_per_cycle=72 if kai else 64)
    return dict(rom=rom,engine='1943 Kai'if kai else'1943',constants=read_constants(rom),stages=stages)
if __name__=='__main__':
    OUT.mkdir(parents=True,exist_ok=True)
    result=[]
    for rom in ROMS:
        data=scan(rom)
        campaign=scan(rom,'campanha/campanha_com_tiro_01',False)
        for target,observed in zip(data['stages'],campaign['stages']):
            target['campaign_results']=observed['results'];target['campaign_carrier']=observed.get('carrier',[])
            if target['family']=='Daihiryu':target['wave_total_firing']=observed.get('wave_total')
            if target['family']=='Navio':assert len(target['parts'])==target['native_count']and target['total_hp']==target['native_total'],target['name']
        result.append(data)
        print(rom,'bonus',data['constants']['bonus'],'overflow',data['constants']['overflow_points'],flush=True)
        print([(s['stage'],s['name'],len(s.get('parts',[])),s.get('total_hp'),s.get('native_total'),s.get('wave_total'),len(s['results']))for s in data['stages']],flush=True)
        (OUT/f'{rom}.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    (OUT/'dados.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
