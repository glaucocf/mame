-- Native campaigns: no enemy, item, difficulty-rank or stage RAM is forced.
local M=manager.machine
local cpu=M.devices[':maincpu'];local mem=cpu.spaces.program
local dest=assert(os.getenv('DIFF_DEST'))
local difficulty=assert(tonumber(os.getenv('DIFF_LEVEL')))
local mode=assert(tonumber(os.getenv('DIFF_PLAYERS')))
local limit=tonumber(os.getenv('DIFF_FRAMES')) or 1000000
local pilot=os.getenv('DIFF_PILOT')=='1'
local n,bank,closed,own,layer,control=0,0,false,false,0,0
local phase,phase_start,ending=-1,0,nil
local visited={};local control_at=nil;local actions={0,0}
local first_players=nil;local wrong_players=false;local snapshots=0
local p2_prepared=false
local missing_frames=0;local hidden_seen={}
local items_seen={};local item_images={};local item_ids={};local enemy_events=0;local item_events=0
local files={};local compressors={}
for _,name in ipairs({'ram','dma'}) do
 files[name]=assert(io.open(dest..'/'..name..'.zlib','wb'))
 compressors[name]=require('zlib').deflate(1)
end
local inputs=assert(io.open(dest..'/inputs.bin','wb'))
local log=assert(io.open(dest..'/eventos.csv','w'))
log:write('frame,event,phase,player,address,before,value,pc,bank,ix,iy,upper,lower,detail\n')
local function emit(name,bytes) local packed=compressors[name](bytes,n%120==0 and 'sync' or 'none');files[name]:write(packed) end
local function event(kind,player,address,before,value,detail)
 if closed then return end
 log:write(string.format('%d,%s,%d,%d,%04X,%d,%d,%04X,%d,%04X,%04X,%d,%d,%s\n',n,kind,mem:read_u8(0xe450),player or 0,address or 0,before or 0,value or 0,
  cpu.state.PC.value,bank,cpu.state.IX.value,cpu.state.IY.value,mem:read_u16(0xd800),mem:read_u16(0xd803),detail or ''))
end
local function dump(bytes) return (bytes:gsub('.',function(c)return string.format('%02X',c:byte())end)) end
local function snapshot(reason)
 if snapshots>=500 or (snapshots>=470 and reason~='stage' and reason~='gatinho') then return end
 snapshots=snapshots+1
 local err=M.screens[':screen']:snapshot(dest..string.format('/f%08d_%s.png',n,reason));if err then event('snapshot_error',0,0,0,0,tostring(err):gsub(',',';'))end
end
local function state(reason)
 local f=assert(io.open(dest..'/status.json','w'))
 local v={};for i=0,15 do if visited[i]then v[#v+1]=tostring(i+1)end end
 f:write(string.format('{"frame":%d,"phase":%d,"difficulty":%d,"players":%d,"visited":[%s],"state":"%s","first_players":%d,"wrong_players":%s,"enemy_events":%d,"item_events":%d}',
 n,math.max(0,phase)+1,difficulty,mode,table.concat(v,','),reason,first_players or 0,tostring(wrong_players),enemy_events,item_events));f:close()
 log:flush();files.ram:flush();files.dma:flush();inputs:flush()
end
local function finish(reason)
 if closed then return end
 event(reason);state(reason);closed=true
 M:save(dest..'/continuar.sta')
 for _,name in ipairs({'ram','dma'}) do local packed=compressors[name]('','finish');files[name]:write(packed);files[name]:close()end
 inputs:close();log:close();closed=true;M:exit()
end
local function pad(port,mask,on)
 for _,f in pairs(M.ioport.ports[port].fields)do if f.mask==mask then f:set_value(on and 1 or 0);return end end
 error('input missing '..port..' '..mask)
end
local function setpad(player,value)
 local p=player==1 and ':P1' or ':P2'
 for _,mask in ipairs({1,2,4,8,16,32})do pad(p,mask,(value&mask)~=0)end
end
for _,f in pairs(M.ioport.ports[':DSWA'].fields)do if f.mask==15 then f.user_value=16-difficulty end end
local swc=M.ioport.ports[':DSWC'];if swc then for _,f in pairs(swc.fields)do if f.mask==15 then f.user_value=0 end end end
local function itemcode(base)
 local a=mem:read_u8(base+1);local code=mem:read_u8(base)+((a&224)<<3)
 local flags=mem:read_u8(base+9);local subtype=mem:read_u8(base+10)&15
 -- Native contact dispatcher uses low nibble +0A. +1C is an animation
 -- reference, not a universal collision function; items use other references.
 local collectible=(flags&1)~=0 and subtype~=0
 return mem:read_u8(base+8)~=0 and (collectible or ((a&15)==9 and code>=0x580 and code<0x600)),code
end
banktap=mem:install_write_tap(0xc804,0xc804,'difficulty_bank',function(a,v)bank=(v&28)>>2;control=v end)
layertap=mem:install_write_tap(0xd806,0xd806,'difficulty_layer',function(a,v)layer=v end)
catrolltap=mem:install_write_tap(0xe00e,0xe00e,'difficulty_cat_condition',function(a,v)
 if closed or own then return end
 local pc=cpu.state.PC.value
 if pc==0x725d or pc==0x73bf then
  local before=mem:read_u8(a)
  event('cat_spawn_roll',0,a,before,v,string.format('eligible=%d;stack=%s',(before&15)==0 and 1 or 0,dump(mem:read_range(cpu.state.SP.value,cpu.state.SP.value+15,8))))
 end
end)
-- Read-only evidence for the shared ship-explosion Mobi branch. The write tap
-- observes the previous E009 byte; returning nothing leaves the game write intact.
mobirolltap=mem:install_write_tap(0xe009,0xe009,'difficulty_mobi_condition',function(a,v)
 if closed or own or bank~=4 or cpu.state.PC.value~=0x834e then return end
 local before=mem:read_u8(a);local free=0
 for base=0xf5c0,0xf7a0,32 do if mem:read_u8(base+8)==0 then free=free+1 end end
 event('mobi_spawn_roll',0,a,before,v,string.format('eligible=%d;free_slots_at_test=%d;credits=%d;cursor=%04X;stack=%s',
  (before&15)==9 and 1 or 0,free,mem:read_u8(0xe312),mem:read_u16(0xe411),dump(mem:read_range(cpu.state.SP.value,cpu.state.SP.value+15,8))))
end)
local function energy(a,v)
 if closed then return end
 local before=mem:read_u8(a)
 if before~=v then
  local p=a==0xf206 and 1 or 2
  event(own and 'energy_assistance' or 'energy_native',p,a,before,v,string.format('state=%02X;weapon=%02X;timer=%02X%02X;capacity=%02X;sp=%04X;stack=%s',mem:read_u8(a+2),mem:read_u8(a+0x4b),mem:read_u8(a+0x50),mem:read_u8(a+0x4e),mem:read_u8(0xe12f),cpu.state.SP.value,dump(mem:read_range(cpu.state.SP.value,cpu.state.SP.value+15,8))))
 end
end
et1=mem:install_write_tap(0xf206,0xf206,'difficulty_energy1',energy)
et2=mem:install_write_tap(0xf286,0xf286,'difficulty_energy2',energy)
objecttap=mem:install_write_tap(0xf5c0,0xffff,'difficulty_objects',function(a,v)
 if closed or own or n<350 then return end
 local before=mem:read_u8(a);if before==v then return end
 local field=a%32;local base=a-field
 if field==8 or field==11 or field==28 or field==29 then
  if field==8 or field==11 then
   local b=mem:read_range(base,base+31,8);b=b:sub(1,field)..string.char(v)..b:sub(field+2)
   event(field==11 and 'object_field0B' or 'object_state',0,a,before,v,dump(b));enemy_events=enemy_events+1
  end
 end
end)
projectiletap=mem:install_write_tap(0xf000,0xf1ff,'difficulty_enemy_projectiles',function(a,v)
 if closed or own or n<350 or a%32~=8 then return end
 local before=mem:read_u8(a)
 if before==0 and v~=0 then
  event('enemy_projectile_spawn',0,a,before,v,dump(mem:read_range(a-8,a+23,8)))
 end
end)
weapontap=mem:install_write_tap(0xf250,0xf2d7,'difficulty_player_fields',function(a,v)
 if closed or own then return end
 local field=(a-0xf200)%128
 if (field==0x51 or (field==0x57 and mem:read_u8(a)==0 and v~=0)) and mem:read_u8(a)~=v then
  event('weapon_native',a<0xf280 and 1 or 2,a,mem:read_u8(a),v)
 end
end)
itemtap=mem:install_write_tap(0xc800,0xc800,'difficulty_item_sound',function(a,v)
 if closed or v~=7 then return end
 local ix=cpu.state.IX.value;local iy=cpu.state.IY.value
 if ix>=0xf5c0 and ix<=0xffe0 and (iy==0xf200 or iy==0xf280) then
  local valid,code=itemcode(ix)
  if valid or item_ids[ix] then
   event('pickup_effect_candidate',iy==0xf200 and 1 or 2,ix,0,code,string.format('actor=%s;sp=%04X;stack=%s',dump(mem:read_range(ix,ix+31,8)),cpu.state.SP.value,dump(mem:read_range(cpu.state.SP.value,cpu.state.SP.value+31,8))));item_events=item_events+1
  end
 end
end)
dmatap=mem:install_write_tap(0xc806,0xc806,'difficulty_dma',function()
 if not closed then emit('dma',string.pack('<I4I1I1',n,layer,control)..mem:read_range(0xf000,0xffff,8))end
end)
local function direction(px,py,tx,ty)
 local keys=0
 if tx>px+3 then keys=keys|1 elseif tx<px-3 then keys=keys|2 end
 if ty>py+3 then keys=keys|4 elseif ty<py-3 then keys=keys|8 end
 return keys
end
local function tick()
 if closed then return end;n=n+1
 if mode==2 and not p2_prepared and n>360 and mem:read_u8(0xf288)~=0 then
  own=true
  for a=0xf200,0xf27f do mem:write_u8(a,0)end
  for a=0xf200,0xf260,32 do mem:write_u8(a+2,0xf8);mem:write_u8(a+3,0xf8)end
  own=false;p2_prepared=true;event('prepare_p2_solo_remove_p1',1,0xf200,1,0,'one-time player-record isolation before takeoff; enemies and rank untouched')
 end
 emit('ram',string.pack('<I4',n)..mem:read_range(0xd000,0xd806,8)..mem:read_range(0xe000,0xffff,8))
 local states={mem:read_u8(0xf208),mem:read_u8(0xf288)}
 local active=(states[1]~=0 and 1 or 0)|(states[2]~=0 and 2 or 0)
 if first_players and not pilot and n>1000 and not ending then
  if (active&(~mode))~=0 then wrong_players=true;finish('wrong_player_configuration');return end
  if active~=mode and mem:read_u8(0xe450)<16 then missing_frames=missing_frames+1 else missing_frames=0 end
  if missing_frames>240 then wrong_players=true;finish('requested_player_lost');return end
 end
 if n>360 and active~=0 then
  if not first_players then first_players=active;event('first_players',0,0,0,active)end
  for i=1,2 do if (mode&(1<<(i-1)))~=0 and states[i]~=0 then
   local base=i==1 and 0xf200 or 0xf280
   own=true;mem:write_u8(base+0x14,2)
   local e=mem:read_u8(base+6)
   if e>0 and e<9 then
    local capacity=mem:read_u8(0xe12f);local fill=math.min(32,capacity)
    if fill<=e then fill=e+1 end
    mem:write_u8(base+6,fill)
   end
   own=false
  end end
 end
 pad(':SYSTEM',64,(n>=300 and n<303)or(n>=310 and n<313)or(n>=320 and n<323))
 pad(':SYSTEM',1,(mode&1)~=0 and n>=360 and n<365)
 pad(':SYSTEM',2,(mode&2)~=0 and n>=360 and n<365)
 local stage=mem:read_u8(0xe450)
 if first_players and n>365 and stage<=16 then
  if stage~=phase then
   if (phase==15 or phase==16)and stage==0 and visited[15]then
    local count=0;for _ in pairs(visited)do count=count+1 end
    if count==16 then ending=n;event('all_16_returned')end
   end
   phase=stage;phase_start=n;if stage<16 then visited[stage]=true end;event('stage_enter')
   if not pilot then M:save(dest..string.format('/fase_%02d_f%08d.sta',stage+1,n));snapshot('stage')end
  end
 end
 if not control_at and (states[1]==2 or states[2]==2)then control_at=n;event('first_control')end
 local candidates={}
 for base=0xf5c0,0xffe0,32 do
  local valid,code=itemcode(base)
  if valid then
   local signature=string.format('%d:%04X:%03X',phase,base,code&0x7fe)
   local sx=mem:read_u8(base+3)-((mem:read_u8(base+1)&16)<<4);local sy=mem:read_u8(base+2)
   if sx>=-16 and sx<256 and sy>=16 and sy<240 then
    candidates[#candidates+1]={base=base,code=code,x=sy-8,y=248-sx}
    item_ids[base]=n
    if not items_seen[signature]then
     items_seen[signature]=true;event(code==0 and 'hidden_contact_candidate' or 'item_visual_candidate',0,base,0,code,dump(mem:read_range(base,base+31,8)));item_events=item_events+1
    end
    -- Keep the first event at spawn, but photograph after clearing the HUD.
    -- This affects PNG selection only; RAM, inputs and game decisions are unchanged.
    local imagekey=string.format('%03X:%X:%X',code&0x7fe,mem:read_u8(base+1)&15,mem:read_u8(base+10)&15)
    local imagey=248-sx
    if not pilot and not item_images[imagekey] and imagey>=40 and imagey<=224 then
     item_images[imagekey]=true
     local cat=(code==0x5c4 or code==0x5c5 or code==0x5cc or code==0x5cd) and (mem:read_u8(base+1)&15)==9
     snapshot(cat and 'gatinho' or 'item')
    end
   end
  end
 end
 for i=1,2 do
  local keys=0;local base=i==1 and 0xf200 or 0xf280
  if (mode&(1<<(i-1)))~=0 and states[i]==2 then
   if pilot then
    if n>=1100 and n<1116 then keys=1 elseif n>=1120 and n<1136 then keys=2
    elseif n>=1140 and n<1156 then keys=8 elseif n>=1160 and n<1176 then keys=4 end
   else
    local px=mem:read_u8(base+2);local py=248-mem:read_u8(base+3)
    local tx,ty=32+(((n-(control_at or n))//180)%2)*160,190
    local best,distance=nil,1000000
    for _,item in ipairs(candidates)do
     local d=math.abs(item.x-px)+math.abs(item.y-py)
     if d<distance then best=item;distance=d end
    end
    if best then tx=best.x;ty=best.y
    elseif control_at and n-control_at<1800 then tx=px;ty=py
    else
     local target,rank=nil,100000
     for enemy=0xf5c0,0xffe0,32 do
      local ref=mem:read_u16(enemy+28);local flags=mem:read_u8(enemy+8)
      local known=ref==0x5a59 or ref==0x5ae3 or ref==0x5eaf or ref==0x5f39 or ref==0x9f48 or ref==0xa42a or ref==0xa6de or ref==0xaba5
        or ref==0x5b6a or ref==0x5bf4 or ref==0x5fb6 or ref==0x6040 or ref==0x9f4d or ref==0xa492 or ref==0xa7a7 or ref==0xac71
      local code=mem:read_u8(enemy)+((mem:read_u8(enemy+1)&224)<<3)
      if flags~=0 and mem:read_u8(enemy+11)>0 and ((mem:read_u8(enemy+9)&2)~=0 or ref==0xaba5 or ref==0xac71) and (known or code==0) then
       local sy=mem:read_u8(enemy+2);local sx=mem:read_u8(enemy+3)-((mem:read_u8(enemy+1)&16)<<4)
       local ex,ey=sy-8,248-sx
       if ey>0 and ey<190 and ex>8 and ex<216 then
        local score=math.abs(ex-px)+math.abs(ey-100)+((i==2 and ex<112 or i==1 and ex>112)and 35 or 0)
        if ref==0xaba5 or ref==0xac71 then score=score-200 end
        if code==0 and ref~=0xaba5 and ref~=0xac71 then
         score=score-150
         local key=string.format('%d:%04X',phase,enemy)
         if not hidden_seen[key]then hidden_seen[key]=true;event('aim_nondrawn_target_candidate',i,enemy,0,0,dump(mem:read_range(enemy,enemy+31,8)))end
        end
        if score<rank then rank=score;target={x=ex,y=math.min(210,ey+70)}end
       end
      end
     end
     if target then tx=target.x;ty=target.y end
    end
    tx=math.max(12,math.min(212,tx));ty=math.max(25,math.min(215,ty))
    keys=direction(px,py,tx,ty)
    if control_at and n-control_at>=1800 and n%6<3 then keys=keys|16 end
   end
  end
  actions[i]=keys;setpad(i,keys)
 end
 inputs:write(string.pack('<I4I1I1',n,actions[1],actions[2]))
 if n%60==0 then event('sample',0,0,mem:read_u8(0xf206),mem:read_u8(0xf286),string.format('p1=%02X;p2=%02X;cap=%d;dip=%02X;rank=%s',states[1],states[2],mem:read_u8(0xe12f),mem:read_u8(0xc003),dump(mem:read_range(0xe1d0,0xe1df,8))));state('running')end
 if not pilot and n%12000==0 then M:save(dest..'/checkpoint.sta')end
 if ending and n-ending>=180 then finish('campaign_complete')
 elseif n>=limit then finish(pilot and 'pilot_complete' or 'frame_limit')end
end
sub=emu.add_machine_frame_notifier(function()
 local ok,err=pcall(tick)
 if not ok and not closed then event('lua_error',0,0,0,0,tostring(err):gsub(',',';'));finish('lua_error')end
end)
