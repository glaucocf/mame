"""Validate Ayako HP-cycle chains and ship evidence, without emulation."""
import csv
import json
from pathlib import Path
import struct
import wave
from pce_inventario_final import DEST, section
from pce_fecha_entrega import state_records


def probe(ram):
    i=47
    return dict(phase=ram[0x83],type=ram[0x8c9+i],hp=ram[0x159b+i]|ram[0x15cb+i]<<8,
                flags=ram[0x9a9+i],collision=ram[0xa89+i],counter=ram[0x1b0b+i])


def chain(label,names,lab=None):
    rows=[];samples=[];cumulative=0;initial=None
    if lab:
        folder=DEST/'navios_lab'/lab/'button_0'
        initial=probe(section((folder/'start.state').read_bytes(),'BaseRAM'))
        raw=(folder/'ram.bin').read_bytes()
        for at in range(0,len(raw),8192):
            cumulative+=1
            samples.append((cumulative,lab,at//8192+1,probe(raw[at:at+8192])))
    for name in names:
        folder=DEST/'trechos'/name
        meta=json.loads((folder/'run.json').read_text())
        if initial is None:
            source=folder/'prepared.state' if (folder/'prepared.state').exists() else Path(meta['source'])
            initial=probe(section(source.read_bytes(),'BaseRAM'))
        last=0
        for frame,state in state_records(folder/'estados.zlib'):
            assert frame==last+1
            ram=section(state,'BaseRAM')
            assert len(ram)==8192 and len(section(state,'VRAM'))==65536
            cumulative+=1;last=frame
            samples.append((cumulative,name,frame,probe(ram)))
        assert last==meta['captured_frames']
        with wave.open(str(folder/'referencia_audio.wav'),'rb') as wav:
            assert wav.getnframes()==meta['audio_sample_frames']
            assert abs(wav.getnframes()/wav.getframerate()-last/meta['fps'])<1/meta['fps']
    previous=initial;deaths=[];counter_events=[]
    for cumulative,run,frame,item in samples:
        if item!=previous:
            rows.append(dict(cumulative_frame=cumulative,run=run,local_frame=frame,**item))
        if previous['hp']<32768 and item['hp']>=32768 and item['flags']&4:
            deaths.append(dict(cumulative_frame=cumulative,run=run,local_frame=frame,
                               hp_before=previous['hp'],hp_after_signed=item['hp']-65536,counter_before=previous['counter']))
        if item['counter']!=previous['counter'] and item['type']==initial['type']:
            counter_events.append(dict(frame=cumulative,before=previous['counter'],after=item['counter']))
        previous=item
    out=DEST/'navios_lab/consolidado'
    out.mkdir(parents=True,exist_ok=True)
    with (out/f'{label}_hp.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0]);writer.writeheader();writer.writerows(rows)
    result=dict(label=label,initial=initial,frames=cumulative,death_threshold_events=deaths,
                counter_events=counter_events,final=previous,
                minimum_damage_to_exhaust=(initial['hp']+1)+2048*(len(deaths)-1),
                caveat='minimum arithmetic threshold; excess damage on the lethal hit can be discarded; terminal HP reset is not another live bar')
    assert len(deaths)==3,(label,deaths)
    assert previous['phase']!=initial['phase']
    (out/f'{label}.json').write_text(json.dumps(result,indent=2))
    print(label,':',len(deaths),'exhaustions; minimum damage',result['minimum_damage_to_exhaust'],
          'death frames',[d['cumulative_frame'] for d in deaths],
          'phase',initial['phase'],'->',previous['phase'],flush=True)
    return result


def main():
    results=[chain('ayako_I',['ayako_I_laser_01','ayako_I_laser_02']),
             chain('ayako_III',['ayako_III_laser_01','ayako_III_laser_02']),
             chain('ayako_KAI',['ayako_kai_destruicao_01','ayako_kai_ciclo_02_01',
                                'ayako_kai_ciclo_03_01','ayako_kai_ciclo_04_01'],lab='ayako_kai_centro_01')]
    (DEST/'navios_lab/consolidado/ciclos.json').write_text(json.dumps(results,indent=2))


if __name__=='__main__':main()
