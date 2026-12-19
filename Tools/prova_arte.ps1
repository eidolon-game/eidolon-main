# Prova di integrazione. Usa lo slot LaGola_collaudo e non porta la finestra in primo piano.
param([int]$Timeout = 1100, [switch]$Ridotta)
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$stamp = Get-Date -Format yyyyMMdd_HHmmss_fff
$foto = Join-Path $root 'Saved\Foto'
$precedenti = Get-ChildItem -LiteralPath $foto -Filter 'arte_*.png' -ErrorAction SilentlyContinue
if ($precedenti) {
    $backup = New-Item -ItemType Directory -Force -Path "$foto\storico\$stamp"
    $precedenti | Copy-Item -Destination $backup.FullName
}
$slot = Join-Path $root 'Saved\SaveGames\LaGola_0.sav'
if (Test-Path $slot) { $prima = (Get-FileHash $slot).Hash }
$spenti = Get-Content "$PSScriptRoot\plugin_spenti.txt" -First 1
$nome = "prova_arte_$stamp.log"
$extra = "-AssetGatherAll=false -DisablePlugins=$spenti -RenderOffscreen -DisablePython -ini:Engine:[SystemSettings]:r.Streaming.PoolSize=300 -AsyncTextureCompilationMaxConcurrency=1 -AsyncStaticMeshCompilationMaxConcurrency=1 -AsyncSkinnedAssetCompilationMaxConcurrency=1 -CoreLimit=3 -novideo -fotoarte -verificapiano"
if($Ridotta){$extra='-RenderOffscreen -novideo -fotoarte -verificapiano -GolaLeggera'}
$inizio = Get-Date
& "$PSScriptRoot\prova_leggera.ps1" -Modo '-foto' -RHI '-dx12' -Extra $extra -Log $nome -Timeout $Timeout -SogliaGB 1.5
if ($LASTEXITCODE -ne 0) { throw "Gioco interrotto, vedere $nome" }
if ($prima -and $prima -ne (Get-FileHash $slot).Hash) { throw 'Salvataggio principale cambiato' }
$righe = Get-Content "$root\Saved\Logs\$nome"
foreach ($pattern in @('\[ESTERNI\] guild = S05_S05_Gilda', '\[ARTE\] piano 1, SM_B01_01_A e SM_B01_04_A',
  '\[PERCORSO_GOLA\] piano=1 passi=[1-9]', '\[ARTE\] angolo coperchio -98[.,]0', '\[MIMIC\] rig e morso caricati',
  '\[FOTO\] FINE arte')) {
    $r = $righe -match $pattern
    if (!$r) { throw "Manca $pattern in $nome" }
    $r | Select-Object -Last 1
}
$posa = $righe -match '\[ARTE\] scheletro_cm=' | Select-Object -Last 1
if (!$posa -or $posa -notmatch 'scheletro_cm=.*?Z=([0-9.,]+) .*mesh_nascosta=0 rendering=1') { throw "Corpo fuori scena in $nome" }
$altezza = [double]::Parse($Matches[1].Replace(',', '.'), [Globalization.CultureInfo]::InvariantCulture)
if ($altezza -lt 40 -or $altezza -gt 400) { throw "Scheletro fuori scala ($altezza cm) in $nome" }
$posa
foreach ($n in 1..6) {
    $f = Get-Item "$foto\arte_0$n.png"
    if ($f.LastWriteTime -lt $inizio -or !$f.Length) { throw "Foto $n mancante" }
}
if ($righe -match 'Fatal error:|Unhandled Exception|Assertion failed:') { throw "Errore durante la prova in $nome" }
"Prova completata, sei foto in $foto. Registro $nome"
