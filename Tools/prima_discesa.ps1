# Prima Discesa dalla stessa copia di La Gola. Richiede i moduli dell'Editor.
param([switch]$Prepara, [switch]$Verifica, [switch]$ConAnimazioneCrawler, [switch]$Ridotta)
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
    $candidate = [IO.Path]::ChangeExtension($index, '.tmp')
    foreach ($outputPath in $index, $candidate, "$root\Content\Eidolon\FirstDescent", "$root\Content\Eidolon\Creatures\MineBorer") {
        if (Test-Path -LiteralPath $outputPath) {
            throw "Destinazione gia presente. Usare -Verifica o preparare una copia separata. $outputPath"
        }
    }
    if (Test-Path -LiteralPath $maps) {
        $old = Get-ChildItem -LiteralPath $maps -Force |
            Where-Object BaseName -Match '^(ValdrisPrologue|CampaignChapter[0-9]+|StairFloor[0-9]+|AbyssFloor[0-9]+)$' |
            Select-Object -First 1
        if ($old) { throw "Pacchetto preesistente. Preparare una copia separata. $($old.FullName)" }
    }
    $script = Join-Path $root 'scripts\create_authored_campaign_maps.py'
    $logs = (New-Item -ItemType Directory -Path "$root\Saved\Logs" -Force).FullName
    $log = Join-Path $logs ("campagna_{0:yyyyMMdd_HHmmss_fff}.log" -f (Get-Date))
    $spenti = (($spenti -split ',') | Where-Object { $_ -notin 'PythonScriptPlugin','EditorScriptingUtilities' }) -join ','
    $flags = @(('"{0}"' -f $project),'-run=pythonscript',('-script="{0}"' -f $script),
        '-nullrhi','-NoPythonPipInstall','-NoLiveCoding','-nop4','-unattended','-nosplash','-nopause',
        '-nosound','-AssetGatherAll=false',"-DisablePlugins=$spenti",('-abslog="{0}"' -f $log))
    if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3200000) { throw 'RAM insufficiente' }
    if ($Ridotta) {
        $flags = @($flags | Where-Object {$_ -notmatch '^-DisablePlugins='})
        $flags += @('-NoEnginePlugins','-CoreLimit=3','-AsyncTextureCompilationMaxConcurrency=1',
            '-AsyncStaticMeshCompilationMaxConcurrency=1','-AsyncSkinnedAssetCompilationMaxConcurrency=1',
            '-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities,Cascade,HairStrands,EnhancedInput,ProceduralMeshComponent,InterchangeAssets,Interchange,InterchangeEditor,Niagara,ChaosSolverPlugin,ChaosCloth,AnimationData,ACLPlugin,ControlRig,IKRig,RigLogic,FullBodyIK')
    }
    $oldRig = $env:EIDOLON_CRAWLER_RIG
    $oldDefer = $env:EIDOLON_DEFER_MANIFEST
    try {
        $env:EIDOLON_CRAWLER_RIG = if ($ConAnimazioneCrawler) { '1' } else { '0' }
        $env:EIDOLON_DEFER_MANIFEST = '1'
        $p = Start-Process -FilePath "$engine\UnrealEditor-Cmd.exe" -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru
    } finally {
        $env:EIDOLON_CRAWLER_RIG = $oldRig
        $env:EIDOLON_DEFER_MANIFEST = $oldDefer
    }
    Write-Host "Preparazione delle mappe. PID $($p.Id) $log"
    $null = $p.Handle
    $p.PriorityClass = 'BelowNormal'
    while (!$p.WaitForExit(5000)) {
        if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1350000) {
            if ($p.HasExited) { break }
            $p.Kill()
            $p.WaitForExit()
            throw "Memoria insufficiente durante la generazione. Conservare le mappe parziali e il registro $log"
        }
    }
    if ($p.ExitCode -ne 0 -or !(Test-Path -LiteralPath $log -PathType Leaf) -or
        !(Select-String -LiteralPath $log -Pattern 'Success - 0 error\(s\)' -Quiet) -or
        (Select-String -LiteralPath $log -Pattern ': (?:Error|Fatal):|Fatal error:' -Quiet)) {
        throw "Generazione incompleta. Consultare $log"
    }
}
$checkPath = if ($Prepara) { $candidate } else { $index }
if (!(Test-Path -LiteralPath $checkPath -PathType Leaf)) { throw "Indice mancante. Preparare le mappe in una copia separata. $checkPath" }
$manifest = & "$root\scripts\build\Test-CampaignCook.ps1" -ProjectRoot $root -ManifestPath $checkPath -FullRoute
$hasDetails = $manifest.PSObject.Properties.Name -contains 'map_files'
if ($hasDetails) {
    if ($manifest.map_files -isnot [array] -or $manifest.map_files.Count -ne $manifest.maps.Count -or
        $manifest.crawler_rig -isnot [bool] -or ($Prepara -and $manifest.crawler_rig -ne $ConAnimazioneCrawler.IsPresent)) {
        throw 'Dati di verifica incompleti o rig non corrispondente alla richiesta'
    }
} elseif ($Prepara -or $manifest.PSObject.Properties.Name -contains 'crawler_rig') {
    throw 'Dimensioni e SHA-256 mancanti nel nuovo indice'
} else {
    Write-Warning 'Indice precedente. Verifica delle sole intestazioni, senza dimensioni e SHA-256.'
}
for ($i = 0; $i -lt $manifest.maps.Count; $i++) {
    $entry = $manifest.maps[$i]
    $package = Join-Path $root ('Content/' + $entry.Substring(6) + '.umap')
    $stream = [IO.File]::OpenRead($package)
    try {
        $signature = [byte[]]::new(4)
        if ($stream.Length -le 4 -or $stream.Read($signature,0,4) -ne 4 -or [BitConverter]::ToString($signature) -ne 'C1-83-2A-9E') {
            throw "Intestazione Unreal non valida in $entry"
        }
        if ($hasDetails) {
            $expected = $manifest.map_files[$i]
            if ($expected.package -isnot [string] -or $expected.package -cne $entry -or
                ($expected.bytes -isnot [int] -and $expected.bytes -isnot [long]) -or $stream.Length -ne $expected.bytes -or
                $expected.sha256 -isnot [string] -or $expected.sha256 -notmatch '^[0-9a-f]{64}$') {
                throw "Pacchetto o dimensioni non corrispondenti per $entry"
            }
            $stream.Position = 0
            if ((Get-FileHash -InputStream $stream -Algorithm SHA256).Hash -ne $expected.sha256) {
                throw "SHA-256 non corrispondente per $entry"
            }
        }
    } finally { $stream.Dispose() }
}
if ($hasDetails -and $manifest.crawler_rig) {
    foreach ($asset in 'SK_CrawlerStrike','A_CrawlerStrike') {
        $rigPath = "$root\Content\Eidolon\FirstDescent\Rig\$asset.uasset"
        if (!(Test-Path -LiteralPath $rigPath -PathType Leaf) -or (Get-Item -LiteralPath $rigPath).Length -le 4) {
            throw "Asset del Crawler mancante o incompleto. $rigPath"
        }
    }
}
# Nessuna sostituzione se un altro processo ha pubblicato un indice nel frattempo.
if ($Prepara) { [IO.File]::Move($candidate, $index) }
Write-Host "Verificati $($manifest.maps.Count) pacchetti di mappa. Avvio previsto da $($manifest.startup_map)."
if ($Prepara -or $Verifica) { return }
$flags = @(('"{0}"' -f $project),$manifest.startup_map,'-game','-EidolonAuthoredCampaign',
    '-dx12','-unattended','-NoLiveCoding','-NoPythonPipInstall','-AssetGatherAll=false',
    "-DisablePlugins=$spenti",'-windowed','-ResX=1280','-ResY=720','-ExecCmds="scalability 1,t.MaxFPS 60"')
if ($Ridotta) {
    . "$PSScriptRoot\profilo_ram.ps1"
    $flags = @($flags | Where-Object {$_ -notmatch '^-(ExecCmds|DisablePlugins|AssetGatherAll|NoLiveCoding|NoPythonPipInstall)'})
    $flags += Get-GolaArgomentiRidotti
    $flags += ('-ExecCmds="{0}"' -f (Get-GolaComandiRidotti))
}
Start-Process -FilePath "$engine\UnrealEditor.exe" -ArgumentList $flags -WorkingDirectory $root
