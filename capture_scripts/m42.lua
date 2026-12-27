local m=manager.machine
local cpu=m.devices[':maincpu']
local mem=cpu.spaces.program
local dest=assert(os.getenv('D42'))
local limit=tonumber(os.getenv('N42'))
local start=tonumber(os.getenv('S42'))
local shooting=os.getenv('F42')=='1'
local out=assert(io.open(dest..'/video.z','wb'))
local log=assert(io.open(dest..'/progresso.csv','w'))
local zip=require('zlib').deflate(1)
local lo,hi,pal,n,prev,entered,closed=0,0,0,0,-1,0,false
local function input(port,mask,on)
 for _,f in pairs(m.ioport.ports[port].fields) do if f.mask==mask then f:set_value(on and 1 or 0) end end
end
local function sample()
 lo=mem:read_u8(0xe0d2);hi=mem:read_u8(0xe0d3);pal=mem:read_u8(0xe0d5)&3
end
local function finish(reason)
 if closed then return end
 closed=true;log:write('# '..reason..'\n');log:close()
 local rest=zip('','finish');out:write(rest);out:close()
 m:exit()
end
local function tick()
 if closed then return end
 n=n+1;sample()
 if n<260 then
  input(':SYSTEM',128,n>=150 and n<154)
  input(':SYSTEM',1,n>=210 and n<216)
 end
 local stage=mem:read_u8(0xe103)
 if start>1 and n>210 and n<285 and stage==0 then mem:write_u8(0xe103,start-1) end
 if n>=260 then
  mem:write_u8(0xe0a5,2)
  if shooting then input(':P1',16,n%4<2) end
 end
 local row=string.pack('<I4I2I1I1',n,lo+256*hi,pal,stage)..mem:read_range(0xcc00,0xcc7f,8)..mem:read_range(0xd800,0xdbff,8)..mem:read_range(0xe000,0xefff,8)
 local packed=zip(row,n%240==0 and 'sync' or 'none');out:write(packed)
 if stage~=prev or n%600==0 then
  log:write(string.format('%d,%d,%d,%d,%02X,%02X,%02X,%02X\n',n,stage,lo+hi*256,pal,mem:read_u8(0xe101),mem:read_u8(0xe102),mem:read_u8(0xe099),mem:read_u8(0xebd0)));log:flush();out:flush()
 end
 if n>260 and stage~=prev then
  if prev==31 then finish('32 etapas');return end
  entered=n
 end
 prev=stage
 if n==400 or n==1000 or n==2100 or n==3500 or (entered>0 and (n-entered==1000 or n-entered==3150)) then
  pcall(function() m.screens[':screen']:snapshot(dest..string.format('/f%07d.png',n)) end)
 end
 if n>=limit or n-entered>22000 then finish('limite') end
end
local function safe()
 local ok,err=pcall(tick);if not ok then finish(tostring(err)) end
end
if emu.add_machine_frame_notifier then sub42=emu.add_machine_frame_notifier(safe)
else emu.register_frame_done(safe,'frame') end
