from jp_textos_catalogo import *
from jp_textos_pce import ROM,state,field
lab=D/'laboratorio'
def entries(sat):
    for j,(y,x,k,a) in enumerate(struct.iter_unpack('<4H',sat)):
        if y and x and y<310 and x<300:yield j,y,x,k,a
def probe():
    for tag in ['alvo_01','selecao_11','falha_02','mergulho']:
        sat=(lab/(tag+'.SAT')).read_bytes()
        vr=(lab/(tag+'.VRAM')).read_bytes()
        blob=ROM.read_bytes()
        print(tag,' '.join(f'{y},{x}:{k:03x}/{a:04x}' for j,y,x,k,a in entries(sat)))
        for j,y,x,k,a in entries(sat):
            if j==0:print(k,hex(blob.find(vr[k*64:k*64+128])))
    for i in range(1,13):
        c=Counter()
        for n,r in enumerate(stream(P/f'fase_{i:02}/coleta_01/quadros.zlib',9732),1):
            if n%10:continue
            sat=r[8196:8708]
            if n==700 and i!=12:assert sat==(lab/f'alvo_{i:02}.SAT').read_bytes(),i
            if n<1000:continue
            big=[(k,a) for _,y,x,k,a in entries(sat) if a in (0x1181,0x1180)]
            if len(big)>=3:c.update([(n//1000,tuple(k for k,a in big[:3]))])
        print(i,c.most_common(6))
if __name__=='__main__':
    guard();probe()

