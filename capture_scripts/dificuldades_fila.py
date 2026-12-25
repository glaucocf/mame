"""Durable serial campaign queue. Only the limited child performs heavy work."""
from pathlib import Path
import csv, datetime, hashlib, html, json, os, shutil, subprocess, sys, time

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/'captures/dificuldades_01'
PYTHON=sys.executable
LIMITER=BASE/'capture_scripts/console_refs/tarefa_limitada.py'
ALL_MODES=(1,16,2,15,3,14,4,13)
SOLO=(6,8,9,10,11)
ORDER=ALL_MODES+SOLO
ROMS=('1943h10000','1943h11111')


def planned_campaigns():
    return [dict(difficulty=d,rom=rom,players=p,state='pending') for d in ORDER
            for rom in ROMS for p in ((1,2,3) if d in ALL_MODES else (1,))]


def panel_error(path,error):
    record=dict(time=datetime.datetime.now().astimezone().isoformat(),path=str(path),error=str(error),
                action='Capture continues; panel publication will be retried on the next queue update.')
    try:
        with (ROOT/'painel_erros.jsonl').open('a',encoding='utf-8') as log:log.write(json.dumps(record)+'\n')
    except OSError:pass
    print('Panel publication delayed:',path.name,str(error),flush=True)


def publish_text(path,text):
    # A reader/antivirus can temporarily deny Windows rename. This report must
    # never terminate an ongoing capture or abandon its completed raw streams.
    tmp=path.with_name(path.name+f'.{os.getpid()}.tmp')
    for delay in (0,.1,.2,.4):
        if delay:time.sleep(delay)
        try:
            tmp.write_text(text,encoding='utf-8');tmp.replace(path);return True
        except OSError as exc:error=exc
    panel_error(path,error);return False


def atomic_json(path, value):
    return publish_text(path,json.dumps(value,indent=2))


def recoverable_capture(dest,row):
    """A candidate for analysis, never proof of stream validity or a new run."""
    try:
        status=json.loads((dest/'status.json').read_text())
        meta=json.loads((dest/'metadados.json').read_text())
        return (status.get('state')=='campaign_complete' and status.get('visited')==list(range(1,17))
            and not status.get('wrong_players') and status.get('first_players')==row['players']
            and all(meta.get(k)==row[k] for k in ('rom','difficulty','players'))
            and (dest/'inputs.bin').stat().st_size==status['frame']*6
            and all((dest/name).stat().st_size>0 for name in ('ram.zlib','dma.zlib','eventos.csv'))
            and hashlib.sha256((dest/'coletor_utilizado.lua').read_bytes()).hexdigest()==meta['collector_sha256'])
    except (OSError,ValueError,KeyError,TypeError):return False


def valid_analysis(dest):
    try:
        result=json.loads((dest/'analise.json').read_text())
        required=('energia.json','itens.json','itens_ram.json','coletas_confirmadas.json',
                  'atores_instancias.json','projeteis_inimigos.json','nascimentos_sem_snapshot.json','modelos_resumo.csv')
        return result['complete'] and result['stream_integrity'] and all((dest/name).exists() for name in required)
    except (OSError,ValueError,KeyError,TypeError):return False


def progress(queue, current=None):
    data=dict(updated=datetime.datetime.now().astimezone().isoformat(),pid=os.getpid(),
              complete=sum(r['state']=='complete' for r in queue),total=len(queue),
              order=ORDER,queue=queue,current=current,paused=(ROOT/'PAUSAR.txt').exists())
    atomic_json(ROOT/'fila.json',data)
    rows=[];active_live={}
    for r in queue:
        folder=ROOT/'campaign'/r['rom']/f"D{r['difficulty']:02d}"/f"P{r['players']}"
        live={}
        try: live=json.loads((folder/'status.json').read_text())
        except (OSError,ValueError): pass
        if r is current:active_live=live
        rel=folder.relative_to(ROOT).as_posix()
        phase='16/16' if r['state']=='complete' else ('Encerramento' if live.get('phase',0)>16 else live.get('phase',''))
        rows.append(f'<tr><td>{r["difficulty"]}</td><td>{r["rom"]}</td><td>{r["players"]}</td>'
                    f'<td>{html.escape(r["state"])}</td><td>{phase}</td><td>{live.get("frame", "")}</td>'
                    f'<td><a href="{rel}/status.json">Estado</a> · <a href="{rel}/analise.json">Análise</a></td></tr>')
    text='<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="15"><title>1943 — dificuldades</title>'
    text+='<style>body{font:16px system-ui;max-width:1100px;margin:30px auto;background:#101820;color:#eee}a{color:#8cd6ff}td,th{padding:7px 14px;text-align:left}tr:nth-child(even){background:#20303a}</style>'
    text+=f'<h1>{data["complete"]}/{data["total"]} campanhas concluídas</h1><p>Fila atualizada em {data["updated"]}. Uma execução por vez, com limite agregado de 2,08% de CPU neste notebook.</p>'
    text+=f'<p>Três modos nas dificuldades {", ".join(map(str,ALL_MODES))}. Depois, apenas 1P nas dificuldades {", ".join(map(str,SOLO))}. Em cada uma, primeiro 1943 e depois Kai.</p>'
    text+='<p>1 = 1P, 2 = 2P sozinho, 3 = ambos. Invencibilidade e reposição de emergência registradas separadamente. Itens são perseguidos pelos controles normais.</p>'
    text+='<p><a href="monitor.html">Monitor de avanço e alertas</a> · <a href="LEIA.md">Procedimento e limitações</a> · <a href="parametros_dificuldade.csv">Tabela nativa de dificuldade</a></p>'
    if isinstance(current,dict):
        mode={1:'1P',2:'2P sozinho',3:'1P e 2P'}.get(current.get('players'),'')
        text+=f'<p>Agora: {html.escape(current["rom"])} · dificuldade {current["difficulty"]} · {mode} · {html.escape(current["state"])}. Último quadro registrado: {active_live.get("frame", "aguardando")}.</p>'
    elif current:text+='<p>'+html.escape(str(current))+'</p>'
    text+='<p>O horário acima é da fila. Para confirmar avanço dos quadros e ver alertas, consulte o <a href="monitor.html">monitor da captura</a>.</p>'
    text+='<table><tr><th>Dificuldade</th><th>ROM</th><th>Jogadores</th><th>Estado</th><th>Fase</th><th>Quadro</th><th>Arquivos</th></tr>'+''.join(rows)+'</table>'
    if data['complete']==data['total']==58 and (ROOT/'comparativo_58.html').exists():
        text=text.replace('</h1>','</h1><p><a href="comparativo_58.html">Análise das 58 campanhas e consulta por fase</a></p>',1)
    publish_text(ROOT/'index.html',text)


def limited(script,args,seconds,queue,current):
    command=[PYTHON,str(LIMITER),'--seconds',str(seconds),'--build-processes','8']
    if seconds>600: command.append('--campaign')
    command += [str(BASE/'capture_scripts'/script),*map(str,args)]
    with (ROOT/'fila_execucao.log').open('a',encoding='utf-8') as out:
        child=subprocess.Popen(command,cwd=BASE,stdout=out,stderr=subprocess.STDOUT,
                               creationflags=subprocess.CREATE_NO_WINDOW)
        while child.poll() is None:
            progress(queue,current);time.sleep(10)
        return child.returncode


def main():
    ROOT.mkdir(parents=True,exist_ok=True)
    lock=ROOT/'fila.lock'
    # Windows releases this exclusive open on process termination.
    import ctypes
    kernel=ctypes.WinDLL('kernel32',use_last_error=True)
    kernel.CreateFileW.restype=ctypes.c_void_p
    kernel.CreateFileW.argtypes=[ctypes.c_wchar_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p,ctypes.c_uint32,ctypes.c_uint32,ctypes.c_void_p]
    handle=kernel.CreateFileW(str(lock),0xC0000000,0,None,4,0,None)
    if handle == ctypes.c_void_p(-1).value: raise RuntimeError('Another queue already owns fila.lock')
    queue=planned_campaigns()
    try:
        for row in queue:
            dest=ROOT/'campaign'/row['rom']/f"D{row['difficulty']:02d}"/f"P{row['players']}"
            if dest.exists():
                if valid_analysis(dest): row['state']='complete';continue
                if recoverable_capture(dest,row):
                    row['state']='analysing';progress(queue,row)
                    code=limited('dificuldades_analise.py',[dest],600,queue,row)
                    if code or not valid_analysis(dest):
                        row['state']='needs_review_analysis';progress(queue,'Análise da captura recuperada requer revisão.');return code or 1
                    row['state']='complete';progress(queue,row);continue
                row['state']='needs_review_existing_run';progress(queue,'Interrompido para preservar uma captura incompleta.');return 1
            while (ROOT/'PAUSAR.txt').exists(): progress(queue,'Pausado entre campanhas.');time.sleep(10)
            if shutil.disk_usage(ROOT).free<15*1024**3:
                row['state']='paused_disk_space';progress(queue,'Menos de 15 GiB livres; captura não iniciada.');return 1
            row['state']='running';progress(queue,row)
            code=limited('dificuldades_run.py',[row['rom'],row['difficulty'],row['players']],7200,queue,row)
            if code:
                row['state']='needs_review_capture';progress(queue,'Captura interrompida; nenhuma campanha seguinte iniciada.');return code
            row['state']='analysing';progress(queue,row)
            code=limited('dificuldades_analise.py',[dest],600,queue,row)
            if code:
                row['state']='needs_review_analysis';progress(queue,'Análise requer revisão; nenhuma campanha seguinte iniciada.');return code
            row['state']='complete';progress(queue,row)
        progress(queue,f'Todas as {len(queue)} campanhas concluídas e fluxos conferidos.');return 0
    finally:
        kernel.CloseHandle.argtypes=[ctypes.c_void_p];kernel.CloseHandle(handle)


if __name__=='__main__': raise SystemExit(main())
