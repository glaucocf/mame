"""1942 Rev B. Decodificação do hardware segundo src/mame/capcom/1942{,_v}.cpp."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
import numpy as np
import csv,zipfile,zlib,hashlib
from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parents[1]/'captures/1942_estudo'
rom=zipfile.ZipFile('E:/Users/glauc/Emulador/MAME/roms/1942.zip')
def read(*names):
 return np.frombuffer(b''.join(rom.read(f) for f in names),'u1')
cpu=read('srb-03.m3','srb-04.m4').tobytes()
prom=read('sb-5.e8','sb-6.e9','sb-7.e10').reshape(3,256).T & 15
rgb=np.array([sum(w*((v>>j)&1) for j,w in enumerate([14,31,67,143])) for v in range(16)],'u1')[prom]
lut=read('sb-4.d6').reshape(32,8)
slut=read('sb-8.k3').reshape(16,16)|64
tiledata=read(*(f'sr-{i+7:02d}.a{i}' for i in range(1,7)))
data=np.unpackbits(tiledata).reshape(3,512,2,16,8).transpose(0,1,3,2,4).reshape(3,512,16,16)
tiles=data[0]*4+data[1]*2+data[2]
def sprites():
 v=read('sr-14.l1','sr-15.l2','sr-16.n1','sr-17.n2')
 a=np.unpackbits(v).reshape(2,512,2,16,2,2,4).transpose(0,5,1,3,2,4,6).reshape(4,512,16,16)
 return np.rot90(a[0]+2*a[1]+4*a[2]+8*a[3],axes=(1,2))
def tab(path,header,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  w=csv.writer(f,delimiter=';'); w.writerow(header.split()); w.writerows(rows)
def indexed(path,v,scale=1):
 im=Image.frombytes('P',(v.shape[1],v.shape[0]),np.ascontiguousarray(v,dtype='u1').tobytes())
 im.putpalette(rgb[:64].tobytes())
 if scale!=1: im=im.resize((im.width*scale,im.height*scale),Image.Resampling.NEAREST)
 im.save(path,compress_level=2,optimize=False)
def palettes():
 p=base/'paletas';p.mkdir(exist_ok=True)
 (p/'bg.rgb').write_bytes(rgb[:64].tobytes())
 (p/'bg.lut').write_bytes(lut.tobytes())
 (p/'bg_proms.bin').write_bytes(prom[:64].T.tobytes())
 tab(p/'fisica.csv','indice_hex banco pos_hex PROM_R PROM_G PROM_B R G B RGB_hex',[(f'{i:02X}',i//16,f'{i%16:X}',*prom[i],*rgb[i],'#'+rgb[i].tobytes().hex().upper()) for i in range(64)])
 tab(p/'linhas.csv','banco linha_hex '+ ' '.join('pixel'+str(i) for i in range(8)),[(b,f'{l:02X}',*(f'{int(x)+16*b:02X}' for x in row)) for b in range(4) for l,row in enumerate(lut)])
 for ext in ('png','gif'):indexed(p/('fisica.'+ext),np.arange(64,dtype='u1').reshape(4,16),32)
 indexed(p/'linhas.png',np.hstack([lut+16*b for b in range(4)]),20)
 tab(p/'fontes.csv','arquivo CRC32 bytes',[(i.filename,f'{i.CRC:08X}',i.file_size) for i in rom.infolist()])
def plane(raw):
 # 16 colunas em retrato. Ordenação das linhas segue a distância percorrida.
 v=raw.reshape(32,2,16)
 c,a=v[:,0].astype(int),v[:,1]
 y,x=np.indices((16,16))
 pen=tiles[(c+((a&128).astype(int)<<1))[...,None,None],y^(((a&64)>>6)*15)[...,None,None],x^(((a&32)>>5)*15)[...,None,None]]
 return lut[(a&31)[...,None,None],pen].transpose(0,3,1,2).reshape(512,256)
def view(r):
 s=int.from_bytes(r[4:6],'little')
 return (plane(r[136:1160])[(s+np.arange(255,-1,-1))&511]+int(r[6])*16)
def records(folder,until=None):
 z=zlib.decompressobj();rem=b''
 with (base/folder/'video.z').open('rb') as f:
  while chunk:=f.read(32768):
   data=rem+z.decompress(chunk)
   n=len(data)//5256;rem=data[n*5256:]
   v=np.frombuffer(data,'u1',count=n*5256).reshape(n,5256)
   if until and int.from_bytes(v[-1,:4],'little')>=until:
    yield v[:until-int.from_bytes(v[0,:4],'little')+1];return
   yield v
 if until is None: assert z.eof and not rem
