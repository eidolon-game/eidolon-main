# Compilazione locale dell'unione, senza interrompere altri compilatori.
param([ValidateRange(1,4)][int]$Paralleli = 2)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$project = Join-Path $root 'LaGola.uproject'
$build = 'D:\UE_5.9\Engine\Build\BatchFiles\Build.bat'
$modules = (Get-Content -LiteralPath $project -Raw | ConvertFrom-Json).Modules.Name
$dlls = @($modules | ForEach-Object {Join-Path $root "Binaries\Win64\UnrealEditor-$_.dll"})
if (Get-Process UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue) { throw 'Unreal aperto' }
$dir = New-Item -ItemType Directory -Force -Path "$root\Saved"
$log = Join-Path $dir.FullName ("compila59_{0:yyyyMMdd_HHmmss_fff}.log" -f (Get-Date))
$env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
$before = @{}
foreach ($dll in $dlls) {
    $before[$dll] = (Get-Item -LiteralPath $dll -ErrorAction SilentlyContinue).LastWriteTimeUtc
}
# La scansione dei sorgenti puo durare minuti. Leggere il PCH solo a coda pronta
# evita sia l'espulsione dalla cache durante la scansione sia 2,4 GiB di letture
# quando non ci sono modifiche. Un solo buffer, mai una copia del file in RAM.
function Read-GolaSharedPch {
    $pch = Get-ChildItem "$root\Intermediate\Build\Win64\x64\LaGolaEditor\Development\UnrealEd\SharedPCH*.pch" -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending | Select-Object -First 1
    if (!$pch -or (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 2900000) { return }
    $stream = $null
    try {
        $stream = [IO.FileStream]::new($pch.FullName, [IO.FileMode]::Open, [IO.FileAccess]::Read,
            [IO.FileShare]::ReadWrite, 65536, [IO.FileOptions]::SequentialScan)
        $buffer = [byte[]]::new(4MB)
        $check = 0
        while (($bytes = $stream.Read($buffer,0,$buffer.Length)) -gt 0) {
            $check += $bytes
            if ($check -ge 512MB) {
                if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1850000) { break }
                $check = 0
            }
        }
        "PCH condiviso letto in sequenza, $([int]($stream.Position/1MB)) MiB"
    } catch [IO.IOException] {
        Write-Warning 'PCH non disponibile durante la compilazione. Proseguo senza preriscaldamento.'
    } finally { if ($stream) { $stream.Dispose() } }
}
$letto = $false
& $build LaGolaEditor Win64 Development "-Project=$project" -WaitMutex -NoHotReload -NoUBA -NoUBALocal "-MaxParallelActions=$Paralleli" "-Log=$log" "-UBARootDir=$root\Saved\UBA" "-UBATraceOutputFile=$root\Saved\UBA\compila.uba" | ForEach-Object {
    $_
    if (!$letto -and $_ -match '(?i)Using .*executor to run [1-9]\d* action') {
        $letto = $true
        Read-GolaSharedPch
    }
}
if ($LASTEXITCODE -ne 0) { throw "Compilazione fallita. Log $log" }
$aggiornato = Select-String -LiteralPath $log -Pattern 'Target is up to date|Result: UpToDate' -Quiet
$nuove = 0
foreach ($dll in $dlls) {
    $item = Get-Item -LiteralPath $dll
    if (!$item.Length) { throw "DLL vuota $dll" }
    if ($item.LastWriteTimeUtc -gt $before[$dll]) {
        ++$nuove
        "DLL NUOVA $($item.Name)"
    } elseif (Select-String -LiteralPath $log -Pattern ('\]\s+Link\s+\[x64\]\s+' + [regex]::Escape($item.Name)) -Quiet) {
        throw "DLL invariata dopo il link. Controllare $log"
    } else {
        "DLL GIA AGGIORNATA $($item.Name)"
    }
}
if (!$nuove -and !$aggiornato) { throw "Nessuna DLL aggiornata. Controllare $log" }
