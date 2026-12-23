$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$project=Split-Path -Parent $root
$path=Join-Path $project 'outputs/mesa_percentual_20261117/Teste_de_mesa_1943_e_Kai.xlsx'
$data=Get-Content -LiteralPath (Join-Path $root 'captures/mesa_percentual_01/dados.json') -Raw -Encoding UTF8 | ConvertFrom-Json
$excel=$null;$book=$null;$results=[System.Collections.Generic.List[object]]::new()
function Assert-Value($sheet,$address,$expected,$description){
    $actual=$sheet.Range($address).Value2
    if($actual -ne $expected){throw "$description $address esperado=$expected observado=$actual"}
}
try{
    $excel=New-Object -ComObject Excel.Application
    $excel.Visible=$false;$excel.DisplayAlerts=$false
    $book=$excel.Workbooks.Open($path,0,$false)
    $excel.Calculation=-4105
    $sim=$book.Worksheets.Item('Simulador');$parts=$book.Worksheets.Item('Partes')
    foreach($engine in $data){foreach($target in $engine.stages){
        $prefix=if($engine.engine -eq '1943'){'1943'}else{'Kai'}
        $key='{0}-{1:00} {2}' -f $prefix,$target.stage,$target.name
        $sim.Range('B3').Value2=$key;$excel.CalculateFullRebuild()
        Assert-Value $sim 'B21' '' $key
        Assert-Value $sim 'E5' 1 $key
        $bonus=if($target.stage -eq 16){0}else{50000}
        Assert-Value $sim 'E7' $bonus $key
        $refill=if($target.stage -eq 16){0}else{$engine.constants.energy[$target.stage-1][1]}
        Assert-Value $sim 'E8' $refill $key
        $results.Add([pscustomobject]@{alvo=$key;percentual=$sim.Range('E5').Value2;bonus=$sim.Range('E7').Value2;recarga=$sim.Range('E8').Value2})
    }}
    $sim.Range('B3').Value2='1943-06 DAIHIRYU I';$sim.Range('B16').Value2=[double]19;$sim.Range('B17').Value2=[double]17;$excel.CalculateFullRebuild()
    Assert-Value $sim 'E5' 0.94 'Daihiryu 17/19'
    Assert-Value $sim 'E7' 10000 'Daihiryu 94%'
    $sim.Range('B3').Value2='Kai-06 DAIHIRYU I';$sim.Range('B16').Value2=[double]14;$sim.Range('B17').Value2=[double]8;$excel.CalculateFullRebuild()
    Assert-Value $sim 'E5' 0.61 'Daihiryu 8/14'
    Assert-Value $sim 'E7' 0 'Daihiryu abortado'
    $sim.Range('B16:B17').ClearContents()
    $sim.Range('B3').Value2='Kai-03 AYAKO I'
    foreach($case in @(@(659,1,50000),@(660,0.9,10000),@(1320,0.8,5000),@(2640,0.6,2000))){
        $sim.Range('B13').Value2=[double]$case[0];$excel.CalculateFullRebuild()
        Assert-Value $sim 'E5' $case[1] 'Ayako quadros'
        Assert-Value $sim 'E7' $case[2] 'Ayako bonus'
    }
    $sim.Range('B12').Value2=[double]0;$sim.Range('B14').Value2=[double]2;$excel.CalculateFullRebuild()
    Assert-Value $sim 'E5' 0.1 'Ayako escapou'
    Assert-Value $sim 'E8' 0 'Ayako escapou sem recarga'
    $sim.Range('B12').Value2=[double]1;$sim.Range('B13').Value2=[double]3060;$excel.CalculateFullRebuild()
    if($sim.Range('B21').Value2 -eq ''){throw '3060 quadros nao rejeitado'}
    $sim.Range('B13').Value2=[double]600
    $sim.Range('B3').Value2='1943-01 TONE'
    $parts.Range('H7').Value2=[double]15;$parts.Range('H8').Value2=[double]15;$parts.Range('H9').Value2=[double]4;$excel.CalculateFullRebuild()
    Assert-Value $sim 'E5' 0.6 'TONE dano parcial 57/91'
    Assert-Value $sim 'E14' 'Repetir alvo' 'TONE tentativa inicial falha'
    $parts.Range('H7').Value2='texto';$excel.CalculateFullRebuild()
    if($sim.Range('B21').Value2 -eq ''){throw 'HP textual nao rejeitado'}
    $parts.Range('H7:H9').Value2=[double]0
    $parts.Range('I7:I8').Value2=[double]0;$excel.CalculateFullRebuild()
    Assert-Value $sim 'B31' 61 'TONE excluindo duas pecas de 15 HP'
    Assert-Value $sim 'E5' 1 'TONE concluiu pecas presentes'
    $parts.Range('I7:I8').Value2=[double]1
    $sim.Range('B8').Value2=[double]1;$excel.CalculateFullRebuild()
    Assert-Value $sim 'E7' 20000 'Repeticao bonus 100%'
    Assert-Value $sim 'E8' 32 'Repeticao recarga TONE'
    $sim.Range('B8').Value2=[double]0;$sim.Range('B9').Value2=[double]64;$excel.CalculateFullRebuild()
    Assert-Value $sim 'E11' 480 'Energia cheia excedente'
    $sim.Range('B9').Value2=[double]32;$sim.Range('B14').Value2=[double]2
    $sim.Range('B3').Value2='1943-01 TONE'
    $excel.CalculateFullRebuild()
    $book.Worksheets.Item('Simulador').Activate()
    $excel.ActiveWindow.ScrollRow=1;$excel.ActiveWindow.ScrollColumn=1
    $book.Save()
    [pscustomobject]@{excel=$excel.Version;alvos=32;resultado='ok';alvosConferidos=$results} | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath (Join-Path $root 'captures/mesa_percentual_01/validacao_excel.json') -Encoding UTF8
    Write-Output "Excel $($excel.Version): 32 alvos e limites de quadros, HP, bonus e energia conferidos."
}finally{
    if($null -ne $book){$book.Close($false)}
    if($null -ne $excel){$excel.Quit();[void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($excel)}
}
