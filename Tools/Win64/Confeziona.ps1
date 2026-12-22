#requires -Version 7.2
<#
    Una sola esecuzione esplicita, senza pubblicazione. Usare un worktree
    staccato, a SHA noto, con le ricevute delle due compilazioni locali.
    La cartella delle uscite deve stare fuori da qualsiasi checkout.
    -ProvaMinuto <cartella QA_Editor_...> è facoltativo. Aggiunge l'avvio
    manuale della sala solo dopo la prova assistita sullo stesso candidato.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Checkout,
    [Parameter(Mandatory)][string]$Sha,
    [Parameter(Mandatory)][string]$Deposito,
    [Parameter(Mandatory)][string]$Uscite,
    [Parameter(Mandatory)][string]$BuildEditor,
    [Parameter(Mandatory)][string]$BuildGioco,
    [string]$ProvaMinuto,
    [string]$Unreal='D:\UE_5.9\Engine',
    [switch]$Controlla
)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
. "$PSScriptRoot\Sessione.ps1"

function Get-EidolonPackages {
    param([string]$Root,[string]$Depot)
    $known = Confirm-EidolonInputs $Root $Depot
    $manifestPath = "$Root\Saved\EidolonAuthoredMaps.json"
    & "$Root\Tools\prima_discesa.ps1" -Verifica
    $maps = Get-Content -Raw -LiteralPath $manifestPath -Encoding utf8 | ConvertFrom-Json
    if (!$maps.crawler_rig -or $maps.maps.Count -ne 224 -or $maps.map_files.Count -ne 224 -or
        $maps.startup_map -cne '/Game/Eidolon/Maps/ValdrisPrologue') { throw 'Percorso o rig non verificato' }
    foreach ($record in $maps.map_files) {
        $known.Add('Content/'+$record.package.Substring(6)+'.umap',$record.sha256)
    }
    $generated = 0
    foreach ($file in Get-ChildItem -LiteralPath "$Root\Content" -File -Force -Recurse) {
        $path = [IO.Path]::GetRelativePath($Root,$file.FullName).Replace('\','/')
        if ($file.Extension -notin '.uasset','.umap') { continue }
        if ($known.Contains($path)) { continue }
        if ($path -cnotmatch '^Content/Eidolon/(FirstDescent|Creatures/MineBorer)/.+\.uasset$') {
            throw "Pacchetto inatteso nella copia di rilascio $path"
        }
        $known.Add($path,(Get-EidolonHash (Resolve-EidolonPath $file.FullName)))
        ++$generated
    }
    if ($generated -lt 6) { throw 'Risorse di Prima Discesa mancanti' }
    return $known
}

function Invoke-EidolonCook {
    param([string]$Engine,[string]$Root,[string]$Run)
    $dotnet = "$Engine\Binaries\ThirdParty\DotNet\10.0\win-x64\dotnet.exe"
    $uat = "$Engine\Binaries\DotNET\AutomationTool"
    $vars = @{
        uebp_LOCAL_ROOT=[IO.Path]::GetDirectoryName($Engine)
        uebp_EngineSavedFolder="$Run\Automation"; uebp_LogFolder="$Run\Logs"; uebp_FinalLogFolder="$Run\Logs"
        'UE-CmdLineArgs'=''; DOTNET_ROOT=[IO.Path]::GetDirectoryName($dotnet)
        Path=[IO.Path]::GetDirectoryName($dotnet)+';'+$env:Path
    }
    # La directory sempre inclusa /Game/Eidolon conserva le mappe di viaggio
    # e i caricamenti per nome di Kael. Non usare la mappa predefinita del progetto.
    $cacheArgs = (Get-EidolonCacheArgs "$Root\Saved\Win64") -join ' '
    $cook = $cacheArgs + ' -SkipZenStore -NoDefaultMaps -NoSound -NoSplash -NoLiveCoding -NoPythonPipInstall' +
        ' -CoreLimit=3 -CookProcessCount=1 -AsyncTextureCompilationMaxConcurrency=1' +
        ' -AsyncStaticMeshCompilationMaxConcurrency=1 -AsyncSkinnedAssetCompilationMaxConcurrency=1'
    $options = @("$uat\AutomationTool.dll",'BuildCookRun',"-project=$Root\LaGola.uproject",
        '-installed','-nop4','-nocompile','-nocompileeditor','-skipbuild','-skipbuildeditor',
        '-platform=Win64','-clientconfig=Development','-target=LaGola','-cook',
        '-map=/Game/Eidolon/Maps/ValdrisPrologue+/Game/Eidolon/Maps/AbyssFloor001',
        "-AdditionalCookerOptions=$cook",'-stage','-pak','-skipiostore','-package','-archive',
        '-nobootstrapexe','-nodebuginfo','-unattended','-utf8output','-noxge',
        "-stagingdirectory=$Run\Stage","-archivedirectory=$Run\Archive")
    $process = Invoke-EidolonProcess -Exe $dotnet -Arguments $options -Directory $uat -Logs $Run -Step UAT -Variables $vars -Seconds 14400
    $log = "$Run\UAT.out.log"
    if ($process.codice -ne 0 -or !(Select-String -Quiet -LiteralPath $log -Pattern 'BUILD SUCCESSFUL') -or
        (Select-String -Quiet -LiteralPath $log -Pattern '(?i)Fatal error:|: Error:|BUILD FAILED|AutomationTool exiting with ExitCode=[1-9]')) {
        throw "Packaging fallito, vedere $log"
    }
    # Il registro completo del commandlet contiene anche le righe non mostrate da UAT.
    $cookLogs = @(Get-ChildItem -LiteralPath "$Run\Logs" -File -Recurse -Filter '*.log' |
        Select-String -List -SimpleMatch 'EidolonLocal: Using data cache path' | ForEach-Object Path)
    if (!$cookLogs.Count) { $cookLogs = @($log) }
    foreach ($cookLog in $cookLogs) {
        Assert-EidolonCacheLog ([IO.File]::ReadAllText($cookLog)) "$Root\Saved\Win64"
    }
}

$root = Resolve-EidolonPath $Checkout
$engine = Get-EidolonEngine $Unreal
$output = Resolve-EidolonPath $Uscite
$depot = Resolve-EidolonPath $Deposito
Assert-EidolonSeparate $root $output
Assert-EidolonSeparate $depot $output
Assert-EidolonExternal $output
Assert-EidolonCheckout $root $Sha
$branch = git --no-optional-locks -C $root branch --show-current
if ($LASTEXITCODE -or $branch) { throw 'Per il packaging usare una copia separata in detached HEAD' }
$editor = Confirm-EidolonBuild $root $Sha $BuildEditor -Editor
$game = Confirm-EidolonBuild $root $Sha $BuildGioco
$editorDll = $editor.prodotti['UnrealEditor-Eidolon.dll']
if ($ProvaMinuto) { $evidence = Get-EidolonMinuteEvidence $root $Sha $ProvaMinuto $editorDll }
$packages = Get-EidolonPackages $root $depot
if ($Controlla) {
    Write-Host "Solo controllo, $($packages.Count) pacchetti, $Sha"
    return
}

Invoke-EidolonExclusive {
    Assert-EidolonHost 4400 8192 22
    $run = New-EidolonOutput $output ('Win64_'+$Sha.Substring(0,12)+'_'+[guid]::NewGuid().ToString('N').Substring(0,8))
    Write-Host "Uscita locale $run"
    Write-EidolonReceipt "$run\input.json" $packages
    Invoke-EidolonCook $engine $root $run
    Assert-EidolonCheckout $root $Sha
    $null = Confirm-EidolonBuild $root $Sha $BuildEditor -Editor
    $null = Confirm-EidolonBuild $root $Sha $BuildGioco
    foreach ($file in $packages.Keys) {
        if ((Get-EidolonHash "$root\$file") -cne $packages[$file]) { throw "Pacchetto cambiato $file" }
    }
    $dir = Resolve-EidolonPath "$run\Archive\Windows"
    $exe = "$dir\LaGola\Binaries\Win64\LaGola.exe"
    if ((Get-EidolonHash $exe) -cne $game.prodotti['LaGola.exe']) { throw 'Eseguibile diverso dal compilato' }
    $paks = @(Get-ChildItem -LiteralPath "$dir\LaGola\Content\Paks" -File -Filter '*.pak')
    if (!$paks.Count) { throw 'Contenitore Win64 assente' }
    $lists = @()
    foreach ($pak in $paks) {
        $step = "Indice$($lists.Count)"
        Assert-EidolonHost 1900 3072 4
        $proc = Invoke-EidolonProcess -Exe "$engine\Binaries\Win64\UnrealPak.exe" -Directory $dir -Logs $run -Step $step -Arguments @(
            $pak.FullName,'-List','-unattended','-nosound','-NoZenAutoLaunch','-ForceUseProjectForEngineSavedDir',"-abslog=$run\$step.log","-UserDir=$run\PakUser")
        if ($proc.codice) { throw "Contenitore illeggibile $($pak.Name)" }
        $lists += "$run\$step.out.log"
    }
    $inventory = (Get-Content -Raw -LiteralPath $lists -Encoding utf8) -join [Environment]::NewLine
    if ($inventory -match '(?i)/LaGola/Maps/|/Content_Raw/|/SaveGames/|\.glb\b|\.fbx\b') {
        throw 'Dati inattesi nel contenitore'
    }
    foreach ($item in $packages.Keys) {
        if (!$inventory.Contains($item,[StringComparison]::OrdinalIgnoreCase)) { throw "Manca nella cottura $item" }
    }
    foreach ($item in 'Content/Eidolon/Data/campaign.json','Content/Eidolon/Data/Dungeons/abyss_001_authored.json') {
        if (!$inventory.Contains($item,[StringComparison]::OrdinalIgnoreCase)) { throw "Dati mancanti $item" }
    }
    $launch = Get-EidolonLauncher
    $launcher = "$dir\Gioca-Eidolon.cmd"
    if (Test-Path -LiteralPath $launcher) { throw 'Avvio già esistente' }
    [IO.File]::WriteAllText($launcher,$launch,[Text.Encoding]::ASCII)
    $identity = [ordered]@{
        sha=$Sha; ue='5.9.0'; target='Win64 Development'; mappa='/Game/Eidolon/Maps/ValdrisPrologue'
        exe_sha256=$game.prodotti['LaGola.exe']; ingresso='Gioca-Eidolon.cmd'; distribuzione='solo locale'
    }
    if ($ProvaMinuto) {
        if ($evidence -cne (Get-EidolonMinuteEvidence $root $Sha $ProvaMinuto $editorDll)) {
            throw 'Prova Editor cambiata durante il confezionamento'
        }
        $identity.minuto = 'Prova-Minuto.cmd'
        $manual = Join-Path $dir $identity.minuto
        if (Test-Path -LiteralPath $manual) { throw 'Avvio della sala già esistente' }
        [IO.File]::WriteAllText($manual,(Get-EidolonLauncher -Minuto),[Text.Encoding]::ASCII)
    }
    Write-EidolonReceipt "$dir\Eidolon.json" $identity
    $files = Get-EidolonFiles $dir
    $zip = "$run\Eidolon-Win64.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip,[IO.Compression.CompressionLevel]::Fastest,$false)
    $zipHash = Get-EidolonHash $zip
    $receipt = [ordered]@{
        sha=$Sha; ue='5.9.0'; compilazione='PASS'; packaging='PASS'; zip_sha256=$zipHash
        indice_sha256=(Get-EidolonHash "$run\input.json"); exe_sha256=$game.prodotti['LaGola.exe']
        avvio_autonomo='NON ESEGUITO'; partita='NON ESEGUITO'; ripresa='NON ESEGUITO'
        file=$files
    }
    if ($ProvaMinuto) { $receipt.minuto_editor_sha256=$evidence }
    Write-EidolonReceipt "$run\Confezione.json" $receipt
    Write-Host "Archivio da verificare $zip, SHA-256 $zipHash"
}
