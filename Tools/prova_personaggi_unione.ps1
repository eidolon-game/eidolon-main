# Richiede i pacchetti privati in un checkout di prova su D e un solo Editor.
param([ValidateSet("Kael","Varro","Folla")][string]$Prova = "Kael", [ValidateRange(60,3600)][int]$Timeout = 1100, [switch]$Ridotta)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$exe = 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
if (Get-Process UnrealEditor, UnrealEditor-Cmd -ErrorAction SilentlyContinue) { throw 'Editor in uso' }
if (!(Test-Path -LiteralPath "$root\Binaries\Win64\UnrealEditor-LaGola.dll")) { throw 'Compilare LaGolaEditor' }
$env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
$dir = (New-Item -ItemType Directory -Force -Path "$root\Saved\Logs").FullName
$log = Join-Path $dir ("personaggi_{0}_{1:yyyyMMdd_HHmmss_fff}.log" -f $Prova,(Get-Date))
$profile = [Guid]::NewGuid().ToString('N')
$spenti = Get-Content "$PSScriptRoot\plugin_spenti.txt" -First 1
$map = '/Game/LaGola/Maps/Gola'
$mode = switch ($Prova) {
    'Kael' {
        if (!(Test-Path "$root\Content\Eidolon\Characters\Kael\R03Fit\SK_Kael.uasset")) { throw 'Kael non installato' }
        $map = if (Test-Path "$root\Content\Eidolon\Maps\ValdrisPrologue.umap") {
            '/Game/Eidolon/Maps/ValdrisPrologue'
        } else { '/Engine/Maps/Entry?game=/Script/Eidolon.EidolonGameMode' }
        '-EidolonProvaKael -EidolonFotoKael'
    }
    'Varro' { '-foto -fotocomparsa -storia=varro' }
    'Folla' { '-foto -fotofolla' }
}
if ($Prova -ne 'Kael' -and !(Test-Path "$root\Content\LaGola\Maps\Gola.umap")) { throw 'Mappa Gola non installata' }
$foto = Join-Path $root 'Saved\Foto'
if ($Prova -ne 'Kael' -and (Test-Path -LiteralPath $foto)) {
    $old = Get-ChildItem -LiteralPath $foto -File -Filter '*.png'
    if ($old) {
        $backup = New-Item -ItemType Directory -Path "$foto\storico\$profile" -Force
        $old | Copy-Item -Destination $backup.FullName
    }
}
$parameters = @(
    ('"{0}\LaGola.uproject"' -f $root), $map, '-game', $mode,
    '-EidolonAuthoredCampaign', '-EidolonSmokeLog', "-EidolonSmokeProfile=$profile",
    '-windowed', '-ResX=960', '-ResY=540', '-dx12', '-novideo', '-unattended',
    '-AsyncTextureCompilationMaxConcurrency=1', '-AsyncStaticMeshCompilationMaxConcurrency=1',
    '-AsyncSkinnedAssetCompilationMaxConcurrency=1', '-CoreLimit=3',
    '-DisablePython', '-ini:Engine:[SystemSettings]:r.Streaming.PoolSize=300',
    '-LogCmds="LogAutomationTest Log"',
    '-RenderOffscreen', '-nosplash', '-nosound', '-NoLiveCoding', '-NoPythonPipInstall',
    '-AssetGatherAll=false', "-DisablePlugins=$spenti", ('-abslog="{0}"' -f $log),
    '-ExecCmds="scalability 0,r.Streaming.PoolSize 300,t.MaxFPS 30"'
)
if($Ridotta){
    . "$PSScriptRoot\profilo_ram.ps1"
    $parameters = @($parameters | Where-Object {$_ -notmatch '^-(ExecCmds|ini:Engine|DisablePlugins|CoreLimit|Async|AssetGatherAll|DisablePython|NoLiveCoding|NoPythonPipInstall)'})
    $parameters += Get-GolaArgomentiRidotti
    $parameters += ('-ExecCmds="{0}"' -f (Get-GolaComandiRidotti))
}
$start = Get-Date
$p = Start-Process -FilePath $exe -ArgumentList $parameters -WindowStyle Hidden -PassThru -WorkingDirectory $root
Write-Output "PID $($p.Id) $log"
$p.PriorityClass = 'BelowNormal'
while (!$p.WaitForExit(5000)) {
    $free = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory
    $elapsed = [int]((Get-Date)-$start).TotalSeconds
    if ($elapsed -gt $Timeout -or $free -lt 1350000) {
        if (!$p.HasExited) { $p.Kill() }
        throw "Interruzione dopo $elapsed secondi, RAM libera $free KiB. Controllare $log"
    }
}
$lines = Get-Content -LiteralPath $log
if ($p.ExitCode -ne 0 -or $lines -match 'Fatal error:|Unhandled Exception|Assertion failed:') { throw "Errore durante $Prova" }
if (!($lines -match 'EIDOLON_QA event=slot occupied=0')) { throw 'Verificare il profilo di collaudo' }
if ($Prova -eq 'Kael') {
    if ($map -eq '/Game/Eidolon/Maps/ValdrisPrologue' -and !($lines -match 'EIDOLON_QA event=map name=ValdrisPrologue chapter=1 cursor=0 objective=veyr_farewell')) { throw 'Avvio del prologo da verificare' }
    $lines -match '\[KAEL\]'
    if ($lines -match 'LogMaterial: Warning: Material /Game/Eidolon/Characters/Kael/.* missing usage flag|Material with missing usage flag was applied to skeletal mesh /Game/Eidolon/Characters/Kael/') {
        throw 'Materiale di Kael sostituito. Correggere il lotto prima del collaudo.'
    }
    if (!($lines -match '\[KAEL\] PASS 8 clip sul personaggio')) { throw 'Prova delle pose non riuscita' }
    $shots = Get-ChildItem "$root\Saved\Screenshots" -Recurse -Filter 'A_Kael_*.png' -File | Where-Object LastWriteTime -ge $start
    foreach ($role in 'Idle','Walk','Start','Stride','TurnLeft90','Approach','Brake','Guild15') {
        if (!($lines -match "\[KAEL\] Riprodotta A_Kael_$role ") -or
            !($shots | Where-Object { $_.Length -gt 0 -and $_.BaseName -match "^A_Kael_$role[\d_]*$" })) {
            throw "Controllare la posa e la foto di $role"
        }
    }
} else {
    $shots = Get-ChildItem $foto -Filter '*.png' -File | Where-Object LastWriteTime -ge $start
    $lines -match '\[COMPARSA\]|\[FOTO\] FINE'
    if ($lines -match '\[STORIE\] corpo .* mancante') { throw 'Una comparsa manca in gioco' }
    if ($Prova -eq 'Varro' -and (!($lines -match '\[COMPARSA\] PASS Corrado') -or !($shots.Name -contains 'comparsa_varro.png'))) {
        throw 'Interazione con Corrado da verificare'
    }
    if (!$shots) { throw 'Scatti mancanti' }
    if ($Prova -eq 'Folla') {
        if (!($lines -match '\[FOTO\] FINE')) { throw 'La sequenza si e interrotta' }
        foreach ($n in 1..6) {
            $model = 'SK_Umano_{0:D2}_' -f $n
            if (!($lines -match "\[FOLLA\] \d+: $model")) { throw "Non risulta in scena $model" }
        }
        foreach ($n in 1..8) {
            $name = 'folla_{0:D2}.png' -f $n
            if (!($shots | Where-Object { $_.Name -eq $name -and $_.Length -gt 0 })) { throw "Manca $name" }
        }
    }
}
$shots | ForEach-Object FullName
