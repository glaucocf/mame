from m42_base import *
import sys
names='Midway Marshall Attu Rabaul Leyte Saipan Iwojima Okinawa'.split()
def folder(i): return base/'fases'/f'{i+1:02d}_{names[i//4]}'
def cuts(x):return np.r_[0,np.flatnonzero(x[1:]!=x[:-1])+1,len(x)]
def stages(src,end=None):
 carry=[];n=0
 for c in records(src,end):
  assert np.array_equal(c[:,:4].copy().view('<u4').ravel(),np.arange(n+1,n+1+len(c)))
  n+=len(c)
  c=c[max(0,216-n+len(c)-1):]
  if len(c)==0:continue
  k=cuts(c[:,7])
  for a,b in zip(k,k[1:]):
   if carry and c[a,7]!=carry[-1][-1,7]:
    yield np.vstack(carry);carry=[]
   carry.append(c[a:b])
 if carry:yield np.vstack(carry)
def maps(src,end=None):
 palettes()
 paths=[];runs=[];checks=[];rows=[];groups={};gfx={};tests=[]
 for v in stages(src,end):
  i=int(v[0,7]);first=int.from_bytes(v[0,:4],'little')
  if i>=32:break
  s=v[:,4:6].copy().view('<u2').ravel().astype(int)
  # Signed difference with 16-bit rollover. Only game frames, before ending resets.
  delta=np.diff(s)&65535
  j=np.flatnonzero(delta>1)
  if len(j):print('descontinuidade',i+1,first+j[0],s[j[0]:j[0]+2],flush=True);v=v[:j[0]+1];s=s[:len(v)]
  dist=(s-s[0])&65535
  size=int(dist[-1]);b=v[:,6];c=cuts(b)
  path=folder(i);windows=path/'telas';windows.mkdir(parents=True,exist_ok=True)
  print(i+1,first,len(v),size,b[c[:-1]].tolist(),flush=True)
  for l,h in zip(c,c[1:]):
   runs.append([i+1,first+l,first+h-1,dist[l],dist[h-1],f'{s[l]:04X}',f'{s[h-1]:04X}',b[l]])
  # One strip of 16 tiles per physical VRAM column. Pick the frame nearest mid-screen.
  origin=int(s[0])%16
  pos=np.arange(-origin,size+256,16)
  indices=np.searchsorted(dist,np.clip(pos-120,0,size),side='right')-1
  chunks=v[:,136:1160].reshape(-1,32,32)[indices,((s[0]+pos)//16)&31]
  (path/'mapa.vram').write_bytes(chunks.tobytes())
  idx=chunks[:,:16].astype(int)+((chunks[:,16:].astype(int)&128)<<1)
  a=chunks[:,16:]
  logical=np.arange(size+256)
  tm=np.searchsorted(dist,np.clip(logical-127,0,size),side='right')-1
  banks=b[tm]
  (path/'bancos.bin').write_bytes(banks.tobytes())
  # Use original tile attributes, including the two columns hidden by the raster window.
  temp=np.pad(chunks,((0,(-len(pos))%32),(0,0)))
  pixels=np.vstack([plane(row) for row in temp.reshape(-1,1024)])[origin:origin+size+256]
  pic=(pixels+banks[:,None]*16)[::-1].copy()
  indexed(path/'mapa.png',pic[:,16:-16]);indexed(path/'completo.png',pic)
  tab(path/'tiles.csv','distancia coluna_hw tile_hex attr_hex linha_hex flipX_hw flipY_hw banco_centro',((p,x,f'{idx[j,x]:03X}',f'{a[j,x]:02X}',f'{a[j,x]&31:02X}',int(bool(a[j,x]&32)),int(bool(a[j,x]&64)),b[indices[j]]) for j,p in enumerate(pos) for x in range(16)))
  points=set(np.searchsorted(dist,np.arange(0,size+1,128),side='right')-1)
  points.update(c[1:-1]);points.update(c[1:-1]-1);points.add(len(v)-1)
  count=0
  for q in sorted(points):
   p=int(dist[q]);frame=view(v[q]);name=f'{p:04X}'
   if (q+1 in points and dist[q+1]==p):name+='_antes'
   indexed(windows/(name+'.png'),frame[:,16:-16])
   mismatch=int(np.sum((frame&15)!=pixels[p:p+256][::-1]))
   count+=mismatch
   paths.append([i+1,first+q,p,f'{p:04X}',f'{s[q]:04X}',b[q],f'fases/{path.name}/telas/{name}.png',mismatch])
  for img in sorted((base/src).glob('f*.png')):
   f=int(img.stem[1:]);k=f-first
   if 0<=k<len(v):
    ref=np.asarray(Image.open(img).convert('RGB'))
    test=rgb[view(v[k])[:,16:-16]]
    same=(test==ref).all(axis=2)
    tests.append([i+1,f,b[k],int(same.sum()),same.size,round(100*same.mean(),3)])
  def group(dic,data):
   h=hashlib.sha256(data).hexdigest()
   return dic.setdefault(h,i+1)
  g=group(groups,chunks.tobytes());vis=group(gfx,pic[:,16:-16].tobytes())
  rows.append([i+1,32-i,names[i//4],i%4+1,first,first+len(v)-1,size,len(points),'/'.join(map(str,b[c[:-1]])),g,vis,count,path.name])
  for bank in np.unique(banks):
   mask=banks==bank
   sel=np.unique((logical[mask]+origin)//16)
   lines=np.unique(a[sel,1:-1]&31)
   physical=np.unique(pic[::-1][mask,16:-16])
   checks.append([i+1,bank,' '.join(f'{x:02X}' for x in lines),' '.join(f'{x:02X}' for x in physical)])
 tab(base/'fases.csv','fase contador bloco etapa quadro_ini quadro_fim scroll_px telas bancos grupo_vram grupo_visivel divergencias_vram pasta',rows)
 tab(base/'bancos.csv','fase quadro_ini quadro_fim desloc_ini desloc_fim scroll_ini_hex scroll_fim_hex banco',runs)
 tab(base/'telas.csv','fase quadro distancia decimal_em_hex scroll_hw_hex banco arquivo pixels_diferentes_do_mapa_sem_banco',paths)
 tab(base/'paletas/uso.csv','fase banco linhas_visiveis_hex indices_fisicos_visiveis_hex',checks)
 tab(base/'validacao.csv','fase quadro banco RGB_igual total porcentagem_com_HUD_e_sprites',tests)
if __name__=='__main__':
 if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('usar tarefa_limitada.py')
 maps(*sys.argv[1:])
