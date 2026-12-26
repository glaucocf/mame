-- A injeção ocorre antes dos testes da CPU. O programa decide se houve impacto.
local m=manager.machine
local cpu=m.devices[':maincpu']
local mem=cpu.spaces.program
local ram=m.memory.shares[':spriteram']
local function get(a) return ram:read_u8(a-0xf000) end
local function set(a,b) mem:write_u8(a,b) end
local ref=tonumber(os.getenv('AY_REF'))
local start=ref==0xaba5 and 0x564f or 0x575b
local dest=os.getenv('AY_PATH')
local out=assert(io.open(dest..'/eventos.csv','w'))
out:write('tick,caixa,caso,cx,cy,dx,dy,rx,ry,hp_inicial,hp_final,energia_final,pc,ix,iy,E131,estado_tiro\n')
local cases={'tiro_fora_x','tiro_fora_y','tiro_limite','contato_fora_x','contato_fora_y','simultaneo','contato_limite'}
local t,pl,q=0,0xf200,0xf380
local done={[80]=0,[16]=0}
local target,row,closed,injecting
local function finish(result)
 if closed then return end
 closed=true;out:close()
 local f=assert(io.open(dest..'/resultado.txt','w'));f:write(result);f:close()
 m:exit()
end
local function coord(c,d) return c>127 and c-d or c+d end
local function place()
 local a=target
 local w,h=get(a+12),get(a+13)
 local j=done[w]+1
 if j>#cases then return end
 local x,y=get(a+2),get(a+3)
 local shot=j<=3 or j==6
 local rx,ry=shot and 8 or get(pl+16),shot and 8 or get(pl+17)
 local dx=w+rx+((j==1 or j==4) and 1 or 0)
 local dy=h+ry+((j==2 or j==5) and 1 or 0)
 if j==1 or j==4 then dy=0 end
 if j==2 or j==5 then dx=0 end
 if j==6 then dx=0;dy=0 end
 injecting=true
 if shot then
  for k=0,31 do set(q+k,0) end
  set(q,0x3f);set(q+1,9);set(q+2,coord(x,dx));set(q+3,coord(y,dy))
  set(q+6,rx);set(q+7,ry);set(q+8,2);set(q+13,1)
 else
  set(a+11,1)
 end
 if j>=4 then
  local u=coord(x,dx)+8;local v=coord(y,dy)
  set(pl+2,u-16);set(pl+34,u)
  set(pl+3,v);set(pl+35,v)
  set(pl+4,0);set(pl+6,64);set(pl+7,1);set(pl+14,0)
 end
 injecting=false
 done[w]=j
 row={t,w==80 and 'asas' or 'fuselagem',cases[j],x,y,dx,dy,rx,ry,get(a+11)}
 row.phase=mem:read_u8(0xe131)
end
function setup()
 for i=0xf5c0,0xffe0,32 do
  if get(i+8)~=0 and get(i+28)+256*get(i+29)==ref then target=i;break end
 end
 assert(target,'alvo ausente')
 ay_read=mem:install_read_tap(target+9,target+9,'ay_edge_test',function()
  if not closed and not row and cpu.state.IX.value==target and cpu.state.PC.value==start then place() end
 end)
 ay_write=mem:install_write_tap(target+11,target+11,'ay_edge_result',function(a,v)
  if row and not injecting and not closed and cpu.state.IX.value==target and get(a)>v then
   row.pc=string.format('%04X',cpu.state.PC.value)
   row.iy=string.format('%04X',cpu.state.IY.value)
  end
 end)
end
local function tick()
 t=t+1
 if t==1 then setup() end
 if row then
  out:write(table.concat(row,',')..string.format(',%d,%d,%s,%04X,%s,%d,%d\n',get(target+11),get(pl+6),row.pc or '-',target,row.iy or '-',row.phase,get(q+8)))
  out:flush()
  row=nil
 end
 if done[80]==#cases and done[16]==#cases then finish('ok');return end
 if t>110 then finish('incompleto '..done[80]..' '..done[16]);return end
 set(q+8,0);set(pl+20,2);set(pl+7,0);set(pl+14,0)
 set(pl+2,96);set(pl+34,112);set(pl+3,48);set(pl+35,48)
end
ay_frame=emu.add_machine_frame_notifier(function()
 if not closed then local ok,err=pcall(tick);if not ok then finish(tostring(err)) end end
end)
