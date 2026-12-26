"""Mapa offline de paletas da campanha de 1P D08. Sem iniciar MAME."""
from pathlib import Path
from collections import Counter
from PIL import Image
import csv,ctypes as ct,json,os,shutil,struct,subprocess,sys,tempfile,zipfile,zlib
import xml.etree.ElementTree as ET
BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/'captures/dificuldades_01'
OUT=ROOT/'paletas_fases'
GAMES={'1943h10000':'1943','1943h11111':'1943kai'}
NAMES=['TONE','KAGA','AYAKO I','FUSO','AKAGI','DAIHIRYU I','ISE','HIRYU','AYAKO II','MUTSU','DAIHIRYU II','YAMASHIRO','SORYU','AYAKO III','NAGATO','YAMATO','FINAL']
def dump(file,rows):
    with file.open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)

def stream(file,size):
    z=zlib.decompressobj()
    buf=b''
    with file.open('rb') as f:
        while chunk:=f.read(16384):
            buf+=z.decompress(chunk)
            n=len(buf)//size*size
            for pos in range(0,n,size):
                yield buf[pos:pos+size]
            buf=buf[n:]
    assert not buf and z.eof and not z.unused_data

def setup(lib,rom,assets):
    parts={k:bytearray() for k in ('gfx1','gfx2','gfx4','tilerom','proms','gfx3')}
    with zipfile.ZipFile(BASE/'roms'/(rom+'.zip')) as archive:
        for node in ET.parse(ROOT/(rom+'_driver.xml')).iter('rom'):
            key=node.get('region')
            if key not in parts:continue
            data=archive.read(node.get('name'))
            assert int(node.get('crc'),16)==zlib.crc32(data)
            start=int(node.get('offset'),16)
            target=parts[key]
            if len(target)<start+len(data):
                target.extend(bytes(start+len(data)-len(target)))
            target[start:start+len(data)]=data
    assert [len(v) for v in parts.values()][:4]==[32768,262144,262144,65536]
    pr=parts['proms']
    assert len(pr)>=2560 and len(parts['gfx3'])==65536
    lib.prepare(*(bytes(v) for v in parts.values()))
    def rgb(i):
        return tuple(sum(w for j,w in enumerate((14,31,67,143)) if pr[i+k]&(1<<j)) for k in (0,256,512))
    # Exportação direta da LUT em ordem física, usando o índice indireto como byte.
    master=[rgb(i) for i in range(64)]
    data=bytes(v for triplet in master for v in triplet)
    (OUT/(GAMES[rom]+'-BG.rgb')).write_bytes(data)
    for plane,offset in [('UPPER',0x400),('LOWER',0x600)]:
        lut=bytes((pr[offset+i]&15)+16*(pr[offset+256+i]&3) for i in range(256))
        (OUT/(GAMES[rom]+'-'+plane+'.lut')).write_bytes(lut)
        pic=Image.frombytes('P',(16,16),lut)
        pic.putpalette(data)
        target=OUT/(GAMES[rom]+'-'+plane+'-Palette.gif')
        pic.save(target,optimize=False)
        check=Image.open(target)
        assert check.tobytes()==lut and check.getpalette()[:192]==list(data)
    gif=Image.open(assets/(GAMES[rom]+'-Palette.gif')).convert('RGB')
    assert gif.size==(16,16)
    rows=[]
    for kind,offset,lines,width in [('OBJ',0x800,16,16),('UPPER',0x400,16,16),('LOWER',0x600,16,16),('CHAR',0x300,32,4)]:
        for pal in range(lines):
            for pen in range(width):
                k=offset+pal*width+pen
                ind=pr[k]&15
                if kind=='CHAR':ind+=64
                elif kind=='OBJ':ind+=128+16*(pr[k+256]&7)
                else:ind+=16*(pr[k+256]&3)
                col=rgb(ind)
                if kind=='OBJ':
                    assert gif.getpixel((pen,pal))==col,(pal,pen)
                rows.append(dict(plano=kind,linha=pal,cor=pen,rgb='#%02X%02X%02X'%col,
                     indice=ind,transparente=int((kind in ('OBJ','CHAR') and pen==0) or (kind=='UPPER' and ind==15)),
                     sob_upper=int(kind=='OBJ' and pen!=0 and bool(pr[k+256]&8))))
    dump(OUT/(rom+'_cores.csv'),rows)

def analyze(lib,rom):
    path=ROOT/'campaign'/rom/'D08/P1'
    meta=json.loads((path/'analise.json').read_text(encoding='utf-8-sig'))
    assert meta['complete'] and meta['stream_integrity'] and meta['metadata']['frameskip']==0
    first,last=meta['stages'][0]['frame'],meta['stages'][17]['frame']
    dma=stream(path/'dma.zlib',4102)
    ptr=lambda x:struct.unpack_from('<I',x)[0] if x else 10**9
    nxt=next(dma,None)
    buf=bytes(4102)
    masks=(ct.c_uint32*6)()
    bg=(ct.c_uint16*32)()
    tiles=bytearray()
    count=0
    stats={}
    lines=bytearray()
    bounds=[]
    old=None
    all_codes=[]
    for f,r in enumerate(stream(path/'ram.zlib',10251),1):
        assert ptr(r)==f
        while ptr(nxt)<f:
            buf=nxt
            count+=1
            nxt=next(dma,None)
        if f<first or f>=last:continue
        s=r[2059+0x450]+1
        state=r[2059+0x1208]
        assert s<=17 and not buf[5]&64
        key=s,state
        if old!=key:
            bounds.append(dict(fase=s,alvo=NAMES[s-1],quadro=f,estado=f'{state:02X}'))
            old=key
        if key not in stats:stats[key]=(ct.c_uint32*32784)()
        lib.frame(r[4:2059],buf[6:],buf[4],buf[5],masks,stats[key],bg)
        assert not masks[5],(rom,f)
        lines.extend(struct.pack('<IBBHHHHI',f,s,state,*masks[:5]))
        tiles.extend(bytes(bg))
    while nxt:
        count+=1
        nxt=next(dma,None)
    assert count==meta['dma_records'] and f==meta['frames'] and len(lines)==18*(last-first)
    for (s,state),data in stats.items():
        for pos,n in enumerate(data[:32768]):
            if n:
                all_codes.append(dict(fase=s,estado=f'{state:02X}',linha=pos//2048,codigo=f'{pos%2048:03X}',celulas=n,cores_linha=f'{data[32768+pos//2048]:04X}'))
    dump(OUT/(rom+'_estados.csv'),bounds)
    dump(OUT/(rom+'_codigos.csv'),all_codes)
    (OUT/(rom+'_quadros.zlib')).write_bytes(zlib.compress(lines,1))
    (OUT/(rom+'_bg.zlib')).write_bytes(zlib.compress(tiles,1))
    print(rom,f,count,len(bounds),len(lines)//18,flush=True)

if __name__=='__main__':
    if os.environ.get('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('Usar tarefa_limitada.py')
    OUT.mkdir(exist_ok=True)
    assets=Path(sys.argv[1]) if len(sys.argv)>1 else Path.home()/'Downloads/Pygame/Kai1943_4/assets'
    cc=shutil.which('gcc') or r'E:\msys64\ucrt64\bin\gcc.exe'
    with tempfile.TemporaryDirectory() as folder:
        dest=Path(folder)/'paletas.dll'
        subprocess.run([cc,'-O3','-shared','-static-libgcc',str(Path(__file__).with_suffix('.c')),'-o',str(dest)],check=True,
                       env=dict(os.environ,PATH=str(Path(cc).parent)+os.pathsep+os.environ['PATH']))
        lib=ct.CDLL(str(dest))
        try:
            lib.prepare.argtypes=[ct.c_char_p]*6
            lib.frame.argtypes=[ct.c_char_p,ct.c_char_p,ct.c_int,ct.c_int,ct.c_void_p,ct.c_void_p,ct.c_void_p]
            lib.frame.restype=lib.prepare.restype=None
            for rom in GAMES:
                print('Lendo',rom,flush=True)
                setup(lib,rom,assets)
                analyze(lib,rom)
        finally:
            import _ctypes
            _ctypes.FreeLibrary(lib._handle)
