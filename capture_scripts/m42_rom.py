"""Segunda leitura, via ponteiros da ROM, independente da reconstrução da VRAM."""
from m42_mapas import *
bank=rom.read('srb-07.m7')
def word(addr):return int.from_bytes(bank[addr-32768:addr-32766],'little')
def decode(addr):
 row=bytearray(32)
 for col in range(4):
  x=word(addr+col*2)
  t=0x995e+8*(x&4095)
  for y in range(4):
   cell=word(t+2*y)
   j=col*4+(3-y if x&0x8000 else y)
   row[j]=cell&255
   row[j+16]=(cell>>8)^((x>>9)&0x60)
 return bytes(row)
def validate():
 out=[];params=[];loops=[];mismatches=[]
 for st in range(32):
  path=folder(st)
  if not (path/'mapa.vram').exists():break
  data=(path/'mapa.vram').read_bytes()
  count=len(data)//512
  stop=st%4==3;boss=st%8==6
  idx=st//4
  b=0 if stop else cpu[0x1ae0+idx]
  enter,body,leave=(0x98dc,0x975c,0x98dc) if stop else [word(x+idx*2) for x in (0x8010,0x8020,0x8000)]
  ptr=[0x8030,0x80b2,0x98dc,enter]+[body+(k%4)*128 for k in range(8)]+[leave,0x98dc,0x8030]
  if boss:
   ptr=ptr[:13]+[0x985c+(k%2)*128 for k in range(count-14)]+[0x8030]
   ring=b''.join(decode(0x985c+8*k) for k in range(32))
   (path/'ciclo.vram').write_bytes(ring)
   indexed(path/'ciclo.png',plane(np.frombuffer(ring,'u1'))[::-1,16:-16])
   loops.append([st+1,count-14,(count-14)*256,512])
  bad=hidden=0;original=bytearray()
  for k in range(count):
   obs=data[k*512:k*512+512]
   addr=ptr[k] if k<len(ptr) else 0
   rec=b''.join(decode(addr+8*j) for j in range(16)) if addr else b''
   original.extend(rec)
   h=sum(u!=v for j,(u,v) in enumerate(zip(rec,obs)) if j%32 in (0,31))
   hidden+=h
   diff=sum(u!=v for u,v in zip(rec,obs))-h if rec else 512
   if diff:
    bad+=diff
    mismatches.append((st+1,k,hex(addr),diff))
   out.append([st+1,k*256,f'{addr:04X}',diff,h,hashlib.sha256(obs).hexdigest()])
  assert len(original)==len(data)
  (path/'original.vram').write_bytes(original)
  blocks=np.frombuffer(original,'u1')
  pixels=np.vstack([plane(r) for r in np.pad(blocks,(0,(-len(blocks))%1024)).reshape(-1,1024)])[:len(data)//2]
  banks=np.frombuffer((path/'bancos.bin').read_bytes(),'u1')
  im=(pixels+banks[:,None]*16)[::-1]
  assert np.array_equal(im[:,16:-16],np.array(Image.open(path/'mapa.png')))
  indexed(path/'original.png',im)
  params.append([st+1,names[idx],st%4+1,b,f'{enter:04X}',f'{body:04X}',f'{leave:04X}','985C' if boss else '',bad,hidden,len(data)])
 tab(base/'ponteiros.csv','fase bloco etapa banco_C805 entrada miolo saida ciclo divergencias_30_copiados diferencas_extremos bytes',params)
 tab(base/'segmentos.csv','fase distancia endereco_banco2 divergencias_30_copiados diferencas_extremos SHA256_VRAM',out)
 tab(base/'ciclos.csv','fase trechos_256 observados_px periodo_px',loops)
 print('diferenças',len(mismatches),mismatches[:12])
if __name__=='__main__':
 if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('usar tarefa_limitada.py')
 validate()
