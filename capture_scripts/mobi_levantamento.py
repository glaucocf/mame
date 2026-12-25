"""Resolve Mobi creation, native hit and score from already recorded campaigns."""
from pathlib import Path
import csv,json,os,struct,subprocess
from dificuldades_analise import records
from segredos_levantamento import graphics

BASE=Path(__file__).resolve().parents[1];ROOT=BASE/'captures/dificuldades_01';OUT=BASE/'captures/segredos_01'
TOOL=Path('E:/laragon/megazord/mame0288b_x64/unidasm.exe')


def main():
    if os.environ.get('CODEX_CPU_LIMITED_WORKER')!='1':raise RuntimeError('Use tarefa_limitada.py')
    occurrences=[]
    for case in sorted((ROOT/'campaign').glob('*/*/P*')):
        path=case/'analise.json'
        if not path.exists():continue
        result=json.loads(path.read_text())
        if not result['complete']:continue
        actors=[]
        for a in json.loads((case/'atores_instancias.json').read_text()):
            c=a.get('constructor') or {};b=bytes.fromhex(a['first_actor'])
            if c.get('bank')==4 and c.get('pc')=='8364' and b[23]==0x8F:
                row=dict(rom=result['metadata']['rom'],difficulty=result['metadata']['difficulty'],mode=result['metadata']['players'],
                    stage=a['stage_raw']+1,slot=a['slot'],first_frame=a['first_frame'],last_frame=a['last_frame'],
                    hp_initial=a['field0B_initial'],hp_min=a['field0B_min'],score_code='8F',programmed_points=100000,
                    first_actor=a['first_actor'],case=case.relative_to(ROOT).as_posix(),shot=None)
                actors.append(row)
        if not actors:continue
        for event in csv.DictReader((case/'eventos.csv').open()):
            if event['event']!='object_field0B' or int(event['before'])<=0 or int(event['value'])!=0:continue
            slot=f'{int(event["address"],16)-11:04X}';frame=int(event['frame'])
            if not 0xF380<=int(event['iy'],16)<0xF5C0:continue
            for a in actors:
                if a['slot']==slot and a['first_frame']-1<=frame<=a['last_frame'] and event['ix']==slot:
                    a['shot']=dict(frame=frame,ram_after=frame+1,pc=event['pc'],bank=int(event['bank']),projectile=event['iy'])
        occurrences.extend(actors)
    # Two representative native kills: no emulation, only existing RAM streams.
    verified=[]
    for rom in ('1943h10000','1943h11111'):
        sample=next((a for a in occurrences if a['rom']==rom and a['shot']),None)
        if not sample:continue
        frame=sample['shot']['frame'];wanted={frame,frame+1};snapshots={}
        for record in records(ROOT/sample['case']/'ram.zlib',10251):
            n=struct.unpack_from('<I',record)[0]
            if n in wanted:
                ram=record[2059:]
                def score(address):
                    digits=ram[address-0xE000:address-0xE000+8]
                    return int(''.join(map(str,digits))) if all(v<10 for v in digits) else None
                snapshots[n]=dict(p1=score(0xF238),p2=score(0xF2B8),energy1=ram[0x1206],energy2=ram[0x1286])
            if n>=frame+1:break
        delta={p:snapshots[frame+1][p]-snapshots[frame][p] for p in ('p1','p2')}
        verified.append(dict(occurrence=sample,snapshots=snapshots,score_delta=delta,
                             exact_100000=100000 in delta.values(),qualification='Other events in the same frame may add extra points.'))
    for rom,scorebase in [('1943h10000',0x239B),('1943h11111',0x2337)]:
        d=OUT/rom;fixed=(ROOT/'disassembly'/rom/'fixed.bin').read_bytes();bank=(ROOT/'disassembly'/rom/'bank4.bin').read_bytes()
        digits=fixed[scorebase+0x8F-7:scorebase+0x8F+1]
        assert int(''.join(map(str,digits)))==100000
        for name,start,end in [('mobi_spawn',0x832E,0x8392),('mobi_template_animation',0x83B2,0x8600),('ship_complete',0x8654,0x870C)]:
            blob=d/f'{name}_bank4_{start:04X}.bin';blob.write_bytes(bank[start-0x8000:end-0x8000])
            with blob.with_suffix('.asm').open('wb') as f:subprocess.run([str(TOOL),str(blob),'-arch','z80','-basepc',hex(start)],stdout=f,check=True)
        graphics(rom,[(c,9) for c in (0xC6,0xC7,0xCE,0xCF)]+[(0x9F,0)],'mobi_animacao.png')
    (OUT/'mobi_ocorrencias.json').write_text(json.dumps(occurrences,indent=2))
    (OUT/'mobi_pontos_verificados.json').write_text(json.dumps(verified,indent=2))
    with (OUT/'mobi_ocorrencias.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['rom','difficulty','mode','stage','slot','first_frame','last_frame','hp_initial','hp_min','programmed_points','shot_frame','shot_pc','case']
        w=csv.DictWriter(f,fields);w.writeheader()
        for row in occurrences:
            flat={k:row[k] for k in fields if k in row};flat.update(shot_frame=(row['shot'] or {}).get('frame'),shot_pc=(row['shot'] or {}).get('pc'));w.writerow(flat)
    print('Natural Mobi creations:',len(occurrences),'native projectile kills:',sum(bool(v['shot']) for v in occurrences),flush=True)
    print('Representative score deltas:',[(v['occurrence']['rom'],v['score_delta']) for v in verified],flush=True)
    lines=['# Mobi-chan — criação nativa encontrada\n',
        'A busca inicial por `09F` era insuficiente: a criação real usa a sequência `0C6/0C7/0CE/0CF`. A pose `09F` continua no conjunto 1943 e foi reutilizada por laser no Kai.\n',
        'No banco 4, `832E` cria quatro destroços; `8346` soma `77` hexadecimal a `E009` e testa o nibble baixo novo. Só tenta criar o robô se ele for zero, equivalente ao valor anterior terminar em `9`. O pool permitido precisa ter um slot livre. Template `83B2`, 1 HP, flags `03`, subtipo baixo zero e código de pontos `8F` = 100.000. É alvo de tiro e a colisão pode causar dano, não um bônus de contato.\n',
        'O caminho do navio atinge conclusão integral: na clássica, `8654–8703` compara `E552/E553`, ativa `E152` e chama a explosão. As entradas podem vir também da destruição direta da ponte; não interpretar a mera comparação final como prova de cada canhão individual destruído.\n',
        f'Foram reconhecidas {len(occurrences)} criações nos casos completos, com {sum(bool(v["shot"]) for v in occurrences)} esgotamentos de HP ligados a projétil do jogador. Isso inclui todas as dificuldades completas presentes ao executar a análise.\n',
        '|Engine|Dificuldade|Modo|Fase|Primeiro snapshot|Impacto|\n|---|---:|---:|---:|---:|---:|']
    for a in occurrences:lines.append(f'|{a["rom"]}|{a["difficulty"]}|{a["mode"]}|{a["stage"]}|{a["first_frame"]}|{(a["shot"] or {}).get("frame", "não qualificado")}|')
    lines+=['\n## Pontuação observada\n']
    for v in verified:
        a=v['occurrence'];lines.append(f'- {a["rom"]}, D{a["difficulty"]:02d}/modo {a["mode"]}, fase {a["stage"]}: delta de pontuação no quadro do impacto {v["score_delta"]}; incremento exato de 100.000: {v["exact_100000"]}.')
    lines+=['\nOutros acontecimentos no mesmo quadro podem somar pontos. O valor programado foi verificado separadamente pela tabela de oito dígitos decimais. Taps rotulados N afetam o snapshot RAM N+1. Modo 1 = 1P; modo 2 = 2P sozinho; modo 3 = ambos. Os resultados usam arquivos existentes, sem novas partidas.\n',
        '[Ocorrências](mobi_ocorrencias.csv) · [Detalhes dos impactos e pontuação](mobi_pontos_verificados.json).\n',
        'A pista externa veio da [nota do Wayder](https://wayder.blog.fc2.com/blog-entry-3122.html). A condição, o template e a sequência foram conferidos na ROM local. Não interpretar automaticamente a máscara como probabilidade independente de 1/16.\n']
    (OUT/'MOBI.md').write_text('\n'.join(lines),encoding='utf-8')
    from segredos_relatorio import main as report
    report()


if __name__=='__main__':main()
