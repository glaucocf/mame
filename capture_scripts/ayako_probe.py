from pathlib import Path
import argparse,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
BASE=Path(__file__).resolve().parents[1]
def run(rom,mode='observe',x=96,weapon=0,stage=3,manual=False,hide_bg=False):
 parent=BASE/'captures/ayako_02'/rom
 if stage!=3:parent=parent/f'fase_{stage:02d}'
 dest=parent/('sessao_sem_bg'if hide_bg else'sessao')if manual else parent/(mode if mode=='observe'else f'{mode}_x{x:03d}_w{weapon:02X}');dest.mkdir(parents=True,exist_ok=True)
 state=BASE/'captures/matriz_colisoes_01'/rom/('M051.sta'if rom=='1943h10111'else'M053.sta')
 if stage!=3:
  start={('1943h10111',9):115200,('1943h10111',14):179400,('1943h11000',9):243600,('1943h11000',14):307800}[rom,stage]
  state=BASE/'captures'/rom/'catalogacao_01'/f'checkpoint_f{start:07d}.sta'
 cfg=dict(dest=dest.as_posix(),frames=12 if mode=='hitboxes'else (2700 if rom=="1943h11000"else 900)if weapon in(16,80)else 360,fire=mode in('attack','destroy'),hitbox_detail=mode=='hitboxes',weapon=weapon,stage=stage)
 cfg.update(manual=manual or mode=="interface",autoexit=mode=="interface",hide_bg=hide_bg,rom=rom,checkpoint=state.as_posix())
 if mode=="interface":cfg["frames"]=45
 if manual:cfg.update(frames=0,fire=False)
 elif mode not in('observe','hitboxes'):cfg['player_x']=x
 def lua(v):return str(v).lower()if isinstance(v,bool)else str(v)if isinstance(v,int)else json.dumps(v)
 config=dest/'config.lua';config.write_text('return {'+','.join(f'{k}={lua(v)}'for k,v in cfg.items())+'}\n')
 args=[str(BASE/'1943h.exe'),rom,'-noreadconfig','-rompath','captures/laboratorio_inimigos_01/roms_suporte;roms','-state',str(state),'-frameskip','0','-noautoframeskip','-video','none','-sound','none','-noplugins','-nocheat','-skip_gameinfo','-cfg_directory',str(dest/'cfg'),'-autoboot_delay','0','-autoboot_script','capture_scripts/ayako_probe.lua']
 if manual:
  at=args.index('-video');args=args[:at]+args[at+2:];args=args+['-throttle','-window','-nomaximize','-resolution','672x768']
  log=(dest/'mame.log').open('w');subprocess.Popen(args,cwd=BASE,env={**os.environ,'AYAKO_CONFIG':str(config)},stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW);log.close();print('Aberto:',dest);return dest
 args+=['-nothrottle']
 with(dest/'mame.log').open('w')as log:subprocess.run(args,cwd=BASE,env={**os.environ,'AYAKO_CONFIG':str(config)},stdout=log,stderr=subprocess.STDOUT,timeout=90,check=True,creationflags=subprocess.CREATE_NO_WINDOW)
 assert 'resultado=ok'in(dest/'status.txt').read_text();print(rom,stage,mode,x,weapon,'done',flush=True)
 return dest
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--attack',action='store_true');p.add_argument('--later-stages',action='store_true');p.add_argument('--destroy',action='store_true');p.add_argument('--abrir',action='store_true');p.add_argument('--rom',choices=['1943h10111','1943h11000'],default='1943h10111');p.add_argument('--fase',type=int,choices=[3,9,14],default=3);p.add_argument('--sem-bg',action='store_true');a=p.parse_args()
 if a.abrir:run(a.rom,stage=a.fase,manual=True,hide_bg=a.sem_bg);raise SystemExit
 jobs=[(r,'attack',x,w)for r in('1943h10111','1943h11000')for x in(48,72,96,112,144,168,192)for w in(0,)]if a.attack else [(r,'observe',96,0)for r in('1943h10111','1943h11000')]
 if a.later_stages:jobs=[(r,m,x,0,stage)for r in('1943h10111','1943h11000')for stage in(9,14)for m,x in [('observe',96)]+[('attack',v)for v in(48,72,96,112,144,168,192)]]
 if a.destroy:jobs=[(r,'destroy',112,16 if r=='1943h10111'else 80,stage)for r in('1943h10111','1943h11000')for stage in(3,9,14)]
 with ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(lambda j:run(*j),jobs))
