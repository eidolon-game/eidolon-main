# Misura la cadenza effettiva in camminata, senza immagini o registrazioni.
param([ValidateRange(45,1000)][int]$Secondi = 120)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$log = 'fluidita_{0:yyyyMMdd_HHmmss_fff}.log' -f (Get-Date)
$path = Join-Path $root "Saved\Logs\$log"
if (Get-Process UnrealEditor, UnrealEditor-Cmd -ErrorAction SilentlyContinue) { throw 'Editor in uso' }
if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3400000) { throw 'RAM insufficiente' }
$slot = Join-Path $root 'Saved\SaveGames\LaGola_0.sav'
function Get-GolaSlotHash {
    if (Test-Path -LiteralPath $slot) { return (Get-FileHash -LiteralPath $slot).Hash }
    return 'assente'
}
$before = Get-GolaSlotHash
"Camminata ridotta, $path"
try {
    & "$PSScriptRoot\prova_leggera.ps1" -Modo '-camminata' -RHI '-dx12' -SogliaGB 1.5 -Log $log -Timeout ($Secondi * 2 + 720) -Extra "-GolaLeggera -RenderOffscreen -novideo -senzafoto -camminatasec=$Secondi"
    if ($LASTEXITCODE -ne 0) { throw "Gioco interrotto. Verificare $path" }
} finally {
    if ((Get-GolaSlotHash) -ne $before) { throw 'Slot principale cambiato' }
}
$lines = Get-Content -LiteralPath $path
$sample = @($lines -match '\[GOLA_MISURA\] frame=[1-9]\d* durata=')
$end = @($lines -match '\[CAMMINATA\] FINE: tappe raggiunte')
if ($sample.Count -ne 1 -or $end.Count -ne 1 -or
    $lines -match 'Tracing Screenshot|Fatal error:|Unhandled Exception|Assertion failed:|LogWindows: Error:') {
    throw "Dati della camminata incompleti o contaminati da foto. Verificare $path"
}
$ram = @(Import-Csv -LiteralPath "$path.ram.csv")
if (!$ram.Count) { throw 'Campioni RAM mancanti' }
$max = ($ram | ForEach-Object { [int]$_.piccoMiB } | Measure-Object -Maximum).Maximum
$min = ($ram | ForEach-Object { [int]$_.liberiMiB } | Measure-Object -Minimum).Minimum
$sample
$end
$lines -match '\[GOLA_MOLO\]'
"Picco fisico $max MiB, minimo libero $min MiB"
$lines -match '\[CAMMINATA\].*(parziale|BLOCCATO|NON ARRIVO|Limite di tempo)'
"Avvisi di movimento $(@($lines -match 'GetSimulationTimeStep\(\).*Max iterations').Count)"
"Avvisi di mobilita $(@($lines -match 'has to be .?Movable|Mobility of .* has to be').Count)"
if (@($lines -match '\[GOLA_MOLO\] lati=2 centro=1').Count -ne 1) { throw 'Controllare la collisione al molo' }
if ($lines -match '\[ANOMALIA\].*sotto la mappa') { throw 'Caduta sotto la mappa' }
