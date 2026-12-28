from jp_textos_sat import *
guard()
report=[]
for i in range(1,13):
    patterns=Counter();first={};last={}
    for n,r in enumerate(stream(P/f'fase_{i:02}/coleta_01/quadros.zlib',9732),1):
        s=r[8196:8708]
        if not (s.count(b'\x8f\x00')>=3 or s.count(b'\x81\x11')>=3):continue
        small=[];big=[]
        for j,y,x,k,a in entries(s):
            if a==0x8f and k>=0x380:small.append((y,x,k))
            if a==0x1181 and k<0x200 and y in (100,115,116,117,180,244,260,196):big.append((y,x,k))
        for family,m in (('pequeno',small),('grande',big)):
            if len(m)<3:continue
            key=(family,' '.join(f'{y},{x},{k:03X}' for y,x,k in sorted(m)))
            first.setdefault(key,n);last[key]=n
            patterns[key]+=1
    for k,v in patterns.items():
        if v>3:report.append([i,*k,first[k],last[k],v])
    print(i,[(k[0],first[k],last[k],v,len(k[1].split())) for k,v in patterns.items() if v>16])
save('pce_janelas','fase tamanho objetos_y_x_padrao primeiro último quadros',report)

