"""One native emulator at a time, inherited CPU quota; no enemy/item writes."""
from pathlib import Path
import argparse,hashlib,json,os,shutil,subprocess,sys,time
BASE=Path(__file__).resolve().parents[1]

def run():
    p=argparse.ArgumentParser();p.add_argument('rom');p.add_argument('difficulty',type=int);p.add_argument('players',type=int)
    p.add_argument('--pilot',action='store_true');p.add_argument('--frames',type=int,default=1000000);p.add_argument('--name',default='campaign')
    a=p.parse_args()
    if os.environ.get('CODEX_CPU_LIMITED_WORKER')!='1':raise RuntimeError('Use tarefa_limitada.py to enforce CPU quota before startup')
    dest=BASE/'captures/dificuldades_01'/a.name/a.rom/f'D{a.difficulty:02d}'/f'P{a.players}'
    dest.mkdir(parents=True,exist_ok=False)
    collector=dest/'coletor_utilizado.lua'
    shutil.copyfile(BASE/'capture_scripts/dificuldades_coleta.lua',collector)
    meta=dict(rom=a.rom,difficulty=a.difficulty,dip_value=16-a.difficulty,players=a.players,pilot=a.pilot,frames=a.frames,
              frameskip=0,invincible='F214/F294=02 only for active requested players',energy='natural writes logged; conditional emergency refill below9',
              frame_convention='RAM n is the frame-notifier snapshot; inputs n apply after it; native taps labelled n occur before RAM n+1',
              system_inputs='Coin1 pulses at frames300/310/320; requested Start1/Start2 held360..364; three credits inserted in all modes',
              items='normal joystick interception, no item or enemy memory forcing',
              secret_condition_logging='Read-only taps: cat E00E at fixed native helper; Mobi E009 at bank4 PC834E, eligibility and free-slot count; actual creation must be linked separately',
              p2_solo='one-time clear of P1 player records before takeoff, since native Start2 starts both; no rank/enemy writes',frame_input='inputs.bin: uint32 frame + uint8 P1 + uint8 P2',
              collector_sha256=hashlib.sha256(collector.read_bytes()).hexdigest(),
              ram_format='uint32 frame + D000-D806 + E000-FFFF, 10251 bytes',dma_format='uint32 frame + uint8 layers + uint8 control + 4096 sprite bytes')
    (dest/'metadados.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    env=dict(os.environ,DIFF_DEST=dest.as_posix(),DIFF_LEVEL=str(a.difficulty),DIFF_PLAYERS=str(a.players),DIFF_FRAMES=str(a.frames),DIFF_PILOT='1' if a.pilot else '0')
    args=[str(BASE/'1943h.exe'),a.rom,'-noreadconfig','-rompath','roms','-nothrottle','-frameskip','0','-noautoframeskip','-numprocessors','1',
          '-video','none','-sound','none','-noplugins','-nocheat','-skip_gameinfo','-cfg_directory',str(dest/'cfg'),'-nvram_directory',str(dest/'nvram'),
          '-autoboot_delay','0','-autoboot_script',str(collector)]
    started=time.monotonic()
    with (dest/'mame.log').open('w',encoding='utf-8') as log:
        result=subprocess.run(args,cwd=BASE,env=env,stdout=log,stderr=subprocess.STDOUT)
    print('Elapsed',round(time.monotonic()-started,2),'seconds;',dest,flush=True)
    print((dest/'mame.log').read_text(errors='replace')[-3500:],flush=True)
    status=json.loads((dest/'status.json').read_text()) if (dest/'status.json').exists() else dict(state='missing_status')
    print(json.dumps(status),flush=True)
    return 0 if result.returncode==0 and status['state'] in ('pilot_complete','campaign_complete') else 1

if __name__=='__main__':sys.exit(run())
