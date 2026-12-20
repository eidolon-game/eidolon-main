param([string]$Eseguibile, [ValidateRange(1,100)][int]$Piano=1, [int]$Secondi=45,[switch]$Ridotta)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$turno=Get-Random -Minimum 10000000 -Maximum 2000000000
$dir=New-Item -ItemType Directory -Path (Join-Path $root "Saved\QA_$turno")
$env:TMP=$env:TEMP=$dir.FullName
$editor= !$Eseguibile
if ($editor) { $Eseguibile='D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe' }
if (Get-Process UnrealEditor,UnrealEditor-Cmd,LaGola,LaGola-Win64-Development -ErrorAction SilentlyContinue) {throw 'Unreal attivo'}
$gameRoot=$root
if (!$editor) {
    $exeDir=Split-Path (Resolve-Path -LiteralPath $Eseguibile).Path
    if ((Split-Path $exeDir -Leaf) -eq 'Win64') { $gameRoot=Split-Path (Split-Path $exeDir) }
    else {
        $gameRoot=Join-Path $exeDir 'LaGola'
        $Eseguibile=Join-Path $gameRoot 'Binaries\Win64\LaGola.exe'
    }
}
$slot=Join-Path $gameRoot 'Saved\SaveGames\LaGola_0.sav'
$prima=if(Test-Path $slot){(Get-FileHash $slot).Hash}
foreach ($passo in 1,2) {
    $log=Join-Path $dir.FullName "partita_$passo.log"
    $parametri=@()
    if ($editor) {
        $parametri+=@(('"{0}\LaGola.uproject"' -f $root),'-game')
        $parametri+="-DisablePlugins=$(Get-Content "$PSScriptRoot\plugin_spenti.txt" -First 1)"
    }
    $parametri+=@('-unattended','-nosplash','-nosound','-RenderOffscreen','-dx12','-novideo','-NoLiveCoding','-NoPythonPipInstall','-AssetGatherAll=false','-ResX=960','-ResY=540','-partita','-provaarchivio','-partitadio',"-partitainizio=$Piano","-partitapiani=$Piano","-partitasec=$Secondi","-provaripresa=$turno",'-verificapiano','-ExecCmds="scalability 0,t.MaxFPS 30,r.Streaming.PoolSize 400"',('-abslog="{0}"' -f $log))
    if ($Ridotta -and $editor) {
        . "$PSScriptRoot\profilo_ram.ps1"
        $parametri = @($parametri | Where-Object {$_ -notmatch '^-(DisablePlugins|ExecCmds|AssetGatherAll|NoLiveCoding|NoPythonPipInstall)'})
        $parametri += Get-GolaArgomentiRidotti
        $parametri += ('-ExecCmds="{0}"' -f (Get-GolaComandiRidotti))
    }
    if ($passo -eq 2) { $parametri+='-rileggipartita' }
    $proc=Start-Process -FilePath $Eseguibile -ArgumentList $parametri -WindowStyle Hidden -PassThru
    $limite=(Get-Date).AddMinutes(20)
    while(!$proc.WaitForExit(3000)){
        if ((Get-Date) -gt $limite -or ($Ridotta -and (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1572864)){
            if(!$proc.HasExited){$proc.Kill()}
            throw "Prova di ripresa interrotta per tempo o memoria. Vedere $log"
        }
    }
    $righe=Get-Content $log
    if ($proc.ExitCode -ne 0 -or !($righe -match '\[PARTITA\] .*FINE: piano raggiunto') -or ($righe -match 'Fatal error:|Unhandled Exception|Assertion failed:')) {throw "Partita incompleta, vedere $log"}
    if (!($righe -match '\[ARCHIVIO\] memoria=PASS') -or ($righe -match '\[ARCHIVIO\] memoria=KO')) {throw "Controllo archivio fallito o assente, vedere $log"}
    if ($passo -eq 1 -and !($righe -match "\[RIPRESA\] id=$turno scrittura")) {throw 'Scrittura non richiesta'}
    if ($passo -eq 1 -and !($righe -match "\[ARCHIVIO_TEST\] salvato=LaGola_QA_$turno byte=[1-9]\d*")) {throw 'Scrittura QA non confermata'}
    if ($passo -eq 2 -and !($righe -match "\[RIPRESA\] id=$turno letto=1 .*profondo=\d+ checkpoint=\d+ verifica=1")) {throw 'Ripresa non verificata'}
    $righe -match '\[RIPRESA\]|\[PARTITA\] .*FINE:'
}
$dopo=if(Test-Path $slot){(Get-FileHash $slot).Hash}
if ($prima -ne $dopo) { throw 'Slot principale modificato' }
"PASS ripresa id=$turno, log $dir"
