from pathlib import Path
import argparse,json,os,subprocess
BASE=Path(__file__).resolve().parents[1]
def run(rom,stage,frames,fire,delay):
    # Original full-context checkpoints; no changes to enemy HP or counters.
    checkpoints={
      ('1943h10111',1):7800,('1943h10111',6):73800,
      ('1943h11000',1):7800,('1943h11000',6):202200,
    }
    state=BASE/'captures'/rom/'catalogacao_01'/f'checkpoint_f{checkpoints.get((rom,stage),0):07d}.sta'
    if stage==3:state=BASE/'captures/matriz_colisoes_01'/rom/('M051.sta'if rom=='1943h10111'else'M053.sta')
    dest=BASE/'captures/percentual_01'/rom/f'fase_{stage:02d}_{"tiro"if fire else"sem_tiro"}_atraso{delay:04d}'
    dest.mkdir(parents=True,exist_ok=True)
    cfg=dict(dest=dest.as_posix(),frames=frames,fire=fire,delay=delay,weapon=16 if rom=='1943h10111'else 80)
    config=dest/'config.lua';config.write_text('return {'+','.join(k+'='+json.dumps(v)for k,v in cfg.items())+'}\n')
    args=[str(BASE/'1943h.exe'),rom,'-noreadconfig','-rompath','captures/laboratorio_inimigos_01/roms_suporte;roms','-state',str(state),'-frameskip','0','-noautoframeskip','-video','none','-sound','none','-noplugins','-nocheat','-skip_gameinfo','-cfg_directory',str(dest/'cfg'),'-autoboot_delay','0','-autoboot_script','capture_scripts/percentual_probe.lua','-nothrottle']
    with(dest/'mame.log').open('w')as log:
        subprocess.run(args,cwd=BASE,env={**os.environ,'PERCENT_CONFIG':str(config)},stdout=log,stderr=subprocess.STDOUT,timeout=120,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
    print(dest, (dest/'status.txt').read_text())
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--rom',default='1943h10111');p.add_argument('--fase',type=int,choices=(1,3,6),default=3);p.add_argument('--quadros',type=int,default=3000);p.add_argument('--tiro',action='store_true');p.add_argument('--atraso',type=int,default=61);a=p.parse_args()
    run(a.rom,a.fase,a.quadros,a.tiro,a.atraso)
