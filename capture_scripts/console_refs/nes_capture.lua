-- 1943 NES: untouched gameplay baseline, with native PPU/APU writes and RAM per frame.
local M=manager.machine;local mem=M.devices[':maincpu'].spaces.program
local vram=M.devices[':ppu'].spaces.videoram
local dest=assert(os.getenv('REF_OUT'));local limit=tonumber(os.getenv('REF_FRAMES')or'3600');local n=0
local menu=os.getenv('REF_MENU')=='1';local phase=tonumber(os.getenv('REF_PHASE')or'0');local mapping=os.getenv('REF_MAP')=='1'
local ram=assert(io.open(dest..'/ram.bin','wb'));local events=assert(io.open(dest..'/eventos.csv','w'));events:write('quadro,tipo,endereco,valor,pc\n')
local ppu=assert(io.open(dest..'/ppu.bin','wb'));local idx=assert(io.open(dest..'/ppu_idx.csv','w'));idx:write('quadro,tipo,offset,tamanho\n')
local pos=0;local last={};ref_taps={}
local function event(kind,a,d)events:write(string.format('%d,%s,%04X,%02X,%04X\n',n,kind,a,d,M.devices[':maincpu'].state.PC.value))end
local function store(kind,a,b)
 local data=vram:read_range(a,b,8)
 if last[kind]~=data then last[kind]=data;idx:write(string.format('%d,%s,%d,%d\n',n,kind,pos,#data));ppu:write(data);pos=pos+#data end
end
frame=emu.add_machine_frame_notifier(function()
 n=n+1
 if n==1 then
  ref_taps[1]=mem:install_write_tap(0x2000,0x3fff,'ref_ppu',function(a,d)event('ppu',0x2000+(a&7),d)end)
  ref_taps[2]=mem:install_write_tap(0x4000,0x4017,'ref_apu_dma',function(a,d)event('apu_dma',a,d)end)
  ref_taps[3]=mem:install_write_tap(0x8000,0xffff,'ref_mapper',function(a,d)event('mapper',a,d)end)
  ref_taps[4]=mem:install_write_tap(0x715,0x715,'ref_stage',function(a,d)
   event('fase_nativa',a,d)
   local pc=M.devices[':maincpu'].state.PC.value
   if os.getenv('REF_PHASE')and(pc==0xf3e3 or pc==0xf3e6)then event('selecao_fase',a,phase);return phase end
  end)
  local f=assert(io.open(dest..'/machine.txt','w'))
  for k,v in pairs(M.ioport.ports)do for name,field in pairs(v.fields)do f:write(k,' ',name,' ',field.mask,'\n')end end;f:close()
 end
 local start=false;for _,s in ipairs(menu and{120,150}or{200,400})do if n>=s and n<s+6 then start=true end end
 if menu and n<115 then mem:write_u8(0x715,phase)end
 if mapping and n>1300 and mem:read_u8(0x400)==0xff then
  local energy=mem:read_u8(0x410)+10*mem:read_u8(0x411)+100*mem:read_u8(0x412)
  if energy>0 and energy<16 then
   event('assist_energy',0x410,64);mem:write_u8(0x410,4);mem:write_u8(0x411,6);mem:write_u8(0x412,0)
  end
 end
 for _,port in pairs(M.ioport.ports)do for name,field in pairs(port.fields)do
  if name=='P1 Start'then if start then field:set_value(1)else field:clear_value()end end
  if name=='P1 A'then field:clear_value()end
  if name=='P1 Right'then field:clear_value()end
  if name=='P1 B'then
   local upgrade=(mem:read_u8(0x400)>=0xfa and mem:read_u8(0x347)>0)
   local tap=(menu and n>=20 and n<200 or not menu and n>=900 and n<1300)and n%12<4
   if tap or(mapping and n>1300 and mem:read_u8(0x400)==0xff)then field:set_value(1)else field:clear_value()end
  end
 end end
 ram:write(mem:read_range(0,0x7ff,8));store('chr',0,0x1fff);store('nt',0x2000,0x2fff);store('pal',0x3f00,0x3f1f)
 if n%600==0 or n==1 then M:save(dest..string.format('/f%06d.sta',n))end
 if n>=limit then ram:close();events:close();ppu:close();idx:close();local f=assert(io.open(dest..'/status.txt','w'));f:write('ok '..n);f:close();M:exit()end
end)
