"""MAME headless, sempre uma instância de cada vez sob tarefa_limitada.py."""
from pathlib import Path
import os,subprocess,sys
BASE=Path(__file__).resolve().parents[1]
ROOT=BASE/'captures/daihiryu_contato'
ROMS=('1943h10000','1943h11111')
STAGES=(6,11)
def run(rom,stage,mode):
    old=BASE/f'captures/dificuldades_01/campaign/{rom}/D08/P1'
    folder=ROOT/rom/f'fase_{stage:02}'
    folder.mkdir(parents=True,exist_ok=True)
    state=next(old.glob(f'fase_{stage:02}_*.sta'))
    if mode in ('testes','extras'):
        state=next(folder.glob('amostra_*.sta'))
    env=dict(os.environ,DAI_DIR=folder.as_posix(),DAI_ROM=rom,DAI_STAGE=str(stage),DAI_MODE=mode)
    args=[str(BASE/'1943h.exe'),rom,'-noreadconfig','-rompath','roms','-state',str(state),'-frameskip','0',
          '-noautoframeskip','-numprocessors','1','-video','none','-sound','none','-noplugins','-nocheat',
          '-skip_gameinfo','-cfg_directory',str(folder/'cfg'),'-autoboot_delay','0','-autoboot_script',
          'capture_scripts/daihiryu_contato.lua','-nothrottle']
    print(rom,stage,mode,flush=True)
    with (folder/(mode+'.log')).open('w') as log:
        subprocess.run(args,cwd=BASE,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=215,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    result=(folder/(mode+'.txt')).read_text()
    print(result,flush=True)
    assert result.startswith('ok')
if __name__=='__main__':
    if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('Use tarefa_limitada.py')
    for i,rom in enumerate(ROMS):
        for s in STAGES:
            if len(sys.argv)>2 and str(i)+'-'+str(s) not in sys.argv[2:]:continue
            run(rom,s,sys.argv[1])
