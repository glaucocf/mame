from pathlib import Path
import os,sys,subprocess
if os.getenv('CODEX_CPU_LIMITED_WORKER')!='1': raise SystemExit('usar tarefa_limitada.py')
base=Path(__file__).resolve().parents[1]
mame=Path('E:/Users/glauc/Emulador/MAME')
dest=base/'captures/1942_estudo'/sys.argv[1]
dest.mkdir(parents=True,exist_ok=False)
os.environ.update(D42=dest.as_posix(),N42=sys.argv[2],S42=sys.argv[3],F42=sys.argv[4])
cmd=[mame/'mame.exe','1942','-rompath',mame/'roms','-noreadconfig','-window','-video','none','-sound','none','-nothrottle','-skip_gameinfo','-noautosave','-frameskip','0','-autoboot_delay','0','-autoboot_script',base/'capture_scripts/m42.lua','-seconds_to_run',str(int(sys.argv[2])//59+12)]
with (dest/'mame.log').open('w') as log:
 p=subprocess.Popen(cmd,cwd=dest,stdout=log,stderr=subprocess.STDOUT,creationflags=subprocess.CREATE_NO_WINDOW)
 import time
 for i in range(30):
  if p.poll()!=None or ((dest/'progresso.csv').exists() and (dest/'progresso.csv').stat().st_size>0): break
  time.sleep(1)
 if p.poll()==None and not ((dest/'progresso.csv').exists() and (dest/'progresso.csv').stat().st_size>0): p.terminate()
 p.wait()
print((dest/'mame.log').read_text(errors='replace')[-900:])
if (dest/'progresso.csv').exists():print((dest/'progresso.csv').read_text()[-450:])
sys.exit(p.returncode)
