"""Render a measured ship comparison from existing BAT and metasprites.

No emulation or tests. This reconstructs the available hull and all gun positions;
weapon orientations come from the already catalogued native states.
"""
import json
from pathlib import Path
import struct
from PIL import Image, ImageDraw, ImageFont
from pce_inventario_final import SOURCE, DEST, section
from pce_catalogo import bg_pixels, rgb
from pce_metasprites import actor


def full_ship(bg_state, parts_state, parts, anchor_y):
    ram=section(bg_state,'BaseRAM')
    vram=section(bg_state,'VRAM')
    colors=struct.unpack('<512H',section(bg_state,'color_table'))
    bat=struct.unpack('<4096H',vram[:8192])
    image=Image.new('RGBA',(160,480))
    # Canonical hull is centered at BAT x128. Two native maps differ by a
    # cyclic 128-pixel BAT displacement, established in the previous comparison.
    cache={}
    for y in range(480):
        by=(anchor_y-266+y)&511
        for x in range(160):
            bx=48+x
            entry=bat[(by//8)*64+bx//8]
            number=entry&4095
            if number not in cache:
                at=(number*32)&65535
                cache[number]=bg_pixels(vram[at:at+32])
            index=cache[number][(by%8)*8+bx%8]
            color=colors[(entry>>12)*16+index] if index else colors[0]
            image.putpixel((x,y),(*rgb(color),255))
    for part in parts:
        # AF2D uses a non-drawn control frame until its collision gate opens.
        if part['family']=='estrutura_central':continue
        sprite,_,meta=actor(parts_state,part['slot'])
        x=80+part['dx']+meta['bounds'][0]
        y=266+part['dy']+meta['bounds'][1]
        image.alpha_composite(sprite,(x,y))
    return image


def main():
    folder=DEST/'comparacao_totaku'
    parts=json.loads((DEST/'navios_lab/relacoes/partes.json').read_text())
    images=[]
    for stage,frame,anchor in ((7,18000,414),(12,6000,30)):
        bg=(SOURCE/f'fase_{stage:02d}/coleta_01/f{frame:06d}.state').read_bytes()
        choice=parts['selected'][str(stage)]
        state=Path(choice['path']).read_bytes()
        images.append(full_ship(bg,state,choice['parts'],anchor))
    font_path='C:/Windows/Fonts/arial.ttf'
    title_font=ImageFont.truetype(font_path,23)
    small_font=ImageFont.truetype(font_path,17)
    number_font=ImageFont.truetype(font_path,17)
    page=Image.new('RGB',(840,1132),'#202630')
    draw=ImageDraw.Draw(page)
    for col,(title,image) in enumerate(zip(('TOTAKU — 17 partes','TOTAKU KAI — 28 partes'),images)):
        x=col*420+50
        draw.text((col*420+35,20),title,font=title_font,fill='white')
        image=image.resize((320,960),Image.Resampling.NEAREST)
        page.paste(image,(x,76))
    draw.text((28,1057),'Reconstrução com dados já coletados; não é uma nova captura.',font=small_font,fill='#c5cbd3')
    draw.text((28,1085),'Casco BAT + sprites de armamento; orientações dos estados de referência.',font=small_font,fill='#c5cbd3')
    page.save(folder/'totakus_lado_a_lado.png')
    marked=page.copy();draw=ImageDraw.Draw(marked)
    extra=sorted((m for m in parts['matches'] if m['kai'] and not m['totaku']),key=lambda p:(p['dy'],p['dx']))
    for number,part in enumerate(extra,1):
        x=470+(80+part['dx'])*2
        y=76+(266+part['dy'])*2
        draw.ellipse((x-13,y-13,x+13,y+13),outline='#ffca38',width=2)
        # Put the label outward from the hull so the underlying barrel remains visible.
        lx=x-29 if part['dx']<0 else x+17
        if part['dx']==0:lx=x+18
        draw.text((lx,y-10),str(number),font=number_font,fill='#ffe68a',stroke_width=2,stroke_fill='#202630')
    draw.rectangle((0,1047,840,1132),fill='#202630')
    draw.text((28,1057),'Amarelo: 11 posições extras da Kai — 6 pequenos, 4 médios e 1 grande.',font=small_font,fill='#ffe68a')
    draw.text((28,1085),'Dados existentes; peças fora da tela original incluídas na reconstrução.',font=small_font,fill='#c5cbd3')
    marked.save(folder/'totakus_11_extras.png')
    (folder/'prancha_fontes.json').write_text(json.dumps(dict(
        mode='offline reconstruction, no emulation or new game tests',
        body_sources=['fase_07/coleta_01/f018000.state','fase_12/coleta_01/f006000.state'],
        weapon_sources=[parts['selected'][s]['path'] for s in ('7','12')],
        canonical_anchor_y=[414,30],bat_cyclic_shift=128,
        extra_positions=[dict(number=i+1,family=p['family'],dx=p['dx'],dy=p['dy']) for i,p in enumerate(extra)],
        limitations=['available BAT hull segment assembled beyond the viewport; not a single native frame',
                     'barrel orientations are those present in the previously catalogued source states']),indent=2))
    note='''\n\n## TOTAKUs lado a lado, com as posições de armamento\n\nVeja [comparação limpa](comparacao_totaku/totakus_lado_a_lado.png) e [11 posições extras marcadas](comparacao_totaku/totakus_11_extras.png). As peças adicionais têm gráficos visíveis: 6 canhões pequenos, 4 médios e 1 grande. A prancha combina o trecho do casco conservado na BAT com os sprites dos armamentos, incluindo todas as posições catalogadas, mesmo as que estavam fora da tela. É uma reconstrução dos dados já coletados, não um novo quadro de jogo nem uma prova de que toda a extremidade do casco está conservada nessa BAT. Os números amarelos correspondem às posições em `comparacao_totaku/prancha_fontes.json`.\n'''
    doc=DEST/'NAVIOS_E_AYAKOES.md'
    text=doc.read_text(encoding='utf-8')
    if '## TOTAKUs completas lado a lado' in text:
        text=text.split('## TOTAKUs completas lado a lado')[0].rstrip()+'\n'
    if '## TOTAKUs lado a lado, com as posições de armamento' not in text:
        doc.write_text(text+note,encoding='utf-8')
    viewer=DEST/'navios_ayakos.html'
    text=viewer.read_text(encoding='utf-8')
    if 'totakus_11_extras.png' not in text:
        text=text.replace('<img src="comparacao_totaku/bg_alinhado.png" alt="Cascos alinhados">',
            '<img src="comparacao_totaku/totakus_11_extras.png" alt="TOTAKUs e onze posições extras">'
            '<p><a href="comparacao_totaku/totakus_lado_a_lado.png">Comparação sem marcações</a> · '
            '<a href="comparacao_totaku/prancha_fontes.json">Posições numeradas e origem</a></p>')
        viewer.write_text(text,encoding='utf-8')
    elif 'totakus_inteiras.png' in text:
        viewer.write_text(text.replace('totakus_inteiras.png','totakus_lado_a_lado.png').replace('TOTAKUs completas e onze posições extras','TOTAKUs e onze posições extras'),encoding='utf-8')
    print(folder/'totakus_11_extras.png',flush=True)


if __name__=='__main__':main()
