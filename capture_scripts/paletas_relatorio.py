"""Agrega a saída de paletas_fases.py sem emular ou alterar as ROMs."""
import os
if os.environ.get('CODEX_CPU_LIMITED_WORKER')!='1':
    raise SystemExit('Usar tarefa_limitada.py.')
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
import csv,json,zlib,zipfile
import numpy as np
from paletas_fases import OUT,GAMES,NAMES,dump
def bits(n,size=16):
    return ' '.join(f'{i:X}' for i in range(size) if n&(1<<i))
def table(name):
    with (OUT/name).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def cut(a):
    starts=np.flatnonzero(np.r_[True,(a['s'][1:]!=a['s'][:-1])|(a['state'][1:]!=a['state'][:-1])])
    ranges=[]
    for pos in starts:
        s,v=int(a['s'][pos]),int(a['state'][pos])
        if not ranges or ranges[-1][0]!=s:
            name='Final' if s==17 else 'Porta-aviões'
        elif v==16:name='Decolagem'
        elif v==8:name='Mergulho'
        elif v==12:name='Resultado'
        elif v==2 and ranges[-1][1]=='Decolagem':name='Céu'
        elif v==2 and ranges[-1][1]=='Mergulho':name='Superfície'
        else:continue
        ranges.append((s,name,int(pos)))
    for j,(s,section,start) in enumerate(ranges):
        stop=ranges[j+1][2] if j+1<len(ranges) else len(a)
        yield s,section,start,stop

def analyze(rom,game):
    a=np.frombuffer(zlib.decompress((OUT/(rom+'_quadros.zlib')).read_bytes()),
       dtype=[('frame','<u4'),('s','u1'),('state','u1'),('visible','<u2'),('raw','<u2'),('upper','<u2'),('lower','<u2'),('char','<u4')])
    b=np.frombuffer(zlib.decompress((OUT/(rom+'_bg.zlib')).read_bytes()),dtype='<u2').reshape((-1,32))
    assert len(a)==len(b) and np.all(np.diff(a['frame'])==1)
    rgb=(OUT/(game+'-BG.rgb')).read_bytes()
    colors=['#'+rgb[n:n+3].hex().upper() for n in range(0,192,3)]
    lut=[*(OUT/(game+'-UPPER.lut')).read_bytes(),*(OUT/(game+'-LOWER.lut')).read_bytes()]
    allow=[sum(1<<c for c in range(16) if k>=16 or lut[k*16+c]!=15) for k in range(32)]
    data=[]
    for k,ix in enumerate(lut):
        p=0x400 if k<256 else 0x600
        position=k&255
        hardware.append(dict(jogo=game,plano='UPPER' if k<256 else 'LOWER',linha=f'{position//16:X}',coluna=f'{position%16:X}',
                         posicao=f'{position:02X}',prom_baixa=f'{p+position:03X}',prom_alta=f'{p+256+position:03X}',
                         indice=f'{ix:02X}',rgb=colors[ix],transparente=int(k<256 and ix==15)))
    for k,rgbcode in enumerate(colors):
        master.append(dict(jogo=game,indice=f'{k:02X}',rgb=rgbcode))
    for s,label,start,end in cut(a):
        seq=a[start:end]
        positions=b[start:end]
        key=dict(jogo=game,fase=s if s<17 else '',alvo=NAMES[s-1],trecho=label,inicio=int(seq['frame'][0]),fim=int(seq['frame'][-1]))
        masks=[int(np.bitwise_or.reduce(seq[col])) for col in ['upper','lower','visible','raw','char']]
        pen=[int(x) for x in np.bitwise_or.reduce(positions,axis=0)]
        line_masks=[sum((1<<i) for i in range(16) if pen[i+j]) for j in (0,16)]
        colored=[v&allow[k] for k,v in enumerate(pen)]
        assert masks[:2]==[sum((1<<i) for i in range(16) if colored[i+j]) for j in (0,16)]
        frames=[]
        for k,m in enumerate(pen):
            on=np.flatnonzero(positions[:,k]&allow[k]) if m else []
            frames.append(len(on))
            if m:
                details.append(dict(**key,plano='UPPER' if k<16 else 'LOWER',linha=f'{k%16:X}',
                      colunas_lidas=bits(m),colunas_opacas=bits(colored[k]),quadros_opacos=len(on),
                      primeiro_opaco=int(seq['frame'][on[0]]) if len(on) else '',ultimo_opaco=int(seq['frame'][on[-1]]) if len(on) else '',
                      indices_opacos=' '.join(f'{lut[k*16+i]:02X}' for i in range(16) if colored[k]&(1<<i))))
        phases.append(dict(**key,upper=bits(masks[0]),lower=bits(masks[1]),upper_incluindo_transparencia=bits(line_masks[0]),
                    sprites=bits(masks[2]),sprites_antes_da_prioridade=bits(masks[3]),caracteres=bits(masks[4],32)))
        data.append([s,label,key['inicio'],key['fim'],masks,pen,frames])
    assert sum(r[3]-r[2]+1 for r in data)==len(a)
    print(game,len(a),len(data),flush=True)
    return dict(game=game,rgb=colors,lut=lut,rows=data)
hardware,master,phases,details=[],[],[],[]
results=[analyze(*x) for x in GAMES.items()]
dump(OUT/'fases.csv',phases)
dump(OUT/'uso_bg.csv',details)
dump(OUT/'ordem_hardware.csv',hardware)
dump(OUT/'indices_rgb.csv',master)
(OUT/'mapa.json').write_text(json.dumps(results,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
assert results[0]['rgb']==results[1]['rgb'] and len(set(results[0]['rgb']))==60
for i,expected in enumerate(([7,10,11,12],[0,3,6,8,9,10,11])):
    offset=256*i
    assert [j for j in range(16) if len({tuple(x['lut'][offset+16*j:offset+16*j+16]) for x in results})>1]==expected
template=OUT.parents[2]/'capture_scripts/paletas_fases.html'
page=template.read_text(encoding='utf-8').replace('@DATA@',(OUT/'mapa.json').read_text(encoding='utf-8')).replace('@NAMES@',json.dumps(NAMES))
(OUT/'index.html').write_text(page,encoding='utf-8')
text="""# Paletas do cenário de 1943 e 1943 Kai

[Abrir painel](index.html) · [Todos os trechos](fases.csv) · [Linhas, posições e quadros](uso_bg.csv) · [Tabelas de consulta](ordem_hardware.csv) · [Cores físicas](indices_rgb.csv)

As ROMs 1943h10000 e 1943h11111 usam a mesma sequência de 64 índices de fundo nas PROMs RGB. Há 60 cores RGB distintas. Mudam 38 posições da tabela de UPPER (linhas 7, A, B, C) e 85 de LOWER (0, 3, 6, 8, 9, A, B). Dentro da campanha as tabelas permanecem fixas. Cada tile escolhe sua linha.

## Ordem no hardware

- Todos os índices de cor, linhas, colunas e endereços desta tabela e dos arquivos de consulta são hexadecimais. Fases, contagens e quadros são decimais. Os arquivos de diagnóstico com sufixo _cores.csv ou _codigos.csv usam o número da linha em decimal.
- As primeiras 64 entradas das PROMs em 000, 100 e 200 fornecem R, G e B. Cada canal combina os pesos 14, 31, 67 e 143, em decimal, conforme o driver local. Os arquivos BG.rgb têm 192 bytes na ordem R, G, B por índice de 00 a 3F.
- UPPER usa gfx2 e a primeira metade de tilerom. LOWER usa gfx3 e a segunda metade. Os bits 2 a 5 do atributo do tile escolhem a linha de 0 a F. A coluna corresponde ao pixel de 4 bits. A posição é linha × 16 + coluna.
- Em UPPER, combine o nibble baixo da PROM 400 com os dois bits baixos da PROM 500 deslocados quatro posições à esquerda. Em LOWER, use 600 e 700. Os endereços são relativos ao bloco proms da ROM. As bases na tabela de canetas do MAME são 080 e 180.
- Os arquivos LUT guardam os 256 índices resultantes por plano na ordem 00 a FF. Os GIFs de 16 × 16 preservam esses mesmos bytes como índices e a paleta física de 64 RGB, sem compactar cores iguais. Coordenada X é coluna e Y é linha. O índice 0F é transparente apenas na composição de UPPER. Os GIFs mantêm o RGB original, sem canal alfa. 00, 1F, 2F e 3F também são pretos.
- Em ordem_hardware.csv, a transparência vale 1 para o índice 0F em UPPER. Em uso_bg.csv, colunas_lidas inclui pixels transparentes e colunas_opacas os exclui. indices_opacos segue a ordem das colunas correspondentes, inclusive repetições. Um índice opaco do LOWER permanece na lista mesmo quando o UPPER cobre o local.

## Fases de combate

Cada célula mostra as linhas com pelo menos uma posição opaca no trecho. Os mergulhos, resultados, espera no porta-aviões e decolagens têm registros próprios no painel. SORYU e YAMATO tiveram segunda passagem na superfície do Kai com as mesmas linhas.

| Fase | Trecho | 1943 UPPER | 1943 LOWER | Kai UPPER | Kai LOWER |
|---|---|---|---|---|---|
"""
for a in phases:
    if a['jogo']!='1943' or a['trecho'] not in ['Céu','Superfície','Final']:continue
    more=[b for b in phases if b['jogo']=='1943kai' and (a['alvo'],a['trecho'])==(b['alvo'],b['trecho'])]
    assert len({(b['upper'],b['lower']) for b in more})==1
    b=more[0]
    text+='| '+str(a['fase'])+' '+a['alvo']+' | '+a['trecho']+' | '+' | '.join([a['upper'],a['lower'],b['upper'],b['lower']])+' |\n'
text+="""
## Alcance e método

As duas campanhas já gravadas de D08, 1P, têm 16 fases cada. O intervalo da entrada da fase 1 até o último quadro anterior ao retorno à fase 1 abrange 163.075 quadros de 1943 e 303.147 de Kai, incluindo o final e a espera inicial longa do Kai. Não há nova partida. O foco são os bancos de cenário. Outros modos, rotas e durações podem mudar as posições efetivamente utilizadas.

As fronteiras seguem E450 e o estado de 1P em F208. O estado 10 identifica a decolagem. A passagem para 02 inicia o céu sob controle. 08 inicia o mergulho e o retorno a 02 inicia a superfície. O estado 0C inicia a seção de resultado. As fases de AYAKO e DAIHIRYU permanecem no céu inclusive durante o combate contra o chefe. O trecho de resultado também inclui o retorno ao porta-aviões antes da próxima fase.

Para cada quadro de RAM, o cálculo usa D800–D804 e a última transferência de sprites anterior ao registro, com as flags de camada amostradas naquele instante. Reconstitui a janela 256 × 224 antes de ROT270, com recorte e inversões dos tiles de 32 × 32. Cada plano é medido separadamente, antes de coberturas por outro plano, texto ou objetos. Duas leituras independentes do recorte foram confrontadas para as máscaras de linhas. A flag de camada é uma amostra por transferência, sem resolução de mudanças dentro de uma linha de varredura.

As informações auxiliares de sprites consideram os pixels não transparentes, prioridade entre objetos, PROM de prioridade sobre UPPER e caracteres. A tabela de caracteres inclui entradas com desenho ativo. Os dois GIFs originais fornecidos para os objetos coincidiram em todas as 256 posições de cada ROM e ficaram intactos.

Fontes locais no projeto MAME incluem src/mame/capcom/1943.cpp, 1943_v.cpp, os dois XML de configuração e os arquivos de RAM e DMA em captures/dificuldades_01/campaign. Os scripts paletas_fases.py e paletas_fases.c fazem a leitura. paletas_relatorio.py e paletas_fases.html geram o relatório sob o limitador de CPU.
"""
(OUT/'LEIA.md').write_text(text,encoding='utf-8')
files=['index.html','LEIA.md','fases.csv','uso_bg.csv','ordem_hardware.csv','indices_rgb.csv','mapa.json']
for game in GAMES.values():
    files.extend(game+ext for ext in ['-UPPER-Palette.gif','-LOWER-Palette.gif','-UPPER.lut','-LOWER.lut','-BG.rgb'])
with zipfile.ZipFile(OUT/'Paletas_1943_Kai.zip','w',compression=zipfile.ZIP_DEFLATED) as z:
    for file in files:z.write(OUT/file,file)
with zipfile.ZipFile(OUT/'Paletas_1943_Kai.zip') as z:assert z.testzip() is None
print('Pacote pronto',len(files))
