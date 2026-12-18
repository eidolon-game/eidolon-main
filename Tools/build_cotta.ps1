<#
  La Gola - crea la build COTTA (Development, Win64) in D:\LaGola_Build e il lanciatore D:\LaGola\GIOCA_cotto.bat.
  Istruzioni complete e righe da aggiungere a Config\DefaultGame.ini: Docs\BUILD_COTTA.md (leggerlo PRIMA del primo avvio:
  senza DirectoriesToAlwaysCook il gioco cotto non trova gli asset caricati per stringa e parte vuoto).

  Uso (PowerShell, editor e gioco CHIUSI):
    powershell -ExecutionPolicy Bypass -File D:\LaGola\Tools\build_cotta.ps1
  Opzioni:
    -CompilaEditor   ricompila anche LaGolaEditor prima del cook (di default no: si usa la DLL dell'editor già compilata)
    -Iterativo       cook iterativo: ricuoce solo ciò che è cambiato (molto più rapido dalla seconda volta)
    -RamMinimaGB 6   RAM libera minima per partire (default 6)
    -Forza           parte anche se i controlli falliscono (sconsigliato con 16 GB)
  Log completo: D:\LaGola\Saved\build_cotta.log
#>
param(
    [switch]$CompilaEditor,
    [switch]$Iterativo,
    [int]$RamMinimaGB = 6,
    [switch]$Forza
)

$ErrorActionPreference = 'Stop'
$Progetto   = 'D:\LaGola\LaGola.uproject'
$Motore     = 'D:\Epic Games\UE_5.8'
$RunUAT     = Join-Path $Motore 'Engine\Build\BatchFiles\RunUAT.bat'
$Archivio   = 'D:\LaGola_Build'
$Log        = 'D:\LaGola\Saved\build_cotta.log'
$Lanciatore = 'D:\LaGola\GIOCA_cotto.bat'
$IniGioco   = 'D:\LaGola\Config\DefaultGame.ini'

New-Item -ItemType Directory -Force (Split-Path $Log) | Out-Null
function Scrivi([string]$m) {
    $riga = '[{0}] {1}' -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $m
    Write-Host $riga
    Add-Content -Path $Log -Value $riga -Encoding UTF8
}

Set-Content -Path $Log -Value "=== Build cotta La Gola ===" -Encoding UTF8
Scrivi "Progetto $Progetto -> $Archivio"

# ---------------------------------------------------------------- controlli prima di partire
$problemi = @()

if (-not (Test-Path $RunUAT)) { $problemi += "RunUAT non trovato: $RunUAT" }

# nessun Unreal aperto: il cook carica tutto il progetto e due processi Unreal insieme non stanno in 16 GB
$unreal = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^(UnrealEditor|UnrealEditor-Cmd|UnrealEditor-Win64-DebugGame|LaGola)$' }
if ($unreal) { $problemi += "Unreal in esecuzione: " + (($unreal | ForEach-Object { "$($_.ProcessName) (pid $($_.Id))" }) -join ', ') + ". Chiudilo (o aspetta la fine del ciclo del guardiano)." }

# ciclo automatico in corso: non sovrapporsi al guardiano
if (Test-Path 'D:\LaGola\Saved\ciclo_in_corso.txt') { $problemi += "Ciclo del guardiano in corso (Saved\ciclo_in_corso.txt)." }

# RAM libera
$os = Get-CimInstance Win32_OperatingSystem
$liberaGB = [math]::Round($os.FreePhysicalMemory / 1MB, 1)
$totaleGB = [math]::Round($os.TotalVisibleMemorySize / 1MB, 1)
Scrivi "RAM libera $liberaGB GB su $totaleGB GB (minimo richiesto $RamMinimaGB GB)"
if ($liberaGB -lt $RamMinimaGB) { $problemi += "RAM libera insufficiente: $liberaGB GB < $RamMinimaGB GB. Chiudi Chrome/Steam/Xbox." }

# spazio su D: (la build occupa diversi GB, il cook altrettanti in Saved\Cooked)
$disco = Get-PSDrive -Name D
$liberoDiscoGB = [math]::Round($disco.Free / 1GB, 1)
Scrivi "Spazio libero su D: $liberoDiscoGB GB"
if ($liberoDiscoGB -lt 30) { $problemi += "Poco spazio su D: ($liberoDiscoGB GB, servono almeno 30 GB tra cook e archivio)." }

# le cartelle da cuocere sempre devono essere in DefaultGame.ini (vedi Docs\BUILD_COTTA.md)
$ini = if (Test-Path $IniGioco) { Get-Content $IniGioco -Raw } else { '' }
if ($ini -notmatch 'DirectoriesToAlwaysCook=\(Path="/Game/LaGola"\)') {
    $problemi += "Config\DefaultGame.ini non contiene +DirectoriesToAlwaysCook=(Path=""/Game/LaGola""): il gioco cotto partirebbe senza asset. Aggiungi le righe di Docs\BUILD_COTTA.md."
}

# avanzi di UBA bloccati (vedi CLAUDE.md): meglio chiuderli prima
$uba = Get-Process -ErrorAction SilentlyContinue | Where-Object { $_.ProcessName -match '^(UbaHost|UbaCli)$' }
if ($uba) {
    Scrivi "Chiudo processi UBA rimasti: $(($uba | ForEach-Object ProcessName) -join ', ')"
    $uba | Stop-Process -Force -ErrorAction SilentlyContinue
}

if ($problemi.Count -gt 0) {
    $problemi | ForEach-Object { Scrivi "PROBLEMA: $_" }
    if (-not $Forza) { Scrivi "Interrotto prima di iniziare (usa -Forza per ignorare)."; exit 1 }
    Scrivi "-Forza: proseguo comunque."
}

# ---------------------------------------------------------------- BuildCookRun
$argomenti = @(
    'BuildCookRun',
    "-project=`"$Progetto`"",
    '-target=LaGola',
    '-platform=Win64',
    '-clientconfig=Development',
    '-build', '-cook', '-iterate', '-stage', '-pak', '-archive',
    "-archivedirectory=`"$Archivio`"",
    '-ubtargs="-NoUBA"',          # UBA con 16 GB a volte si blocca o va in swap (CLAUDE.md)
    '-NoXGE',
    '-SkipCookingEditorContent',
    '-unattended', '-utf8output', '-nop4'
)
if (-not $CompilaEditor) { $argomenti += '-nocompileeditor' }
if ($Iterativo)          { $argomenti += '-iterativecooking' }

Scrivi ("Comando: `"$RunUAT`" " + ($argomenti -join ' '))
$inizio = Get-Date

# Il comando va in un .bat d'appoggio (in Saved, su D:) così le virgolette arrivano intatte a RunUAT;
# l'uscita va sia a schermo sia nel log. In PowerShell 5.1 lo stderr dei programmi nativi diventa ErrorRecord:
# con 'Stop' interromperebbe lo script alla prima riga di avviso, quindi qui si passa a 'Continue'.
$appoggio = 'D:\LaGola\Saved\build_cotta_comando.bat'
[System.IO.File]::WriteAllText($appoggio, "@echo off`r`ncall `"$RunUAT`" $($argomenti -join ' ')`r`nexit /b %ERRORLEVEL%`r`n", [System.Text.Encoding]::ASCII)
$ErrorActionPreference = 'Continue'
& cmd.exe /c $appoggio 2>&1 | ForEach-Object {
    $riga = "$_"
    if ($riga -ne '') { Write-Host $riga; Add-Content -Path $Log -Value $riga -Encoding UTF8 }
}
$codice = $LASTEXITCODE
$ErrorActionPreference = 'Stop'
$durata = (Get-Date) - $inizio
Scrivi ("RunUAT finito con codice {0} in {1:hh\:mm\:ss}" -f $codice, $durata)

if ($codice -ne 0) {
    Scrivi "Build FALLITA. Cerca 'Error' nel log: $Log"
    exit $codice
}

# ---------------------------------------------------------------- lanciatore GIOCA_cotto.bat
# In 5.x l'archivio Win64 sta in <archivio>\Windows\ ; LaGola.exe in cima è il lanciatore (quello vero è in LaGola\Binaries\Win64)
$exe = Get-ChildItem -Path $Archivio -Filter 'LaGola.exe' -Recurse -ErrorAction SilentlyContinue |
       Where-Object { $_.FullName -notmatch '\\Binaries\\' } | Select-Object -First 1
if (-not $exe) {
    $exe = Get-ChildItem -Path $Archivio -Filter 'LaGola*.exe' -Recurse -ErrorAction SilentlyContinue | Select-Object -First 1
}
if (-not $exe) { Scrivi "Build finita ma LaGola.exe non trovato in $Archivio"; exit 2 }
Scrivi "Eseguibile: $($exe.FullName)"

# stessi argomenti di GIOCA.bat (senza il percorso dell'editor e del .uproject: la mappa iniziale è GameDefaultMap)
$bat = @'
@echo off
REM LA GOLA - build COTTA (creata da Tools\build_cotta.ps1): parte in pochi secondi, senza editor.
REM Stessi argomenti di GIOCA.bat: schermo intero, registrazione in Saved\Registrazioni (dentro la cartella della build),
REM 60 fps con sincronia verticale, DirectX 11.
echo La Gola (build cotta) si sta avviando...
start "" /high "__EXE__" -fullscreen -registra -unattended -d3d11 -ExecCmds="t.MaxFPS 60,r.VSync 1,sg.ShadowQuality 2,sg.EffectsQuality 2"
'@
$bat = $bat.Replace('__EXE__', $exe.FullName)
# cmd vuole ANSI/OEM, non UTF-8 con BOM
[System.IO.File]::WriteAllText($Lanciatore, $bat, [System.Text.Encoding]::ASCII)
Scrivi "Creato $Lanciatore"
Scrivi "Fatto. Prova: doppio clic su GIOCA_cotto.bat"
exit 0
