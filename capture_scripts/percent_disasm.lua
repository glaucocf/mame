-- Disassembly only; not a gameplay experiment.
local M=manager.machine;local mem=M.devices[':maincpu'].spaces.program
local dest=assert(os.getenv('DEST'));local done=false
frame=emu.add_machine_frame_notifier(function()
 if done then return end;done=true
 local ok,err=pcall(function()
  assert(M.debugger,'debugger unavailable')
  M.debugger:command('dasm "'..dest..'/fixed.asm",0,8000,1')
  for b=0,7 do
   mem:write_u8(0xc804,b<<2)
   M.debugger:command('dasm "'..dest..'/bank'..b..'.asm",8000,4000,1')
  end
 end)
 local f=assert(io.open(dest..'/dasm_status.txt','w'));f:write(ok and'ok'or tostring(err));f:close();M:exit()
end)
