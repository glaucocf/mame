"""Compare existing YAMATO / TOTAKU material, without emulation or new tests."""
from pathlib import Path
import argparse, csv, json, struct, sys, zlib
import os, zipfile
os.environ['OPENBLAS_NUM_THREADS']='1'
from PIL import Image, ImageDraw, ImageFont
from pce_inventario_final import BASE, DEST, SOURCE, section

OUT = DEST/'comparacao_yamato_totakus'
ROM = '1943h10111'
CAP = BASE/'captures'/ROM/'catalogacao_01'

def prepare():
    OUT.mkdir(parents=True, exist_ok=True)
    data=json.loads((BASE/'captures/mesa_percentual_01/dados.json').read_text())
    ship=next(d for d in data if d['rom']==ROM)['stages'][15]
    targets={p['frame']+n for p in ship['parts'] for n in (0,12,40)}
    targets.update(range(205960,206941,20))
    decoder=zlib.decompressobj(); pending=b''; found=[]; done=False
    with (CAP/'ram.zlib').open('rb') as stream:
        while chunk:=stream.read(65536):
            pending+=decoder.decompress(chunk)
            end=len(pending)//10251*10251
            for at in range(0,end,10251):
                frame=struct.unpack_from('<I',pending,at)[0]
                if frame in targets:
                    record=pending[at:at+10251]
                    (OUT/f'arcade_f{frame}.bin').write_bytes(record)
                    d=record[4:2059]; ram=record[2059:]
                    actors=[]
                    for offset in range(0x15c0,8192,32):
                        b=ram[offset:offset+32]
                        if b[8] and 1<=b[15]<=31 and int.from_bytes(b[28:30],'little') in (0x5ae3,0x5f39):
                            actors.append(dict(index=b[15],address=f'{0xe000+offset:04X}',
                                code=f'{b[0]+((b[1]&224)<<3):03X}',sx=b[3]-((b[1]&16)<<4),
                                sy=b[2],bytes=b.hex()))
                    found.append(dict(frame=frame,scroll=int.from_bytes(d[0x800:0x802],'little'),
                                      scrolly=d[0x802],actors=actors))
                if frame>max(targets):done=True;break
            if done:break
            pending=pending[end:]
    (OUT/'arcade_amostras.json').write_text(json.dumps(dict(rom=ROM,parts=ship['parts'],samples=found),indent=2))
    print('Existing trace samples:',len(found),flush=True)
    for p in ship['parts']:
        row=next(s for s in found if s['frame']==p['frame']+12)
        actor=next((a for a in row['actors'] if a['index']==p['index']),None)
        if actor:print(p['index'],p['code'],row['scroll'],actor['sx'],actor['sy'],
                       (row['scroll']+actor['sx'])%65536,flush=True)

def arcade():
    sys.path.insert(0,str(BASE/'capture_scripts'))
    from analisa_paletas_bg import member, decode_tiles
    import numpy as np
    data=json.loads((OUT/'arcade_amostras.json').read_text())
    points=[]
    for part in data['parts']:
        choices=[(s,a) for s in data['samples'] for a in s['actors']
                 if a['index']==part['index'] and s['frame']>=part['frame']+20 and 20<a['sx']<210]
        if not choices:raise ValueError(f'No visible reference: {part}')
        sample,a=min(choices,key=lambda sa:abs(sa[1]['sx']-120))
        world=sample['scroll']+a['sx']
        lateral=(sample['scrolly']+a['sy'])&255
        points.append(dict(**part,source_frame=sample['frame'],world=world,lateral=lateral,
                           sample_actor=a))
    (OUT/'arcade_posicoes.json').write_text(json.dumps(points,indent=2))
    for p in points:print(p['index'],p['code'],p['world'],p['lateral'],p['source_frame'],flush=True)
    with zipfile.ZipFile(BASE/'roms'/f'{ROM}.zip') as z:
        prom=b''.join(member(z,n) for n in ('1.12a','2.13a','3.14a','5.7f','10.7l','9.6l','12.12m','11.12l','8.8c','7.7c','4.12c','6.4b'))
        colors=np.array([[sum(w*((prom[c*256+i]>>b)&1) for b,w in enumerate((14,31,67,143))) for c in range(3)] for i in range(256)],dtype=np.uint8)
        tiles=decode_tiles(b''.join(member(z,f'{n}.{loc}') for n,loc in zip(range(15,23),('10f','11f','12f','14f','10j','11j','12j','14j'))))
        tilemap=member(z,'14.5f')
        rawsprites=b''.join(member(z,n) for n in ('06.10a','07.11a','08.12a','09.14a','10.10c','11.11c','12.12c','13.14c'))
    # Tilemap scan is column-major before ROT270. Only the ship's map interval.
    start,end=31968,32512
    physical=np.full((256,end-start),15,dtype=np.uint8)
    for cx in range(start//32,end//32):
        for cy in range(8):
            at=(cx*8+cy)*2;code=tilemap[at];attr=tilemap[at+1]
            code|=(attr&1)<<8;pal=(attr>>2)&15
            pix=tiles[code]
            if attr&128:pix=pix[::-1,:]
            if attr&64:pix=pix[:,::-1]
            lut=np.array([((prom[0x500+pal*16+i]&3)<<4)|(prom[0x400+pal*16+i]&15) for i in range(16)],dtype=np.uint8)
            physical[cy*32:(cy+1)*32,(cx*32-start):(cx*32-start+32)]=lut[pix]
    bg=colors[physical].copy();bg[physical==15]=(0,22,54)
    surface=Image.fromarray(bg,'RGB').convert('RGBA')
    sprite_cache={}
    def sprite(code,pal):
        key=code,pal
        if key in sprite_cache:return sprite_cache[key]
        values=[]
        for y in range(16):
            for x in range(16):
                base=code*512+y*16+(x//8)*256+(x%8//4)*8+x%4
                index=0
                for plane,offset in enumerate((len(rawsprites)*4+4,len(rawsprites)*4,4,0)):
                    bit=base+offset
                    index|=((rawsprites[bit//8]>>(7-bit%8))&1)<<(3-plane)
                indirect=((prom[0x900+pal*16+index]&7)<<4)|(prom[0x800+pal*16+index]&15)|128
                values.append((*map(int,colors[indirect]),255 if index else 0))
        image=Image.new('RGBA',(16,16));image.putdata(values)
        sprite_cache[key]=image
        return image
    for p in points:
        rec=(OUT/f'arcade_f{p["source_frame"]}.bin').read_bytes();ram=rec[2059:]
        parent=int(p['address'],16)-0xe000
        count=1 if p['ref']=='5AE3' else 4
        for i in range(count):
            b=ram[parent+i*32:parent+(i+1)*32]
            code=b[0]+((b[1]&224)<<3);pal=b[1]&15
            x=b[3]-((b[1]&16)<<4)+next(s['scroll'] for s in data['samples'] if s['frame']==p['source_frame'])-start
            y=(b[2]+next(s['scrolly'] for s in data['samples'] if s['frame']==p['source_frame']))&255
            surface.alpha_composite(sprite(code,pal),(x,y))
    result=surface.transpose(Image.Transpose.ROTATE_90).crop((48,0,224,end-start))
    result.save(OUT/'yamato_reconstruida.png')
    print('Arcade reconstructed:',result.size,flush=True)

def inspect():
    data=json.loads((OUT/'arcade_amostras.json').read_text())
    for idx in (5,6,13,29,30,31):
        p=next(p for p in json.loads((OUT/'arcade_posicoes.json').read_text()) if p['index']==idx)
        ram=(OUT/f'arcade_f{p["source_frame"]}.bin').read_bytes()[2059:]
        at=int(p['address'],16)-0xe000
        print('ARCADE',idx,[(f'{0xe000+o:04X}',ram[o:o+32].hex()) for o in range(at,at+128,32)])
    from pce_navios_relacoes import ship_parts
    for stage in (7,12):
        for frame in (9000,10500,12000,18000) if stage==7 else (4500,5100,6000,7500):
            p=SOURCE/f'fase_{stage:02d}/coleta_01/f{frame:06d}.state'
            state=p.read_bytes();ram=section(state,'BaseRAM')
            parts=ship_parts(state)
            anchors=[i for i in parts if i['family']=='estrutura_central']
            print('PCE',stage,frame,'BYR',section(state,'BYR').hex(),'BXR',section(state,'BXR').hex(),
                  'center',[(i['x'],i['y']) for i in anchors], 'reg',ram[0x80:0xa0].hex())

def pce_hulls():
    from pce_catalogo import bg_pixels,rgb
    from pce_metasprites import actor
    from pce_comparacao_totaku import tile_keys,match
    catalog=json.loads((DEST/'navios_lab/relacoes/partes.json').read_text())
    reference=(SOURCE/'fase_07/coleta_01/f012000.state').read_bytes()
    refkeys=tile_keys(reference,range(11,22),'indices')
    candidates=[]
    for path in sorted((SOURCE/'fase_12/coleta_01').glob('f*.state')):
        frame=int(path.stem[1:])
        if frame<3000:continue
        state=path.read_bytes()
        m=match(refkeys,tile_keys(state,range(11,22),'indices'))
        candidates.append((m['equal_tiles'],path,m))
    best=max(candidates,key=lambda v:v[0])
    print('KAI full-hull source',best[1].name,best[2],flush=True)
    (OUT/'pce_casco_fontes.json').write_text(json.dumps(dict(
        normal='fase_07/coleta_01/f012000.state',kai=str(best[1].relative_to(BASE)),
        planar_comparison=best[2],anchor_normal=408,
        anchor_kai=(408+best[2]['cyclic_row_shift']*8)%512),indent=2))
    for stage in (7,12):
        choice=catalog['selected'][str(stage)]
        partsstate=Path(choice['path']).read_bytes()
        state=reference if stage==7 else best[1].read_bytes()
        # Native object Y + BYR = 408 / 24. The older two-ship plate used
        # a six-pixel visual estimate (414 / 30); retain measured registration.
        anchor=408 if stage==7 else (408+best[2]['cyclic_row_shift']*8)%512
        vram=section(state,'VRAM');colors=struct.unpack('<512H',section(state,'color_table'))
        bat=struct.unpack('<4096H',vram[:8192]);cache={}
        stern=(SOURCE/'fase_12/coleta_01/f006000.state').read_bytes() if stage==12 else state
        sternv=section(stern,'VRAM');sternc=struct.unpack('<512H',section(stern,'color_table'))
        sternbat=struct.unpack('<4096H',sternv[:8192])
        # Same canonical anchor as the existing plate, extended into the bow.
        image=Image.new('RGBA',(176,544))
        for y in range(544):
            use_stern=stage==12 and y>=480
            vv,cc,bb=(sternv,sternc,sternbat) if use_stern else (vram,colors,bat)
            by=((24 if use_stern else anchor)-300+y)&511
            for x in range(176):
                bx=40+x;e=bb[(by//8)*64+bx//8];number=e&4095;key=use_stern,number
                if key not in cache:cache[key]=bg_pixels(vv[(number*32)&65535:((number*32)&65535)+32])
                index=cache[key][by%8*8+bx%8];color=cc[(e>>12)*16+index] if index else cc[0]
                image.putpixel((x,y),(*rgb(color),255))
        # Exclude the preceding/following repeated ship in the cyclic BAT.
        water=image.getpixel((0,200))
        ImageDraw.Draw(image).rectangle((0,0,176,15),fill=water)
        ImageDraw.Draw(image).rectangle((0,524,176,544),fill=water)
        for p in choice['parts']:
            if p['family']=='estrutura_central':continue
            sprite,_,meta=actor(partsstate,p['slot'])
            image.alpha_composite(sprite,(88+p['dx']+meta['bounds'][0],300+p['dy']+meta['bounds'][1]))
        image.save(OUT/f'pce_{stage:02d}_reconstruida.png')
        print('PCE rendered',stage,flush=True)
    # Larger working preview, all content at the same integer pixel scale.
    images=[Image.open(OUT/n) for n in ('yamato_reconstruida.png','pce_07_reconstruida.png','pce_12_reconstruida.png')]
    page=Image.new('RGB',(1104,1264),'#202630')
    for i,image in enumerate(images):
        page.paste(image.resize((image.width*2,image.height*2),Image.Resampling.NEAREST),(8+i*368,32))
    page.save(OUT/'previa.png')

def plate():
    from pce_metasprites import actor
    catalog=json.loads((DEST/'navios_lab/relacoes/partes.json').read_text())
    arc=json.loads((OUT/'arcade_posicoes.json').read_text())
    extra=sorted((p for p in catalog['matches'] if p['kai'] and not p['totaku']),key=lambda p:(p['dy'],p['dx']))
    names=('yamato_reconstruida.png','pce_07_reconstruida.png','pce_12_reconstruida.png')
    font=lambda n:ImageFont.truetype('C:/Windows/Fonts/arial.ttf',n)
    title,small,number=font(25),font(18),font(16)
    page=Image.new('RGB',(1176,1550),'#19232e');draw=ImageDraw.Draw(page)
    draw.text((24,18),'YAMATO / TOTAKU / TOTAKU KAI — posições de armamento',font=title,fill='white')
    draw.text((24,53),'Reconstrução do material existente • pixels ampliados 2× • nenhuma nova execução dos jogos',font=small,fill='#b5c3d2')
    titles=('YAMATO · ARCADE KAI','TOTAKU · PCE','TOTAKU KAI · PCE')
    counts=('31 armamentos cadastrados','16 armamentos + 1 alvo central','27 armamentos + 1 alvo central')
    for col,name in enumerate(names):
        x=col*392+20
        draw.text((x,91),titles[col],font=title,fill='white')
        draw.text((x,124),counts[col],font=small,fill='#b5c3d2')
        image=Image.open(OUT/name).convert('RGB')
        # Suppress blue sea only; retain ship, armament and black hull shadow.
        image.putdata([(3,17,34) if b>r and b>g else (r,g,b) for r,g,b in image.getdata()])
        page.paste(image.resize((352,1088),Image.Resampling.NEAREST),(x,160))
    clean=page.copy()
    draw.text((24,1290),'Casco e armamentos provêm de momentos diferentes das coletas antigas.',font=small,fill='#b5c3d2')
    draw.text((24,1320),'Arte Kai do arcade: 1943h10111. Orientações dos canhões preservam os estados escolhidos.',font=small,fill='#b5c3d2')
    page.save(OUT/'tres_navios_limpos.png')
    marked=clean;draw=ImageDraw.Draw(marked)
    red,yellow,cyan='#ff727c','#ffda55','#61e4f2'
    positions=[]
    def mark(col,cx,cy,label,color,side=1,empty=False):
        px=col*392+20+cx*2;py=160+cy*2
        draw.ellipse((px-13,py-13,px+13,py+13),outline=color,width=3)
        lx=px+side*24;ly=py-10
        draw.line((px+side*13,py,lx,py),fill=color,width=2)
        box=draw.textbbox((lx,ly),label,font=number)
        draw.rectangle((box[0]-2,box[1]-2,box[2]+2,box[3]+2),fill='#19232e')
        draw.text((lx,ly),label,font=number,fill=color)
        if empty:draw.line((px-7,py-7,px+7,py+7),fill=color,width=2)
        positions.append(dict(column=col,label=label,x=cx,y=cy,empty=empty))
    for p in arc:
        if p['index']<=4:
            mark(0,p['lateral']+8-48,32512-p['world']-8,'F'+str(p['index']),red,1 if p['lateral']>140 else -1)
        if p['index']==29:
            mark(0,p['lateral']+16-48,32512-p['world'],'1',yellow,1)
    pcepos={}
    for stage in (7,12):
        state=Path(catalog['selected'][str(stage)]['path']).read_bytes()
        for p in catalog['selected'][str(stage)]['parts']:
            if p['family']=='estrutura_central':continue
            _,_,meta=actor(state,p['slot']);x0,y0,x1,y1=meta['bounds']
            pcepos[stage,p['family'],p['dx'],p['dy']]=(88+p['dx']+(x0+x1)/2,300+p['dy']+(y0+y1)/2)
    for n,p in enumerate(extra,1):
        cx,cy=pcepos[12,p['family'],p['dx'],p['dy']]
        # Inner batteries label toward the bridge; outer batteries outward.
        side=(-1 if p['dx']<0 else 1) if abs(p['dx'])>=32 else (1 if p['dx']<=0 else -1)
        for col in (1,2):mark(col,cx,cy,str(n),yellow,side,empty=col==1)
    for stage,col in ((7,1),(12,2)):
        for n,dx in ((1,-24),(2,24)):
            cx,cy=pcepos[stage,'canhao_medio',dx,-81]
            mark(col,cx,cy,'N'+str(n),cyan,-1 if dx<0 else 1)
    # The lateral rows differ in count and spacing. No invented one-to-one
    # identity for the missing arcade row: highlight the complete region.
    for col,n in ((0,4),(1,0),(2,3)):
        left=col*392+20
        for xx in (left+72,left+280):
            yy=160+265*2;bottom=160+319*2
            draw.line((xx,yy,xx,bottom),fill=red,width=2)
            draw.line((xx-6,yy,xx+6,yy),fill=red,width=2)
            draw.line((xx-6,bottom,xx+6,bottom),fill=red,width=2)
        draw.text((left+4,160+322*2),f'L: {n} pares externos',font=number,fill=red,
                  stroke_width=2,stroke_fill='#19232e')
    notes=[(red,'F1–F4: quatro canhões da popa do arcade, ausentes nas duas versões do PCE.'),
           (yellow,'1–11: posições ausentes na TOTAKU e presentes na KAI. 1 = canhão central TK07.'),
           (cyan,'N1/N2: par entre as baterias dianteiras no PCE; sem par nessa posição no arcade.'),
           (red,'L: faixa lateral com 4 pares no arcade e 3 na KAI; não foi isolada uma fila equivalente omitida.'),
           ('#b5c3d2','Os números 1–11 com traço indicam posições vazias. Acréscimo de posição não prova entidade inédita.'),
           ('#b5c3d2','O alvo central condicional do PCE entra nas contagens 17/28; não é um canhão adicional desenhado.'),
           ('#b5c3d2','Montagem de casco + armas de estados distintos; cores do mar suprimidas para facilitar a comparação.')]
    for i,(color,text) in enumerate(notes):draw.text((24,1282+i*34),text,font=small,fill=color)
    marked.save(OUT/'tres_navios_marcados.png')
    (OUT/'marcacoes.json').write_text(json.dumps(dict(
        mode='offline only, no emulator or new tests',arcade_rom=ROM,
        arcade_trace=str(CAP/'ram.zlib'),arcade_world_interval=[31968,32512],
        pce_body_sources=json.loads((OUT/'pce_casco_fontes.json').read_text()),
        pce_stern_kai='fase_12/coleta_01/f006000.state; reconstruction rows >=480',
        pce_weapon_sources=[catalog['selected'][s]['path'] for s in ('7','12')],
        markers=positions,extra_positions=[dict(number=i+1,family=p['family'],dx=p['dx'],dy=p['dy']) for i,p in enumerate(extra)],
        limits=['lateral arcade rows 4 vs KAI 3; individual correspondence unresolved',
                'N1/N2 denote a different layout, not proof of newly programmed entity types',
                'different barrel orientations combined from native existing states',
                'blue sea colors replaced by uniform navy; hull/weapon colors retained']),indent=2))
    html='''<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>YAMATO e TOTAKUs</title>
<style>body{background:#19232e;color:#e4edf6;font:18px Arial;margin:28px}a{color:#61e4f2}img{display:block;width:100%;max-width:1176px;height:auto;image-rendering:pixelated}button{padding:12px;margin:0 8px 20px 0;cursor:pointer}p{max-width:1050px;line-height:1.5}</style>
<h1>YAMATO, TOTAKU e TOTAKU KAI</h1><p>Comparação montada exclusivamente com material existente. Os três navios conservam a escala de pixels. Nenhum jogo foi executado novamente.</p>
<button onclick="document.getElementById('navios').src='tres_navios_marcados.png'">Com marcações</button><button onclick="document.getElementById('navios').src='tres_navios_limpos.png'">Sem marcações</button>
<a href="tres_navios_marcados.png">Abrir imagem em tamanho integral</a><img id="navios" src="tres_navios_marcados.png" alt="Três navios com canhões destacados">
<p>Vermelho: quatro canhões da popa omitidos e a faixa lateral cuja distribuição foi reduzida. Amarelo: onze posições acrescentadas na KAI em relação à TOTAKU do PCE. Ciano: par dianteiro presente nas duas TOTAKUs, sem par na mesma posição da YAMATO.</p>
<p>A correspondência entre as quatro filas externas do arcade e as três do PCE ainda não permite apontar uma fila específica como removida. O par dianteiro pode representar uma redistribuição: sua posição não demonstra uma nova entidade programada.</p>
<p>As contagens PCE incluem um alvo central condicional sem canhão próprio desenhado: 16 armas + 1 alvo na TOTAKU e 27 armas + 1 alvo na KAI. Não comparar 31, 17 e 28 como se todos fossem contagens homogêneas de gráficos de canhão.</p>
<p>A proa PCE foi recuperada de outros estados existentes, e a popa KAI foi completada com f006000. Consulte <a href="marcacoes.json">fontes e coordenadas</a> ou <a href="COMPARACAO.md">notas da comparação</a>.</p></html>'''
    (OUT/'index.html').write_text(html,encoding='utf-8')
    print('Delivered',OUT/'tres_navios_marcados.png',flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepare',action='store_true')
    parser.add_argument('--arcade',action='store_true')
    parser.add_argument('--inspect',action='store_true')
    parser.add_argument('--pce',action='store_true')
    parser.add_argument('--plate',action='store_true')
    args=parser.parse_args()
    if args.prepare:prepare()
    if args.arcade:arcade()
    if args.inspect:inspect()
    if args.pce:pce_hulls()
    if args.plate:plate()
