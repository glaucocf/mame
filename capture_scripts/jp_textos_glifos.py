from jp_textos_catalogo import *
from collections import defaultdict
from hashlib import sha256
from html.parser import HTMLParser
guard()
def read(fn):
    with (D/(fn+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def glyphs():
    entries={}
    tables=defaultdict(list)
    for r in read('arcade_tiles'):
        tables[r['rom'],r['fase'],r['tela'],r['quadro']].append((int(r['x8']),int(r['y8']),r['código'],r['paleta']))
    for row in read('arcade'):
        rom,i,t,f=[row[k] for k in ['rom','fase','tela','quadro']]
        if t=='titulo':continue
        cells=tables[rom,i,t,f]
        for y,text in zip([6,11,16,21] if t=='mergulho' else [7,12,17,21],row['texto'].split(' / ')):
            purpose='alvo' if y==12 and t in ('alvo','sucesso') else 'branco'
            wh=4 if purpose=='alvo' else 3
            if wh==4 and len(text)==2:text=text[0]+'　'+text[1]
            if text.startswith('破壊率'):text=text[:3]+text[4:-1].rjust(3,'　')+'%'
            start=min(x for x,cy,_,_ in cells if cy==y)
            assert len([x for x,cy,_,_ in cells if cy==y])==len(text)*wh,(rom,i,t,text,y)
            for j,char in enumerate(text):
                if char=='　':continue
                tile=[]
                for sy in range(y,y+wh):
                    rowdata=sorted((cy,x,k,p) for x,cy,k,p in cells if cy==sy)
                    tile.extend(rowdata[j*wh:j*wh+wh])
                assert len(tile)==wh*wh,(rom,i,t,y,text,char,tile)
                codes=' '.join(k for _,_,k,p in tile)
                palettes=','.join(sorted(set(p for _,_,k,p in tile)))
                k=(rom,purpose,char,codes,palettes)
                entries.setdefault(k,[rom,purpose,char,f'{wh}x{wh}',codes,palettes,i,t,f,row['VRAM'],row['PNG']])
    save('glifos_arcade','rom uso glifo grade sequência_tiles paletas fase tela quadro VRAM PNG',entries.values())
    print('Arcade',len(entries))
    groups=defaultdict(list);entries={}
    for row in read('pce_sat'):groups[row['fonte'],row['linha']].append(row)
    for (stem,txt),objects in groups.items():
        chars=txt.replace(' ','')
        assert len(objects)==len(chars),(stem,txt,len(objects))
        for c,r in zip(chars,sorted(objects,key=lambda o:int(o['X_SAT']))):
            purpose='alvo' if r['atributo']=='1180' else 'branco'
            k=(purpose,c,r['padrão'],r['assinatura'])
            entries.setdefault(k,[purpose,c,r['padrão'],r['atributo'],r['VRAM_byte'],r['assinatura'],r['índice'],r['tela'],txt,stem])
    save('glifos_pce','uso glifo padrão atributo VRAM_byte assinatura índice tela linha fonte',entries.values())
    print('PCE',len(entries))
class Check(HTMLParser):
    def __init__(self):
        super().__init__();self.images=set()
    def handle_starttag(self,tag,attrs):
        for k,v in attrs:
            if k not in ['src','href'] or v.startswith('#'):continue
            if k=='src':self.images.add(v)
            assert (D/v).is_file(),v
def check():
    c=Check();c.feed((D/'index.html').read_text(encoding='utf8'))
    for k,n in [('arcade',139),('pce',52)]:
        data=read(k)
        assert len(data)==n
        for row in data:
            assert row['PNG'] in c.images
            assert (D/row['PNG']).read_bytes()==(BASE/row['fonte']).read_bytes()
    assert len(c.images)==191,len(c.images)
    print('PNG',len(c.images))
    for rom in ['1943h00000','1943h01111']:
        covered=set();rest=set()
        for fn in ([D/'1943.json'] if rom=='1943h00000' else D.glob('kai*.json')):
            for s,p,n,d,cols,span in json.loads(fn.read_text()):
                if not d:continue
                buf=(D/'vram'/f'{d}.bin').read_bytes()
                target=covered if span>=40 else rest
                target.update(buf[t]+((buf[1024+t]&224)<<3) for t in range(64,960) if buf[t+1024]&224)
        print(rom,'códigos dos estados breves fora das telas estáveis',len(rest-covered),[hex(i) for i in sorted(rest-covered)[:30]])
if __name__=='__main__':
    glyphs()
    if (D/'LEIA.md').exists():check()

