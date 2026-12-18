# Prima Discesa dalla stessa copia di La Gola. Richiede i moduli dell'Editor.
param([switch]$Prepara, [switch]$Verifica, [switch]$ConAnimazioneCrawler)
if ($Prepara -and $Verifica) { throw 'Usare una sola modalita per volta' }
if ($ConAnimazioneCrawler -and !$Prepara) { throw 'Il rig si importa con -Prepara' }
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$project = Join-Path $root 'LaGola.uproject'
$engine = 'D:\UE_5.9\Engine\Binaries\Win64'
$maps = Join-Path $root 'Content\Eidolon\Maps'
$index = Join-Path $root 'Saved\EidolonAuthoredMaps.json'
if (!$Verifica) {
    if (Get-Process UnrealEditor, UnrealEditor-Cmd, LaGola -ErrorAction SilentlyContinue) { throw 'Editor gia in uso' }
    foreach ($module in 'LaGola','Eidolon') {
        if (!(Test-Path -LiteralPath "$root\Binaries\Win64\UnrealEditor-$module.dll")) { throw 'Compilare LaGolaEditor' }
    }
    $env:TMP = $env:TEMP = (New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
    $spenti = (Get-Content "$PSScriptRoot\plugin_spenti.txt" -First 1)
}
if ($Prepara) {
    $old = @(Get-ChildItem -LiteralPath $maps -Filter '*.umap' -File -ErrorAction SilentlyContinue |
        Where-Object BaseName -Match '^(ValdrisPrologue|CampaignChapter[0-9]+|StairFloor[0-9]+|AbyssFloor[0-9]+)$')
    if ($old.Count -or (Test-Path -LiteralPath $index)) {
        throw 'Mappe preesistenti. Usare -Verifica o preparare una copia separata.'
    }
    $script = Join-Path $root 'scripts\create_authored_campaign_maps.py'
    $logs = (New-Item -ItemType Directory -Path "$root\Saved\Logs" -Force).FullName
    $log = Join-Path $logs ("campagna_{0:yyyyMMdd_HHmmss_fff}.log" -f (Get-Date))
    $spenti = (($spenti -split ',') | Where-Object { $_ -notin 'PythonScriptPlugin','EditorScriptingUtilities' }) -join ','
    $flags = @(('"{0}"' -f $project),'-run=pythonscript',('-script="{0}"' -f $script),
        '-nullrhi','-NoPythonPipInstall','-NoLiveCoding','-nop4','-unattended','-nosplash','-nopause',
        '-nosound','-AssetGatherAll=false',"-DisablePlugins=$spenti",('-abslog="{0}"' -f $log))
    $oldRig = $env:EIDOLON_CRAWLER_RIG
    try {
        $env:EIDOLON_CRAWLER_RIG = if ($ConAnimazioneCrawler) { '1' } else { '0' }
        $p = Start-Process -FilePath "$engine\UnrealEditor-Cmd.exe" -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru
    } finally { $env:EIDOLON_CRAWLER_RIG = $oldRig }
    Write-Host "Preparazione delle mappe. PID $($p.Id) $log"
    $p.PriorityClass = 'BelowNormal'
    $p.WaitForExit()
    if ($p.ExitCode -ne 0 -or !(Test-Path -LiteralPath $log) -or
        !(Select-String -LiteralPath $log -Pattern 'Success - 0 error\(s\)' -Quiet)) {
        throw "Generazione incompleta. Consultare $log"
    }
}
if (!(Test-Path -LiteralPath $index -PathType Leaf)) { throw 'Preparare le mappe con -Prepara in un checkout di prova senza mappe di Campagna.' }
$manifest = & "$root\scripts\build\Test-CampaignCook.ps1" -ProjectRoot $root -ManifestPath $index -FullRoute
foreach ($entry in $manifest.maps) {
    $package = Join-Path $root ('Content/' + $entry.Substring(6) + '.umap')
    $stream = [IO.File]::OpenRead($package)
    try {
        $signature = [byte[]]::new(4)
        if ($stream.Read($signature,0,4) -ne 4 -or [BitConverter]::ToString($signature) -ne 'C1-83-2A-9E') {
            throw "Intestazione Unreal non valida in $entry"
        }
    } finally { $stream.Dispose() }
}
Write-Host "Verificati $($manifest.maps.Count) pacchetti di mappa. Avvio previsto da $($manifest.startup_map)."
if ($Prepara -or $Verifica) { return }
$flags = @(('"{0}"' -f $project),$manifest.startup_map,'-game','-EidolonAuthoredCampaign',
    '-dx12','-unattended','-NoLiveCoding','-NoPythonPipInstall','-AssetGatherAll=false',
    "-DisablePlugins=$spenti",'-windowed','-ResX=1280','-ResY=720','-ExecCmds="scalability 1,t.MaxFPS 60"')
Start-Process -FilePath "$engine\UnrealEditor.exe" -ArgumentList $flags -WorkingDirectory $root
