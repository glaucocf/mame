-- Ensaio de impacto no controlador da AYAKO a partir dos checkpoints de arcade.
local m=manager.machine
local cpu=m.devices[':maincpu']
local mem=cpu.spaces.program
local ram=m.memory.shares[':spriteram']
local function get(a) return ram:read_u8(a-0xf000) end
local function word(a) return get(a)+256*get(a+1) end
local pl=0xf200
local out=assert(io.open(os.getenv('AY_PATH')..'/eventos.csv','w'))
local hp=tonumber(os.getenv('AY_HP'))
local energy=tonumber(os.getenv('AY_EN'))
local escort=tonumber(os.getenv('AY_ESC'))
local cycles=tonumber(os.getenv('AY_CYC'))
local ref=tonumber(os.getenv('AY_REF'))
local t,hit,control=0,nil,nil
local modifying,closed=false,false
local function save(kind,a,v)
 local ix=cpu.state.IX.value
 local iy=cpu.state.IY.value
 local function buf(p,len) return (mem:read_range(p,p+len-1,8):gsub('.',function(c) return string.format('%02X',c:byte()) end)) end
 out:write(string.format('%d,%s,%04X,%04X,%04X,%04X,%02X,%02X,%04X,%s,%s,%d\n',t,kind,cpu.state.PC.value,ix,iy,a,get(a),v,control,buf(control,32),buf(pl,36),mem:read_u8(0xe131)))
end
out:write('tick,evento,pc,ix,iy,addr,antes,depois,alvo,ayako,jogador,E131\n')
local function finish(res)
 if closed then return end
 closed=true;out:close()
 local status=assert(io.open(os.getenv('AY_PATH')..'/resultado.txt','w'))
 status:write(res);status:close();m:exit()
end
ay_taps={}
local function watch(a)
 ay_taps[#ay_taps+1]=mem:install_write_tap(a,a,'ay_impact_'..a,function(address,v)
  if modifying or closed or not control or v==get(address) then return end
  save('write',address,v)
  if address==control+11 and v==0 and cpu.state.IX.value==control and cpu.state.IY.value==pl then hit=t end
 end)
end
local function tick()
 t=t+1
 if t==1 then
  for i=0xf5c0,0xffe0,32 do
   if get(i+8)~=0 and word(i+28)==ref then control=i;break end
  end
  if not control then finish('sem controlador');return end
  save('original',control+11,get(control+11))
  for _,o in ipairs({4,6,7,8,14,16,17,20}) do watch(pl+o) end
  for _,o in ipairs({8,9,11,14,16}) do watch(control+o) end
  modifying=true
  if hp>=0 then mem:write_u8(control+11,hp) end
  if cycles>0 then mem:write_u8(control+16,cycles) end
  if energy>=0 then mem:write_u8(pl+6,energy) end
  if escort>0 then mem:write_u8(pl+4,escort);mem:write_u8(pl+16,20) end
  mem:write_u8(pl+20,0)
  modifying=false
 end
 if not hit then
  if t>15 then finish('sem impacto');return end
  modifying=true
  local x=get(control+2)-8
  local y=get(control+3)
  mem:write_u8(pl+2,x);mem:write_u8(pl+34,x+16)
  mem:write_u8(pl+3,y);mem:write_u8(pl+35,y)
  modifying=false
  save('preparado',control+11,get(control+11))
 else
  save('depois',control+11,get(control+11))
  if t>=hit+((hp==8 and energy==64) and 190 or 7) then finish('ok') end
 end
end
ay_frame=emu.add_machine_frame_notifier(function()
 if not closed then local ok,err=pcall(tick);if not ok then finish(tostring(err)) end end
end)
