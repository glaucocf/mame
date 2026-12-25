"""Lightweight capture watchdog. Never starts, stops, or raises priority of workers."""
from pathlib import Path
import ctypes as C
from ctypes import wintypes as W
import datetime, html, json, os, subprocess, sys, time
from dificuldades_fila import recoverable_capture

BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/'captures/dificuldades_01'
INTERVAL=10
STALL=60


def stamp():
    return datetime.datetime.now().astimezone().isoformat()


def read_json(path):
    try:return json.loads(path.read_text(encoding='utf-8'))
    except (OSError,ValueError):return None


def atomic(path,data):
    tmp=path.with_name(path.name+'.vigia.tmp')
    for delay in (0,.1,.2,.4):
        if delay:time.sleep(delay)
        try:
            tmp.write_text(data,encoding='utf-8');tmp.replace(path);return True
        except OSError as exc:error=exc
    print('Watchdog report publication delayed:',path.name,str(error),file=sys.stderr,flush=True)
    return False


class Native:
    def __init__(self):
        self.k=C.WinDLL('kernel32',use_last_error=True)
        signatures={
            'OpenProcess':([W.DWORD,W.BOOL,W.DWORD],W.HANDLE),
            'CloseHandle':([W.HANDLE],W.BOOL),
            'GetExitCodeProcess':([W.HANDLE,C.POINTER(W.DWORD)],W.BOOL),
            'GetProcessAffinityMask':([W.HANDLE,C.POINTER(C.c_size_t),C.POINTER(C.c_size_t)],W.BOOL),
            'SetProcessAffinityMask':([W.HANDLE,C.c_size_t],W.BOOL),
            'GetPriorityClass':([W.HANDLE],W.DWORD),
            'CreateMutexW':([C.c_void_p,W.BOOL,W.LPCWSTR],W.HANDLE),
            'GetProcessTimes':([W.HANDLE,*([C.POINTER(W.FILETIME)]*4)],W.BOOL),
        }
        for name,(args,result) in signatures.items():
            f=getattr(self.k,name);f.argtypes=args;f.restype=result
        class Entry(C.Structure):
            _fields_=[('size',W.DWORD),('usage',W.DWORD),('pid',W.DWORD),('heap',C.c_size_t),
                      ('module',W.DWORD),('threads',W.DWORD),('parent',W.DWORD),
                      ('priority',W.LONG),('flags',W.DWORD),('name',W.WCHAR*260)]
        self.Entry=Entry
        for name in ('Process32FirstW','Process32NextW'):
            f=getattr(self.k,name);f.argtypes=[W.HANDLE,C.POINTER(Entry)];f.restype=W.BOOL
        self.k.CreateToolhelp32Snapshot.argtypes=[W.DWORD,W.DWORD]
        self.k.CreateToolhelp32Snapshot.restype=W.HANDLE
        class Perf(C.Structure):
            _fields_=[(v,C.c_longlong) for v in ('idle','kernel','user','dpc','interrupt')]+[('count',W.ULONG)]
        self.Perf=Perf;self.previous_cpu=None
        self.nt=C.WinDLL('ntdll').NtQuerySystemInformation
        self.nt.argtypes=[W.ULONG,C.c_void_p,W.ULONG,C.POINTER(W.ULONG)];self.nt.restype=W.LONG

    def info(self,pid):
        h=self.k.OpenProcess(0x1000,False,pid)
        if not h:return dict(pid=pid,alive=False)
        try:
            code=W.DWORD();self.k.GetExitCodeProcess(h,C.byref(code))
            p,s=C.c_size_t(),C.c_size_t();self.k.GetProcessAffinityMask(h,C.byref(p),C.byref(s))
            times=[W.FILETIME() for _ in range(4)]
            self.k.GetProcessTimes(h,*(C.byref(t) for t in times))
            return dict(pid=pid,alive=code.value==259,priority=self.k.GetPriorityClass(h),
                        affinity=p.value,system_affinity=s.value,
                        cpu_seconds=sum((t.dwHighDateTime<<32)+t.dwLowDateTime for t in times[2:])/1e7)
        finally:self.k.CloseHandle(h)

    def descendants(self,pid):
        snap=self.k.CreateToolhelp32Snapshot(2,0)
        if snap==C.c_void_p(-1).value:raise C.WinError(C.get_last_error())
        processes=[]
        try:
            e=self.Entry();e.size=C.sizeof(e)
            ok=self.k.Process32FirstW(snap,C.byref(e))
            while ok:
                processes.append(dict(pid=e.pid,parent=e.parent,name=e.name))
                ok=self.k.Process32NextW(snap,C.byref(e))
        finally:self.k.CloseHandle(snap)
        owned={pid}
        while True:
            more={p['pid'] for p in processes if p['parent'] in owned}
            if more<=owned:break
            owned|=more
        return [p for p in processes if p['pid'] in owned and p['pid']!=pid]

    def loads(self):
        perf=(self.Perf*(os.cpu_count() or 1))();length=W.ULONG()
        if self.nt(8,C.byref(perf),C.sizeof(perf),C.byref(length))<0:return {}
        now=[(p.idle,p.kernel+p.user) for p in perf];old=self.previous_cpu;self.previous_cpu=now
        if old is None:return {}
        return {i:max(0,min(1,1-(idle-old[i][0])/(total-old[i][1])))
                for i,(idle,total) in enumerate(now) if total>old[i][1]}

    def move(self,pid,mask):
        h=self.k.OpenProcess(0x1200,False,pid)
        if not h:raise C.WinError(C.get_last_error())
        try:
            if self.k.GetPriorityClass(h)!=0x40:raise RuntimeError('Refusing to modify a non-idle process')
            if not self.k.SetProcessAffinityMask(h,mask):raise C.WinError(C.get_last_error())
        finally:self.k.CloseHandle(h)

    def research_busy(self):
        # The same named mutex protects both the console and arcade workers.
        h=self.k.CreateMutexW(None,False,'Local\\1943hybrid_console_research_single_worker')
        if not h:return True
        exists=C.get_last_error()==183
        self.k.CloseHandle(h)
        return exists


def restart_candidate(queue,root):
    current=queue.get('current')
    if not isinstance(current,dict) or current.get('state') not in ('running','analysing','complete'):return False
    if (root/'PAUSAR.txt').exists() or queue.get('complete',0)>=queue.get('total',0):return False
    dest=root/'campaign'/current['rom']/f'D{current["difficulty"]:02d}'/f'P{current["players"]}'
    return recoverable_capture(dest,current)


class Progress:
    def __init__(self):self.key=None;self.frame=None;self.changed=None

    def observe(self,key,frame,mtime,now):
        delta=0
        if key!=self.key:
            self.key=key;self.changed=min(now,mtime)
        elif frame!=self.frame:
            delta=max(0,frame-(self.frame or 0));self.changed=now
        self.frame=frame
        age=max(0,now-self.changed)
        return dict(frame_delta=delta,seconds_without_frame_progress=round(age,1),stalled=age>=STALL)


def publish(data,queue):
    atomic(ROOT/'monitor.json',json.dumps(data,indent=2,ensure_ascii=False))
    esc=lambda x:html.escape(str(x))
    color='#ff9292' if data['health'] in ('stalled','error','queue_missing','unreadable') else '#9ce6b4'
    current=data.get('current') or {};live=data.get('capture') or {}
    if isinstance(current,dict):
        mode={1:'1P',2:'2P sozinho',3:'1P e 2P'}.get(current.get('players'),'—')
        current=f'{current.get("rom", "—")} / dificuldade {current.get("difficulty", "—")} / {mode}'
    page='<!doctype html><html lang="pt-BR"><meta charset="utf-8"><title>Monitor da coleta</title>'
    page+='<style>body{font:18px/1.5 system-ui;max-width:1000px;margin:32px auto;padding:0 20px;background:#111923;color:#eee}a{color:#91d6ff}dt{font-weight:bold}dd{margin-bottom:14px}.status{padding:18px;background:#23303d}</style>'
    page+=f'<h1>Monitor da coleta — {esc(queue.get("complete","?"))}/{esc(queue.get("total","?"))} concluídas</h1>'
    page+=f'<p class="status" style="color:{color}">{esc(data["message"])}</p>'
    page+=f'<p id="heartbeat" data-time="{data["checked_epoch"]}">Monitor verificado em {esc(data["checked_at"])}</p>'
    page+='<p>Use Atualizar para carregar uma leitura nova. O avanço é medido pelo número do quadro; a regravação do HTML não é considerada avanço.</p><dl>'
    for label,value in [('Campanha',current),('Fase',live.get('phase','—')),('Quadro confirmado',live.get('frame','—')),
                        ('Quadros desde a leitura anterior',data.get('frame_delta','—')),
                        ('Segundos sem avanço de quadro',data.get('seconds_without_frame_progress','—')),
                        ('Última gravação do estado',data.get('status_written','—')),
                        ('Bytes de RAM gravados',data.get('ram_bytes','—')),('Última recuperação',data.get('last_recovery','Nenhuma'))]:
        page+=f'<dt>{esc(label)}</dt><dd>{esc(value)}</dd>'
    page+='</dl><p><a href="index.html">Tabela das campanhas</a> · <a href="monitor.json">Dados do monitor</a> · <a href="monitor_eventos.jsonl">Histórico de alertas</a></p>'
    page+='''<script>function age(){const p=document.getElementById('heartbeat');const n=Date.now()/1000-Number(p.dataset.time);if(n>35){p.style.color='#ff9292';p.textContent='Esta leitura tem '+Math.floor(n)+' segundos. Clique em Atualizar para conferir o estado atual.';}}setInterval(age,1000);age();</script></html>'''
    atomic(ROOT/'monitor.html',page)


def main():
    native=Native();mutex=native.k.CreateMutexW(None,False,'Local\\1943hybrid_campaign_watchdog')
    if not mutex or C.get_last_error()==183:raise RuntimeError('Watchdog already running or mutex unavailable')
    progress=Progress();previous_health=None;last_move=0;last_recovery=None
    restart_times=[];started_queue=None
    def event(kind,**detail):
        try:
            with (ROOT/'monitor_eventos.jsonl').open('a',encoding='utf-8') as f:
                row=dict(time=stamp(),event=kind);row.update(detail)
                f.write(json.dumps(row,ensure_ascii=False)+'\n')
        except OSError as exc:print('Watchdog event logging delayed:',str(exc),file=sys.stderr,flush=True)
    event('watchdog_started',pid=os.getpid(),poll_seconds=INTERVAL,stall_seconds=STALL)
    try:
        while True:
            q=read_json(ROOT/'fila.json') or {};current=q.get('current');now=time.time()
            data=dict(checked_at=stamp(),checked_epoch=now,pid=os.getpid(),current=current,
                      health='waiting',message='Aguardando estado da fila.',last_recovery=last_recovery)
            try:
                loads=native.loads();alive=native.info(int(q.get('pid') or 0)).get('alive',False)
                if isinstance(current,dict) and current.get('state')=='running':
                    case=ROOT/'campaign'/current['rom']/f'D{current["difficulty"]:02d}'/f'P{current["players"]}'
                    status=read_json(case/'status.json')
                    if status is None:
                        data.update(health='unreadable',message='Estado da captura indisponível nesta leitura; sem confirmação de avanço.')
                    else:
                        mtime=(case/'status.json').stat().st_mtime
                        tracked=progress.observe(str(case),status['frame'],mtime,now)
                        data.update(tracked,capture=status,ram_bytes=(case/'ram.zlib').stat().st_size,
                                    status_written=datetime.datetime.fromtimestamp(mtime).astimezone().isoformat())
                        data.update(health='stalled' if tracked['stalled'] else 'capturing',
                                    message='ALERTA: captura sem avanço de quadro há pelo menos 60 segundos.' if tracked['stalled'] else 'Captura com gravação recente de quadros.')
                        if tracked['stalled'] and alive and now-last_move>=120:
                            owned=native.descendants(q['pid']);mames=[p for p in owned if p['name'].lower()=='1943h.exe']
                            if len(mames)==1:
                                m=mames[0];info=native.info(m['pid']);allowed=native.info(q['pid']).get('affinity',0)
                                current_cores=[i for i in loads if info.get('affinity',0)&(1<<i)]
                                candidates=[i for i in loads if allowed&(1<<i)]
                                best=min(candidates,key=loads.get) if candidates else None
                                if (info.get('priority')==0x40 and len(current_cores)==1 and best is not None
                                    and loads[current_cores[0]]>=.95 and loads[best]<=.70):
                                    parent=next((p for p in owned if p['pid']==m['parent']),None)
                                    if parent and parent['name'].lower()=='python.exe' and native.info(parent['pid']).get('priority')==0x40:
                                        mask=1<<best
                                        native.move(parent['pid'],mask);native.move(m['pid'],mask);last_move=now
                                        last_recovery=dict(time=stamp(),pid=m['pid'],old_core=current_cores[0],new_core=best,
                                                           qualification='Affinity only; original job CPU quota and idle priority preserved. Waiting for frame advance.')
                                        data['last_recovery']=last_recovery;event('affinity_recovery',**last_recovery)
                elif isinstance(current,dict) and current.get('state')=='analysing':
                    data.update(health='analysing',message='Conferindo os registros da campanha; nenhum novo emulador iniciado.')
                elif isinstance(current,dict) and current.get('state')=='complete':
                    data.update(health='transition',message='Campanha conferida; preparando a próxima execução.')
                elif q.get('total') and q.get('complete')==q['total']:
                    data.update(health='complete',message=f'{q["total"]} campanhas concluídas segundo a fila.')
                elif current=='Pausado entre campanhas.':
                    data.update(health='paused',message='Fila pausada entre campanhas.')
                elif current:
                    data.update(health='error',message=str(current))
                if q and not alive and data['health']!='complete':
                    data.update(health='queue_missing',message='ALERTA: coordenador da fila não está ativo.')
                    if started_queue is not None and started_queue.poll() is None:
                        data.update(health='recovering',message='Coordenador reiniciado; aguardando publicação do novo estado.')
                    elif native.research_busy():
                        data['message']='Coordenador ausente; aguardando o trabalhador ativo terminar antes de retomar a fila.'
                    elif restart_candidate(q,ROOT):
                        restart_times=[t for t in restart_times if now-t<3600]
                        if len(restart_times)<3 and (not restart_times or now-restart_times[-1]>=120):
                            with (ROOT/'fila_stdout.log').open('a',encoding='utf-8') as out,(ROOT/'fila_stderr.log').open('a',encoding='utf-8') as err:
                                started_queue=subprocess.Popen([sys.executable,'-u',str(BASE/'capture_scripts/dificuldades_fila.py')],
                                    cwd=BASE,stdout=out,stderr=err,creationflags=subprocess.CREATE_NO_WINDOW)
                            restart_times.append(now)
                            event('coordinator_restart',pid=started_queue.pid,previous_pid=q.get('pid'),current=current,
                                  qualification='No limited worker active; completed raw capture will be analysed, never replayed.')
                            data.update(health='recovering',message='Retomando o coordenador para conferir a campanha já gravada, sem repetir a partida.')
                        else:
                            data['message']='Coordenador ausente; limite de tentativas de retomada atingido ou em espera. Revisão necessária.'
                    else:
                        data['message']='Coordenador ausente. Captura incompleta, pausa ou parada para revisão: não será reiniciada automaticamente.'
                if data['health']!=previous_health:
                    event('health_changed',previous=previous_health,health=data['health'],current=current,
                          frame=(data.get('capture') or {}).get('frame'))
                    previous_health=data['health']
                publish(data,q)
            except Exception as exc:
                event('watchdog_error',error=str(exc));data.update(health='error',message='Falha na verificação: '+str(exc))
                publish(data,q)
            time.sleep(INTERVAL)
    finally:native.k.CloseHandle(mutex)


if __name__=='__main__':main()
