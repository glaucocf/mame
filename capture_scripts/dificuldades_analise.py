"""Bounded-memory analysis of native frame traces and exploratory Z80 evidence."""
from pathlib import Path
import argparse, collections, csv, hashlib, json, struct, zipfile, zlib

BASE = Path(__file__).resolve().parents[1]
ROOT = BASE / 'captures/dificuldades_01'
ANALYSER_SOURCE=Path(__file__).read_bytes()


def static():
    rows, routines = [], {}
    signature = bytes.fromhex('DD7E06D6013005DD360600C9DD7706D608')
    for rom, table in [('1943h10000', 0x096A), ('1943h11111', 0x08CA)]:
        directory = ROOT / 'disassembly' / rom
        fixed = (directory / 'fixed.bin').read_bytes()
        for level in range(1, 17):
            values = fixed[table + (level-1)*4:table + level*4]
            rows.append(dict(rom=rom, difficulty=level, dip=16-level,
                             table=f'{table:04X}', E1D0_E1D4=values[0], E1D1=values[1],
                             E1D2_E1D6=values[2], E1D3=values[3]))
        hits = []
        for bank in range(8):
            data = (directory / f'bank{bank}.bin').read_bytes()
            offset = data.find(signature)
            while offset >= 0:
                hits.append(dict(bank=bank, start=0x8000+offset,
                                 write=0x8000+offset+12, tap_pc=0x8000+offset+15))
                offset = data.find(signature, offset+1)
        routines[rom] = hits
    with (ROOT / 'parametros_dificuldade.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, rows[0].keys()); writer.writeheader(); writer.writerows(rows)
    (ROOT / 'rotinas_energia.json').write_text(json.dumps(routines, indent=2), encoding='utf-8')
    print(json.dumps(routines), flush=True)


def records(path, size):
    decoder, pending = zlib.decompressobj(), b''
    with path.open('rb') as f:
        while packed := f.read(32768):
            # Input block is small; never inflate an entire campaign in memory.
            pending += decoder.decompress(packed)
            count = len(pending) // size
            for offset in range(0, count*size, size):
                yield pending[offset:offset+size]
            pending = pending[count*size:]
    pending += decoder.flush()
    if not decoder.eof or pending or decoder.unused_data:
        raise ValueError(f'Incomplete or malformed stream: {path}')


def comparative_tables(dest, result, actors):
    groups=collections.defaultdict(list)
    for actor in actors:
        model=(actor.get('catalog') or {}).get('model')
        constructor=actor.get('constructor') or {}
        key=model or f"?{constructor.get('bank','')}:{constructor.get('pc','')}"
        groups[(actor['stage_raw']+1,key)].append(actor)
    rows=[]
    for (stage,model),instances in sorted(groups.items()):
        rows.append(dict(rom=result['metadata']['rom'],difficulty=result['metadata']['difficulty'],players=result['metadata']['players'],
            stage=stage,model=model,instances=len(instances),
            first_frame=min(v['first_frame'] for v in instances),last_frame=max(v['last_frame'] for v in instances),
            initial_field0B=' '.join(map(str,sorted({v['field0B_initial'] for v in instances}))),
            min_lifetime=min(v['last_frame']-v['first_frame']+1 for v in instances),
            max_lifetime=max(v['last_frame']-v['first_frame']+1 for v in instances),
            qualification='Raw field0B, not universal HP; catalogue labels require visual qualification.'))
    with (dest/'modelos_resumo.csv').open('w',newline='',encoding='utf-8-sig') as f:
        if rows:
            writer=csv.DictWriter(f,rows[0].keys());writer.writeheader();writer.writerows(rows)
    if not result['complete']: return
    campaigns=[]; model_files=[]
    for path in sorted((ROOT/'campaign').glob('*/*/*/analise.json')):
        data=json.loads(path.read_text(encoding='utf-8'))
        if not data['complete']:continue
        m=data['metadata']
        campaigns.append(dict(rom=m['rom'],difficulty=m['difficulty'],players=m['players'],frames=data['frames'],
            initial_energy_1P=data['initial_energy']['1'],initial_energy_2P=data['initial_energy']['2'],
            capacities=' '.join(sorted(data['capacity_samples'],key=int)),
            natural_decay_intervals=' '.join(map(str,sorted({v['frames'] for v in data['natural_energy_intervals']}))),
            confirmed_pickup_effects=data['confirmed_pickup_effects'],actor_instances=data['actor_instances'],
            enemy_projectiles=data['enemy_projectile_instances'],path=path.parent.relative_to(ROOT).as_posix()))
        model_files.append(path.parent/'modelos_resumo.csv')
    with (ROOT/'comparacao_campanhas.csv').open('w',newline='',encoding='utf-8-sig') as f:
        if campaigns:
            writer=csv.DictWriter(f,campaigns[0].keys());writer.writeheader();writer.writerows(campaigns)
    with (ROOT/'comparacao_modelos.csv').open('w',newline='',encoding='utf-8-sig') as f:
        writer=csv.writer(f); header=False
        for path in model_files:
            if not path.exists():continue
            with path.open(encoding='utf-8-sig',newline='') as source:
                reader=csv.reader(source); columns=next(reader,None)
                if not columns:continue
                if not header:writer.writerow(columns);header=True
                writer.writerows(reader)


def analyse(dest):
    (dest/'analisador_utilizado.py').write_bytes(ANALYSER_SOURCE)
    meta = json.loads((dest / 'metadados.json').read_text(encoding='utf-8'))
    status = json.loads((dest / 'status.json').read_text(encoding='utf-8'))
    routines = json.loads((ROOT / 'rotinas_energia.json').read_text())
    decay_pcs = {(r['bank'], r['tap_pc']) for r in routines[meta['rom']]}
    counters = collections.Counter(); stage_events = []; energy = []; items = []; confirmed_effects=[]
    secret_conditions=[]
    constructors={}; pending_spawns=collections.defaultdict(dict); projectile_sources=collections.defaultdict(dict)
    cross_rom='1943h10111' if meta['rom']=='1943h10000' else '1943h11000'
    catalog=BASE/'captures'/cross_rom/'catalogacao_01/analise/modelos.csv'
    programs={}
    for rom in (meta['rom'],cross_rom):
        with zipfile.ZipFile(BASE/'roms'/f'{rom}.zip') as archive:
            programs[rom]=hashlib.sha256(b''.join(archive.read(name) for name in ('01.12d','02.13d','03.14d'))).hexdigest()
    matching_program=programs[meta['rom']]==programs[cross_rom]
    if matching_program:
        for model in csv.DictReader(catalog.open(encoding='utf-8-sig')):
            for pc in model['pc_apos_LDIR'].split():
                constructors[pc.upper()]=dict(model=model['modelo'],template=model['modelo_ROM'],
                    source_catalog=cross_rom,source_label=model['rotulo'],appearance='Source used crossed artwork; visual label not confirmed here.')
    fixed=(ROOT/'disassembly'/meta['rom']/'fixed.bin').read_bytes()
    dispatch=0x57E5 if meta['rom']=='1943h10000' else 0x58E6
    handlers=struct.unpack_from('<16H',fixed,dispatch)
    # Only writes inside actual native pickup handlers qualify. Initialisation,
    # emergency refill, timed expiration and a mere SFX do not.
    effect_pcs={}
    for subtype,start in enumerate(handlers[1:],1):
        if not 0x5800<=start<0x5B00: continue
        end=min([v for v in handlers if v>start]+[start+60])
        for pos in range(start,min(end,len(fixed)-4)):
            if fixed[pos:pos+3] in (b'\xfd\x77\x06',b'\xfd\x70\x06'):
                effect_pcs[pos+3]=dict(subtype=subtype,effect='energy',handler=f'{start:04X}')
            if fixed[pos:pos+3]==b'\xfd\x36\x51':
                effect_pcs[pos+4]=dict(subtype=subtype,effect='weapon',weapon=f'{fixed[pos+3]:02X}',handler=f'{start:04X}')
    last_decay = {}; intervals = collections.Counter(); interval_candidates=[]; active_items = {}
    for row in csv.DictReader((dest / 'eventos.csv').open(encoding='utf-8')):
        kind = row['event']; counters[kind] += 1
        frame, player, phase = (int(row[k]) for k in ('frame', 'player', 'phase'))
        before, value = int(row['before']), int(row['value'])
        if kind in ('cat_spawn_roll','mobi_spawn_roll'):
            secret_conditions.append(dict(item='Mobi-chan' if kind=='mobi_spawn_roll' else 'Gatinho da sorte',
                frame=frame,ram_frame_after=frame+1,stage_raw=phase,address=row['address'],
                before=before,value=value,eligible=(before&15)==(9 if kind=='mobi_spawn_roll' else 0),
                bank=int(row['bank']),pc=row['pc'],detail=row['detail'],
                qualification='Native condition test only; favorable value does not prove successful allocation or pickup.'))
        if kind=='object_state' and before==0 and value!=0:
            pending_spawns[frame][int(row['address'],16)-8]=dict(pc=row['pc'],bank=int(row['bank']),ix=row['ix'],iy=row['iy'],
                stage_raw=phase,bytes_on_state_write=row['detail'])
        if kind=='enemy_projectile_spawn':
            projectile_sources[frame][int(row['address'],16)-8]=dict(pc=row['pc'],bank=int(row['bank']),ix=row['ix'],iy=row['iy'])
        if kind in ('energy_native','weapon_native'):
            effect=effect_pcs.get(int(row['pc'],16))
            if effect and 0xF5C0<=int(row['ix'],16)<=0xFFE0 and int(row['iy'],16) in (0xF200,0xF280):
                confirmed_effects.append(dict(frame=frame,ram_frame_after_effect=frame+1,player=player,stage_raw=phase,actor=row['ix'],
                    before=before,value=value,pc=row['pc'],**effect))
        if kind == 'stage_enter':
            stage_events.append(dict(frame=frame, stage_raw=phase)); last_decay.clear()
        if kind.startswith('energy_'):
            natural = (kind == 'energy_native' and before-value == 1 and
                       (int(row['bank']), int(row['pc'], 16)) in decay_pcs)
            energy.append(dict(frame=frame, player=player, stage_raw=phase, before=before,
                               value=value, classification='decay' if natural else kind,
                               bank=int(row['bank']), pc=row['pc'], detail=row['detail']))
            if natural:
                if player in last_decay:
                    old_frame, old_phase = last_decay[player]
                    if old_phase == phase: interval_candidates.append((player,phase+1,old_frame,frame))
                last_decay[player] = (frame, phase)
            else:
                last_decay.pop(player, None)
        if kind == 'weapon_native': last_decay.pop(player, None)
        if kind == 'item_visual_candidate':
            active_items[row['address']] = dict(frame=frame, stage_raw=phase, code=f'{value:03X}',
                address=row['address'], bytes=row['detail'])
            items.append(dict(kind=kind, **active_items[row['address']]))
        elif kind == 'pickup_effect_candidate':
            items.append(dict(kind=kind, frame=frame, player=player, stage_raw=phase,
                              address=row['address'], code=f'{value:03X}',
                              prior_visual=active_items.get(row['address']),
                              qualification='Sound/contact candidate; effect still needs matching.'))
    previous, count, active_masks = 0, 0, collections.Counter()
    capacities=collections.Counter()
    control_segments={1:[],2:[]}; control_start={1:None,2:None}
    samples=(dest / 'atores_por_segundo.jsonl').open('w',encoding='utf-8')
    # RAM format: frame + D000..D806 + E000..FFFF.
    ram_offset = 4 + 0x807
    def read(r, address): return r[ram_offset+address-0xE000]
    item_episodes=[]; tracked={}; effects_by_frame=collections.defaultdict(list)
    actors=[]; live_actors={}; projectiles=[]; live_projectiles={}; matched_births=set()
    # Native taps run between two frame notifiers: CSV n -> next RAM snapshot n+1.
    # Inputs labelled n are likewise applied after RAM n for the following frame.
    for effect in confirmed_effects: effects_by_frame[effect['ram_frame_after_effect']].append(effect)
    for record in records(dest / 'ram.zlib', 10251):
        frame = struct.unpack_from('<I', record)[0]
        if frame != previous+1: raise ValueError(f'RAM frame gap: {previous}->{frame}')
        previous = frame; count += 1
        p1, p2 = read(record, 0xF208), read(record, 0xF288)
        for player,player_state in ((1,p1),(2,p2)):
            if player_state==2:
                if control_start[player] is None:control_start[player]=frame
            elif control_start[player] is not None:
                control_segments[player].append((control_start[player],frame-1));control_start[player]=None
        mask = bool(p1) + 2*bool(p2)
        if frame > 1000: active_masks[mask] += 1
        stage=read(record,0xE450)
        for a in range(0xF000,0xF200,32):
            offset=ram_offset+a-0xE000
            if not record[offset+8]: live_projectiles.pop(a,None);continue
            projectile_birth=projectile_sources.get(frame-1,{}).get(a)
            if a not in live_projectiles or projectile_birth:
                actor=dict(slot=f'{a:04X}',first_frame=frame,last_frame=frame,stage_raw=stage,
                           first_actor=record[offset:offset+32].hex(),source=projectile_birth)
                projectiles.append(actor);live_projectiles[a]=actor
            live_projectiles[a]['last_frame']=frame
            live_projectiles[a]['last_x_raw']=record[offset+2];live_projectiles[a]['last_y_raw']=record[offset+3]
        for a in range(0xF5C0,0x10000,32):
            offset=ram_offset+a-0xE000
            if not record[offset+8]: live_actors.pop(a,None);continue
            trigger=pending_spawns.get(frame-1,{}).get(a)
            if trigger:matched_births.add((frame-1,a))
            if a not in live_actors or trigger:
                actor=dict(slot=f'{a:04X}',first_frame=frame,last_frame=frame,stage_raw=stage,
                    first_actor=record[offset:offset+32].hex(),constructor=trigger,
                    rank_at_spawn=bytes(read(record,v) for v in range(0xE1D0,0xE1E0)).hex(),
                    field0B_initial=record[offset+11],field0B_min=record[offset+11],field0B_max=record[offset+11])
                if trigger:
                    key=f'{trigger["bank"]}:{trigger["pc"]}'.upper()
                    actor['catalog']=constructors.get(key)
                    if actor['catalog'] is None and int(trigger['pc'],16)<0x8000:
                        actor['catalog']=next((v for k,v in constructors.items() if k.split(':')[1]==trigger['pc'].upper()),None)
                actors.append(actor);live_actors[a]=actor
            actor=live_actors[a];actor['last_frame']=frame
            actor['field0B_min']=min(actor['field0B_min'],record[offset+11]);actor['field0B_max']=max(actor['field0B_max'],record[offset+11])
            actor['last_x_raw']=record[offset+2];actor['last_y_raw']=record[offset+3]
        # Recover all candidates, including animation families missed by earlier
        # live classification. Link actual pickup writes to the preceding actor.
        for effect in effects_by_frame.get(frame,[]):
            prior=tracked.get(int(effect['actor'],16))
            if prior and frame-prior['last_frame']<=3:
                effect['prior_actor']=dict(prior)
        for a in range(0xF5C0,0x10000,32):
            offset=ram_offset+a-0xE000
            state,flags,subtype=record[offset+8],record[offset+9],record[offset+10]&15
            attr=record[offset+1]; code=record[offset]+((attr&224)<<3)
            valid=state and ((flags&1 and subtype) or (attr&15==9 and 0x580<=code<0x600))
            if not valid:
                tracked.pop(a,None); continue
            key=(read(record,0xE450),code&0x7FE,attr&15,subtype)
            prior=tracked.get(a)
            if not prior or prior['_key']!=key:
                prior=dict(_key=key,first_frame=frame,last_frame=frame,stage_raw=key[0],
                           slot=f'{a:04X}',code_pair=f'{code&0x7FE:03X}',palette=attr&15,
                           subtype=subtype,flags=flags,animation_ref=f'{record[offset+28]+256*record[offset+29]:04X}',
                           first_actor=record[offset:offset+32].hex(),qualification='Contact/graphic candidate; identity not proved.')
                item_episodes.append(prior);tracked[a]=prior
            prior['last_frame']=frame
        if frame % 60 == 0:
            capacities[read(record,0xE12F)]+=1
            # Field0B is kept raw; not every actor uses it as HP.
            sample_actors = []
            for a in range(0xF5C0, 0x10000, 32):
                if read(record, a+8):
                    sample_actors.append(dict(slot=f'{a:04X}', code=f'{read(record,a)+((read(record,a+1)&224)<<3):03X}',
                        palette=read(record,a+1)&15, state=read(record,a+8), flags=read(record,a+9),
                        subtype=read(record,a+10), field0B=read(record,a+11),
                        ref=f'{read(record,a+28)+256*read(record,a+29):04X}', x_raw=read(record,a+2), y_raw=read(record,a+3)))
            samples.write(json.dumps(dict(frame=frame, stage_raw=read(record,0xE450),
                capacity=read(record,0xE12F), p1_energy=read(record,0xF206), p2_energy=read(record,0xF286),
                p1_state=p1, p2_state=p2, rank=bytes(read(record,a) for a in range(0xE1D0,0xE1E0)).hex(),
                actors=sample_actors))+'\n')
    samples.close()
    no_snapshot=[dict(event_frame=f,ram_frame_after=f+1,slot=f'{a:04X}',constructor=v)
                 for f,values in pending_spawns.items() for a,v in values.items() if (f,a) not in matched_births]
    for player in (1,2):
        if control_start[player] is not None:control_segments[player].append((control_start[player],count))
    excluded_intervals=collections.Counter()
    for player,stage,start,end in interval_candidates:
        qualified=any(left<=start+1 and end+1<=right for left,right in control_segments[player])
        (intervals if qualified else excluded_intervals)[(player,stage,end-start)]+=1
    dma_count, dma_last = 0, 0
    for record in records(dest / 'dma.zlib', 4102):
        frame = struct.unpack_from('<I', record)[0]
        if frame < dma_last or frame > count: raise ValueError('DMA frame outside recorded timeline')
        dma_last = frame; dma_count += 1
    inputs = dest / 'inputs.bin'
    if inputs.stat().st_size != count*6: raise ValueError('Input trace length differs from RAM trace')
    with inputs.open('rb') as f:
        for expected in range(1, count+1):
            if struct.unpack('<IBB', f.read(6))[0] != expected: raise ValueError('Input frame gap')
    wrong_masks = {k:v for k,v in active_masks.items() if k & ~meta['players']}
    complete = (status['state'] == 'campaign_complete' and status['visited'] == list(range(1,17))
                and not status['wrong_players'] and not wrong_masks and count == status['frame'])
    result = dict(metadata=meta, status=status, complete=complete, frames=count, dma_records=dma_count,
        analysis_sha256=hashlib.sha256(ANALYSER_SOURCE).hexdigest(),
        catalog_program_match=matching_program,program_sha256=programs,capacity_samples=dict(capacities),
        initial_energy={str(p):(next((e['value'] for e in energy if e['player']==p and e['before']==0 and e['value']>0),None)
                                  if meta['players']&(1<<(p-1)) else None) for p in (1,2)},
        stream_integrity=True, active_masks_after_1000=dict(active_masks), unexpected_masks=wrong_masks,
        event_counts=dict(counters), stages=stage_events,
        natural_energy_intervals=[dict(player=p, stage=s, frames=d, count=n)
                                  for (p,s,d),n in sorted(intervals.items())],
        energy_intervals_crossing_noncontrol=[dict(player=p,stage=s,frames=d,count=n) for (p,s,d),n in sorted(excluded_intervals.items())],
        energy_events=len(energy), item_candidates=len(items),item_ram_episodes=len(item_episodes),confirmed_pickup_effects=len(confirmed_effects),
        actor_instances=len(actors),enemy_projectile_instances=len(projectiles),births_without_next_snapshot=len(no_snapshot),
        limitations=['Invincibility masks received damage.', 'Emergency refills are separated from native energy.',
                     'Pickup candidates require effect confirmation; graphics alone do not prove identity.',
                     'Initial field0B is the first frame snapshot and may already include same-frame damage; use native write taps to qualify pristine HP.',
                     'Actor disappearance or minimum field0B=0 does not by itself prove destruction; stage cleanup also clears records.',
                     'Sampled actor list is an index; full movement remains in every-frame RAM/DMA.',
                     'P2 solo uses disclosed one-time P1 record removal before takeoff.'])
    (dest / 'analise.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
    (dest / 'energia.json').write_text(json.dumps(energy, indent=2), encoding='utf-8')
    (dest / 'itens.json').write_text(json.dumps(items, indent=2), encoding='utf-8')
    (dest / 'itens_ram.json').write_text(json.dumps(item_episodes,indent=2),encoding='utf-8')
    (dest / 'coletas_confirmadas.json').write_text(json.dumps(confirmed_effects,indent=2),encoding='utf-8')
    collector=(dest/'coletor_utilizado.lua').read_text(encoding='utf-8')
    mobi_creations=[]
    for actor in actors:
        constructor=actor.get('constructor') or {}
        if constructor.get('bank')==4 and constructor.get('pc')=='8364' and bytes.fromhex(actor['first_actor'])[23]==0x8F:
            mobi_creations.append(dict(slot=actor['slot'],stage_raw=actor['stage_raw'],
                first_frame=actor['first_frame'],last_frame=actor['last_frame'],
                field0B_initial=actor['field0B_initial'],field0B_min=actor['field0B_min'],
                constructor=constructor,first_actor=actor['first_actor'],
                qualification='Native Mobi creation. Minimum HP or disappearance alone does not prove a projectile kill.'))
    (dest/'condicoes_segredos.json').write_text(json.dumps(dict(
        available_taps=dict(cat='difficulty_cat_condition' in collector,mobi='difficulty_mobi_condition' in collector),
        events=secret_conditions,mobi_creations=mobi_creations,
        qualification='Only instrumented native tests. Missing instrumentation is not evidence of absence; see actor creation records and per-frame RAM.'),indent=2),encoding='utf-8')
    item_groups=collections.defaultdict(list)
    for episode in item_episodes:
        item_groups[(episode['code_pair'],episode['palette'],episode['subtype'],episode['animation_ref'])].append(episode)
    item_rows=[]
    for (code,palette,subtype,ref),episodes in sorted(item_groups.items()):
        linked=[effect for effect in confirmed_effects if effect.get('prior_actor',{}).get('code_pair')==code
                and effect['prior_actor']['palette']==palette and effect['prior_actor']['subtype']==subtype
                and effect['prior_actor']['animation_ref']==ref]
        item_rows.append(dict(code_pair=code,palette=palette,subtype=f'{subtype:02X}',animation_ref=ref,
            identity='Gatinho da sorte' if code in ('5C4','5CC') and palette==9 else 'A identificar',
            episodes=len(episodes),first_frame=min(v['first_frame'] for v in episodes),last_frame=max(v['last_frame'] for v in episodes),
            confirmed_energy_weapon_effects=len(linked),qualification='Candidate episodes; effect count is not a count of all pickups.'))
    with (dest/'itens_resumo.csv').open('w',newline='',encoding='utf-8-sig') as f:
        if item_rows:
            writer=csv.DictWriter(f,item_rows[0].keys());writer.writeheader();writer.writerows(item_rows)
    (dest / 'atores_instancias.json').write_text(json.dumps(actors,indent=2),encoding='utf-8')
    (dest / 'nascimentos_sem_snapshot.json').write_text(json.dumps(no_snapshot,indent=2),encoding='utf-8')
    (dest / 'projeteis_inimigos.json').write_text(json.dumps(projectiles,indent=2),encoding='utf-8')
    comparative_tables(dest,result,actors)
    print(json.dumps(dict(complete=complete, frames=count, dma_records=dma_count,
                         events=dict(counters), energy_intervals=result['natural_energy_intervals'][:10])), flush=True)
    return complete


if __name__ == '__main__':
    p=argparse.ArgumentParser(); p.add_argument('directory', nargs='?', type=Path); p.add_argument('--static', action='store_true')
    args=p.parse_args()
    if args.static: static()
    elif args.directory: raise SystemExit(0 if analyse(args.directory) else 1)
    else: p.error('Specify --static or a completed campaign directory')
