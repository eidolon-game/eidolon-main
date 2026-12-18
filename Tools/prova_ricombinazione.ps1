# Due partite indipendenti con salvataggio di collaudo.
param([ValidateRange(1,21)][int]$Piano=1, [ValidateRange(20,1200)][int]$Secondi=60)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$stamp = Get-Date -Format yyyyMMdd_HHmmss_fff
$spenti = Get-Content "$PSScriptRoot\plugin_spenti.txt" -First 1
$precedente = $null
foreach ($giro in 1,2) {
    $nome = "ingresso_" + $Piano + "_" + $stamp + "_" + $giro
    $extra = "-AssetGatherAll=false -DisablePlugins=$spenti -RenderOffscreen -novideo -verificapiano -partitainizio=$Piano -partitapiani=$Piano -partitasec=$Secondi"
    $inizio = Get-Date
    & "$PSScriptRoot\prova_leggera.ps1" -Modo '-partita' -RHI '-dx12' -Extra $extra -Log "$nome.log" -Timeout ($Secondi + 900) -SogliaGB 1.6
    if ($LASTEXITCODE -ne 0) { throw "Partita interrotta al giro $giro" }
    $righe = Get-Content "$root\Saved\Logs\$nome.log"
    if ($righe -match 'Failed to find /Game/LaGola/(Input/|M_Gola\.)|Fatal error:') { throw 'Input, materiale o esecuzione non validi' }
    $sezione = $righe | Where-Object { $_ -match "\[SEZIONI\] piano $($Piano): \d+ sezioni," } | Select-Object -First 1
    $passi = $righe | Where-Object { $_ -match "\[PERCORSO_GOLA\] piano=$Piano passi=[1-9]\d* " } | Select-Object -First 1
    if (!$sezione -or !$passi) { throw "Sezioni o percorso mancanti in $nome" }
    $pianta = $sezione -replace '^.*strettoie scavate: ', ''
    if ($pianta -eq $precedente) { throw "Ripetizione della stessa pianta al piano $Piano" }
    $precedente = $pianta
    $report = "$root\Saved\partita.txt"
    if ((Get-Item $report).LastWriteTime -lt $inizio -or !(Select-String -LiteralPath $report -SimpleMatch 'FINE: piano raggiunto' -Quiet)) { throw 'Partita incompleta' }
    Copy-Item $report "$root\Saved\Logs\$nome.txt"
    $sezione
    $passi
    Get-Content $report -Tail 1
}
