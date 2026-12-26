-- Registros de colisão dos DAIHIRYUs no Z80, fases 6 e 11.
local m=manager.machine
local cpu=m.devices[':maincpu']
local mem=cpu.spaces.program
local ram=m.memory.shares[':spriteram']
local function get(a) return ram:read_u8(a-0xf000) end
local function set(a,v) mem:write_u8(a,v) end
local function read(a) return mem:read_u8(a) end
local function ref(a) return get(a+28)+256*get(a+29) end
local function hex(x) return string.format('%04X',x) end
local dest=os.getenv('DAI_DIR')..'/'
local kai=os.getenv('DAI_ROM')=='1943h11111'
local stage=tonumber(os.getenv('DAI_STAGE'))
local mode=os.getenv('DAI_MODE')
local bonus=kai and 0xe554 or 0xe553
local large=kai and 0x65c5 or 0x6490
local medium=kai and 0x5dfd or 0x5cec
local small=kai and 0x578c or 0x5680
local t,closed=0,false
local pl,q=0xf200,0xf380
local taps={}
dai_taps=taps
local files={}
local function file(name,header)
 local f=assert(io.open(dest..name..'.csv','w'));files[#files+1]=f;f:write(header..'\n');return f
end
local function finish(res)
 if closed then return end
 closed=true
 for _,f in ipairs(files)do f:close()end
 local status=assert(io.open(dest..mode..'.txt','w'));status:write(res);status:close()
 m:exit()
end
local function watch(kind,a,fn)
 local nm='dai_'..kind..hex(a)
 if kind=='w' then taps[#taps+1]=mem:install_write_tap(a,a,nm,fn)
 else taps[#taps+1]=mem:install_read_tap(a,a,nm,fn) end
end
local function coords(a,big)
 if get(a+8)==32 then return get(a+34),get(a+3) end
 local o=big and 64 or 0
 return get(a+o+2),get(a+o+3)
end
local function eligible(a,pc)
 return (pc==large or pc==small or pc==medium) and cpu.state.IX.value==a and get(a+9)&3==3
end
local tick
if mode=='onda' then
 local born=file('nascimentos','tick,addr,pc,hl,estado,e164,e165')
 local dat=file('passagens','tick,addr,pc,hl,ref,estado,hp,rx,ry,x,y,pal,cod,raiz_x,raiz_y,flag,e131,contador,total')
 local birth,saved,requested,done={},{},nil,0
 local open=false
 for a=0xf5c0,0xffe0,32 do
  watch('w',a+8,function(_,v)
   if closed or v==0 or get(a+8)~=0 then return end
   local pc=cpu.state.PC.value
   local hl=cpu.state.HL.value
   birth[a]={hl=hl,pc=pc}
   if read(0xe165)~=0 then born:write(table.concat({t,hex(a),hex(pc),hex(hl),v,read(0xe164),read(0xe165)},',')..'\n') end
  end)
  watch('r',a+9,function()
   if closed or not open then return end
   local pc=cpu.state.PC.value
   if not eligible(a,pc) then return end
   local big=pc==large
   local x,y=coords(a,big)
   local b=birth[a] or {hl=0,pc=0}
   local r=ref(a)
   local code=get(a)+((get(a+1)&224)<<3)
   dat:write(table.concat({t,hex(a),hex(b.pc),hex(b.hl),hex(r),get(a+8),get(a+11),get(a+12),get(a+13),x,y,get(a+1)&15,hex(code),get(a+2),get(a+3),get(a+9),read(0xe131),read(bonus),read(0xe552)},',')..'\n')
   local id=hex(b.hl)
   if not requested and not saved[id] and x>=46 and x<=210 and y>=50 and y<=202 and get(a+11)>0 then
    requested={id=id,a=a,x=x,y=y,big=big}
   end
  end)
 end
 local samples=file('amostras','id,addr,ref,pc,estado,x,y,raiz_x,raiz_y,hp,rx,ry,tick,controle')
 tick=function()
  set(pl+20,2)
  if get(pl+6)<16 then set(pl+6,64) end
  if requested then
   local a,id=requested.a,requested.id
   local x,y=coords(a,requested.big)
   if get(a+9)&3==3 and get(a+8)~=0 then
    local prefix=dest..'amostra_'..id
    m:save(prefix..'.sta')
    assert(not m.screens[':screen']:snapshot(prefix..'.png'))
    samples:write(table.concat({id,hex(a),hex(ref(a)),hex(birth[a].pc),get(a+8),x,y,get(a+2),get(a+3),get(a+11),get(a+12),get(a+13),t,get(pl+8)},',')..'\n')
    samples:flush();saved[id]=true;done=done+1
   end
   requested=nil
  end
  if read(0xe165)~=0 and not open then open=true end
  if (open and (read(0xe165)==0 or read(0xe450)~=stage-1 or get(pl+8)==12)) or t>10500 then
   finish((done>0 and 'ok ' or 'sem amostras ')..done..' snapshots, '..t..' ticks')
  end
 end
elseif mode=='testes' or mode=='extras' then
 local out=file(mode=='extras' and 'extras' or 'impactos','id,alvo,ref,caso,tick,grande,x,y,raiz_x,raiz_y,rx,ry,dx,dy,px,py,tiro_x,tiro_y,hp0,hp1,forca0,forca1,estado_tiro,energia0,energia1,estado_p,escolta0,escolta1,contagem0,contagem1,e131,pc_dano,iy,pc_energia,pc_contagem,dono')
 local poses=mode=='extras' and file('poses','id,x,y,raiz_x,raiz_y,estado,hp,rx,ry,capacidade,tick') or nil
 local trials={}
 local further=file(mode..'_outras_escritas','id,caso,tick,alvo,ix,iy,pc,addr,antes,depois')
 local cases={'tiro_fora_x','tiro_fora_y','tiro_limite','por_igual','residuo','simultaneo','contato_fora_x','contato_fora_y','contato_limite','integro','fraco','escolta1','escolta3','empate','excesso','lateral_tiro','lateral_corpo','vertical_tiro','vertical_corpo'}
 if mode=='extras' then cases={'capacidade','2p','dupla','imagem'} end
 for line in io.lines(dest..'amostras.csv') do
  local id,a,r=line:match('^(%x+),(%x+),(%x+),')
  if id then
   for _,c in ipairs(cases)do
    trials[#trials+1]={id=id,a=tonumber(a,16),ref=tonumber(r,16),case=c}
   end
  end
 end
 local pos=0
 local tr,step,row,editing
 local function record()
  local a=tr.a
  local vals={tr.id,hex(a),hex(tr.ref),tr.case,t,row.big and 1 or 0,row.x,row.y,row.rootx,row.rooty,row.rx,row.ry,
   row.dx,row.dy,row.px,row.py,row.qx,row.qy,row.hp,row.hp1 or row.hp,row.power,row.power1 or row.power,row.shot1 or (row.power>0 and 2 or 0),row.en,
   row.en1 or row.en,row.state or 2,row.es,row.es1 or row.es,row.count,row.count1 or row.count,row.phase,
   row.pc or '-',row.iy or '-',row.pcen or '-',row.pcscore or '-',row.owner or 0}
  out:write(table.concat(vals,',')..'\n');out:flush()
 end
 local function place(a,pc)
  local big=pc==large
  local x,y=coords(a,big)
  local rx,ry=get(a+12),get(a+13)
  local c=tr.case
  local shot=c:find('tiro')~=nil or c=='por_igual' or c=='residuo' or c=='simultaneo'
  local contact=not shot or c=='simultaneo'
  local dx,dy=0,0
  if c:find('fora_x') then dx=rx+(shot and 9 or 8)
  elseif c:find('fora_y') then dy=ry+(shot and 9 or 6)
  elseif c:find('limite') then dx=rx+(shot and 8 or 7);dy=ry+(shot and 8 or 5)
  elseif c:find('lateral') then dx=rx+(shot and 8 or 7)
  elseif c:find('vertical') then dy=ry+(shot and 8 or 5) end
  if x>128 then dx=-dx end
  if y>128 then dy=-dy end
  local px=x+(pc==small and 8 or 0)+dx
  local py=y-(pc==small and 0 or 8)+dy
  local qx,qy=x+dx-(pc==medium and 8 or 0),y+dy-(pc==medium and 8 or 0)
  local hp=get(a+11)
  local es=c=='escolta1' and 1 or c=='escolta3' and 3 or 0
  local en=c=='capacidade' and read(0xe12f) or 64
  if c=='fraco' then hp=1 end
  if c=='empate' or c=='excesso' then
   hp=math.min(16,hp);en=hp*(big and 4 or 8)-(c=='excesso' and 1 or 0)
  end
  local power=c=='por_igual' and hp or c=='residuo' and hp+3 or 1
  if not shot then power=0 end
  editing=true
  set(a+11,hp)
  set(pl+4,es);set(pl+16,es~=0 and 20 or 7);set(pl+17,5)
  set(pl+7,contact and 1 or 0);set(pl+6,en);set(pl+14,0)
  if contact then
   set(pl+2,px-16);set(pl+34,px);set(pl+3,py);set(pl+35,py)
  end
  if c=='2p' or c=='dupla' then
   local other=0xf280
   set(other+2,px-16);set(other+34,px);set(other+3,py);set(other+35,py)
   set(other+4,0);set(other+5,1);set(other+6,en);set(other+7,1);set(other+8,2)
   set(other+16,7);set(other+17,5);set(other+14,0)
   if c=='2p' then set(pl+7,0) end
  end
  if shot then
   for j=0,31 do set(q+j,0) end
   set(q,0x3f);set(q+1,9);set(q+2,qx);set(q+3,qy)
   set(q+6,8);set(q+7,8);set(q+8,2);set(q+13,power)
  end
  row={big=big,x=x,y=y,rx=rx,ry=ry,rootx=get(a+2),rooty=get(a+3),dx=dx,dy=dy,
       px=contact and px or '-',py=contact and py or '-',qx=shot and qx or '-',qy=shot and qy or '-',
       hp=hp,en=en,es=es,power=power,count=read(bonus),phase=read(0xe131)}
  editing=false
 end
 local seen={}
 for _,sample in ipairs(trials)do
  local a=sample.a
  if not seen[a] then
   seen[a]=true
   watch('r',a+9,function()
    if closed or not tr or a~=tr.a or row or t<=step or get(pl+8)~=2 or ref(a)~=tr.ref or tr.case=='imagem' then return end
    local pc=cpu.state.PC.value
    if eligible(a,pc) then place(a,pc) end
   end)
   watch('w',a+11,function(addr,v)
    if row and not editing and tr.a==a and cpu.state.IX.value==a and v<get(addr) then
     row.pc=hex(cpu.state.PC.value);row.iy=hex(cpu.state.IY.value)
     row.hp1=v
    end
   end)
   watch('w',a+14,function(_,v)
    if row and not editing and tr.a==a and cpu.state.IX.value==a then row.owner=v end
   end)
  end
 end
 for _,addr in ipairs({pl+6,pl+8,pl+4,bonus,0xf286,0xf288,q+13,q+8}) do
  watch('w',addr,function(a,v)
   if not row or editing then return end
   if cpu.state.IX.value~=tr.a then
    if get(a)~=v then
     further:write(table.concat({tr.id,tr.case,t,hex(tr.a),hex(cpu.state.IX.value),hex(cpu.state.IY.value),hex(cpu.state.PC.value),hex(a),get(a),v},',')..'\n')
    end
    return
   end
   if a==pl+6 or a==0xf286 then row.en1=v;row.pcen=hex(cpu.state.PC.value)
   elseif a==pl+8 or a==0xf288 then row.state=v
   elseif a==pl+4 then row.es1=v
   elseif a==bonus then row.pcscore=hex(cpu.state.PC.value);row.count1=v
   elseif a==q+13 then row.power1=v
   elseif a==q+8 then row.shot1=v end
  end)
 end
 tick=function()
  if row then record();row=nil;tr=nil end
  if not tr then
   pos=pos+1
   tr=trials[pos]
   if not tr then finish('ok '..(pos-1)..' casos');return end
   step=t
   m:load(dest..'amostra_'..tr.id..'.sta')
   return
  end
  if tr.case=='imagem' then
   local a=tr.a
   local big=get(a+8)==64
   local x,y=coords(a,big)
   if t-step>2 and (t-step==14 or t-step==24 or t-step==38) and get(a+8)~=0 and ref(a)==tr.ref then
    assert(not m.screens[':screen']:snapshot(dest..'pose_'..tr.id..'_'..(t-step)..'.png'))
    poses:write(table.concat({tr.id,x,y,get(a+2),get(a+3),get(a+8),get(a+11),get(a+12),get(a+13),read(0xe12f),t-step},',')..'\n')
   end
   if t-step>=38 then tr=nil;return end
   set(pl+20,2);return
  end
  if t-step>25 then finish('falha '..tr.id..' '..tr.case..' '..hex(ref(tr.a)));return end
  set(pl+20,2);set(pl+7,0)
  for j=q,0xf5a0,32 do set(j+8,0) end
 end
else
 tick=function() finish('erro de modo') end
end
dai_frame=emu.add_machine_frame_notifier(function()
 if closed then return end
 t=t+1
 local ok,why=pcall(tick)
 if not ok then finish(tostring(why)) end
end)
