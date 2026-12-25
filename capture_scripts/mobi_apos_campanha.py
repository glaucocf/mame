"""Light coordinator: wait for the deliberate queue pause, run one limited audit, resume."""
from pathlib import Path
import json,os,subprocess,sys,time
BASE=Path(__file__).resolve().parents[1];ROOT=BASE/'captures/dificuldades_01'
TOKEN='Pausa Mobi:'

def main():
    while True:
        try:q=json.loads((ROOT/'fila.json').read_text())
        except (OSError,ValueError):time.sleep(10);continue
        if q.get('paused') and q.get('current')=='Pausado entre campanhas.':break
        time.sleep(10)
    pause=ROOT/'PAUSAR.txt'
    if not pause.exists() or not pause.read_text().startswith(TOKEN):raise RuntimeError('Pause ownership changed; audit not started')
    with (ROOT/'mobi_auditoria.log').open('w',encoding='utf-8') as log:
        result=subprocess.run([sys.executable,str(BASE/'capture_scripts/console_refs/tarefa_limitada.py'),
            '--seconds','600','--build-processes','8',str(BASE/'capture_scripts/mobi_levantamento.py')],
            cwd=BASE,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
    if result.returncode:raise RuntimeError('Mobi audit failed; campaign queue remains paused')
    if pause.exists() and pause.read_text().startswith(TOKEN):pause.unlink()
    print('Mobi audit complete; original queue resumed.',flush=True)

if __name__=='__main__':main()
