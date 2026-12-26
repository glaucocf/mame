"""Choque físico com AYAKO, isolado dos ensaios de tiro. Não salva o estado alterado."""
from pathlib import Path
import csv,json,os,subprocess,sys
BASE=Path(__file__).resolve().parents[1]
OUT=BASE/'captures/ayako_contato'
STAGES={3:None,9:(115200,243600),14:(179400,307800)}
ROMS=['1943h10111','1943h11000']
CASES={'limites':(-1,-1,0,0),'integra':(-1,-1,0,0),'fraca':(1,64,0,0),'igual':(8,64,0,0),'excesso':(9,64,0,0),
       'limite':(32,64,0,0),'escolta':(-1,64,1,0),'ultimo':(1,64,0,1),'escolta3':(-1,64,3,0)}
def run(rom,s,case):
    i=ROMS.index(rom)
    game=['1943h10000','1943h11111'][i]
    trace=BASE/f'captures/dificuldades_01/campaign/{game}/D08/P1/analise.json'
    meta=json.loads(trace.read_text(encoding='utf-8-sig'))
    assert meta['program_sha256'][game]==meta['program_sha256'][rom]
    if s==3:state=BASE/'captures/matriz_colisoes_01'/rom/['M051.sta','M053.sta'][i]
    else:state=BASE/'captures'/rom/'catalogacao_01'/f'checkpoint_f{STAGES[s][i]:07}.sta'
    hp,energy,escort,cycles=CASES[case]
    folder=OUT/rom/f'fase_{s:02}'/case
    folder.mkdir(exist_ok=True,parents=True)
    env=dict(os.environ,AY_PATH=folder.as_posix(),AY_HP=str(hp),AY_EN=str(energy),AY_ESC=str(escort),AY_CYC=str(cycles),AY_REF=str([0xaba5,0xac71][i]))
    args=[str(BASE/'1943h.exe'),rom,'-noreadconfig','-rompath','captures/laboratorio_inimigos_01/roms_suporte;roms',
          '-state',str(state),'-frameskip','0','-noautoframeskip','-video','none','-sound','none','-noplugins',
          '-nocheat','-skip_gameinfo','-cfg_directory',str(folder/'cfg'),'-autoboot_delay','0','-autoboot_script',
          'capture_scripts/ayako_limites.lua' if case=='limites' else 'capture_scripts/ayako_contato.lua','-nothrottle']
    with (folder/'mame.log').open('w') as log:
        subprocess.run(args,cwd=BASE,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=60,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    status=(folder/'resultado.txt').read_text()
    print(rom,s,case,status,flush=True)
    assert status=='ok'
if __name__=='__main__':
    if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1':raise SystemExit('Use tarefa_limitada.py')
    for s in STAGES:
        for rom in ROMS:
            for case in CASES:
                if case not in ('limites','integra','fraca') and s!=3:continue
                if sys.argv[1:] and case not in sys.argv[1:]:continue
                run(rom,s,case)
