from m42_mapas import *
from collections import Counter
import m42_icones as icons
families=['Leve_A','Leve_B','Leve_C','Medio','Grande','Ayako','Especial','POW']
gifts=['Varredura','Tiro_quádruplo','Escoltas','Suspender_tiros','Vida','Loop','Pontos']
def hp(t,r,st):
 flavor=int(r[29])
 if t<=2 or t==6:return 1
 if t==3:return cpu[0x381a+((int(r[8])>>3)&3)*8+6+flavor]
 if t==4:return cpu[0x376a+flavor]
 if t==5:return cpu[0x37e4+st//8]
 return ''
def groups(df,a):
 # The same slot can be re-used on the very tick when an explosion ends.
 reborn=((a[:-1,0]&2)!=0)&((a[1:,0]&2)==0)&((a[1:,0]&192)!=64)
 reborn|=(a[:-1,3]!=0)&(a[1:,3]==0)&((a[1:,0]&192)==0)
 ch=np.unique(np.r_[cuts(df),1+np.flatnonzero(reborn)])
 for j,h in zip(ch,ch[1:]):
  if df[j]:yield int(j),int(h),int(df[j])-1
def routes(v):
 slots=v[:,2184:2952].reshape(-1,16,48)
 for k in range(16):
  a=slots[:,k].copy()
  kind=np.choose(a[:,0]>>6,[a[:,1]>>6,4+((a[:,1]>>6)&1),7,6])
  active=(a[:,0]&1)!=0
  for j,h,t in groups(np.where(active,kind+1,0),a):
   act=a[j:h]; valid=np.flatnonzero(((act[:,0]&10)==0)&((act[:,3]!=0) if t!=7 else (act[:,3]==0)))
   if not len(valid):continue
   d=int(valid[0]);u=int(valid[-1])
   yield j+d,j+u,t,k,act[d:u+1],act
def classify(t,r):
 if t in [0,1,2] and r[8]&224:return f'Esquadrilha_{r[8]&224:02X}'
 return families[t]
def analyse(src,end=None,tag=''):
 stats=[];ev=[];form=[];prizes=[];shots=[];seen=Counter();eg=[];large=[];samples={}
 icons.rewards()
 poses=set();yash=[];traj=[]

 for v in stages(src,end):
  st=int(v[0,7])
  if st>31:break
  n=int.from_bytes(v[0,:4],'little')
  # Ignore movie after the final landing.
  sc=v[:,4:6].copy().view('<u2').ravel().astype(int)
  cut=np.flatnonzero((np.diff(sc)&65535)>1)
  if len(cut):v=v[:cut[0]+1]
  ram=v[:,1160:]
  d=(sc-sc[0])&65535;counts=Counter()
  proj=ram[:,0x300:0x3f0].reshape(-1,15,16)
  live=proj[:,:,0]==1
  at,slot=np.where(live & ~np.vstack([np.zeros((1,15),bool),live[:-1]]))
  for j,k in zip(at,slot):
   r=proj[j,k];shots.append([st+1,n+j,d[j],k,f'{r[0]:02X}',int(r[14])-16,240-int(r[15])+16*int(r[13]&16),r.tobytes().hex()])
  squad={}
  for j,e,t,k,track,full in sorted(routes(v),key=lambda x:x[0]):
   r=track[0];typ=classify(t,r)
   counts[families[t]]+=1
   if t==7:
    typ=gifts[r[2]&7] if r[2]&7<len(gifts) else '?'
    got=np.flatnonzero(full[:,3]!=0)
    prizes.append([st+1,n+j,d[j],k,f'{r[2]:02X}',typ,f'{icons.code(cpu[0x652b+int(r[2]&7)],14):03X}',n+j+len(track) if len(got) else '',int(r[14])-16,240-int(r[15])+16*int(r[13]&16)])
   if typ.startswith('Esquad'):
    ptr=int.from_bytes(r[30:32],'little')
    key=(ptr,int(r[2]&15),int(r[8]&224))
    if key not in squad or j-squad[key][0]>100:squad[key]=[j,[]];form.append([st+1,n+j,d[j],f'{ptr:04X}',typ,int(r[2]&15),squad[key][1]])
    squad[key][1].append(k);counts['Formacao']+=1
   # Use an active frame after initialisation; +0C..0F are the compact descriptors.
   q=track[min(len(track)//3,35)]
   code=int(q[12]&127)+4*int(q[13]&32)+2*int(q[12]&128)
   pal=q[13]&15
   key=(typ,f'{r[8]&0xf8:02X}',int(r[29]))
   seen[key]+=1
   if t==6:
    values=full[:,3]
    yash.append([st+1,n+j,k,int(ram[j,0x109]),int(np.any(values>=2)),int(np.any(values==4)),int(np.any(values==5))])
   imkey=(typ,int(r[29]),int(r[8]&0x98) if t==3 else 0,st if t==5 else 0)
   if t!=7 and imkey not in poses:
    for u in [len(track)//2, len(track)//3, 2*len(track)//3, 2]:
     if u>=len(track):continue
     pose=track[u]
     fname='ator_'+str(len(poses)).zfill(2)+'.png'
     if icons.sample(t,pose,ram[j+u],fname):
      poses.add(imkey);eg.append([typ,st+1,n+j+u,k,r[29],f'{r[8]:02X}',hp(t,r,st),pose[13]&15,fname]);break
   palset=sorted(set((track[:,13]&15).tolist()))
   if key not in samples:samples[key]=(code,int(pal),int(q[13]>>6),n+j,int(q[12]),int(q[13]))
   endhit=bool(np.any(full[:,0]&2))
   ev.append([st+1,n+j,n+e,d[j],k,typ,hp(t,r,st),int(full[:,10].max()),int(endhit),f'{r[0]:02X}',f'{r[1]:02X}',f'{r[2]:02X}',f'{r[8]:02X}',r[29],f'{code:03X}','/'.join(map(str,palset)),int(r[14])-16,240-int(r[15])+16*int(r[13]&16),int(track[-1,14])-16,240-int(track[-1,15])+16*int(track[-1,13]&16),r.tobytes().hex()])
   if t!=7:
    # Exact visible anchor range and width of the track, ignoring wrapped offscreen positions.
    xx=track[:,14].astype(int)-16
    yy=240-track[:,15].astype(int)+16*(track[:,13].astype(int)&16)
    active=np.flatnonzero((yy>=-15)&(yy<256)&(xx>=-15)&(xx<224))
    if len(active):
     start=active[0];stop=active[-1]
     xx=xx[active];yy=yy[active]
     traj.append([st+1,n+j,k,typ,n+j+start,n+j+stop,int(xx[0]),int(yy[0]),int(xx[-1]),int(yy[-1]),int(xx.min()),int(xx.max()),int(yy.min()),int(yy.max()),len(active)])
   if t in (3,4,5,6):
    large.append([st+1,n+j,d[j],k,typ,hp(t,r,st),int(full[:,10].max()),int(endhit),f'{r[8]:02X}',r[29],f'{code:03X}','/'.join(map(str,palset)),int(ram[j,0xc07]),int(ram[min(len(v)-1,e+1),0xc07])])
  measured=sum(counts[k] for k in families[:5])+counts["Especial"]
  assert measured==int(ram[-10,0x165])+256*int(ram[-10,0x166]),(st,measured)
  stats.append([st+1,names[st//4],st%4+1,*[counts[f] for f in families],counts['Formacao'],len(at),int(live.sum(1).max()),int(ram[-10,0x15d])+256*int(ram[-10,0x15e]),int(ram[-10,0x165])+256*int(ram[-10,0x166])])
  print(st+1,*stats[-1][3:14],flush=True)
 def out(name,head,rows):tab(base/(name+tag+'.csv'),head,rows)
 out('inimigos','fase bloco etapa '+' '.join(families)+' em_esquadrilha entradas_E300 pico_E300 E15D_16b_final E165_16b_final',stats)
 out('atores','fase quadro_ini quadro_fim distancia slot tipo impactos_normal contador_max flag_morte b00 b01 b02 b08 b1D grafico_ref paletas_0D x0 y0 x1 y1 registro_hex',ev)
 out('grandes','fase quadro distancia slot tipo impactos_normal contador_max flag_morte b08 b1D grafico_ref paletas_0D EC07_ini EC07_fim',large)
 out('esquadrilhas','fase quadro distancia ponteiro tipo seletor membros slots', [r[:-1]+[len(r[-1]),' '.join(map(str,r[-1]))] for r in form])
 out('brindes','fase quadro distancia slot codigo efeito grafico_hex quadro_coleta x0 y0',prizes)
 out('tiros','fase quadro distancia slot flag x0 y0 registro_hex',shots)
 out('trajetos','fase quadro_ator slot tipo quadro_ancora_ini quadro_ancora_fim x0 y0 x1 y1 minX maxX minY maxY quadros_ancora',traj)
 out('icones','tipo fase quadro slot b1D b08 impactos paleta arquivo',eg)
 out('yashichi','fase quadro slot E109 atingido virou_item coletado',yash)
 out('variantes','tipo b08_mascara b1D instancias sprite_decimal paleta altura quadro raw_c raw_d', [list(key)+[val,*samples[key]] for key,val in seen.items()])
if __name__=='__main__':
 if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('usar tarefa_limitada.py')
 analyse(*sys.argv[1:])
