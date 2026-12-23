"""Headless wrapper for the installed Beetle PCE Fast core; no shared emulator files modified."""
import ctypes as C
from pathlib import Path
from PIL import Image

CORE=Path('E:/Users/glauc/Emulador/SEGADEV/romhacks/ContraProbotector/captures/rondo/pce/mednafen_pce_fast_libretro.dll')
class Game(C.Structure):_fields_=[('path',C.c_char_p),('data',C.c_void_p),('size',C.c_size_t),('meta',C.c_char_p)]
class PCE:
 def __init__(self,rom,dest):
  self.dest=Path(dest);self.dest.mkdir(parents=True,exist_ok=True);self.keys=set();self.frame=None;self.fmt=0;self.n=0;self.callbacks=[]
  self.lib=C.CDLL(str(CORE));self.dirs=[str(self.dest).encode(),str(Path('E:/Users/glauc/Emulador/mednafen/firmware')).encode()]
  self.lib.retro_serialize_size.restype=C.c_size_t
  self.lib.retro_serialize.argtypes=[C.c_void_p,C.c_size_t];self.lib.retro_serialize.restype=C.c_bool
  self.lib.retro_unserialize.argtypes=[C.c_void_p,C.c_size_t];self.lib.retro_unserialize.restype=C.c_bool
  self.lib.retro_get_memory_data.restype=C.c_void_p;self.lib.retro_get_memory_size.restype=C.c_size_t
  def cb(name,restype,*args):
   def wrap(f):
    c=C.CFUNCTYPE(restype,*args)(f);self.callbacks.append(c);getattr(self.lib,'retro_set_'+name)(c);return f
   return wrap
  self.log=C.CFUNCTYPE(None,C.c_uint,C.c_char_p)(lambda *_:None)
  @cb('environment',C.c_bool,C.c_uint,C.c_void_p)
  def env(cmd,p):
   if cmd==27:C.cast(p,C.POINTER(C.c_void_p))[0]=C.cast(self.log,C.c_void_p);return True
   if cmd in(9,31):C.cast(p,C.POINTER(C.c_char_p))[0]=self.dirs[cmd==9];return True
   if cmd==10:self.fmt=C.cast(p,C.POINTER(C.c_uint))[0];return True
   if cmd==3:C.cast(p,C.POINTER(C.c_bool))[0]=False;return True
   return False
  @cb('video_refresh',None,C.c_void_p,C.c_uint,C.c_uint,C.c_size_t)
  def video(p,w,h,pitch):
   if p and p!=C.c_void_p(-1).value:self.frame=(C.string_at(p,h*pitch),w,h,pitch)
  @cb('audio_sample',None,C.c_short,C.c_short)
  def sound(*_):pass
  @cb('audio_sample_batch',C.c_size_t,C.c_void_p,C.c_size_t)
  def batch(p,n):return n
  @cb('input_poll',None)
  def poll():pass
  @cb('input_state',C.c_short,C.c_uint,C.c_uint,C.c_uint,C.c_uint)
  def pad(port,device,index,key):return int(port==0 and key in self.keys)
  self.lib.retro_init();self.rompath=str(Path(rom)).encode();self.lib.retro_load_game.argtypes=[C.POINTER(Game)];self.lib.retro_load_game.restype=C.c_bool
  assert self.lib.retro_load_game(C.byref(Game(self.rompath,None,0,None)))
  self.lib.retro_set_controller_port_device(0,1)
 def step(self,keys=()):self.keys=set(keys);self.lib.retro_run();self.n+=1
 def state(self):
  size=self.lib.retro_serialize_size();buf=C.create_string_buffer(size);assert self.lib.retro_serialize(buf,size);return buf.raw
 def restore(self,state):assert self.lib.retro_unserialize(state,len(state))
 def ram(self):
  size=self.lib.retro_get_memory_size(2);return C.string_at(self.lib.retro_get_memory_data(2),size)if size else b''
 def snapshot(self,path):
  raw,w,h,pitch=self.frame
  Image.frombytes('RGB',(w,h),raw,'raw','BGR;16'if self.fmt==2 else'BGRX',pitch).save(path)
 def close(self):self.lib.retro_unload_game();self.lib.retro_deinit()
if __name__=='__main__':
 import argparse,json,zlib
 p=argparse.ArgumentParser();p.add_argument('--dest',required=True);p.add_argument('--frames',type=int,default=3000);a=p.parse_args();dest=Path(a.dest)
 core=PCE('E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce',dest)
 with(dest/'ram.zlib').open('wb')as f:
  zip=zlib.compressobj(3)
  for n in range(1,a.frames+1):
   core.step((3,)if any(start<=n<start+6 for start in(200,400,600,900))else())
   ram=core.ram();f.write(zip.compress(ram))
   if n%300==0 or n==1:core.snapshot(dest/f'f{n:06d}.png');(dest/f'f{n:06d}.state').write_bytes(core.state())
  f.write(zip.flush())
 (dest/'run.json').write_text(json.dumps(dict(frames=core.n,ram_bytes_per_frame=len(core.ram()),core=str(CORE),pixel_format=core.fmt),indent=2));core.close();print(dest)
