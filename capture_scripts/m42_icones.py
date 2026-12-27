"""Decodifica amostras da própria ROM e das listas de vídeo de cada família."""
from m42_base import *
chars=sprites()
dest=base/'catalogo'
def code(c,d):return (c&127)+4*(d&32)+2*(c&128)
def det(a):
 c,d,x,y=map(int,a)
 return code(c,d),d&15,x-16,240-y+(256 if d&16 else 0),[1,2,4,4][d>>6]
def render(pcs,path):
 items=[det(a) for a in pcs]
 x0=min(i[2] for i in items);y0=min(i[3] for i in items)
 w=max(i[2]+16*i[4] for i in items)-x0;h=max(i[3] for i in items)+16-y0
 if w>192 or h>192:return False
 img=np.zeros((h,w,4),'u1')
 for c,p,x,y,n in items:
  x-=x0;y-=y0
  arr=np.hstack([chars[(c+j)%512] for j in range(n)])
  dst=img[y:y+16,x:x+16*n]
  dst[arr!=15,:3]=rgb[slut[p,arr[arr!=15]]];dst[arr!=15,3]=255
 if not img.any():return False
 Image.fromarray(img).save(path)
 return True
def rewards():
 dest.mkdir(exist_ok=True)
 for i,c in enumerate([*cpu[0x652b:0x6532],0xbe]):
  render([[c,14,16,32]],dest/f'item{i}.png')
def sample(t,r,ram,path):
 if t==5:pieces=ram[0xb40:0xb80].reshape(16,4)
 elif t==4:pieces=[r[12:16],*(ram[k:k+4] for k in (0xc12,0xc17,0xc1c))]
 elif t==3:pieces=[r[12:16],r[44:48]]
 else:pieces=[r[12:16]]
 return render(pieces,dest/path)
