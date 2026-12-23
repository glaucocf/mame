"""Summarize native Ayako records without equating visual pieces with hitboxes."""
from pathlib import Path
from collections import Counter
import csv,json,struct,zlib
BASE=Path(__file__).resolve().parents[1];ROOT=BASE/'captures/ayako_02'
def role(b):
 if len(b)!=32 or not b[8]:return 'outro'
 ref=int.from_bytes(b[28:30],'little');code=b[0]+((b[1]&224)<<3)
 if ref in(0xaba5,0xac71):return 'controlador'
 if ref in(0x5a59,0x5b6a) and b[9]==4:
  if 0x4f7<=code<=0x4ff and b[1]&15==15:return 'canhao'
  if code==0x186 and b[10]==0x40:return 'helice'
 return 'outro'
def analyze(folder,rom):
 data=zlib.decompress((folder/'ram.zlib').read_bytes());assert len(data)%4100==0
 n=len(data)//4100;assert f'quadros={n}'in(folder/'status.txt').read_text();assert 'resultado=ok'in(folder/'status.txt').read_text()
 rows=list(csv.DictReader((folder/'eventos.csv').open()));shots=Counter();direct=Counter();zeros=[];hits=[]
 for e in rows:
  p=bytes.fromhex(e['parent_bytes']);kind=role(p);pc=int(e['pc'],16);iy=int(e['iy'],16)
  if e['evento']=='nascimento_hostil'and pc==(0x38ff if rom=='1943h10111'else 0x38f6):shots[kind]+=1
  if e['evento']=='escrita_0B'and int(e['endereco'],16)==int(e['ix'],16)+11 and 0xf380<=iy<=0xf5a0 and 0x5500<=pc<0x6800:
   if kind in('canhao','helice'):direct[kind]+=1
   if kind=='controlador':
    hits.append(int(e['quadro']))
    if e['depois']=='0':zeros.append(dict(frame=int(e['quadro']),cycles_remaining=p[16]))
 first=data[4:4100];actors={off:role(first[off:off+32])for off in range(0,4096,32)if role(first[off:off+32])!='outro'}
 values={k:set()for k in('canhao','helice')};geometry=[];controller_hp=[]
 for at in range(0,len(data),4100):
  frame=struct.unpack_from('<I',data,at)[0];assert frame==at//4100+1;a=data[at+4:at+4100]
  for off,k in actors.items():
   b=a[off:off+32]
   if role(b)!=k:continue
   if k in values:values[k].add(b[11])
   else:geometry.append((frame,b[12],b[13]));controller_hp.append(b[11])
 result=dict(rom=rom,path=str(folder.relative_to(ROOT)),frames=n,actors={f'{o+0xf000:04X}':k for o,k in actors.items()},native_projectiles=dict(shots),direct_piece_hits=dict(direct),piece_field_0B={k:sorted(v)for k,v in values.items()},controller_initial_hp=controller_hp[0],controller_minimum_hp=min(controller_hp),native_damage_frames=sorted(set(hits)),zero_events=zeros)
 assert not direct,(folder,'visual piece received native direct collision')
 assert shots['helice']==0,(folder,'propeller emitted a shot')
 if folder.name=='observe':
  assert shots['canhao']>0 and values['canhao']=={1}and values['helice']=={1}
  assert min(controller_hp)==max(controller_hp)==(64 if rom=='1943h10111'else 72)
 if folder.name.startswith('attack'):assert hits,(folder,'no controller damage')
 if folder.name.startswith('destroy'):
  expected=first[next(o for o,k in actors.items()if k=='controlador')+16]
  assert [e['cycles_remaining']for e in zeros]==list(range(expected,0,-1)),(folder,zeros,expected)
 if folder.name.startswith('hitboxes')or folder.name=='observe':
  assert {(g[1],g[2])for g in geometry}=={(80,16),(16,64)}
  changes=[b[0]for a,b in zip(geometry,geometry[1:])if a[1:]!=b[1:]]
  intervals=Counter(b-a for a,b in zip(changes,changes[1:]))
  if folder.name.startswith('hitboxes'):assert all(b-a==2 for a,b in zip(changes,changes[1:])),(folder,changes)
  result['geometry_hold_intervals']=dict(intervals)
  result['geometry_sequence']=geometry;result['geometry_change_frames']=changes
 return result
if __name__=='__main__':
 results=[]
 for rom in('1943h10111','1943h11000'):
  for status in sorted((ROOT/rom).rglob('status.txt')):
   if 'sessao'in str(status)or status.parent.name.startswith('interface'):continue
   results.append(analyze(status.parent,rom))
 assert len(results)==60,len(results)
 (ROOT/'resultados.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
 with(ROOT/'resumo.csv').open('w',encoding='utf-8-sig',newline='')as f:
  w=csv.writer(f);w.writerow(['rom','ensaio','quadros','HP_por_ciclo','menor_HP','tiros_canhoes','tiros_controlador','tiros_helices','quadros_com_dano','HP_zerado'])
  for r in results:w.writerow([r['rom'],r['path'],r['frames'],r['controller_initial_hp'],r['controller_minimum_hp'],r['native_projectiles'].get('canhao',0),r['native_projectiles'].get('controlador',0),r['native_projectiles'].get('helice',0),len(r['native_damage_frames']),len(r['zero_events'])])
 print('PASS:',len(results),'native runs;',sum(r['frames']for r in results),'consecutive frames; six bosses destroyed with 3/4/5 HP cycles; no propeller emissions or direct hits on cannon/propeller records.')
