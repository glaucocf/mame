from jp_textos_sonda import *
import json,hashlib
from itertools import groupby
def scan(path,tag):
    sel=bytes(i&224 for i in range(256))
    last=old=None
    out=[]
    seen=set()
    for i,raw in enumerate(stream(path/'ram.zlib',10251),1):
        assert int.from_bytes(raw[:4],'little')==i
        r=raw[4:2052]
        # area útil sem o HUD. Isolar caracteres japoneses e outros bancos altos.
        at=r[1088:1984].translate(sel)
        screen=r[64:960]+at
        if screen==last:continue
        last=screen
        if not at.strip(b'\0'):
            if out and out[-1][3]:out.append([i,0,0,'',[]])
            continue
        pts=[(31-t%32,t//32-2,r[t]+((a&224)<<3),r[1024+t]&31) for t,a in enumerate(at,64) if a]
        code=tuple((y,x,k) for y,x,k,p in pts)
        if out and out[-1][3] and code==old:continue
        old=code
        digest=hashlib.sha1(r).hexdigest()[:15]
        (D/'vram'/f'{digest}.bin').write_bytes(r)
        top=[f'{y}.'+','.join(f'{k:03X}' for yy,x,k,p in pts if y==yy) for y in sorted(set(p[0] for p in pts)) if y in (7,12,17,21)]
        out.append([i,raw[2059+0x450]+1,len(pts),digest,top])
        seen.update(k for y,x,k in code)
    for a,b in zip(out,out[1:]+[[i+1]]):a.append(b[0]-a[0])
    summary=[(s,p,n,l,','.join(v.split('.')[1][:3] for v in cols)) for s,p,n,d,cols,l in out if n and l>=48]
    print(tag,i,len(out),len(seen),len(summary),summary[:7],flush=True)
    (D/(tag+'.json')).write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':
    guard()
    (D/'vram').mkdir(exist_ok=True,parents=True)
    for tag,p in [('1943',J)]+[(f'kai{j+1:02}',K/(f'jp_kai_ok_f{j:02}' if j else 'jp_kai_dip_f00')) for j in range(16)]:
        if not (D/(tag+'.json')).exists():scan(p,tag)

