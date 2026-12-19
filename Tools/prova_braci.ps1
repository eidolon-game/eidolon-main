# Richiede prima_discesa.ps1 -Prepara e i due lotti privati per il confronto.
param([string]$Importa, [ValidateRange(60,3600)][int]$Timeout = 900, [switch]$Ridotta)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$engine = 'D:\UE_5.9\Engine\Binaries\Win64'
$prefix = "$root\Content\Eidolon"
$level = "$prefix\Maps\AbyssFloor001.umap"
$before = (Get-FileHash -LiteralPath $level).Hash
$env:TMP=$env:TEMP=(New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
$dir = (New-Item -ItemType Directory -Force -Path "$root\Saved\Logs").FullName
$spenti = (Get-Content "$PSScriptRoot\plugin_spenti.txt" -First 1)
$common = @(('"{0}\LaGola.uproject"' -f $root),'-unattended','-nosound','-nosplash','-AssetGatherAll=false','-NoPythonPipInstall','-NoLiveCoding')
function Invoke-BraciTest([string]$Mode, [string]$Exe, [string[]]$Flags) {
    if (Get-Process UnrealEditor, UnrealEditor-Cmd, LaGola -ErrorAction SilentlyContinue) { throw 'Editor in uso' }
    if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3200000) { throw 'RAM insufficiente' }
    $log = Join-Path $dir ("braci_{0}_{1:yyyyMMdd_HHmmss_fff}.log" -f $Mode,(Get-Date))
    $params = $common[0..0] + $Flags + $common[1..($common.Count-1)] + @('-abslog="{0}"' -f $log)
    if ($Ridotta) {
        $params = @($params | Where-Object { $_ -notmatch '^-(DisablePlugins|ExecCmds)' })
        if ($Mode -eq 'import') {
            $params += @('-NoEnginePlugins','-CoreLimit=3','-AsyncTextureCompilationMaxConcurrency=1',
                '-AsyncStaticMeshCompilationMaxConcurrency=1',
                '-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities,Cascade,HairStrands,EnhancedInput,ProceduralMeshComponent,InterchangeAssets,Interchange,InterchangeEditor,Niagara,ChaosSolverPlugin,ChaosCloth,AnimationData,ACLPlugin,ControlRig,IKRig,RigLogic,FullBodyIK')
        } else {
            . "$PSScriptRoot\profilo_ram.ps1"
            $params = @($params | Where-Object { $_ -notmatch '^-(NoPythonPipInstall|NoLiveCoding|AssetGatherAll)' })
            $params += Get-GolaArgomentiRidotti
            $params += ('-ExecCmds="{0}"' -f (Get-GolaComandiRidotti))
        }
    }
    $start = Get-Date
    $p = Start-Process -FilePath "$engine\$Exe" -ArgumentList $params -WorkingDirectory $root -WindowStyle Hidden -PassThru
    Write-Host "PID $($p.Id) $log"
    $null = $p.Handle
    $p.PriorityClass = 'BelowNormal'
    while (!$p.WaitForExit(5000)) {
        if (((Get-Date)-$start).TotalSeconds -gt $Timeout -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1350000) {
            if (!$p.HasExited) { $p.Kill() }
            throw "Tempo esaurito o RAM insufficiente. Controllare $log"
        }
    }
    $lines=Get-Content -LiteralPath $log
    $lines -match '\[BRACI\]' | ForEach-Object { Write-Host $_ }
    if ($p.ExitCode -ne 0 -or $lines -match 'Fatal error:|Unhandled Exception|Assertion failed:|LogPython: Error:|\[BRACI\] FAIL') { throw "Errore in $log" }
    if ($Mode -eq 'import') {
        if (!($lines -match '\[BRACI\] Import completato') -or !($lines -match 'Success - 0 error\(s\)')) { throw "Controllare $log" }
        return
    }
    if (!($lines -match 'EIDOLON_QA event=slot occupied=0') -or !($lines -match "\[BRACI\] PASS collisione, tre passaggi e rientro $Mode")) { throw "Controllare $log" }
    $pics = Get-ChildItem "$root\Saved\Screenshots" -Filter "Braci_$Mode*.png" -Recurse -File |
        Where-Object { $_.LastWriteTime -ge $start -and $_.Length -gt 0 }
    foreach ($view in 'Contesto','Dettaglio','Percorso') {
        if (!($pics | Where-Object { $_.BaseName -match "^Braci_$($Mode)_$view[\d_]*$" })) { throw "Scatto $view mancante per $Mode" }
    }
    $pics | ForEach-Object FullName
}
if ($Importa) {
    $enabled = (($spenti -split ',') | Where-Object { $_ -notin 'PythonScriptPlugin','EditorScriptingUtilities' }) -join ','
    $old = $env:EIDOLON_BRACI
    try {
        $env:EIDOLON_BRACI = (Resolve-Path -LiteralPath $Importa).Path
        Invoke-BraciTest 'import' 'UnrealEditor-Cmd.exe' @('-run=pythonscript',('-script="{0}\scripts\checkpoint_review.py"' -f $root),'-nullrhi','-nop4','-nopause',"-DisablePlugins=$enabled")
    } finally { $env:EIDOLON_BRACI = $old }
}
foreach ($version in 'base','R12') {
    if (!(Test-Path -LiteralPath "$prefix\QA\Braci\$version\Scena\SM_Abyss001_CheckpointBrazier.uasset")) { throw "Preparare $version con -Importa" }
    $profile = [Guid]::NewGuid().ToString('N')
    $game = @('/Game/Eidolon/Maps/AbyssFloor001','-game','-EidolonProvaBraci','-EidolonAuthoredCampaign',
        '-EidolonSmokeLog',"-EidolonSmokeProfile=$profile",'-windowed','-ResX=1080','-ResY=720','-dx12',
        '-RenderOffscreen',"-DisablePlugins=$spenti",'-ExecCmds="scalability 1,r.Streaming.PoolSize 350,t.MaxFPS 30"')
    if ($version -eq 'R12') { $game += '-EidolonBraciR12' }
    Invoke-BraciTest $version 'UnrealEditor.exe' $game
    if ((Get-FileHash -LiteralPath $level).Hash -ne $before) { throw 'Mappa di Campagna cambiata' }
}
