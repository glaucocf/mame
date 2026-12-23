import fs from 'node:fs/promises';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath,pathToFileURL } from 'node:url';
const require=createRequire(import.meta.url);
const packages='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1112-737-0_26.1112.737.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const {Workbook,SpreadsheetFile}=await import(pathToFileURL(require.resolve('@oai/artifact-tool',{paths:[packages]})).href);
const base=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const dest=path.join(base,'captures/mesa_percentual_01');
const output=path.resolve(base,'../outputs/mesa_percentual_20261117');
await fs.mkdir(output,{recursive:true});
const data=JSON.parse(await fs.readFile(path.join(dest,'dados.json'),'utf8'));
const wb=Workbook.create();
const sim=wb.worksheets.add('Simulador'),alvos=wb.worksheets.add('Alvos'),parts=wb.worksheets.add('Partes'),rules=wb.worksheets.add('Regras');
const dark='#253A50',amber='#FFF0BD',ink='#243447',muted='#62758A';
function val(s,a,v){s.getRange(a).values=[[v]];}
function formula(s,a,v){s.getRange(a).formulas=[[v]];}
function heading(s,a){s.getRange(a).format={fill:dark,font:{name:'Arial',bold:true,color:'#FFFFFF'},rowHeight:32,wrapText:true,horizontalAlignment:'center',verticalAlignment:'center'};}
function input(s,a){s.getRange(a).format.fill=amber;s.getRange(a).format.font.color='#875400';}
function setup(s,range,title){s.showGridLines=false;s.getRange(range).format={font:{name:'Arial',size:10,color:ink},rowHeight:23,verticalAlignment:'center'};val(s,'A2',title);s.getRange('A2').format.font={name:'Arial',size:16,bold:true,color:dark};}
const rows=[],pRows=[];let pn=7;
for(const engine of data)for(const t of engine.stages){
 const key=`${engine.engine==='1943'?'1943':'Kai'}-${String(t.stage).padStart(2,'0')} ${t.name}`;
 const [cap,first,later]=engine.constants.energy[t.stage-1];
 rows.push([key,engine.engine,t.stage,t.name,t.alias,t.family,t.total_hp??0,t.parts?.length??0,t.cycles??0,t.hp_per_cycle??0,t.wave_total_firing??0,cap,first,later,t.minimum,engine.rom,t.parts?.[0]?.frame??0]);
 for(const p of t.parts??[])pRows.push([key,engine.engine,t.stage,t.name,p.index,p.code,p.hp,0,1,null,null,p.frame,p.ref,null]);
}
setup(alvos,'A1:Q40','Alvos de 1943 e 1943 Kai');
val(alvos,'A4','Referência: primeira tentativa nas capturas inglesas híbridas. Kai inclui as 16 fases estendidas.');
alvos.getRange('A6:Q6').values=[['Identificação','Engine','Fase','Alvo','Alias','Família','HP total','Partes','Ciclos','HP/ciclo','Dai: gerados¹','Energia máx.','Recarga inicial','Recarga repetida','Mínimo (%)','ROM de referência','Quadro da peça']];
alvos.getRange('A7:Q38').values=rows;heading(alvos,'A6:Q6');
alvos.getRange('A:A').format.columnWidth=28;alvos.getRange('B:B').format.columnWidth=15;alvos.getRange('C:C').format.columnWidth=8;alvos.getRange('D:F').format.columnWidth=16;alvos.getRange('G:O').format.columnWidth=14;alvos.getRange('P:P').format.columnWidth=18;alvos.getRange('Q:Q').format.columnWidth=19;
alvos.getRange('G7:O38').setNumberFormat('0');alvos.freezePanes.freezeRows(6);alvos.freezePanes.freezeColumns(1);
val(alvos,'A40','¹ Quantidade observada na campanha com tiros. O total dos Daihiryus varia com a execução; pode ser substituído no Simulador.');
alvos.tables.add('A6:Q38',true,'AlvosArcade');
setup(parts,`A1:N${pRows.length+7}`,'Partes dos navios');
val(parts,'A4','Filtre o alvo. HP restante: 0 = destruída. Participa: 0 exclui a peça desta tentativa; 1 a inclui.');
parts.getRange('A6:N6').values=[['Identificação','Engine','Fase','Alvo','Peça','Gráfico (hex)','HP inicial','HP restante','Participa: 0/1','Dano creditado','Entrada inválida','Quadro de origem','Rotina (hex)','HP considerado']];heading(parts,'A6:N6');
parts.getRange(`A7:N${pRows.length+6}`).values=pRows;
parts.getRange('A:A').format.columnWidth=28;parts.getRange('B:B').format.columnWidth=14;parts.getRange('C:C').format.columnWidth=8;parts.getRange('D:D').format.columnWidth=17;parts.getRange('E:L').format.columnWidth=16;
const last=pRows.length+6;
parts.getRange(`J7:J${last}`).formulas=pRows.map((_,i)=>[`=IF(K${i+7}=0,(G${i+7}-H${i+7})*I${i+7},0)`]);
parts.getRange(`N7:N${last}`).formulas=pRows.map((_,i)=>[`=IF(K${i+7}=0,G${i+7}*I${i+7},0)`]);
parts.getRange(`K7:K${last}`).formulas=pRows.map((_,i)=>[`=IF(OR(NOT(ISNUMBER(H${i+7})),NOT(ISNUMBER(I${i+7}))),1,IF(AND(H${i+7}>=0,H${i+7}<=G${i+7},MOD(H${i+7},1)=0,OR(I${i+7}=0,I${i+7}=1)),0,1))`]);
input(parts,`H7:I${last}`);parts.getRange(`G7:I${last}`).setNumberFormat('0');parts.getRange(`J7:L${last}`).setNumberFormat('0');parts.getRange('M:N').format.columnWidth=16;
parts.getRange(`H7:H${last}`).dataValidation={rule:{type:'whole',operator:'between',formula1:0,formula2:'G7'}};
parts.getRange(`K7:K${last}`).conditionalFormats.add('cellIs',{operator:'greaterThan',formula:0,format:{fill:'#FCE4E4',font:{color:'#A71919',bold:true}}});
parts.getRange(`I7:I${last}`).dataValidation={rule:{type:'list',values:['0','1']}};
parts.tables.add(`A6:N${last}`,true,'PartesNavios');parts.freezePanes.freezeRows(6);parts.freezePanes.freezeColumns(1);
setup(rules,'A1:F40','Regras do arcade e modo de uso');
rules.getRange('A6:B6').values=[['Dígito da fração','Conversão nativa']];heading(rules,'A6:B6');
rules.getRange('A7:B22').values=[0,1,1,2,3,4,4,5,5,6,6,7,8,8,9,9].map((x,i)=>[i,x]);
rules.getRange('D6:F6').values=[['Faixa a partir de (%)','Primeira tentativa','Nova tentativa']];heading(rules,'D6:F6');
rules.getRange('D7:F12').values=[0,60,70,80,90,100].map((p,i)=>[p,data[0].constants.bonus[0][i],data[0].constants.bonus[1][i]]);
val(rules,'D15','Pontos / energia excedente');val(rules,'E15',10);
val(rules,'D17','Fonte das regras');val(rules,'D18','ROMs: banco 1, percentual; banco 0, Ayako; ROM fixa, bônus e recarga.');rules.getRange('D18:F20').format.wrapText=true;rules.getRange('D18').format.rowHeight=80;
const notes=[
 ['1. Escolher o alvo','Em Simulador, escolha uma das 32 identificações no campo amarelo.'],
 ['2. Navios','Na aba Partes, filtre a identificação e altere HP restante das peças. O percentual soma o dano dessas peças.'],
 ['3. Ayako','Informe se foi abatida e quantos quadros decorreram desde o início da contagem. Se escapou, informe os ciclos restantes.'],
 ['4. Daihiryu','Informe gerados e abatidos. Campos vazios usam o total observado e consideram todos abatidos.'],
 ['5. Porta-aviões','Informe energia ao pousar e tentativa: 0 é a primeira; 1 é a repetição. A tabela por fase determina a recarga.'],
 ['Fórmula da fração','q = inteiro(256 × dano / total). O percentual é 10 × tabela[inteiro(q/16)] + tabela[resto(q,16)].'],
 ['Ayako abatida','Percentual = 100 − 10 × inteiro(quadros/660). Antes de 3060 quadros. Cada ciclo tem 64 HP no 1943 e 72 HP no Kai.'],
 ['Ayako escapou','Percentual = 10 × ciclos completos removidos. O dano parcial no último ciclo aberto não é creditado.'],
 ['Bônus e energia','O percentual escolhe os pontos. A energia depende da fase, da tentativa e do sucesso; o excedente rende 10 pontos/unidade.'],
 ['YAMATO','A conclusão final segue para o encerramento. Não há recarga para outra fase nem bônus de retorno ao porta-aviões neste cálculo.'],
 ['Repetição do combate','Os HP de referência são da primeira tentativa. Para peças ausentes na repetição, marque Participa = 0 na aba Partes; elas saem do total e do dano.'],
 ['Referências','Dados: catalogacao_01 e campanha_com_tiro_01 das ROMs 1943h10111 e 1943h11000. Scripts de coleta preservam HP e contadores dos alvos.'],
 ];
rules.getRange('A25:B36').values=notes;rules.getRange('A25:A36').format.font.bold=true;rules.getRange('B25:B36').format.wrapText=true;rules.getRange('A25:B36').format.rowHeight=54;
rules.getRange('A:A').format.columnWidth=25;rules.getRange('B:B').format.columnWidth=56;rules.getRange('C:C').format.columnWidth=3;rules.getRange('D:D').format.columnWidth=30;rules.getRange('E:F').format.columnWidth=19;
rules.getRange('E7:F12').setNumberFormat('#,##0');
setup(sim,'A1:F46','Teste de mesa dos alvos');sim.tabColor=dark;
sim.getRange('A:A').format.columnWidth=31;sim.getRange('B:B').format.columnWidth=29;sim.getRange('C:C').format.columnWidth=3;sim.getRange('D:D').format.columnWidth=30;sim.getRange('E:E').format.columnWidth=22;sim.getRange('F:F').format.columnWidth=3;
val(sim,'A3','Alvo');val(sim,'B3',rows[0][0]);input(sim,'B3');sim.getRange('B3').dataValidation={rule:{type:'list',formula1:'Alvos!$A$7:$A$38'}};
const lookup=col=>`INDEX(Alvos!$${col}$7:$${col}$38,$B$28)`;
val(sim,'A5','Engine');formula(sim,'B5',`=${lookup('B')}`);val(sim,'A6','Família');formula(sim,'B6',`=${lookup('F')}`);
const inputs=[['A8','Tentativa: 0 inicial, 1 repetida','B8',0],['A9','Energia ao pousar','B9',32],['A10','Conclusão integral E152: 0/1','B10',0],['A12','Ayako abatida: 0/1','B12',1],['A13','Quadros até abater a Ayako','B13',600],['A14','Ciclos restantes se escapou','B14',2],['A16','Daihiryu: total gerado¹','B16',null],['A17','Daihiryu: abatidos¹','B17',null],['A19','Mínimo (%) — vazio usa original','B19',null]];
for(const [a,label,b,value]of inputs){val(sim,a,label);val(sim,b,value);input(sim,b);}
val(sim,'A21','Entradas');formula(sim,'B21',`=IF(OR(NOT(ISNUMBER(B8)),AND(B8<>0,B8<>1),NOT(ISNUMBER(B9)),B9<0,B9>255,MOD(B9,1)<>0),"Rever tentativa/energia",IF(AND(B19<>"",OR(NOT(ISNUMBER(B19)),B19<0,B19>100,MOD(B19,1)<>0)),"Rever mínimo",IF(B6="Navio",IF(OR(AND(B10<>0,B10<>1),SUMIFS(Partes!$K$7:$K$${last},Partes!$A$7:$A$${last},B3)>0),"Rever peças/conclusão",""),IF(B6="Ayako",IF(OR(AND(B12<>0,B12<>1),AND(B12=1,OR(NOT(ISNUMBER(B13)),B13<0,B13>=3060,MOD(B13,1)<>0)),AND(B12=0,OR(NOT(ISNUMBER(B14)),B14<1,B14>B30,MOD(B14,1)<>0))),"Rever quadros/ciclos",""),IF(OR(B31<1,B32<0,B32>B31,MOD(B31,1)<>0,MOD(B32,1)<>0),"Rever gerados/abatidos","")))))`);
sim.getRange('B21').conditionalFormats.add('notContainsBlanks',{format:{font:{color:'#A71919',bold:true}}});
const priorValidation=sim.getRange('B21').formulas[0][0].slice(1);
formula(sim,'B21',`=IF(COUNTIF(Alvos!$A$7:$A$38,B3)<>1,"Selecione um alvo",IF(OR(NOT(ISNUMBER(B8)),NOT(ISNUMBER(B9)),AND(B19<>"",NOT(ISNUMBER(B19))),AND(B6="Navio",NOT(ISNUMBER(B10))),AND(B6="Ayako",OR(NOT(ISNUMBER(B12)),AND(B12=1,NOT(ISNUMBER(B13))),AND(B12=0,NOT(ISNUMBER(B14))))),AND(B6="Daihiryu",OR(AND(B16<>"",NOT(ISNUMBER(B16))),AND(B17<>"",NOT(ISNUMBER(B17)))))),"Use entradas numéricas",${priorValidation}))`);
val(sim,'A23','Amarelo: editar. Fórmulas: automáticas.');val(sim,'D16','Navio: edite o HP restante na aba Partes.');val(sim,'D17','Ayako: os quadros contam desde o início do combate.');val(sim,'D18','¹ Vazio: total observado e todos abatidos.');val(sim,'D19','Daihiryu: o número gerado varia com a execução.');val(sim,'D20','Total inclui Special Bonus + energia excedente.');val(sim,'D21','Outros bônus do jogo não entram nesse total.');
sim.getRange('D16:D21').format.wrapText=true;sim.getRange('D16:D21').format.rowHeight=36;sim.getRange('D16:D21').format.font.color=muted;
const helperLabels=['Índice do alvo','Fase','Ciclos iniciais da Ayako','Total contabilizado','Dano / abates creditados','Fração q (0–255)','Percentual nativo (%)','Mínimo de aprovação (%)','Missão cumprida: 0/1','Capacidade de energia','Recarga prevista','Faixa do bônus','Special Bonus','Energia recuperada','Pontos de energia excedente','Energia ao sair','Soma destes bônus'];
sim.getRange('A27:B27').values=[['Etapas do cálculo','Valor']];heading(sim,'A27:B27');helperLabels.forEach((s,i)=>val(sim,`A${i+28}`,s));
formula(sim,'B28','=IF(COUNTIF(Alvos!$A$7:$A$38,B3)=1,MATCH(B3,Alvos!$A$7:$A$38,0),1)');formula(sim,'B29',`=${lookup('C')}`);formula(sim,'B30',`=${lookup('I')}`);
formula(sim,'B31',`=IF(B6="Daihiryu",IF(B16="",${lookup('K')},B16),IF(B6="Navio",SUMIFS(Partes!$N$7:$N$${last},Partes!$A$7:$A$${last},B3),B30*${lookup('J')}))`);
formula(sim,'B32',`=IF(B6="Daihiryu",IF(B17="",B31,B17),IF(B6="Navio",SUMIFS(Partes!$J$7:$J$${last},Partes!$A$7:$A$${last},B3),0))`);
formula(sim,'B33','=IF(AND(B31>0,B32>=0,B32<B31),INT(256*B32/B31),0)');
formula(sim,'B34','=IF(B21<>"","",IF(B6="Ayako",IF(B12=1,100-10*INT(B13/660),10*(B30-B14)),IF(AND(B6="Navio",B10=1),100,IF(B32=0,0,IF(B32=B31,100,10*INDEX(Regras!$B$7:$B$22,INT(B33/16)+1)+INDEX(Regras!$B$7:$B$22,MOD(B33,16)+1))))))');
formula(sim,'B35',`=IF(B19="",${lookup('O')},B19)`);
formula(sim,'B36','=IF(B21<>"","",IF(B6="Ayako",B12,IF(B34>=B35,1,0)))');formula(sim,'B37',`=${lookup('L')}`);
formula(sim,'B38',`=IF(B21<>"","",IF(OR(B36=0,B29=16),0,IF(B8=0,${lookup('M')},${lookup('N')})))`);
formula(sim,'B39','=IF(B21<>"","",IF(B34<60,1,2+INT((B34-60)/10)))');
formula(sim,'B40','=IF(B21<>"","",IF(OR(B36=0,B29=16),0,INDEX(Regras!$E$7:$F$12,B39,B8+1)))');
formula(sim,'B41','=IF(B21<>"","",MIN(B38,MAX(0,B37-B9)))');formula(sim,'B42','=IF(B21<>"","",(B38-B41)*Regras!$E$15)');formula(sim,'B43','=IF(B21<>"","",B9+B41)');formula(sim,'B44','=IF(B21<>"","",B40+B42)');
const outputs=[['D5','Destruição do alvo','E5','=IF(B21<>"","",B34/100)'],['D6','Situação','E6','=IF(B21<>"","Rever entradas",IF(B36=1,"Cumprida","Abortada"))'],['D7','Special Bonus (pontos)','E7','=B40'],['D8','Recarga prevista (unidades)','E8','=B38'],['D9','Energia recuperada','E9','=B41'],['D10','Energia ao sair','E10','=B43'],['D11','Pontos de energia excedente','E11','=B42'],['D12','Total destes bônus (pontos)','E12','=B44'],['D14','Próxima etapa','E14','=IF(B21<>"","",IF(B29=16,IF(B36=1,"Encerramento","Continuar combate"),IF(AND(B6="Navio",B36=0,B8=0),"Repetir alvo","Fase "&(B29+1))))']];
for(const [a,label,b,f]of outputs){val(sim,a,label);formula(sim,b,f);}sim.getRange('E5').setNumberFormat('0%');sim.getRange('E7:E12').setNumberFormat('#,##0');sim.getRange('D5:E5').format.font={name:'Arial',size:16,bold:true,color:dark};sim.getRange('D12:E12').format.font.bold=true;
sim.getRange('B8').dataValidation={rule:{type:'list',values:['0','1']}};for(const a of ['B10','B12'])sim.getRange(a).dataValidation={rule:{type:'list',values:['0','1']}};
sim.getRange('A27:B44').format.rowHeight=24;sim.getRange('A28:A44').format.font.color=muted;
// Verification and preview. Excel performs an additional native recalculation after export.
wb.recalculate();
console.log((await wb.inspect({kind:'table',range:'Simulador!D5:E14',include:'values,formulas',tableMaxRows:10,tableMaxCols:2,maxChars:2000})).ndjson);
console.log((await wb.inspect({kind:'match',searchTerm:'#REF!|#DIV/0!|#VALUE!|#NAME\\?|#N/A|#NUM!|#NULL!|#SPILL!|#CALC!',options:{useRegex:true,maxResults:20},summary:'formula errors',maxChars:1200})).ndjson);
for(const [s,r]of [['Simulador','A1:F23'],['Alvos','A1:J12'],['Partes','A1:K13'],['Regras','A1:F22']]){
 const blob=await wb.render({sheetName:s,range:r,scale:1,format:'png'});await fs.writeFile(path.join(dest,`preview_${s}.png`),new Uint8Array(await blob.arrayBuffer()));
}
await(await SpreadsheetFile.exportXlsx(wb)).save(path.join(output,'Teste_de_mesa_1943_e_Kai.xlsx'));
console.log('Saved',path.join(output,'Teste_de_mesa_1943_e_Kai.xlsx'));
