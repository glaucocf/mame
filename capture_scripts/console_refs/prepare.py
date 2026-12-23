"""Local ROM inventory and preservation of the user's existing PCE reference images."""
from pathlib import Path
import hashlib,json,shutil,xml.etree.ElementTree as ET,zlib
from PIL import Image,ImageDraw
BASE=Path(__file__).resolve().parents[2];ROOT=BASE/'captures/referencias_consoles_01'
ROMS={'nes_u':Path('E:/Users/glauc/Emulador/NES/Roms/1943 (U).nes'),'nes_j':Path('E:/Users/glauc/Emulador/NES/Roms/1943 (J).nes'),'pce':Path('E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce')}
def digest(p):
 a=p.read_bytes();return dict(path=str(p),bytes=len(a),sha256=hashlib.sha256(a).hexdigest(),sha1=hashlib.sha1(a).hexdigest(),crc32=f'{zlib.crc32(a):08x}')
if __name__=='__main__':
 ROOT.mkdir(parents=True,exist_ok=True);manifest={}
 for name,p in ROMS.items():
  row=digest(p);a=p.read_bytes()
  if name.startswith('nes'):
   assert a[:4]==b'NES\x1a';row.update(mapper=(a[6]>>4)|(a[7]&240),prg_bytes=a[4]*16384,chr_rom_bytes=a[5]*8192,chr_ram=a[5]==0,payload_sha1=hashlib.sha1(a[16:]).hexdigest())
  manifest[name]=row
 source=Path('E:/Users/glauc/Emulador/PCE/Magic-Engine 1.1.3/screenshots');out=ROOT/'pce/referencias_usuario';out.mkdir(parents=True,exist_ok=True)
 images=[]
 for p in sorted(source.glob('1943_Kai_(J)-*.png')):
  row=digest(p);row['copy']=p.name;images.append(row);shutil.copy2(p,out/p.name)
 canvas=Image.new('RGB',(6*200,((len(images)+5)//6)*180),'#192633');draw=ImageDraw.Draw(canvas)
 for i,row in enumerate(images):
  img=Image.open(out/row['copy']).convert('RGB');img.thumbnail((190,150));x=(i%6)*200;y=(i//6)*180
  canvas.paste(img,(x+(200-img.width)//2,y+20));draw.text((x+8,y+3),row['copy'].split('-')[-1],fill='white')
 canvas.save(out/'indice.png');(out/'manifest.json').write_text(json.dumps(images,indent=2),encoding='utf-8')
 (ROOT/'manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8');print(json.dumps(manifest,indent=2));print('Existing PCE screenshots preserved:',len(images))
