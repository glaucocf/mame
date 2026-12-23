"""A bounded replay of an existing PCE state: audio + full state every frame.

Run only via tarefa_limitada.py. Audio is gameplay reference including effects,
not an isolated soundtrack. Energy assistance is conditional and logged.
"""
import argparse
import csv
import ctypes as C
import hashlib
import json
from pathlib import Path
import struct
import wave
import zlib
from pce_inventario_final import BASE, DEST, section
from pce_core import PCE


class Geometry(C.Structure):
    _fields_ = [(n, C.c_uint) for n in ('base_width', 'base_height', 'max_width', 'max_height')] + [('aspect_ratio', C.c_float)]


class Timing(C.Structure):
    _fields_ = [('fps', C.c_double), ('sample_rate', C.c_double)]


class AVInfo(C.Structure):
    _fields_ = [('geometry', Geometry), ('timing', Timing)]


def capture(source, name, frames, fire, track_slot=None, weapon=None, level=2, stop_change=False, keep_player=False, track_offset=0):
    if not 1 <= frames <= 1800:
        raise ValueError('Use separate runs of at most 1800 frames.')
    source = source.resolve()
    initial = source.read_bytes()
    phase = section(initial, 'BaseRAM')[0x83]
    dest = DEST / 'trechos' / name
    dest.mkdir(parents=True, exist_ok=False)
    meta = dict(status='incomplete', source=str(source), source_sha256=hashlib.sha256(initial).hexdigest(),
                phase_start=phase, requested_frames=frames, frameskip=0,
                inputs='held fire (libretro joypad B / id 0)' if fire else 'no buttons',
                fire_button_id=0 if fire else None,
                assistance='conditional energy rescue: positive energy below 24 -> 64; logged',
                audio='native stereo gameplay mix, includes sound effects, not isolated music',
                stream_record='little-endian uint32 local frame, uint32 state size, full serialized state; zlib',
                source_files_changed=False)
    meta['controlled_setup']=dict(track_slot=track_slot,weapon=weapon,level=level if weapon is not None else None,
                                  player_initial_x_y='target X, Y210; energy112' if track_slot is not None and not keep_player else None,
                                  track_offset_x=track_offset,
                                  stop_on_phase_change=stop_change,enemy_hp_writes=False)
    meta['controlled_setup']['preserve_existing_player_state']=keep_player
    manifest = dest / 'run.json'
    manifest.write_text(json.dumps(meta, indent=2), encoding='utf-8')
    core = PCE('E:/Users/glauc/Emulador/PCE/HuCard/1943_Kai_(J).pce', dest)
    try:
        core.restore(initial)
        ptr = core.lib.retro_get_memory_data(2)
        if track_slot is not None and not keep_player:
            ram=core.ram()
            target=((ram[0x10a9+track_slot] | ram[0x1119+track_slot]<<8)&511)+track_offset
            C.c_ubyte.from_address(ptr+0x1089).value=min(240,max(16,target))
            C.c_ubyte.from_address(ptr+0x10f9).value=0
            C.c_ubyte.from_address(ptr+0x11d9).value=210
            C.c_ubyte.from_address(ptr+0x1548).value=112
        if weapon is not None:
            C.c_ubyte.from_address(ptr+0x153f).value=weapon
            C.c_ubyte.from_address(ptr+0x1557).value=level
            C.c_ubyte.from_address(ptr+0x1551).value=153
        if track_slot is not None or weapon is not None:
            (dest/'prepared.state').write_bytes(core.state())
        info = AVInfo()
        core.lib.retro_get_system_av_info.argtypes = [C.POINTER(AVInfo)]
        core.lib.retro_get_system_av_info(C.byref(info))
        if not (8000 <= info.timing.sample_rate <= 192000 and 40 < info.timing.fps < 70):
            raise ValueError(f'Invalid AV timing: {info.timing.fps}, {info.timing.sample_rate}')
        audio_frames = 0
        nonzero = False
        ptr = core.lib.retro_get_memory_data(2)
        with wave.open(str(dest / 'referencia_audio.wav'), 'wb') as wav, \
                (dest / 'estados.zlib').open('wb') as stream, \
                (dest / 'eventos.csv').open('w', newline='') as events:
            wav.setnchannels(2)
            wav.setsampwidth(2)
            wav.setframerate(round(info.timing.sample_rate))
            def write_audio(raw, count):
                nonlocal audio_frames, nonzero
                wav.writeframesraw(raw)
                audio_frames += count
                nonzero = nonzero or any(raw)
            @C.CFUNCTYPE(C.c_size_t, C.c_void_p, C.c_size_t)
            def batch(data, count):
                write_audio(C.string_at(data, count * 4), count)
                return count
            @C.CFUNCTYPE(None, C.c_short, C.c_short)
            def sample(left, right):
                write_audio(struct.pack('<hh', left, right), 1)
            core.callbacks.extend((batch, sample))
            core.lib.retro_set_audio_sample_batch(batch)
            core.lib.retro_set_audio_sample(sample)
            writer = csv.writer(events)
            writer.writerow(('local_frame', 'event', 'before', 'after'))
            compressor = zlib.compressobj(3)
            last_phase = phase
            for frame in range(1, frames + 1):
                energy = C.c_ubyte.from_address(ptr + 0x1548)
                if 0 < energy.value < 24:
                    writer.writerow((frame, 'energy_1548', energy.value, 64))
                    energy.value = 64
                keys={0} if fire else set()
                if track_slot is not None:
                    ram=core.ram()
                    target=((ram[0x10a9+track_slot] | ram[0x1119+track_slot]<<8)&511)+track_offset
                    target=min(240,max(16,target))
                    if ram[0x1089]<target-4: keys.add(7)
                    elif ram[0x1089]>target+4: keys.add(6)
                core.step(keys)
                state = core.state()
                ram = core.ram()
                stream.write(compressor.compress(struct.pack('<II', frame, len(state)) + state))
                if ram[0x83] != last_phase:
                    writer.writerow((frame, 'phase_0083', last_phase, ram[0x83]))
                    last_phase = ram[0x83]
                ended=stop_change and ram[0x83]!=phase
                if frame == 1 or frame % 60 == 0 or frame == frames or ended:
                    (dest / f'f{frame:06d}.state').write_bytes(state)
                    core.snapshot(dest / f'f{frame:06d}.png')
                if ended:
                    break
            stream.write(compressor.flush())
        meta.update(status='complete', captured_frames=frame, phase_end=last_phase,
                    fps=info.timing.fps, sample_rate=info.timing.sample_rate,
                    audio_sample_frames=audio_frames, audio_nonzero=nonzero)
        manifest.write_text(json.dumps(meta, indent=2), encoding='utf-8')
        if audio_frames == 0 or not nonzero:
            raise ValueError('No nonzero audio was captured; see run.json')
        print(json.dumps(meta), flush=True)
    finally:
        core.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--state', type=Path, required=True)
    parser.add_argument('--name', required=True)
    parser.add_argument('--frames', type=int, default=900)
    parser.add_argument('--fire', action='store_true')
    parser.add_argument('--track-slot',type=int,choices=range(48))
    parser.add_argument('--weapon',type=int,choices=range(5))
    parser.add_argument('--level',type=int,choices=range(5),default=2)
    parser.add_argument('--stop-on-phase-change',action='store_true')
    parser.add_argument('--keep-player-state',action='store_true')
    parser.add_argument('--track-offset-x',type=int,default=0)
    args = parser.parse_args()
    capture(args.state, args.name, args.frames, args.fire,args.track_slot,args.weapon,args.level,args.stop_on_phase_change,args.keep_player_state,args.track_offset_x)
