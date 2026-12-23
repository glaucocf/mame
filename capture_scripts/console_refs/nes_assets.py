"""Render captured pattern/nametable data; these images are PPU reconstructions, not native screenshots."""
from pathlib import Path
import csv,runpy,argparse
from PIL import Image
COLORS=runpy.run_path('E:/Users/glauc/Emulador/SEGADEV/contra/oraculo/tools/ppu_captura.py')['NES_RGB']
def rgb(n):v=COLORS[n&63];return(v>>16&255,v>>8&255,v&255)
def tile(chr,number):
 b=number*16;return[(((chr[b+y]>>(7-x))&1)|(((chr[b+y+8]>>(7-x))&1)<<1))for y in range(8)for x in range(8)]
def blocks(dest,frame):
 latest={}
 for row in csv.DictReader((dest/'ppu_idx.csv').open()):
  if int(row['quadro'])>frame:break
  latest[row['tipo']]=row
 blob=(dest/'ppu.bin').open('rb');out={}
 for key,row in latest.items():blob.seek(int(row['offset']));out[key]=blob.read(int(row['tamanho']))
 blob.close();return out
def render(dest,frame):
 d=blocks(dest,frame);out=dest/'assets'/f'f{frame:06d}';out.mkdir(parents=True,exist_ok=True)
 for kind,base in [('bg',0),('sprite',16)]:
  atlas=Image.new('RGB',(16*8*4,32*8))
  for pal in range(4):
   for n in range(512):
    im=Image.new('RGB',(8,8));im.putdata([rgb(d['pal'][0 if v==0 else base+pal*4+v])for v in tile(d['chr'],n)]);atlas.paste(im,((n%16)*8+pal*128,(n//16)*8))
  atlas.save(out/f'chr_{kind}_4pal.png')
 for pattern in range(2):
  atlas=Image.new('RGB',(512,480))
  for page in range(4):
   nt=d['nt'][page*1024:(page+1)*1024]
   for y in range(30):
    for x in range(32):
     a=nt[960+(y//4)*8+x//4];p=(a>>(((y&2)*2)+(x&2)))&3
     im=Image.new('RGB',(8,8));im.putdata([rgb(d['pal'][0 if v==0 else p*4+v])for v in tile(d['chr'],nt[y*32+x]+pattern*256)]);atlas.paste(im,((page%2)*256+x*8,(page//2)*240+y*8))
  atlas.save(out/f'nametables_pattern{pattern}.png')
 return out
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('dest',type=Path);p.add_argument('--frame',type=int,default=3600);a=p.parse_args();print(render(a.dest,a.frame))
