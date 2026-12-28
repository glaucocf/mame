from jp_textos_sat import *
from hashlib import sha256
import html
A='1943h00000';KAI='1943h01111'
wb=[
('Apresentação','攻撃目標','攻撃目標','Alvo do ataque'),
('Votos','健闘ヲ祈ル','健闘ヲ祈ル！','Boa sorte no combate!'),
('Avistamento','ワレ敵艦隊\n発見セリ','ワレ敵艦隊発見セリ','Avistei a frota inimiga.'),
('Mergulho','コレヨリ\n攻撃ニウツル','コレヨリ攻撃ニウツル','Vou iniciar o ataque.'),
('Vitória','作戦成功','作戦成功','Missão cumprida.'),
('Navio','撃沈','撃沈','Afundado.'),
('Avião','撃墜','撃破','Abatido no arcade. Destruído no PCE.'),
('Fortaleza e trem','','撃破','Destruído.'),
('Taxa','破壊率','破壊率','Percentual de destruição.'),
('Derrota','残念　作戦失敗！','作戦失敗','Que pena! Missão fracassada. No PCE, Missão fracassada.'),
('Nova tentativa','再度攻撃セヨ！','再度攻撃セヨ！','Ataque novamente!')]
groups=[
('alvo','Apresentação','O nome ocupa a linha central. No arcade, o voto termina em ル. O PCE acrescenta ！ e mostra as linhas em etapas.',[1,1,1]),
('mergulho','Avistamento e mergulho','O mesmo texto ocupa quatro linhas no arcade e duas no PCE. Na captura PCE de CHOKO apareceu somente a primeira linha completa.',[1,1,1]),
('sucesso','Vitória naval','Os dois repetem o nome e usam 撃沈 antes da taxa. Os percentuais são exemplos individuais.',[1,1,1]),
('sucesso','Vitória aérea','O arcade usa 撃墜. O PCE usa 撃破 para aviões, fortaleza e trem.',[3,3,2]),
('repetir','Falha com nova tentativa','A inscrição do arcade começa com 残念 e termina com ！. O PCE encurta o título. Os dois mandam atacar de novo.',[2,2,1]),
('falha','Falha sem nova ordem','O nome do alvo e a ordem de repetir ficam ausentes. A taxa continua visível.',[2,2,2]),
('titulo','Título','O arcade usa ミッドウェイ海戦. No PCE, a tela de título mostra 1943改.',[0,0,0])]
def pce_data():
    matches=[];sprites=[]
    def item(i,typ,txt,path,frame,condition,stem=None):
        link=saved(path,f'pce/{i:02}_{typ}_{frame}.png')
        matches.append(['PCE',i,typ,' / '.join(txt),condition,frame,link,str(path.relative_to(BASE))])
        if not stem:return
        sat=(lab/(stem+'.SAT')).read_bytes()
        vr=(lab/(stem+'.VRAM')).read_bytes()
        info=sorted(entries(sat),key=lambda r: (r[1]//8,r[2]))
        for slot,y,x,key,attr in info:
            if typ=='mergulho':
                if attr!=0x008f or key<0x380:continue
                label=0 if y==104 else 1
            else:
                if attr not in [0x1180,0x1181]:continue
                if typ=='alvo':label=0 if y<130 else 1 if y==180 else 2
                elif typ=='sucesso':label={100:0,164:1,196:2,260:3}[y]
                else:label={116:0,180:1,244:2}[y]
            sprites.append([i,typ,txt[label],slot,x,y,f'{key:03X}',f'{attr:04X}',f'{key*64:04X}',sha256(vr[key*64:key*64+(512 if attr&256 else 128)]).hexdigest()[:16],stem])
    item(0,'titulo',['1943改'],lab/'boot_1800.png',1800,'Abertura do HuCard')
    for i,title in enumerate(pce,1):
        stem=f'alvo_{i:02}'
        item(i,'alvo',['攻撃目標',title,'健闘ヲ祈ル！'],lab/(stem+'.png'),700,'Estado de abertura da fase',stem)
    for i,name in enumerate(pce[:10]+['地上砲台','トウタク改'],1):
        verb='撃沈' if i in (1,4,6,7,12) else '撃破'
        stem=f'selecao_{i:02}'
        item(i,'sucesso',['作戦成功',name,verb,'破壊率 100%'],lab/(stem+'.png'),11910,'Teste da tabela · índice e taxa controlados',stem)
    item(1,'mergulho',['ワレ敵艦隊発見セリ','コレヨリ攻撃ニウツル'],lab/'mergulho.png',7098,'Trecho retomado antes do mergulho','mergulho')
    item(1,'repetir',['作戦失敗','破壊率 16%','再度攻撃セヨ！'],lab/'repetir_01.png',13400,'Sem alteração de taxa','repetir_01')
    item(2,'falha',['作戦失敗','破壊率 44%'],lab/'falha_02.png',11910,'Sem alteração de taxa','falha_02')
    for i,f,value in [(4,12900,2),(6,12300,12),(7,13800,3),(12,9000,2),(3,10200,3),(5,11700,46),(9,10500,49),(10,10500,18),(12,17700,4)]:
        retry=(i,f) in ((6,12300),(7,13800),(12,9000))
        item(i,'repetir' if retry else 'falha_parcial' if i==4 else 'falha',['作戦失敗',f'破壊率 {value}%']+(['再度攻撃セヨ！'] if retry else []),P/f'fase_{i:02}/coleta_01/f{f:06}.png',f,'Captura anterior · antes da ordem de repetir' if i==4 else 'Captura anterior')
    for i,f in [(1,19500),(4,18900),(6,18900),(7,19500)]:
        item(i,'falha',['作戦失敗',f'破壊率 {dict(zip([1,4,6,7],[7,5,2,5]))[i]}%'],P/f'fase_{i:02}/invenc_laser_01/f{f:06}.png',f,'Captura anterior · laser assistido')
    for i,f,file in [(1,19740,'navio1'),(2,11850,'placar_02'),(3,10200,'placar_03'),(4,19020,'navio4'),(5,11700,'placar_05'),(6,18960,'navio6'),(7,20100,'navio7'),(9,10500,'placar_09'),(10,10500,'placar_10'),(12,17700,'placar_12')]:
        path=lab/(f'{file}_{f}'+('_10' if file.startswith('placar') else '')+'.png')
        item(i,'sucesso_local',['作戦成功',pce[min(i-1,10)],'撃沈' if i in (1,4,6,7,12) else '撃破','破壊率 100%'],path,f,'Estado da própria fase · taxa controlada')
    for n,t in [(6,'64%'),(7,'74%')]:
        item(2,'limiar_'+str(n),['作戦失敗','破壊率 '+t] if n==6 else ['作戦成功','アヤコ','撃破','破壊率 '+t],lab/f'placar_02_11850_{n}.png',11850,'Teste com a dezena controlada')
    save('pce','plataforma índice tela texto condição quadro PNG fonte',matches)
    save('pce_sat','índice tela linha slot X_SAT Y_SAT padrão atributo VRAM_byte assinatura fonte',sprites)
    return matches
def card(label,text,pic,note):
    path=D/pic
    assert path.exists() and path.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n'
    return f'<article><b>{label}</b><a href="{pic}"><img loading="lazy" src="{pic}" alt="{html.escape(text)}"></a><div lang="ja">{text.replace(" / ","<br>")}</div><small>{note}</small></article>'
def panel(a,p):
    def by(src,i,t):
        data=next((r for r in (p if src=='PCE' else a) if r[:3]==[src,i,t]),None)
        if not data:return '<article>Sem exemplo nesta coleta.</article>'
        if src=='PCE':pic,note=data[6],data[4]+' · F'+str(data[5])
        else:pic,note=data[8],'F'+str(data[7])+' · tela estável de '+str(data[5])+' a '+str(data[6])
        return card({A:'1943',KAI:'1943 Kai','PCE':'PC Engine'}[src]+(f' · {i:02}' if i else ''),data[3],pic,note)
    body=['''<!doctype html><html lang="pt-BR"><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>1943 · Mensagens japonesas</title><style>
*{box-sizing:border-box}body{margin:0;background:#f5f2e9;color:#173439;font:16px/1.5 system-ui,sans-serif}main,header>div{max-width:1140px;margin:auto;padding:28px 4%}header{background:#0f3239;color:white;border-bottom:5px solid #d87044}header a{color:#a3e5db}h1{margin:8px 0;letter-spacing:-.045em;font-size:clamp(28px,4vw,46px)}h2{font-size:24px;line-height:1.25}nav{display:flex;flex-wrap:wrap;gap:10px 18px}a{color:#00665c;text-underline-offset:3px}small{display:block;font-size:13px;color:#52656b}section{margin:26px 0;padding-bottom:22px;border-bottom:1px solid #c8d1cb}article{flex:1;background:white;border-radius:6px;min-width:256px;text-align:center;overflow:hidden;padding:14px 0}article a{display:flex;align-items:center;justify-content:center;height:258px;background:black;margin:12px 0}img{image-rendering:pixelated;max-width:100%}.deck{display:flex;gap:12px;flex-wrap:wrap}article small{max-width:290px;margin:8px auto 0;padding:0 10px}table{border-collapse:collapse;background:white;width:100%;font-size:14px}th,td{padding:9px 13px;text-align:left;border-bottom:1px solid #e0e5e3;vertical-align:top}th{background:#dcece6}td[lang=ja],div[lang=ja]{font-family:"Yu Gothic","Meiryo",sans-serif;font-size:19px;white-space:nowrap;font-weight:650}td[lang=ja]{color:#0a5650}td strong{color:#ad452c}.scroll{overflow:auto}.note{padding:16px;border-left:4px solid #d87044;background:#fff8de}summary{cursor:pointer;font-weight:bold;margin:12px 0}details{padding:4px 8px;background:#e9eee9;margin:8px 0}details[open]{padding:12px}code{font-size:.9em}</style><header><div>1943 &nbsp; / &nbsp; 1943 改 &nbsp; • &nbsp; ARCADE + PC ENGINE<h1>Mensagens japonesas</h1><nav><a href="#branco">Textos brancos</a><a href="#cenas">Telas lado a lado</a><a href="#pce">12 resultados PCE</a><a href="#alvos">Alvos alternativos</a><a href="#todas">Todas as capturas</a><a href="#fontes">Dados da engine</a></nav></div></header><main>
<p class="note"><b>O nome reaparece na vitória.</b> Na derrota aparece a taxa sem o nome. No PCE, a palavra de vitória aérea é 撃破 e a dos navios é 撃沈. As vitórias do PCE foram provocadas para ler as mensagens. Os 100% dessas telas são valores de teste.</p>
<h2 id="branco">Textos brancos</h2><p>As quebras de linha reproduzem a apresentação de cada sistema. Os espaços variáveis e a pontuação de largura cheia foram normalizados. O jogo monta o número e o sinal de porcentagem separadamente.</p><div class="scroll"><table><tr><th>Momento</th><th>1943 e Kai</th><th>PC Engine</th><th>Sentido em português</th></tr>''']
    for k,u,v,pt in wb:
        body.append('<tr><td>'+k+'</td><td lang="ja">'+(u or '—').replace('\n','<br>')+'</td><td lang="ja">'+v.replace('\n','<br>')+'</td><td>'+pt+'</td></tr>')
    body.append('</table></div><h2 id="cenas">Telas lado a lado</h2><p>Clique no PNG para abrir o quadro original. A comparação é por mensagem, mesmo quando os alvos são diferentes. Os quadros são locais de cada coleta.</p>')
    for t,k,desc,idx in groups:
        body.append(f'<section><h3>{k}</h3><p>{desc}</p><div class="deck">'+''.join(by(r,i,t) for r,i in zip([A,KAI,'PCE'],idx))+'</div></section>')
    body.append('<h2 id="pce">As 12 entradas de resultado do PCE</h2><p>Uma mesma tela de vitória foi chamada com cada índice e taxa 100%. Os índices 11 e 12 estão separados. Na abertura normal da etapa 11 aparece トウタク改. O nome 地上砲台 surgiu na tabela de resultado em teste controlado.</p><div class="deck">')
    for i in range(1,13):body.append(by('PCE',i,'sucesso'))
    body.append('</div><h2 id="alvos">Nomes por fase do arcade</h2><p>A coluna alternativa vem do arquivo histórico do autor, que reúne o NES e o PCE. Só os nomes da última coluna foram confirmados na apresentação do HuCard. Os números I, II e III de AYAKO distinguem encontros. O arcade mostra 亜也虎 nos três.</p><div class="scroll"><table><tr><th>Fase</th><th>Alvo</th><th>Arcade</th><th>Alternativa histórica</th><th>PCE confirmado</th></tr>')
    for i in range(16):
        h=xref.index(i+1) if i+1 in xref else None
        body.append(f'<tr><td>{i+1}</td><td>{named[i]}</td><td lang="ja">{jp[i]}</td><td lang="ja">{aliases[i]}</td><td lang="ja">'+(f'{h+1:02} · {pce[h]}' if h is not None else '—')+'</td></tr>')
    body.append('</table></div><h2 id="todas">Todas as capturas catalogadas</h2>')
    for r in [A,KAI,'PCE']:
        for i in range(17):
            items=[x for x in (p if r=='PCE' else a) if x[0]==r and x[1]==i]
            if not items:continue
            body.append(f'<details><summary>{r} · {i:02} · {len(items)} imagens</summary><div class="deck">')
            for x in items:
                q=r=='PCE'
                body.append(card(x[2],x[3],x[6 if q else 8],('F'+str(x[5])+' · '+x[4]) if q else 'F'+str(x[7])))
            body.append('</div></details>')
    body.append('<h2 id="fontes">Dados para a engine</h2><p>Os textos brancos do arcade ocupam grades de 3 × 3 tiles por caractere. Os nomes usam 4 × 4. No PCE, o mesmo padrão de sprite pode mudar de desenho entre telas. Use o glifo e a cena para escolher o banco.</p><nav>')
    for f,t in [('LEIA.md','Procedimento e limites'),('textos_brancos.csv','Textos brancos'),('nomes.csv','Alvos'),('arcade.csv','Cenas arcade'),('glifos_arcade.csv','Glifos do arcade'),('glifos_pce.csv','Glifos do PCE'),('arcade_tiles.csv','Tiles do arcade'),('pce.csv','Cenas PCE'),('pce_sat.csv','Objetos de texto PCE'),('pce_janelas.csv','Ocorrências PCE'),('mensagens.json','Mensagens JSON')]:
        body.append(f'<a href="{f}">{t}</a>')
    body.append('</nav></main></html>')
    (D/'index.html').write_text(''.join(body),encoding='utf8')
if __name__=='__main__':
    guard()
    a=arcade();p=pce_data()
    save('textos_brancos','momento arcade PCE tradução',wb)
    (D/'mensagens.json').write_text(json.dumps(dict(textos_brancos=[dict(momento=k,arcade=u.splitlines(),pce=v.splitlines(),pt=pt) for k,u,v,pt in wb],arcade=jp,alternativos_historicos=aliases,pce_abertura=pce,pce_resultado=pce[:10]+['地上砲台','トウタク改'],pce_equivalencia_arcade=xref),indent=2,ensure_ascii=False),encoding='utf8')
    panel(a,p)
    print('OK',len(a),len(p))

