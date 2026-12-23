"""Per-stage PCE oracle. Phase selection/player assistance are logged; enemies remain native."""
from pathlib import Path
import argparse,ctypes as C,json,struct,zlib
from pce_core import PCE
BASE=Path(__file__).resolve().parents[2];ROOT=BASE/'captures/referencias_consoles_01'
def field(state,name):
 marker=bytes([len(name)])+name.encode();at=state.find(marker);assert at>=0,name
 at+=len(marker);size=struct.unpack_from('<I',state,at)[0];return state[at+4:at+4+size]
def capture(stage,frames,run):
 dest=ROOT/'pce'/f'fase_{stage:02d}'/run;dest.mkdir(parents=True,exist_ok=True)
 core=PCE('E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce',dest)
 ptr=core.lib.retro_get_memory_data(2);events=(dest/'eventos.csv').open('w');events.write('quadro,tipo,endereco,antes,depois\n')
 raw=(dest/'quadros.zlib').open('wb');zip=zlib.compressobj(3);vfile=(dest/'vram.zlib').open('wb');vzip=zlib.compressobj(3);last_phase=None
 for n in range(1,frames+1):
  if 400<=n<=680:
   p=C.c_ubyte.from_address(ptr+0x83)
   if p.value!=stage:events.write(f'{n},selecao_fase,0083,{p.value},{stage}\n');p.value=stage
  # Conditional rescue only while the ship has positive energy. Does not force enemy HP.
  energy=C.c_ubyte.from_address(ptr+0x1548)
  if n>850 and 0<energy.value<24:events.write(f'{n},resgate_energia,1548,{energy.value},64\n');energy.value=64
  keys={3}if any(s<=n<s+6 for s in(200,400))else set()
  if n>900:keys.add(8) # PCE button I; no rapid-fire memory writes.
  core.step(keys);state=core.state();ram=core.ram();sat=field(state,'SAT');colors=field(state,'color_table')
  assert len(sat)==512 and len(colors)==1024
  raw.write(zip.compress(struct.pack('<I',n)+ram+sat+colors))
  if ram[0x83]!=last_phase:events.write(f'{n},fase_nativa,0083,{last_phase},{ram[0x83]}\n');last_phase=ram[0x83]
  if n%60==0:vfile.write(vzip.compress(struct.pack('<I',n)+field(state,'VRAM')))
  if n%300==0 or n==1:
   core.snapshot(dest/f'f{n:06d}.png');(dest/f'f{n:06d}.state').write_bytes(state)
 raw.write(zip.flush());vfile.write(vzip.flush());raw.close();vfile.close();events.close()
 (dest/'run.json').write_text(json.dumps(dict(stage_requested=stage,frames=frames,phase_at_end=last_phase,record_bytes=9732,vram_record_bytes=65540,frameskip=0,assistance='phase at startup; conditional player energy rescue; held native I'),indent=2))
 core.close();print(dest,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--stage',type=int,required=True);p.add_argument('--frames',type=int,default=18000);p.add_argument('--run',default='coleta_01');a=p.parse_args();capture(a.stage,a.frames,a.run)
