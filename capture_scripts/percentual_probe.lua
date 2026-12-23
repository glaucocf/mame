-- Observe native result accounting; only protect the player and select a weapon.
local M=manager.machine;local cpu=M.devices[':maincpu'];local mem=cpu.spaces.program
local cfg=dofile(assert(os.getenv('PERCENT_CONFIG')));local n,closed=0,false
local out=assert(io.open(cfg.dest..'/eventos.csv','w'))
out:write('quadro,endereco,antes,depois,pc,ix,iy,estado,alvo\n')
local function hex(s)return(s:gsub('.',function(c)return string.format('%02X',c:byte())end))end
percent_taps={}
for _,range in ipairs({{0xe1a0,0xe1a3},{0xe450,0xe458},{0xe550,0xe560},{0xe151,0xe153},{0xe164,0xe165}})do
 percent_taps[#percent_taps+1]=mem:install_write_tap(range[1],range[2],'percent_'..range[1],function(a,d)
  if closed or (mem:read_u8(a)==d and a~=0xe454 and a~=0xe452)then return end
  local ix=cpu.state.IX.value
  out:write(string.format('%d,%04X,%d,%d,%04X,%04X,%04X,%s,%s\n',n,a,mem:read_u8(a),d,cpu.state.PC.value,ix,cpu.state.IY.value,hex(mem:read_range(0xe450,0xe458,8)),ix>=0xf000 and ix<=0xffe0 and hex(mem:read_range(ix,ix+31,8))or''))
  if a==0xe454 or (a==0xe458 and d==5)then snapshot_due=n+4 end
 end)
end
local function button(on)for _,f in pairs(M.ioport.ports[':P1'].fields)do if f.mask==16 then f:set_value(on and 1 or 0)end end end
local function finish(reason)
 if closed then return end;closed=true;out:close()
 local f=assert(io.open(cfg.dest..'/status.txt','w'));f:write(reason..' '..n);f:close();M:exit()
end
frame=emu.add_machine_frame_notifier(function()
 if closed then return end
 local ok,err=pcall(function()
  n=n+1;mem:write_u8(0xf214,2)
  if mem:read_u8(0xf206)<12 then mem:write_u8(0xf206,64)end
  button(cfg.fire and n>=cfg.delay)
  if cfg.fire then mem:write_u8(0xf251,cfg.weapon);mem:write_u8(0xf257,99)end
  if n==1 then
   local f=assert(io.open(cfg.dest..'/inicio.bin','wb'));f:write(mem:read_range(0xe000,0xffff,8));f:close()
  end
  if snapshot_due and n==snapshot_due then M.screens[':screen']:snapshot(cfg.dest..string.format('/evento_%05d.png',n));snapshot_due=nil end
  if n%120==0 then M.screens[':screen']:snapshot(cfg.dest..string.format('/f%05d.png',n))end
  if n>=cfg.frames then finish('ok')end
 end)
 if not ok then finish(tostring(err))end
end)
