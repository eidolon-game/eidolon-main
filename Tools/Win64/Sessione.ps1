#requires -Version 7.2
# Funzioni condivise. Nessun avvio, modifica di sistema o pianificazione al caricamento.
function Resolve-EidolonPath {
    param([Parameter(Mandatory)][string]$Path)
    if (![IO.Path]::IsPathFullyQualified($Path) -or $Path -notmatch '^[dD]:[\\/]') {
        throw 'Usare un percorso assoluto locale sul disco D'
    }
    $full = [IO.Path]::GetFullPath($Path)
    if ($full.Substring(3) -match '[:*?"<>|]' -or $full.Length -le 3) { throw 'Percorso non valido' }
    $p = [IO.DirectoryInfo]::new($full)
    while ($null -ne $p) {
        if ((Test-Path -LiteralPath $p.FullName) -and
            ((Get-Item -LiteralPath $p.FullName -Force).Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw "Percorso reindirizzato $($p.FullName)"
        }
        $p = $p.Parent
    }
    return $full.TrimEnd('\','/')
}

# La sola posizione dei dati non sposta l’installazione globale di Zen.
# La cache appartiene alla copia e non modifica le impostazioni del PC.
function Get-EidolonCacheArgs {
    param([string]$Base)
    $cache = (Resolve-EidolonPath "$Base\Cache").Replace('\','/')
    # Anche UE-CmdLineArgs e AdditionalCookerOptions devono conservare un unico argomento.
    if ($cache -cnotmatch '^[dD]:/[A-Za-z0-9._/-]+$') { throw 'Percorso cache non adatto a Unreal' }
    [void][IO.Directory]::CreateDirectory($cache)
    # Store esplicito, non ereditato dalle preferenze Editor o dal registro di Windows.
    $local = "EidolonLocal=(Type=FileSystem,Path=$cache,DeprecationWarning=false,PromptIfMissing=false)"
    @("-DDC=(ProjectPak,EnginePak=InstalledEnginePak,$local)",'-DDC-NoDefaultGraph',
        '-NoZenAutoLaunch','-ForceUseProjectForEngineSavedDir')
}

function Assert-EidolonCacheLog {
    param([string]$Data,[string]$Base)
    $cache = (Resolve-EidolonPath "$Base\Cache").Replace('\','/')
    $observed = $Data.Replace('\','/')
    $expected = 'EidolonLocal: Using data cache path '+$cache+': Writable'
    if ($observed -notmatch ('LogDerivedDataCache: (?:Display: )?'+[regex]::Escape($expected)+'\b') -or
        $observed -match 'LogDerivedDataCache: [^\r\n]*(?:Using ZenServer HTTP service|Using data cache path [^dD]:/)' -or
        $observed -match 'LogZenServiceInstance: [^\r\n]*(?:Writing|Launching|Auto-launching)') {
        throw 'Cache locale su D non confermata dal registro di Unreal'
    }
}

function Assert-EidolonSeparate {
    param([string]$First,[string]$Second)
    $a = (Resolve-EidolonPath $First) + '\'
    $b = (Resolve-EidolonPath $Second) + '\'
    if ($a.StartsWith($b,[StringComparison]::OrdinalIgnoreCase) -or
        $b.StartsWith($a,[StringComparison]::OrdinalIgnoreCase)) { throw 'Servono cartelle disgiunte' }
}

function New-EidolonOutput {
    param([string]$Parent,[string]$Name)
    $base = Resolve-EidolonPath $Parent
    if ($Name -notmatch '^[a-zA-Z0-9_-]+$') { throw 'Nome uscita non valido' }
    $dest = Join-Path $base $Name
    if (Test-Path -LiteralPath $dest) { throw "Uscita già presente $dest" }
    return (New-Item -ItemType Directory -Path $dest -ErrorAction Stop).FullName
}

function Get-EidolonHash {
    param([string]$Path)
    return (Get-FileHash -LiteralPath $Path -Algorithm SHA256 -ErrorAction Stop).Hash.ToLowerInvariant()
}

function Write-EidolonReceipt {
    param([string]$Path,[object]$Data)
    $file = [IO.File]::Open((Resolve-EidolonPath $Path),'CreateNew','Write','None')
    try {
        $json = [Text.Encoding]::UTF8.GetBytes(($Data | ConvertTo-Json -Depth 10) + [Environment]::NewLine)
        $file.Write($json,0,$json.Length)
    } finally { $file.Dispose() }
}

function Assert-EidolonCheckout {
    param([string]$Root,[string]$Sha)
    $project = Resolve-EidolonPath $Root
    if ($Sha -cnotmatch '^[0-9a-f]{40}$') { throw 'È richiesto lo SHA Git completo' }
    $top = git --no-optional-locks -C $project rev-parse --show-toplevel
    if ($LASTEXITCODE -or [IO.Path]::GetFullPath($top) -ne $project) { throw 'Radice Git diversa dal progetto' }
    $actual = git --no-optional-locks -C $project rev-parse HEAD
    if ($LASTEXITCODE -or $actual -cne $Sha) { throw "Lavoro richiesto a $Sha, trovato $actual" }
    $status = git --no-optional-locks -C $project status --porcelain=v1 --untracked-files=all
    if ($LASTEXITCODE -or $status) { throw 'Copia con modifiche o file non tracciati' }
    $uproject = Get-Content -Raw -LiteralPath "$project\LaGola.uproject" | ConvertFrom-Json
    if ($uproject.EngineAssociation -ne '5.9' -or 'Eidolon' -cnotin $uproject.Modules.Name) {
        throw 'Manca il modulo Eidolon per UE 5.9'
    }
}

function Get-EidolonEngine {
    param([string]$Unreal)
    $engine = Resolve-EidolonPath $Unreal
    $v = Get-Content -Raw -LiteralPath "$engine\Build\Build.version" | ConvertFrom-Json
    if ("$($v.MajorVersion).$($v.MinorVersion).$($v.PatchVersion)" -ne '5.9.0') {
        throw 'Serve Unreal Engine 5.9.0'
    }
    return $engine
}

function Get-EidolonIdleSeconds {
    # Solo l'istante dell'ultimo input, senza leggere tasti o accedere allo schermo.
    if (!('EidolonWindows.LastAction' -as [type])) {
        Add-Type -Namespace EidolonWindows -Name LastAction -MemberDefinition @'
[System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
private struct Stamp { public uint Size; public uint Tick; }
[System.Runtime.InteropServices.DllImport("user32.dll")]
private static extern bool GetLastInputInfo(ref Stamp value);
public static double Seconds() {
    var value = new Stamp { Size = 8 };
    if (!GetLastInputInfo(ref value)) throw new System.InvalidOperationException("Input non disponibile");
    return unchecked((uint)System.Environment.TickCount - value.Tick) / 1000.0;
}
'@
    }
    return [EidolonWindows.LastAction]::Seconds()
}

function Assert-EidolonHost {
    param([int]$RamMiB=4096, [int]$CommitMiB=6144, [int]$DiskGiB=8)
    $busy = @(Get-Process -Name UnrealEditor,UnrealEditor-Cmd,UnrealPak,UnrealBuildTool,ShaderCompileWorker,AutomationTool,LaGola*,CodiceNero*,UbaHost,UbaCli,cl,link,MSBuild,Blender -ErrorAction SilentlyContinue)
    if ($busy.Count) { throw "Altro carico in corso $($busy.Name -join ', ')" }
    $dotnet = Get-CimInstance -ClassName Win32_Process -Filter "Name='dotnet.exe'" -ErrorAction Stop
    if ($dotnet | Where-Object CommandLine -Match 'UnrealBuildTool|AutomationTool|MSBuild\.dll') { throw 'Compilazione già in corso' }
    $os = Get-CimInstance -ClassName Win32_OperatingSystem -ErrorAction Stop
    $idle = Get-EidolonIdleSeconds
    $disk = [IO.DriveInfo]::new('D').AvailableFreeSpace
    Write-Host ('Host {0:o}, RAM {1:N0} MiB, virtuale {2:N0} MiB, liberi {3:N1} GiB, inattivo {4:N0} s' -f
        (Get-Date),($os.FreePhysicalMemory/1024),($os.FreeVirtualMemory/1024),($disk/1GB),$idle)
    if ($idle -lt 60 -or $os.FreePhysicalMemory -lt $RamMiB*1024 -or
        $os.FreeVirtualMemory -lt $CommitMiB*1024 -or $disk -lt $DiskGiB*1GB) {
        throw 'PC in uso o risorse insufficienti. Nessun avvio.'
    }
}

function Invoke-EidolonExclusive {
    param([scriptblock]$Work)
    $lock = [Threading.Mutex]::new($false,'Local\Eidolon_Windows_Unreal')
    $owned = $false
    try {
        try { $owned = $lock.WaitOne(0) } catch [Threading.AbandonedMutexException] { $owned = $true }
        if (!$owned) { throw 'Un altro processo ha già il turno Windows' }
        & $Work
    } finally {
        if ($owned) { $lock.ReleaseMutex() }
        $lock.Dispose()
    }
}

function Invoke-EidolonProcess {
    param(
        [string]$Exe,[string[]]$Arguments,[string]$Directory,[string]$Logs,[string]$Step,
        [hashtable]$Variables=@{},[int]$Seconds=1800,[switch]$IsolatedPlay,[string]$NativeArguments
    )
    $bin = Resolve-EidolonPath $Exe
    $work = Resolve-EidolonPath $Directory
    $out = Resolve-EidolonPath $Logs
    if ($Step -notmatch '^[a-zA-Z0-9_-]+$') { throw 'Nome fase non valido' }
    $temp = [IO.Directory]::CreateDirectory((Join-Path $out 'Temp')).FullName
    $info = [Diagnostics.ProcessStartInfo]::new($bin)
    $info.WorkingDirectory = $work
    $info.UseShellExecute = $false
    $info.CreateNoWindow = $true
    $info.WindowStyle = [Diagnostics.ProcessWindowStyle]::Hidden
    $info.RedirectStandardOutput = $info.RedirectStandardError = $true
    if ($NativeArguments) {
        if ($Arguments) { throw 'Usare una sola forma per gli argomenti' }
        $info.Arguments = $NativeArguments
    } else {
        foreach ($arg in $Arguments) { $info.ArgumentList.Add($arg) }
    }
    $settings = @{
        TEMP=$temp; TMP=$temp; DOTNET_CLI_HOME=$temp; DOTNET_NOLOGO='1'
        DOTNET_CLI_TELEMETRY_OPTOUT='1'; DOTNET_SKIP_FIRST_TIME_EXPERIENCE='1'
        PYTHONDONTWRITEBYTECODE='1'; PYTHONNOUSERSITE='1'; GIT_OPTIONAL_LOCKS='0'
        'UE-SharedDataCachePath'='None'; 'UE-CloudDataCacheHost'='None'
    }
    foreach ($key in $Variables.Keys) { $settings[$key] = $Variables[$key] }
    foreach ($key in $settings.Keys) { $info.Environment[$key] = [string]$settings[$key] }
    $stdout = $stderr = $proc = $null
    $watch = [Diagnostics.Stopwatch]::StartNew()
    $min = [double]::PositiveInfinity
    $stop = ''
    try {
        $stdout = [IO.File]::Open("$out\$Step.out.log",'CreateNew','Write','Read')
        $stderr = [IO.File]::Open("$out\$Step.err.log",'CreateNew','Write','Read')
        $proc = [Diagnostics.Process]::Start($info)
        $a = $proc.StandardOutput.BaseStream.CopyToAsync($stdout)
        $b = $proc.StandardError.BaseStream.CopyToAsync($stderr)
        try { $proc.PriorityClass = 'BelowNormal' } catch {
            if (!$proc.HasExited) { Write-Warning 'Impossibile impostare la priorità ridotta' }
        }
        Write-Host "$Step, PID $($proc.Id)"
        while (!$proc.WaitForExit(3000)) {
            $os = Get-CimInstance -ClassName Win32_OperatingSystem -ErrorAction SilentlyContinue
            if ($os) { $min = [Math]::Min($min, $os.FreePhysicalMemory / 1024.0) }
            $low = $os -and ($os.FreePhysicalMemory -lt 1200*1024 -or $os.FreeVirtualMemory -lt 1400*1024)
            if (!$stop -and ($low -or $watch.Elapsed.TotalSeconds -gt $Seconds)) {
                $stop = if ($low) { 'Memoria insufficiente' } else { 'Tempo superato' }
                Write-Warning "$Step, $stop"
                # Solo sessioni di gioco dedicate, con slot QA sacrificabile. Nessun arresto di build o cotture.
                if ($IsolatedPlay -and !$proc.HasExited) { $proc.Kill($true) }
            }
        }
        $a.GetAwaiter().GetResult() | Out-Null
        $b.GetAwaiter().GetResult() | Out-Null
        $receipt = [ordered]@{
            fase=$Step; pid=$proc.Id; codice=$proc.ExitCode
            secondi=[math]::Round($watch.Elapsed.TotalSeconds,3); arresto=$stop
            minimoMiB=if ([double]::IsFinite($min)) { [int]$min } else { $null }
        }
        Write-EidolonReceipt "$out\$Step.process.json" $receipt
        if ($stop) { throw "$Step, $stop. Controllare $out" }
        return $receipt
    } finally {
        if ($proc) { $proc.Dispose() }
        if ($stdout) { $stdout.Dispose() }
        if ($stderr) { $stderr.Dispose() }
    }
}

function Confirm-EidolonInputs {
    param([string]$Root,[string]$Depot,[switch]$Restore)
    Assert-EidolonSeparate $Root $Depot
    $groups = @(
        @{path='Kael-materiali-b58ff28'; index='Kael.json'; count=49
          digest='8a1320813e6c874d6a79fb1384fe274b176d18a2bdb0978fa060ff1be2ad32b1'
          pattern='^Content/Eidolon/Characters/Kael/R03Fit/(?:[\w-]+/)*[\w-]+\.uasset$'}
        @{path='Ripristino-c9c0f411686c'; index='pacchetti.json'; count=23
          digest='d04d174b4a76896503d924bacf5540c8c1be1de9f9c13a1ad1048e4eaf083915'
          pattern='^Content/LaGola/(Input/(IA_\w+|IMC_Gola)|M_Gola)\.uasset$'}
    )
    $all = [ordered]@{}
    foreach ($g in $groups) {
        $base = Join-Path $Depot $g.path
        $list = Resolve-EidolonPath (Join-Path $base $g.index)
        if ((Get-EidolonHash $list) -cne $g.digest) { throw 'Indice di origine non corrispondente' }
        $items = Get-Content -LiteralPath $list -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable
        $selected = @($items.Keys | Where-Object { $_ -cmatch $g.pattern })
        if ($selected.Count -ne $g.count) { throw "Indice incompleto $($g.index)" }
        foreach ($rel in $selected) {
            $src = Resolve-EidolonPath "$base\Risorse\$rel"
            $dst = Resolve-EidolonPath "$Root\$rel"
            $expected = $items[$rel]
            if ((Get-EidolonHash $src) -cne $expected) { throw "Sorgente diversa $rel" }
            if ((Test-Path -LiteralPath $dst) -or !$Restore) {
                if ((Get-EidolonHash $dst) -cne $expected) { throw "Conflitto $rel" }
            }
            $all.Add($rel,@{source=$src; destination=$dst; hash=$expected})
        }
    }
    # Copia esclusiva solo dopo il controllo di tutte le sorgenti e dei conflitti.
    $verified = [ordered]@{}
    foreach ($rel in $all.Keys) {
        $item = $all[$rel]
        if ($Restore -and !(Test-Path -LiteralPath $item.destination)) {
            [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($item.destination))
            [IO.File]::Copy($item.source,$item.destination,$false)
        }
        if ((Get-EidolonHash $item.destination) -cne $item.hash) { throw "Copia diversa $rel" }
        $verified[$rel] = $item.hash
    }
    return $verified
}

function Confirm-EidolonBuild {
    param([string]$Root,[string]$Sha,[string]$Receipt,[switch]$Editor)
    $path = Resolve-EidolonPath $Receipt
    if (!$path.StartsWith("$Root\Saved\Win64\",[StringComparison]::OrdinalIgnoreCase)) { throw 'Ricevuta fuori dalla copia' }
    $r = Get-Content -Raw -LiteralPath $path | ConvertFrom-Json -AsHashtable
    $name = if ($Editor) { 'LaGolaEditor' } else { 'LaGola' }
    $required = if ($Editor) { 'UnrealEditor-Eidolon.dll','UnrealEditor-LaGola.dll','LaGolaEditor.target' }
                else { 'LaGola.exe','LaGola.target' }
    if ($r.sha -cne $Sha -or $r.ue -ne '5.9.0' -or $r.compilazione -cne 'PASS' -or $r.target -cne $name) {
        throw 'Ricevuta della compilazione non corrispondente'
    }
    foreach ($file in $required) {
        if ((Get-EidolonHash "$Root\Binaries\Win64\$file") -cne $r.prodotti[$file]) { throw "Prodotto diverso $file" }
    }
    return $r
}

function Assert-EidolonExternal {
    param([string]$Path)
    $parent = [IO.DirectoryInfo]::new((Resolve-EidolonPath $Path))
    while ($null -ne $parent) {
        if (Test-Path -LiteralPath (Join-Path $parent.FullName '.git')) {
            throw "Percorso interno a un checkout $($parent.Name)"
        }
        $parent = $parent.Parent
    }
}

function Assert-EidolonEntry {
    param([string]$Name)
    if (!$Name -or $Name -match '[\x00-\x1f\\:*?"<>|]' -or
        $Name -match '(^|/)(?:$|/|[^/]*[. ](?:/|$)|(?:aux|con|prn|nul|com\d|lpt\d)(?:\.|/|$))' -or
        $Name -match '(^|/)(\.git|\.env|Content_Raw|Source|SaveGames|Saved|Backup|Backups|Intermediate|Profilo)(/|$)' -or
        $Name -match '(^|/)(?:UnrealEditor[^/]*|UnrealPak|AutomationTool|ShaderCompileWorker)\.exe$' -or
        $Name -match '\.(gl[bt]f?|fbx|blend|sav|pdb|log|pem|key|bak|dmp|uproject|zip|7z|rar|uasset|umap)$') {
        throw "Voce non ammessa nella preview $Name"
    }
}

function Get-EidolonFiles {
    param([string]$Path)
    $root = Resolve-EidolonPath $Path
    $index = [ordered]@{}
    foreach ($f in Get-ChildItem -LiteralPath $root -Force -Recurse -ErrorAction Stop) {
        if ($f.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'Collegamento non ammesso' }
        $name = [IO.Path]::GetRelativePath($root,$f.FullName).Replace('\','/')
        Assert-EidolonEntry $name
        if (!$f.PSIsContainer) { $index.Add($name,(Get-EidolonHash $f.FullName)) }
    }
    foreach ($must in 'Gioca-Eidolon.cmd','Eidolon.json','LaGola/Binaries/Win64/LaGola.exe') {
        if ($must -cnotin $index.Keys) { throw "File obbligatorio assente $must" }
    }
    if (!($index.Keys -cmatch '^LaGola/Content/Paks/[^/]+\.pak$')) { throw 'Pak assente' }
    return $index
}

function Confirm-EidolonArchive {
    param([string]$Path,[string]$Sha,[string]$Digest)
    $folder = Resolve-EidolonPath $Path
    Assert-EidolonExternal $folder
    $zip = Resolve-EidolonPath "$folder\Eidolon-Win64.zip"
    $receipt = Resolve-EidolonPath "$folder\Confezione.json"
    $source = Resolve-EidolonPath "$folder\input.json"
    $r = Get-Content -Raw -LiteralPath $receipt -Encoding utf8 | ConvertFrom-Json -AsHashtable
    if ($Sha -cnotmatch '^[0-9a-f]{40}$' -or $r.sha -cne $Sha -or $r.ue -cne '5.9.0' -or
        $r.compilazione -cne 'PASS' -or $r.packaging -cne 'PASS' -or $Digest -cnotmatch '^[0-9a-f]{64}$' -or
        $r.zip_sha256 -cne $Digest -or $r.indice_sha256 -cne (Get-EidolonHash $source) -or
        (Get-EidolonHash $zip) -cne $Digest) { throw 'Versione, ricevuta o integrità ZIP non confermate' }
    return $r
}

function Get-EidolonLauncher {
    param([switch]$Minuto)
    # Il giocatore apre il file dal pacchetto. Nessuna opzione di input assistito.
    # Il profilo è accanto alla copia estratta, fuori dai file verificati.
    $common = @'
@echo off
setlocal DisableDelayedExpansion
if /i not "%~d0"=="D:" exit /b 2
cd /d "%~dp0" || exit /b 3
if not exist ".\LaGola\Binaries\Win64\LaGola.exe" exit /b 4
for %%P in ("%~dp0.") do set "EL_PROFILE=%%~fP-Profilo"
'@
    $command = if ($Minuto) {
        @'
set "EL_ID="
for /f "delims=" %%G in ('%SystemRoot%\System32\WindowsPowerShell\v1.0\powershell.exe -NoLogo -NoProfile -NonInteractive -Command "[guid]::NewGuid().ToString([string][char]78)"') do set "EL_ID=%%G"
if "%EL_ID:~31,1%"=="" exit /b 5
if not "%EL_ID:~32%"=="" exit /b 5
for /f "delims=0123456789abcdefABCDEF" %%G in ("%EL_ID%") do exit /b 5
start "" ".\LaGola\Binaries\Win64\LaGola.exe" /Game/Eidolon/Maps/AbyssFloor001 -EidolonAuthoredCampaign -EidolonSmokeLog -EidolonSmokeProfile=%EL_ID% -EidolonQA=Minuto -EidolonMeasure -culture=it -dx12 -windowed -NoZenAutoLaunch -ForceUseProjectForEngineSavedDir -ResX=1280 -ResY=720 -nosplash -UserDir="%EL_PROFILE%\Minuto\%EL_ID%"
'@
    } else {
        @'
start "" ".\LaGola\Binaries\Win64\LaGola.exe" /Game/Eidolon/Maps/ValdrisPrologue -EidolonAuthoredCampaign -culture=it -dx12 -windowed -NoZenAutoLaunch -ForceUseProjectForEngineSavedDir -ResX=1280 -ResY=720 -nosplash -UserDir="%EL_PROFILE%\Valdris"
'@
    }
    $template = $common + [Environment]::NewLine + $command
    return ($template -replace '\r?\n',[Environment]::NewLine)
}

function Get-EidolonMinuteEvidence {
    param([string]$Root,[string]$Sha,[string]$Run,[string]$EditorDll)
    $dir = Resolve-EidolonPath $Run
    $folder = Resolve-EidolonPath "$Root\Saved\Win64"
    if ([IO.Path]::GetDirectoryName($dir) -ne $folder) { throw 'Prova esterna alla copia' }
    $receipt = Resolve-EidolonPath "$dir\Primo.json"
    $first = Get-Content -Raw -LiteralPath $receipt -Encoding utf8 | ConvertFrom-Json -AsHashtable
    if ($first.sha -cne $Sha -or $first.ue -cne '5.9.0' -or $first.impronta -cne $EditorDll -or
        $first.origine -cne 'Editor' -or $first.percorso -cne 'Minuto' -or $first.comandi -cne 'assistiti' -or
        $first.avvio -cne 'PASS' -or $first.partita -cne 'PASS' -or $first.minuto -cne 'PASS' -or
        $first.movimento -cne 'PASS' -or [IO.Path]::GetFileName($dir) -cne ('QA_Editor_'+$first.profilo) -or
        $first.registro -cne (Get-EidolonHash "$dir\Primo.log") -or
        $first.misure -cne (Get-EidolonHash "$dir\Movimento.out.log") -or
        $first.risorse -cne (Get-EidolonHash "$dir\Risorse.out.log")) { throw 'Minuto Editor non verificato per questo candidato' }
    $live = Confirm-EidolonRuntime ([IO.File]::ReadAllText("$dir\Primo.log")) $first.pid $first.profilo 'Minuto'
    $frames = Confirm-EidolonFrames "$dir\Utente" $live.immagini
    if ($live.esecuzione -cne $first.riscontro -or $first.immagini.Count -ne $frames.Count -or
        ((Test-Path -LiteralPath "$dir\Utente\Saved\SaveGames") -and
            @(Get-ChildItem -LiteralPath "$dir\Utente\Saved\SaveGames" -Recurse -Force -File).Count)) {
        throw 'Dati della prova isolata diversi'
    }
    foreach ($id in $frames.Keys) {
        if ($first.immagini[$id] -cne $frames[$id]) { throw "Immagine diversa $id" }
    }
    return Get-EidolonHash $receipt
}

function Confirm-EidolonExtract {
    param([string]$Path,[System.Collections.IDictionary]$Receipt)
    $root = Resolve-EidolonPath $Path
    Assert-EidolonExternal $root
    $index = Get-EidolonFiles $root
    if ($index.Count -ne $Receipt.file.Count) { throw 'Dimensione indice diversa' }
    foreach ($key in $index.Keys) {
        if ($key -cnotin $Receipt.file.Keys -or $index[$key] -cne $Receipt.file[$key]) { throw "File diverso $key" }
    }
    $meta = Get-Content -LiteralPath "$root\Eidolon.json" -Raw -Encoding utf8 | ConvertFrom-Json -AsHashtable
    if ($meta.sha -cne $Receipt.sha -or $meta.ue -cne '5.9.0' -or
        $meta.ingresso -cne 'Gioca-Eidolon.cmd' -or $meta.mappa -cne '/Game/Eidolon/Maps/ValdrisPrologue' -or
        $meta.exe_sha256 -cne $Receipt.exe_sha256 -or $index['LaGola/Binaries/Win64/LaGola.exe'] -cne $Receipt.exe_sha256) {
        throw 'Eseguibile o mappa di avvio non corrispondenti'
    }
    $launch = [IO.File]::ReadAllText("$root\Gioca-Eidolon.cmd")
    if ($launch -cne (Get-EidolonLauncher)) { throw 'Launcher non corrispondente' }
    $manual = 'Prova-Minuto.cmd'
    $hasRoom = $manual -cin $index.Keys
    if ($hasRoom -ne $Receipt.Contains('minuto_editor_sha256') -or $hasRoom -ne $meta.Contains('minuto')) {
        throw 'Accesso alla sala privo di riscontro'
    }
    if ($hasRoom -and ($Receipt.minuto_editor_sha256 -cnotmatch '^[a-f0-9]{64}$' -or $meta.minuto -cne $manual -or
        [IO.File]::ReadAllText("$root\$manual") -cne (Get-EidolonLauncher -Minuto))) {
        throw 'Avvio manuale del minuto non corrispondente'
    }
    return $index
}

function Expand-EidolonArchive {
    param([string]$Zip,[string]$Destination,[System.Collections.IDictionary]$Receipt)
    $root = Resolve-EidolonPath $Destination
    Assert-EidolonExternal $root
    if (Test-Path -LiteralPath $root) { throw 'Estrazione preesistente' }
    $found = [Collections.Generic.HashSet[string]]::new([StringComparer]::OrdinalIgnoreCase)
    $file = [IO.File]::Open((Resolve-EidolonPath $Zip),'Open','Read','Read')
    $archive = $null
    try {
        $hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($file)).ToLowerInvariant()
        if ($hash -cne $Receipt.zip_sha256) { throw 'Archivio cambiato' }
        $file.Position = 0
        $archive = [IO.Compression.ZipArchive]::new($file,'Read',$true)
        [long]$bytes = 0
        foreach ($entry in $archive.Entries) {
            $name = $entry.FullName
            $rel = $name.TrimEnd('/')
            Assert-EidolonEntry $rel
            if (!$found.Add($rel) -or $name -match '//|^/' -or
                (($entry.ExternalAttributes -shr 16) -band 0xf000) -eq 0xa000 -or
                ($entry.ExternalAttributes -band 0x400) -ne 0) { throw "Voce duplicata o anomala $name" }
            $target = [IO.Path]::GetFullPath([IO.Path]::Combine($root,$rel))
            if (!$target.StartsWith($root+'\',[StringComparison]::OrdinalIgnoreCase)) { throw 'Destinazione fuori radice' }
            if ($name.EndsWith('/')) {
                if ($entry.Length -ne 0) { throw 'Directory con dati' }
                continue
            }
            if ($name -cnotin $Receipt.file.Keys) { throw "File fuori indice $name" }
            $bytes += $entry.Length
        }
        if (@($archive.Entries | Where-Object Name).Count -ne $Receipt.file.Count) { throw 'Archivio incompleto' }
        if ($bytes + 2GB -gt [IO.DriveInfo]::new('D').AvailableFreeSpace) { throw 'Spazio per estrazione insufficiente' }
        [void](New-Item -ItemType Directory -Path $root -ErrorAction Stop)
        [IO.Compression.ZipFileExtensions]::ExtractToDirectory($archive,$root,$false)
    } finally {
        if ($archive) { $archive.Dispose() }
        $file.Dispose()
    }
    return Confirm-EidolonExtract $root $Receipt
}

function Get-EidolonQaTool {
    param([string]$Root,[ValidateSet('sala','risorse','ripresa')][string]$Name)
    $checkout = Resolve-EidolonPath $Root
    $file = "scripts/qa_win64/$Name.py"
    $head = git --no-optional-locks -C $checkout rev-parse HEAD
    if ($LASTEXITCODE) { throw 'Lettore fuori checkout' }
    Assert-EidolonCheckout $checkout $head
    $blob = git --no-optional-locks -C $checkout rev-parse ('HEAD:'+$file)
    if ($LASTEXITCODE) { throw "Lettore assente $Name" }
    $path = Resolve-EidolonPath (Join-Path $checkout $file)
    $current = git --no-optional-locks -C $checkout hash-object --no-filters -- $file
    if ($LASTEXITCODE -or $current -cne $blob) { throw "Lettore modificato $Name" }
    Write-Host "Lettore $Name, SHA $head, blob $blob"
    return $path
}

function Confirm-EidolonRecovery {
    # Controllo nello stesso processo. La ripresa da disco dopo la chiusura resta indipendente.
    param([string]$Text)
    $prefix = 'LogTemp: Display: '
    $writes = [regex]::Matches($Text,$prefix+'EIDOLON_CHECKPOINT operation=(\w+) chapter=(\d+) cursor=(\d+) revision=(\d+)')
    $events = @($writes | ForEach-Object { ($_.Groups[1..4] | ForEach-Object Value) -join '/' })
    if (($events -join ',') -cne 'written/2/0/0,written/2/1/0,written/2/2/0,loaded/2/2/0' -or
        $Text -match 'PD_GATE |PD_DEFEAT |Checkpoint write blocked|checkpoint could not be read') {
        throw 'Checkpoint di rientro incoerente'
    }
    $floor = [regex]::Matches($Text,$prefix+'PD_MAP name=/Game/Eidolon/Maps/AbyssFloor001 ')
    $enemy = [regex]::Matches($Text,$prefix+'PD_ENEMY id=(\d+) t=[^\r\n]+ rig=1')
    $hits = [regex]::Matches($Text,$prefix+'PD_DAMAGE hit=(\d+) t=\S+ from=(\d+\.\d+) to=(\d+\.\d+) enemy=(\d+)')
    $death = [regex]::Matches($Text,$prefix+'PD_DEATH t=\S+ hits=(\d+) chapter=2 cursor=2 gate=closed')
    $input = [regex]::Matches($Text,$prefix+'PD_INPUT key=(R|Gamepad_FaceButton_Top) t=')
    $spawn = [regex]::Matches($Text,$prefix+'PD_RETURN t=\S+ x=\S+ y=\S+ z=\S+ hp=1\.000 distance=(\d+\.\d+) gate=closed')
    $move = [regex]::Matches($Text,$prefix+'PD_CONTROL t=\S+ delta=(\d+\.\d+) v=(\d+\.\d+)')
    if ($floor.Count -ne 2 -or $enemy.Count -ne 2 -or $hits.Count -lt 2 -or
        $death.Count -ne 1 -or $input.Count -ne 1 -or $spawn.Count -ne 1 -or $move.Count -ne 1 -or
        [int]$death[0].Groups[1].Value -ne $hits.Count -or [double]$spawn[0].Groups[1].Value -gt 40 -or
        [double]$move[0].Groups[1].Value -lt 100 -or [double]$move[0].Groups[2].Value -le 0) { throw 'Sconfitta o nuovo controllo non confermati' }
    $sequence = @($floor[0],$enemy[0],$hits[0],$hits[-1],$death[0],$input[0],$writes[3],$floor[1],$enemy[1],$spawn[0],$move[0])
    for ($i=1;$i -lt $sequence.Count;$i++) {
        if ($sequence[$i].Index -le $sequence[$i-1].Index) { throw 'Eventi di rientro fuori ordine' }
    }
    if ($writes[2].Index -ge $enemy[0].Index) { throw 'Checkpoint tardivo' }
    [double]$hp = 1
    for ($i=0;$i -lt $hits.Count;$i++) {
        $h = $hits[$i].Groups
        if ([int]$h[1].Value -ne ($i+1) -or [double]$h[2].Value -ne $hp -or [double]$h[3].Value -ge $hp -or
            $h[4].Value -cne $enemy[0].Groups[1].Value) { throw 'Serie dei danni discontinua' }
        $hp = [double]$h[3].Value
    }
    if ($hp -ne 0) { throw 'Salute non esaurita prima del rientro' }
}

function Confirm-EidolonMinute {
    # I due osservatori aggiornano nello stesso fotogramma, anche in ordine inverso.
    # Il tempo del gioco parte al contatto con il suolo, quello del driver in Tick.
    param([string]$Text,[int]$Start,[int]$End,[double]$Seconds)
    if ($Seconds -lt 60 -or $Text -match 'EIDOLON_CHECKPOINT |event=completed|PD_MOV_END |PD_RETURN |PD_DEATH ') {
        throw 'Minuto troppo breve o profilo di campagna non isolato'
    }
    $tags = [regex]::Matches($Text, '(?m)LogTemp: Display: EIDOLON_MINUTE event=(\w+) t=(\d+\.\d+) x=(\d+\.\d+) y=(\d+\.\d+) id=([1-9]\d*)\r?$')
    $order = ($tags | ForEach-Object { $_.Groups[1].Value }) -join ','
    if ($order -cnotmatch '^entry,jump,land,(dodge,checkpoint|checkpoint,dodge),movement,ready,spawn,defeat,exit$' -or
        [regex]::Matches($Text, 'LogTemp: Display: EIDOLON_MINUTE\b').Count -ne $tags.Count -or
        $tags[0].Index -le $Start -or $tags[-1].Index -ge $End) { throw 'Sequenza S1 assente, interrotta o duplicata' }
    $s = @{}
    $last = -1.
    foreach ($row in $tags) {
        $parts = $row.Groups
        $name = $parts[1].Value
        $actor = $parts[5].Value
        $time = [double]$parts[2].Value
        $x = [double]$parts[3].Value
        $y = [double]$parts[4].Value
        if ($time -lt $last -or $time -gt $Seconds + .5 -or $x -le 0 -or $x -ge 3200 -or $y -le 0 -or $y -ge 1400 -or
            (($name -cin 'spawn','defeat') -eq ($actor -ceq $tags[0].Groups[5].Value))) {
            throw "Identità di Kael, coordinate o tempo incoerenti a $name"
        }
        $s[$name] = @{i=$row.Index; t=$time; x=$x; y=$y; id=$actor}
        $last = $time
    }
    if ($s.entry.t -ne 0 -or [math]::Abs($s.entry.x-100) -gt 40.01 -or [math]::Abs($s.entry.y-500) -gt 40.01 -or
        [math]::Abs($s.movement.x-1100) -gt 40.01 -or [math]::Abs($s.movement.y-500) -gt 40.01 -or
        $s.ready.t - $s.movement.t -lt 14.9999 -or $s.ready.x - $s.movement.x -lt 42 -or
        $s.spawn.x -ne 1500 -or $s.spawn.y -ne 500 -or $s.spawn.id -cne $s.defeat.id -or
        $s.exit.t -lt 60 -or $s.exit.x -lt 2055 -or [math]::Abs($s.exit.y-500) -gt 33) {
        throw 'Tratto di gioco, scontro o uscita fuori dai limiti S1'
    }
    $samples = [regex]::Matches($Text, 'LogTemp: Display: EIDOLON_MOV15 \{"t":(\d+\.\d+),')
    $wait = [regex]::Matches($Text, 'LogTemp: Display: PD_WAIT_ENCOUNTER t=(\d+\.\d+)')
    $survey = [regex]::Matches($Text, 'LogTemp: Display: PD_SURVEY step=(\d+) t=')
    $keys = [regex]::Matches($Text, 'LogTemp: Display: PD_INPUT key=(E|Gamepad_FaceButton_Left) t=')
    $attack = [regex]::Matches($Text, 'LogTemp: Display: PD_INPUT key=(LeftMouseButton|Gamepad_RightShoulder) t=')
    $enemy = [regex]::Matches($Text, 'LogTemp: Display: PD_ENEMY id=(\d+) t=')
    $down = [regex]::Matches($Text, 'LogTemp: Display: PD_DEFEAT id=(\d+) t=')
    $gates = [regex]::Matches($Text, 'LogTemp: Display: PD_GATE t=(\d+\.\d+) x=(\d+\.\d+) y=(\d+\.\d+) defeated=1\b')
    $repass = [regex]::Matches($Text, 'LogTemp: Display: PD_REPASS step=(\w+) t=(\d+\.\d+) x=(\d+\.\d+) y=(\d+\.\d+) wall=(\d+\.\d+)')
    if ($wait.Count -ne 1 -or $samples.Count -lt 61 -or [double]$samples[0].Groups[1].Value -ne 0 -or
        [double]$samples[-1].Groups[1].Value -lt 15 -or $samples[0].Index -le $s.dodge.i -or
        $samples[-1].Index -ge $wait[0].Index -or $wait[0].Index -ge $s.spawn.i -or
        ($survey | ForEach-Object { $_.Groups[1].Value }) -join ',' -cne '1,2,3,4,5,6' -or
        $survey[0].Index -le [math]::Max($s.ready.i,$wait[0].Index) -or
        !$keys.Count -or $keys.Count -gt 3 -or $keys[0].Index -le $survey[-1].Index -or $keys[-1].Index -ge $s.spawn.i) {
        throw 'Cammino, esame della sala o risveglio fuori sequenza'
    }
    if ($enemy.Count -ne 1 -or $down.Count -ne 1 -or $gates.Count -ne 1 -or !$attack.Count -or
        $enemy[0].Groups[1].Value -cne $s.spawn.id -or $down[0].Groups[1].Value -cne $s.defeat.id -or
        $enemy[0].Index -le $s.spawn.i -or $attack[0].Index -le $enemy[0].Index -or
        $attack[-1].Index -ge [math]::Min($s.defeat.i,$down[0].Index) -or
        $gates[0].Index -le [math]::Max($s.defeat.i,$down[0].Index) -or
        [double]$gates[0].Groups[1].Value -lt 60 -or [double]$gates[0].Groups[2].Value -lt 2055 -or
        [math]::Abs([double]$gates[0].Groups[3].Value-500) -gt 33) { throw 'Il driver e il gioco non confermano lo stesso scontro e il varco' }
    if (($repass | ForEach-Object { $_.Groups[1].Value }) -join ',' -cne 'outbound,inside,outside' -or
        $repass[0].Index -le [math]::Max($s.exit.i,$gates[0].Index) -or $repass[-1].Index -ge $End -or
        [double]$repass[0].Groups[3].Value -lt 2160 -or [double]$repass[1].Groups[3].Value -gt 1900 -or
        [double]$repass[2].Groups[3].Value -lt 2160) { throw 'Manca il ritorno e il ripasso dello stesso varco' }
    $last = [double]$gates[0].Groups[1].Value
    $wall = 60.
    foreach ($step in $repass) {
        $at = [double]$step.Groups[2].Value
        $now = [double]$step.Groups[5].Value
        if ($at -le $last -or $at -gt $Seconds -or $now -le $wall -or [math]::Abs([double]$step.Groups[4].Value-500) -gt 33) {
            throw 'Ripasso del varco interrotto o fuori asse'
        }
        $last = $at
        $wall = $now
    }
    return [ordered]@{
        giocatore=$s.entry.id; strisciante=$s.spawn.id; azioni=$keys.Count; campioni=$samples.Count
        secondi_al_varco=$s.exit.t; prima_uscita_x=$s.exit.x; ritorno_x=[double]$repass[1].Groups[3].Value
        ripasso_x=[double]$repass[2].Groups[3].Value; secondi_reali_al_ripasso=$wall
    }
}

function Confirm-EidolonRuntime {
    # Controllo del processo e delle azioni. La ripresa da disco è una prova separata.
    param([string]$Text,[int]$ProcessId,[string]$Guid,[string]$Route)
    if ($Guid -cnotmatch '^[A-F0-9]{32}$' -or $Guid -eq ('0'*32) -or $ProcessId -le 0 -or
        $Route -cnotin 'Gilda','Noah','Rientro','Movimento','Minuto','RipresaGilda','RipresaNoah') { throw 'Identità QA non valida' }
    if ($Text -match '(?i)Fatal error:|: Error:|ensure condition failed|result=FAIL|Game class is .?GolaGameMode|(?:LoadMap:|Bringing World|Browse:|Command Line:).*?/Game/LaGola/Maps/|\[(RIPRESA|PARTITA)\]') {
        throw 'Errore o campagna estranea alla prova'
    }
    $channels = [regex]::Matches($Text, '(?m)LogTemp: Display: EIDOLON_QA event=(start|stop) profile=(\w+) run=([A-F0-9]{32}) pid=(\d+) ticks=(\d+)\s*$')
    $map = [regex]::Matches($Text, '(?m)LogTemp: Display: PD_MAP name=/Game/Eidolon/Maps/(\w+) t=')
    $finish = [regex]::Matches($Text, '(?m)LogTemp: Display: EIDOLON_WIN route=(\w+) result=PASS reason=input_path elapsed=(\d+\.\d+) enemies=(\d+) defeated=(\d+) jump=(\d) land=(\d) dodge=(\d) crossed=(\d) requests=(\d+)\s*$')
    $config = [regex]::Matches($Text, 'LogInit: Build Configuration: Development\b')
    $exit = [regex]::Matches($Text, 'LogExit: Exiting\.')
    $drive = [regex]::Matches($Text, "LogTemp: Display: PD_DRIVER mode=assisted route=$Route ")
    if ($config.Count -ne 1 -or $exit.Count -ne 1 -or $drive.Count -ne 1 -or
        $channels.Count -ne 2 -or $finish.Count -ne 1 -or !$map.Count -or
        $channels[0].Groups[1].Value -cne 'start' -or $channels[1].Groups[1].Value -cne 'stop' -or
        $config[0].Index -ge $channels[0].Index -or $channels[0].Index -ge $map[0].Index -or
        $map[-1].Index -ge $finish[0].Index -or $finish[0].Index -ge $channels[1].Index -or
        $exit[0].Index -le $channels[1].Index -or $drive[0].Index -ge $map[0].Index) {
        throw 'Ciclo Development incompleto o sovrapposto'
    }
    foreach ($event in $channels) {
        if ($event.Groups[2].Value -cne $Guid -or $event.Groups[3].Value -cne $channels[0].Groups[3].Value -or
            $event.Groups[4].Value -cne [string]$ProcessId) { throw 'Processo o profilo incoerenti' }
    }
    if ([long]$channels[0].Groups[5].Value -ge [long]$channels[1].Groups[5].Value) { throw 'Sequenza temporale errata' }
    $slot = [regex]::Matches($Text, 'LogTemp: Display: EIDOLON_QA event=slot occupied=(\d)\b')
    $resume = [int]$Route.StartsWith('Ripresa')
    if ($slot.Count -ne 1 -or $slot[0].Index -le $channels[0].Index -or $slot[0].Index -ge $map[0].Index -or
        [int]$slot[0].Groups[1].Value -ne $resume) { throw 'Occupazione dello slot diversa da quella prevista' }
    $expected = switch ($Route) {
        'Minuto' { 'AbyssFloor001' }
        'Movimento' { 'AbyssFloor001' }
        'Noah' { 'ValdrisPrologue,AbyssFloor001,ValdrisPrologue' }
        'Rientro' { 'ValdrisPrologue,AbyssFloor001,AbyssFloor001' }
        default { 'ValdrisPrologue' }
    }
    $visited = ($map | ForEach-Object { $_.Groups[1].Value }) -join ','
    $f = $finish[0].Groups
    if ($visited -cne $expected -or $f[1].Value -cne $Route -or $Text -cnotmatch '\[KAEL\] Corpo attivo .*SK_Kael\.SK_Kael, 8 clip') {
        throw 'Percorso o corpo di Kael non confermato'
    }
    $seconds = [double]::Parse($f[2].Value,[Globalization.CultureInfo]::InvariantCulture)
    $proof = $null
    if ($Route -cne 'Minuto' -and $Text -cmatch 'LogTemp: Display: EIDOLON_MINUTE\b') { throw 'Modalità di prova sovrapposte' }
    if ($Route -cin 'Minuto','Noah') {
        $count = if ($Route -ceq 'Minuto') { 1 } else { 2 }
        $enemies = [regex]::Matches($Text,'LogTemp: Display: PD_ENEMY id=(\d+) t=[^\r\n]+ rig=1')
        $defeats = [regex]::Matches($Text,'LogTemp: Display: PD_DEFEAT id=(\d+) t=')
        $gate = [regex]::Matches($Text,"LogTemp: Display: PD_GATE t=[^\r\n]+ defeated=$count\b")
        if ([int]$f[3].Value -ne $count -or [int]$f[4].Value -ne $count -or
            $enemies.Count -ne $count -or $defeats.Count -ne $count -or $gate.Count -ne 1 -or
            $gate[0].Index -le $defeats[-1].Index -or $gate[0].Index -ge $finish[0].Index -or
            ($f[5].Value+$f[6].Value+$f[7].Value+$f[8].Value) -cne '1111') { throw 'Scontro o varco incompleti' }
        for ($i=0; $i -lt $count; $i++) {
            if ($enemies[$i].Groups[1].Value -cne $defeats[$i].Groups[1].Value -or $enemies[$i].Index -ge $defeats[$i].Index -or
                ($i -gt 0 -and ($enemies[$i].Index -le $defeats[$i-1].Index -or $enemies[$i].Groups[1].Value -ceq $enemies[$i-1].Groups[1].Value))) {
                throw 'Ordine o identità dei nemici errati'
            }
        }
        $previous = $map[([int]($Route -ceq 'Noah'))].Index
        $floorText = $Text.Substring($previous, $gate[0].Index - $previous)
        foreach ($command in 'SpaceBar|Gamepad_FaceButton_Bottom','Q|Gamepad_FaceButton_Right','LeftMouseButton|Gamepad_RightShoulder') {
            if ($floorText -cnotmatch "PD_INPUT key=($command) t=") { throw "Comando mancante $command" }
        }
        foreach ($kind in 'JUMP','LAND','DODGE') {
            $step = [regex]::Matches($Text,"LogTemp: Display: PD_$kind t=")
            if ($step.Count -ne 1 -or $step[0].Index -le $previous -or $step[0].Index -ge $gate[0].Index) { throw "Evento fuori sequenza $kind" }
            $previous = $step[0].Index
        }
        if ($Route -ceq 'Minuto') {
            $proof = Confirm-EidolonMinute $Text $slot[0].Index $finish[0].Index $seconds
        }
    }
    if ($Route -ceq 'Movimento') {
        if ($f[3].Value -cne '0' -or $f[4].Value -cne '0' -or $f[8].Value -cne '0' -or
            ($f[5].Value+$f[6].Value+$f[7].Value) -cne '111' -or
            $Text -match 'PD_GATE |PD_ENEMY |EIDOLON_CHECKPOINT |event=completed|PD_WAIT_ENCOUNTER' -or
            [regex]::Matches($Text, 'LogTemp: Display: PD_MOV_END t=').Count -ne 1 -or
            $Text -cnotmatch '(?s)PD_JUMP t=.*?PD_LAND t=.*?PD_DODGE t=.*?EIDOLON_MOV15 \{.*?PD_MOV_END t=') {
            throw 'Ripresa di movimento incompleta o non isolata'
        }
    }
    if ($Route -ceq 'Rientro') {
        if ($f[3].Value -cne '2' -or $f[4].Value -cne '0' -or $f[8].Value -cne '0') { throw 'Incontro di rientro incoerente' }
        Confirm-EidolonRecovery $Text
    }
    $shots = @([regex]::Matches($Text, 'LogTemp: Display: PD_SHOT request=(\w+) t=') | ForEach-Object { $_.Groups[1].Value })
    if (!$shots.Count -or $shots.Count -ne [int]$f[9].Value -or @($shots | Sort-Object -Unique).Count -ne $shots.Count) {
        throw 'Richieste di immagine incomplete o duplicate'
    }
    foreach ($name in $shots) {
        if ($name -cnotmatch "^Eidolon_($Route)_\d{4,5}_\w+$") { throw 'Richiesta di immagine fuori dalla prova' }
    }
    return [ordered]@{
        profilo=$Guid; pid=$ProcessId; esecuzione=$channels[0].Groups[3].Value; percorso=$Route
        mappe=$visited; secondi=$seconds; immagini=$shots; nemici=[int]$f[3].Value; sala=$proof
    }
}

function Confirm-EidolonFrames {
    param([string]$UserDir,[string[]]$Names)
    $screens = Resolve-EidolonPath "$UserDir\Saved\Screenshots"
    $index = [ordered]@{}
    foreach ($file in Get-ChildItem -LiteralPath $screens -Filter '*.png' -File -Recurse -ErrorAction Stop) {
        if ($file.BaseName -cnotin $Names) { continue }
        $path = Resolve-EidolonPath $file.FullName
        $stream = [IO.File]::OpenRead($path)
        try {
            $magic = [byte[]]::new(8)
            if ($stream.Length -lt 64 -or $stream.Read($magic,0,8) -ne 8 -or [Convert]::ToHexString($magic) -cne '89504E470D0A1A0A') {
                throw "Formato immagine inatteso $($file.Name)"
            }
            $stream.Position = $stream.Length - 8
            if ($stream.Read($magic,0,8) -ne 8 -or [Convert]::ToHexString($magic) -cne '49454E44AE426082') { throw "PNG troncato $($file.Name)" }
        } finally { $stream.Dispose() }
        $index.Add($file.BaseName,(Get-EidolonHash $path))
    }
    if (!$Names.Count -or $index.Count -ne $Names.Count) { throw "Trovate $($index.Count) immagini su $($Names.Count) richieste" }
    return $index
}

function Get-EidolonSlotHash {
    param([string]$UserDir,[string]$Guid,[string]$Copy)
    $source = Resolve-EidolonPath "$UserDir\Saved\SaveGames"
    $files = @(Get-ChildItem -LiteralPath $source -Force -File -Recurse -ErrorAction Stop)
    $name = "EidolonQA_$Guid.sav"
    if ($Guid -cnotmatch '^[0-9A-F]{32}$' -or $files.Count -ne 1 -or $files[0].Name -cne $name -or
        $files[0].DirectoryName -ne $source -or $files[0].Length -le 4) { throw 'Slot mancante o estraneo' }
    $real = Resolve-EidolonPath $files[0].FullName
    $hash = Get-EidolonHash $real
    if ($Copy) {
        $dest = Resolve-EidolonPath $Copy
        Assert-EidolonSeparate $source $dest
        [void][IO.Directory]::CreateDirectory($dest)
        [IO.File]::Copy($real,"$dest\$name",$false)
        if ((Get-EidolonHash "$dest\$name") -cne $hash) { throw 'Copia slot non corrispondente' }
    }
    return $hash
}

function Invoke-EidolonReader {
    param([string]$Tool,[string]$Interpreter,[string[]]$Params,[string]$Run,[string]$Step)
    $python = Resolve-EidolonPath $Interpreter
    $runner = Invoke-EidolonProcess -Exe $python -Arguments (@('-B','-I','-S','-X','utf8',$Tool) + $Params) -Directory $Run -Logs $Run -Step $Step -Seconds 180
    if ($runner.codice -ne 0) { throw "Lettore $Step in errore, vedere $Run" }
    $output = Get-Content -Raw -LiteralPath "$Run\$Step.out.log" -Encoding utf8
    if (!$output) { throw "Riscontro assente $Step" }
    Write-Host $output
    return (Get-EidolonHash "$Run\$Step.out.log")
}

function Invoke-EidolonPlay {
    param(
        [string]$Root,[string]$Sha,[string]$Out,[string]$Route,[string]$Engine,
        [string]$Risorse,[string]$Ripresa,[string]$Python,[string]$Continue,
        [string]$Digest,[switch]$Serie,[switch]$Gamepad,[switch]$Rilievi,[switch]$MixLocale
    )
    $project = Resolve-EidolonPath $Root
    $standalone = [bool]$Digest
    $base = Resolve-EidolonPath $Out
    $second = [bool]$Continue
    $minute = $Route -ceq 'Minuto'
    $motion = $Route -ceq 'Movimento'
    $isolated = $motion -or $minute
    if ($MixLocale) {
        if (!$minute -or $second) { throw 'Il mix locale richiede Minuto e un profilo nuovo' }
        $mixTool = Resolve-EidolonPath "$PSScriptRoot\Suono.py"
        $mixHash = Get-EidolonHash $mixTool
    }
    if ($Rilievi) {
        if (!$isolated) { throw 'I rilievi richiedono Minuto o Movimento' }
        $gestures = Resolve-EidolonPath "$PSScriptRoot\Gesti.py"
        $gestureHash = Get-EidolonHash $gestures
    }
    if ($second -and ($Route -ceq 'Rientro' -or $isolated)) { throw 'Occorre un profilo nuovo, in un singolo processo' }
    $map = if ($isolated) { '/Game/Eidolon/Maps/AbyssFloor001' } else { '/Game/Eidolon/Maps/ValdrisPrologue' }
    if ($Route -cnotin 'Gilda','Noah','Rientro','Movimento','Minuto' -or $Sha -cnotmatch '^[0-9a-f]{40}$') { throw 'Percorso o SHA errato' }
    $prefix = @()
    if ($standalone) {
        Assert-EidolonExternal $base
        Assert-EidolonSeparate $base $project
        $exe = "$project\LaGola\Binaries\Win64\LaGola.exe"
        $prefix += $map
        $mode = 'Win64'
        $key = $Digest
        $options = @('-CoreLimit=3','-ExecCmds=t.MaxFPS 30')
    } else {
        $exe = "$Engine\Binaries\Win64\UnrealEditor.exe"
        $prefix += @("$project\LaGola.uproject",$map,'-game')
        $mode = 'Editor'
        $key = Get-EidolonHash "$project\Binaries\Win64\UnrealEditor-Eidolon.dll"
        . "$project\Tools\profilo_ram.ps1"
        $options = @(Get-GolaArgomentiRidotti) + @("-ExecCmds=$(Get-GolaComandiRidotti)")
    }
    $exeHash = Get-EidolonHash $exe
    $qa = Get-EidolonQaTool $Ripresa 'ripresa'
    $assets = if ($Route -cin 'Noah','Rientro','Movimento','Minuto') { Get-EidolonQaTool $Risorse 'risorse' }
    $toolHash = Get-EidolonHash $qa
    $step = if ($second) { 'Secondo' } else { 'Primo' }
    $play = if ($second) { "Ripresa$Route" } else { $Route }
    if ($second) {
        $run = Resolve-EidolonPath $Continue
        if ([IO.Path]::GetDirectoryName($run) -ne $base) { throw 'Directory di ripresa errata' }
        $first = Get-Content -Raw -LiteralPath (Resolve-EidolonPath "$run\Primo.json") | ConvertFrom-Json -AsHashtable
        $guid = $first.profilo
        if ($first.sha -cne $Sha -or $first.origine -cne $mode -or $first.impronta -cne $key -or
            $first.programma -cne $exeHash -or $first.lettore -cne $toolHash -or $first.percorso -cne $Route -or
            $first.partita -cne 'PASS' -or $first.comandi -cne 'assistiti' -or $first.registro -cne (Get-EidolonHash "$run\Primo.log") -or
            $first.slot -cne (Get-EidolonHash "$run\Prima\EidolonQA_$guid.sav") -or
            $first.slot -cne (Get-EidolonSlotHash "$run\Utente" $guid) -or
            (Test-Path -LiteralPath "$run\Secondo.out.log")) { throw 'Prima sessione diversa o ripresa già iniziata' }
        $null = Confirm-EidolonRuntime ([IO.File]::ReadAllText("$run\Primo.log")) $first.pid $guid $Route
    }
    Assert-EidolonHost 3800 6300 $(if ($Serie) { 5 } else { 2 })
    if (!$second) {
        $guid = [guid]::NewGuid().ToString('N').ToUpperInvariant()
        $run = New-EidolonOutput $base ("QA_"+$mode+'_'+$guid)
    }
    Write-Host "Prova $run"
    $user = Resolve-EidolonPath "$run\Utente"
    if (!$second) { [void](New-Item -ItemType Directory -Path $user -ErrorAction Stop) }
    $log = "$run\$step.log"
    $options += @('-EidolonAuthoredCampaign','-EidolonSmokeLog',"-EidolonSmokeProfile=$guid","-EidolonQA=$play",
        '-EidolonMeasure','-culture=it','-dx12','-unattended','-RenderOffscreen',
        '-nosplash','-nopause','-NoLiveCoding','-NoPythonPipInstall','-novideo','-windowed',
        '-ResX=960','-ResY=540',"-abslog=$log","-UserDir=$user")
    if ($MixLocale) {
        $options += @('-DeterministicAudio','-MuteAudio','-EidolonMixQA')
    } else { $options += '-nosound' }
    if ($standalone) { $options += @('-NoZenAutoLaunch','-ForceUseProjectForEngineSavedDir') }
    else { $options += Get-EidolonCacheArgs $base }
    if ($Serie) { $options += '-EidolonSerie' }
    if ($Gamepad) { $options += '-EidolonGamepadQA' }
    if ($Rilievi) { $options += '-EidolonRilievi' }
    $vars = @{'UE-CmdLineArgs'=''}
    $report = [ordered]@{
        sha=$Sha; ue='5.9.0'; origine=$mode; profilo=$guid; impronta=$key; programma=$exeHash
        comandi='assistiti'; tasti_pad=$Gamepad.IsPresent; percorso=$Route; lettore=$toolHash
        avvio='NON ESEGUITO'; partita='NON ESEGUITO'; ripresa='NON ESEGUITO'; rientro='NON ESEGUITO'
        movimento='NON ESEGUITO'; minuto='NON ESEGUITO'
        audio='muto'; ambiente='NON ESEGUITO'; ascolto='NON ESEGUITO'; confronto_visivo='NON ESEGUITO'
    }
    if ($MixLocale) { $report.audio='renderer offline con uscita silenziata' }
    try {
        $proc = Invoke-EidolonProcess -Exe $exe -Arguments ($prefix+$options) -Directory $project -Variables $vars -Logs $run -Step $step -IsolatedPlay -Seconds 840
        $report.pid = $proc.pid
        $report.avvio = 'FAIL'
        if (!(Test-Path -LiteralPath $log)) { throw 'Registro assente' }
        $report.registro = Get-EidolonHash $log
        $lines = [IO.File]::ReadAllText($log)
        if ($lines -cmatch ("LogTemp: Display: PD_MAP name="+[regex]::Escape($map)+" ") -and
            $lines -match "EIDOLON_QA event=start profile=$guid run=\w+ pid=$($proc.pid) ") { $report.avvio='PASS' }
        if ($Route -ceq 'Rientro') { $report.rientro = 'FAIL' }
        if ($minute) { $report.minuto = 'FAIL'; $report.movimento = 'FAIL' }
        if ($second) { $report.ripresa = 'FAIL' }
        elseif ($motion) { $report.movimento = 'FAIL' }
        else { $report.partita = 'FAIL' }
        if ($proc.codice -ne 0 -or $report.avvio -ne 'PASS') { throw 'Uscita irregolare o ingresso non confermato' }
        if (!$standalone) { Assert-EidolonCacheLog $lines $base }
        $live = Confirm-EidolonRuntime $lines $proc.pid $guid $play
        $report.durata = $live.secondi
        $report.mappe = $live.mappe
        $report.riscontro = $live.esecuzione
        $report.immagini = Confirm-EidolonFrames $user $live.immagini
        if ((Get-EidolonHash $exe) -cne $exeHash) { throw 'Eseguibile cambiato' }
        if (!$standalone -and (Get-EidolonHash "$project\Binaries\Win64\UnrealEditor-Eidolon.dll") -cne $key) {
            throw 'Modulo cambiato durante la prova'
        }
        if ($isolated) {
            if ((Test-Path -LiteralPath "$user\Saved\SaveGames") -and
                @(Get-ChildItem -LiteralPath "$user\Saved\SaveGames" -Recurse -Force -File).Count) { throw 'Slot inatteso nella prova isolata' }
            $report.lettore_risorse = Get-EidolonHash $assets
            $report.misure = Invoke-EidolonReader $assets $Python @('--movimento',$log) $run 'Movimento'
            $report.movimento = 'PASS'
            if ($Rilievi) {
                if ($gestureHash -cne (Get-EidolonHash $gestures)) { throw 'Lettore dei gesti cambiato' }
                $report.lettore_gesti = $gestureHash
                $evidence = @($log,$guid,$live.esecuzione,[string]$proc.pid,$Route)
                $report.gesti = Invoke-EidolonReader $gestures $Python $evidence $run 'Gesti'
            }
            if ($minute) {
                $report.sala = $live.sala
                $report.risorse = Invoke-EidolonReader $assets $Python @('--registro',$log) $run 'Risorse'
                $report.minuto = 'PASS'
                $report.partita = 'PASS'
                if ($MixLocale) {
                    $report.ambiente = 'FAIL'
                    if ($mixHash -cne (Get-EidolonHash $mixTool)) { throw 'Lettore del mix cambiato' }
                    $report.lettore_mix = $mixHash
                    $signal = Resolve-EidolonPath "$user\Saved\MixQA.f32"
                    $report.traccia = Get-EidolonHash $signal
                    $measure = @($log,$guid,$live.esecuzione,[string]$proc.pid,$report.traccia)
                    $report.mix = Invoke-EidolonReader $mixTool $Python $measure $run 'Suono'
                    if ($report.traccia -cne (Get-EidolonHash $signal)) { throw 'Traccia cambiata' }
                    $report.ambiente = 'PASS'
                }
            }
        } elseif (!$second) {
            $report.slot = Get-EidolonSlotHash $user $guid "$run\Prima"
            if ($assets) {
                $report.lettore_risorse = Get-EidolonHash $assets
                $report.risorse = Invoke-EidolonReader $assets $Python @('--registro',$log) $run 'Risorse'
            }
            $report.partita = 'PASS'
            if ($Route -ceq 'Rientro') { $report.rientro = 'PASS' }
        } else {
            $report.slot = Get-EidolonSlotHash $user $guid "$run\Dopo"
            if ($first.pid -eq $proc.pid -or $first.riscontro -ceq $live.esecuzione -or
                $first.partita -cne 'PASS' -or $first.slot -cne $report.slot) { throw 'Ripresa non indipendente o slot riscritto' }
            $params = @("$run\Primo.log",$log,'--save-before',"$run\Prima\EidolonQA_$guid.sav",
                '--save-after',"$run\Dopo\EidolonQA_$guid.sav")
            if ($Route -ceq 'Gilda') { $params += '--registro' }
            $report.eventi = Invoke-EidolonReader $qa $Python $params $run 'Checkpoint'
            $report.partita = $first.partita
            $report.ripresa = 'PASS'
        }
        Write-EidolonReceipt "$run\$step.json" $report
        Write-Host "$step $Route, prova assistita. Immagini da esaminare $($report.immagini.Count)"
    } catch {
        if ($report.avvio -eq 'NON ESEGUITO' -and (Test-Path -LiteralPath "$run\$step.process.json")) { $report.avvio = 'FAIL' }
        Write-EidolonReceipt "$run\$step-errore.json" $report
        throw
    }
}
