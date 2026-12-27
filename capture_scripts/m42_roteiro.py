from m42_base import *
from collections import Counter
def scripted():
 data=rom.read('srb-06.m6')
 titles={0:'Leve_A',1:'Leve_B',2:'Leve_C',3:'Medio',4:'Reserva',8:'Grande',9:'Ayako',16:'Esquadrilha'}
 for s in range(32):
  p=int.from_bytes(data[2*s:2*s+2],'little')-32768
  section=0;seq=0
  while True:
   pos=p;c=data[p];p+=1
   if c==255:break
   if c==253:section+=1;continue
   if c==254:seq+=1;continue
   b=None
   if c<128:
    b=data[p];p+=1
    kind=titles.get(c&31,'outro')
   elif c==252:kind='Bloqueio'
   elif c&64:kind='Limite_tiros'
   else:kind='Limite_leves'
   yield s+1,pos+32768,section,seq,c,b,kind

labels=['Varredura','Tiro quádruplo','Escoltas','Bloqueio de disparos','Vida extra','Loop extra','Pontos']
def detail(c,b,k,st):
 if k=='Esquadrilha':
  val=b&15
  if b&224==96:val=5 if val==5 else 6
  return str(10 if b&224==96 else 5)+' aviões · '+labels[val]
 if k in ['Limite_tiros','Limite_leves']:return str(c&15)
 if k=='Medio':return str(cpu[0x381a+(b&24)+6+((c>>5)&3)])+' impactos'
 if k=='Grande':return str(cpu[0x376a+((c>>5)&3)])+' impactos'
 if k=='Ayako':return str(cpu[0x37e4+((st-1)//8)])+' impactos'
 return ''
def export():
 rows=[];sums=[];lst=list(scripted())
 for st,pos,sec,seq,c,b,typ in lst:
  rows.append([st,f'{pos:04X}',sec,seq,f'{c:02X}','' if b==None else f'{b:02X}',typ,detail(c,b,typ,st)])
 for i in range(1,33):
  v=[r for r in rows if r[0]==i]
  stats=Counter(r[6] for r in v)
  sums.append([i,*(stats[k] for k in ('Medio','Grande','Ayako')),max(int(r[7]) for r in v if r[6]=='Limite_tiros'),' / '.join(r[5]+' '+r[7] for r in v if r[6]=='Esquadrilha')])
 tab(base/'roteiro.csv','fase PC_banco1 setor ordem comando parametro categoria valor_normal',rows)
 tab(base/'previstos.csv','fase medios grandes ayako limite_tiros_max formacoes_base',sums)
 tab(base/'premios_grandes.csv','EC07 pontos',[ (i,100*int(cpu[0x7e8e+4*i])*10+100*int(cpu[0x7e8f+4*i])) for i in range(15)])
if __name__=='__main__':export()
