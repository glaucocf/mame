from pathlib import Path
import argparse,concurrent.futures,os,subprocess,sys
BASE=Path(__file__).resolve().parents[2];TOOLS=Path(__file__).resolve().parent
def pce(stage):
 cmd=[sys.executable,str(TOOLS/'pce_collect.py'),'--stage',str(stage),'--frames','18000','--run','coleta_01']
 subprocess.run(cmd,cwd=BASE,check=True,timeout=180,creationflags=subprocess.CREATE_NO_WINDOW)
def nes(region='U',frames=2400,video='none',run='boot_03',phase=None,mapping=False):
 dest=BASE/'captures/referencias_consoles_01'/f'nes_{region.lower()}'/run;dest.mkdir(parents=True,exist_ok=True)
 env={**os.environ,'REF_OUT':dest.as_posix(),'REF_FRAMES':str(frames),'REF_MENU':'0','REF_MAP':'1'if mapping else'0'}
 if phase is not None:env['REF_PHASE']=str(phase)
 cmd=['E:/laragon/megazord/mame0288b_x64/mame.exe','nes','-cart',f'E:/Users/glauc/Emulador/NES/Roms/1943 ({region}).nes','-video',video,'-sound','none','-nothrottle','-frameskip','0','-noautoframeskip','-skip_gameinfo','-noplugins','-nocheat','-cfg_directory',str(dest/'cfg'),'-autoboot_delay','0','-autoboot_script',str(TOOLS/'nes_capture.lua')]
 if video!='none':cmd+=['-window','-nomaximize','-resolution','512x480']
 startup=subprocess.STARTUPINFO();startup.dwFlags|=subprocess.STARTF_USESHOWWINDOW;startup.wShowWindow=0
 with(dest/'mame.log').open('w')as f:subprocess.run(cmd,cwd='E:/laragon/megazord/mame0288b_x64',env=env,stdout=f,stderr=subprocess.STDOUT,check=True,timeout=180,startupinfo=startup,creationflags=subprocess.CREATE_NO_WINDOW)
 print(dest,flush=True)
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--pce',action='store_true');p.add_argument('--nes',choices=('U','J'));p.add_argument('--video',default='none');p.add_argument('--run',default='boot_03');p.add_argument('--frames',type=int,default=2400);p.add_argument('--phase',type=lambda s:int(s,0));p.add_argument('--mapping',action='store_true');a=p.parse_args()
 if a.pce:
  with concurrent.futures.ThreadPoolExecutor(max_workers=2)as pool:list(pool.map(pce,range(1,13)))
 if a.nes:nes(a.nes,a.frames,a.video,a.run,a.phase,a.mapping)
