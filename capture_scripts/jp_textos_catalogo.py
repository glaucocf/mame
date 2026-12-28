"""Organiza a evidência de texto das campanhas em japonês sem mudar as ROMs."""
from jp_textos_sonda import *
import csv,json,shutil,html
jp='利根 加賀 亜也虎 扶桑 赤城 大飛龍 伊勢 飛龍 亜也虎 陸奥 大飛龍 山城 蒼龍 亜也虎 長門 大和'.split()
aliases='リカク カク アヤコ カクシ キョシュウ ガンリョウ チョウコウ ロシュク アヤコII カユウ ブンシュウ チョウジン リジュ アヤコIII リョフ トウタク'.split()
named='TONE KAGA AYAKO-I FUSO AKAGI DAIHIRYU-I ISE HIRYU AYAKO-II MUTSU DAIHIRYU-II YAMASHIRO SORYU AYAKO-III NAGATO YAMATO'.split()
pce=['キョシュウ','アヤコ','ガンリョウ','チョウコウ','アヤコⅢ','リョフ','トウタク','水上要塞','アヤコ改','戦闘列車','トウタク改']
xref=[5,3,6,7,14,15,16]
digits={x:str(i) for i,x in enumerate([0x680,0x603,0x606,0x609,0x60c,0x630,0x633,0x636,0x639,0x63c])}
digits[0x600]=''
def save(name,header,rows):
    with (D/(name+'.csv')).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def saved(pic,name):
    dst=D/'png'/name
    dst.parent.mkdir(exist_ok=True,parents=True)
    if not dst.exists() or dst.read_bytes()!=pic.read_bytes():shutil.copyfile(pic,dst)
    return dst.relative_to(D).as_posix()
def arcade():
    index=[];tiles=[]; patterns=Counter()
    seen=set();stamps={}
    for j in range(17):
        tag='1943' if not j else f'kai{j:02}'
        rom='1943h00000' if not j else '1943h01111'
        path=J if not j else K/('jp_kai_dip_f00' if j==1 else f'jp_kai_ok_f{j-1:02}')
        data=json.loads((D/f'{tag}.json').read_text())
        for start,p,n,digest,cols,span in data:
            if not digest or span<40:continue
            buf=(D/'vram'/f'{digest}.bin').read_bytes()
            cells=[(t//32-2,31-t%32,buf[t]+((buf[t+1024]&224)<<3),buf[t+1024]&31,t) for t in range(64,960) if buf[t+1024]&224]
            assert len(cells)==n
            rows={y:[k for x,yy,k,pal,t in cells if yy==y] for y in range(32)}
            category={129:'alvo',171:'mergulho',165:'sucesso',198:'repetir',135:'falha',204:'titulo',234:'titulo'}.get(n)
            if not category:
                print('Rever',tag,start,n,cols)
                continue
            if category=='titulo' and (rom,'titulo') in seen:continue
            seen.add((rom,category))
            percent=''
            phase=0 if category=='titulo' else p
            if category in ('alvo','sucesso'):
                assert len(rows[12])==12
                assert stamps.setdefault(p,rows[12])==rows[12],(tag,p,rows[12])
            if category in ('sucesso','repetir','falha'):
                line=rows[21 if category=='sucesso' else 12]
                percent=''.join(digits[k] for k in line[9:-3:3])+'%'
            if category=='sucesso':
                status='撃沈' if rows[17][-1]==0x585 else '撃墜'
                assert (status=='撃墜')==(p in (3,6,9,11,14))
                lines=['作戦成功',jp[p-1],status,'破壊率 '+percent]
            elif category=='alvo':lines=['攻撃目標',jp[p-1],'健闘ヲ祈ル']
            elif category=='mergulho':lines=['ワレ敵艦隊','発見セリ','コレヨリ','攻撃ニウツル']
            elif category=='titulo':lines=['1943改' if j else '1943','ミッドウェイ海戦']
            else:lines=['残念　作戦失敗！','破壊率 '+percent]+(['再度攻撃セヨ！'] if category=='repetir' else [])
            step=120 if j else 4
            f=round((start+span/2)/step)*step
            pic=path/f'f{f:07}.png'
            assert start<=f<start+span and pic.exists(),(path,f)
            link=saved(pic,f'{rom}/{phase:02}_{category}_{f:07}.png')
            index.append([rom,phase,category,' / '.join(lines),percent,start,start+span-1,f,link,str(pic.relative_to(BASE)),digest])
            for x,y,k,pal,t in cells:tiles.append([rom,phase,category,f,x,y,f'{k:03X}',f'{pal:02X}',f'{0xd000+t:04X}',f'{0xd400+t:04X}'])
            patterns[rom,category]+=1
    print(patterns)
    assert len(stamps)==16
    for r in ['1943h00000','1943h01111']:
        assert {v[1] for v in index if v[0]==r and v[2]=='alvo'}==set(range(1,17))
    save('arcade','rom fase tela texto taxa início_estável fim_estável quadro PNG fonte VRAM',index)
    save('arcade_tiles','rom fase tela quadro x8 y8 código paleta VRAM atributo',tiles)
    save('nomes','fase_arcade alvo japonês alternativo_pesquisa fase_PCE nome_PCE',[[i,named[i-1],jp[i-1],aliases[i-1],xref.index(i)+1 if i in xref else '',pce[xref.index(i)] if i in xref else ''] for i in range(1,17)])
    return index
if __name__=='__main__':
    guard()
    arcade()

