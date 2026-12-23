-- Ayako investigation: preserve the complete boss context and native collisions.
local M=manager.machine;local cpu=M.devices[':maincpu'];local mem=cpu.spaces.program
local cfg=dofile(assert(os.getenv('AYAKO_CONFIG')));local dest=cfg.dest
local manual=cfg.manual or false;local weapon=cfg.weapon or 0
local weapons=cfg.rom=='1943h11000'and{0,1,2,3,4,8,16,48,80}or{0,1,2,3,4,8,16}
local weapon_index=1
local keys={};if manual then for _,k in ipairs({'N','R'})do keys[k]=M.input:code_from_token('KEYCODE_'..k)end end
local n,closed=0,false;local ram=assert(M.memory.shares[':spriteram'])
local function peek(a)return ram:read_u8(a-0xf000)end
local function hex(s)return(s:gsub('.',function(c)return string.format('%02X',c:byte())end))end
local csv=assert(io.open(dest..'/eventos.csv','w'));csv:write('quadro,evento,endereco,antes,depois,pc,ix,iy,parent_bytes,bytes\n')
local raw=assert(io.open(dest..'/ram.zlib','wb'));local zip=require('zlib').deflate(3)
local function emit(s,flush)local p=zip(s,flush or'none');raw:write(p)end
local function event(kind,a,b,d)
 local ix=cpu.state.IX.value;local parent=(ix>=0xf000 and ix<=0xffe0)and hex(mem:read_range(ix,ix+31,8))or''
 local base=a&0xffe0
 csv:write(string.format('%d,%s,%04X,%d,%d,%04X,%04X,%04X,%s,%s\n',n,kind,a,b,d,cpu.state.PC.value,ix,cpu.state.IY.value,parent,hex(mem:read_range(base,base+31,8))))
end
local function button(mask,on)for _,f in pairs(M.ioport.ports[':P1'].fields)do if f.mask==mask then f:set_value(on and 1 or 0);return end end end
local function finish(reason)
 if closed then return end;closed=true;emit('','finish');raw:close();csv:close()
 local f=assert(io.open(dest..'/status.txt','w'));f:write('resultado='..reason..'\nquadros='..n..'\n');f:close();if not manual or cfg.autoexit then M:exit()end
end
ayako_taps={}
for base=0xf000,0xffe0,32 do
 if cfg.hitbox_detail then
  for _,o in ipairs({2,3,12,13})do
   ayako_taps[#ayako_taps+1]=mem:install_write_tap(base+o,base+o,'ayako_box_'..base..'_'..o,function(a,d)
    local ref=peek(base+28)+256*peek(base+29)
    if not closed and (ref==0xaba5 or ref==0xac71) and peek(a)~=d then event('geometria_'..o,a,peek(a),d)end
   end)
  end
 end
 ayako_taps[#ayako_taps+1]=mem:install_write_tap(base+11,base+11,'ayako_hp_'..base,function(a,d)
  if closed then return end;local before=peek(a);local pc=cpu.state.PC.value
  if d~=before and peek(base+8)~=0 and base>=0xf5c0 then event('escrita_0B',a,before,d)end
 end)
 ayako_taps[#ayako_taps+1]=mem:install_write_tap(base+8,base+8,'ayako_birth_'..base,function(a,d)
  if closed then return end;local before=peek(a);local pc=cpu.state.PC.value
  if d~=before and d~=0 and before==0 and base<0xf200 then event('nascimento_hostil',a,before,d)end
 end)
end
local function tick()
 n=n+1
 if not manual then for _,mask in ipairs({1,2,4,8,16,32})do button(mask,false)end end
 if manual then
  if M.input:code_pressed_once(keys.R)then M:load(cfg.checkpoint);return end
  if M.input:code_pressed_once(keys.N)then weapon_index=weapon_index%#weapons+1;weapon=weapons[weapon_index]end
 end
 mem:write_u8(0xf214,2);if peek(0xf206)<12 then mem:write_u8(0xf206,64)end
 if cfg.player_x then mem:write_u8(0xf202,cfg.player_x);mem:write_u8(0xf222,cfg.player_x+16)end
 if cfg.weapon then mem:write_u8(0xf251,weapon);mem:write_u8(0xf257,99)end
 if cfg.fire and n>=61 then button(16,true)end
 emit(string.pack('<I4',n)..mem:read_range(0xf000,0xffff,8),n%120==0 and'sync'or'none')
 if not manual and(n==1 or n==60 or n==180 or n==300)then assert(not M.screens[':screen']:snapshot(dest..string.format('/f%04d.png',n)))end
 if cfg.frames>0 and n>=cfg.frames then assert(not M.screens[':screen']:snapshot(dest..'/final.png'));finish('ok')end
end
frame=emu.add_machine_frame_notifier(function()if not closed then local ok,err=pcall(tick);if not ok then finish(tostring(err))end end end)

if cfg.hide_bg then
 layer_tap=mem:install_write_tap(0xd806,0xd806,'ayako_somente_sprites',function()return 0x40 end)
 mem:write_u8(0xd806,0x40)
end
stop=emu.add_machine_stop_notifier(function()if not closed then finish('encerrado')end end)
if manual then emu.register_frame_done(function()
 local target=nil;local ref=cfg.rom=='1943h11000'and 0xac71 or 0xaba5
 for a=0xf5c0,0xffe0,32 do if peek(a+8)~=0 and peek(a+28)+peek(a+29)*256==ref then target=a;break end end
 local ui=M.render.ui_container;local hp=target and peek(target+11)or 0;local cycles=target and peek(target+16)or 0
 local region=target and(peek(target+12)==80 and 'ASAS'or'FUSELAGEM')or'FIM'
 ui:draw_text('left',0.81,string.format('AYAKO | HP/CICLO %d | CICLOS %d',hp,cycles),0xffffffff,0xc0000000)
 ui:draw_text('left',0.855,string.format('COLISAO %s | ARMA %02X',region,weapon),0xffffff00,0xc0000000)
 ui:draw_text('left',0.90,'CANHOES DISPARAM | HELICES SEM TIRO',0xffffffff,0xc0000000)
 ui:draw_text('left',0.945,'N arma | R restaurar | ESC sair',0xffffffff,0xc0000000)
end)end
