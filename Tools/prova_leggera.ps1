# Avvia una prova di La Gola "leggera": priorita bassa, finestra piccola, qualita minima,
# texture limitate; la chiude se la RAM libera scende sotto la soglia.
param([string]$Modo = "-camminata", [int]$Timeout = 900, [double]$SogliaGB = 1.3, [string]$Log = "camminata_run.log", [string]$Qualita = "minima", [string]$RHI = "-d3d11", [string]$Extra = "", [string]$Cmds = "", [ValidateRange(1,20)][int]$FotoModello, [switch]$MemoriaRidotta)
if ($Qualita -eq "gioco" -and $RHI -eq "-d3d11") { $RHI = "-dx12"; $Cmds = ",sg.GlobalIlluminationQuality 1,sg.ReflectionQuality 1,r.Lumen.Reflections.Allow 0" + $Cmds }   # (14 nov) la qualita di gioco e quella di GIOCA.bat: DX12 + Lumen Lite
if ($MemoriaRidotta -and $Extra -notmatch '(?i)(^|\s)-GolaLeggera(\s|$)') { throw 'MemoriaRidotta richiede -GolaLeggera' }
$root = Split-Path $PSScriptRoot
if (Get-Process UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue) { throw "Unreal aperto" }
$exe = "D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
# Ispezione dei materiali senza luci di scena. Non modifica l'illuminazione in partita.
if ($FotoModello) {
  $Modo = '-foto'
  $spenti = Get-Content "$root\Tools\plugin_spenti.txt" -First 1
  $Extra = "-AssetGatherAll=false -DisablePlugins=$spenti -RenderOffscreen -novideo -fotozonapiano=$FotoModello -fotozona=EID,0,1000 -fotocmd=showflag.lighting_0 $Extra"
  $Log = "modello_$FotoModello.log"
  $foto = Join-Path $root 'Saved\Foto'
  $backup = Join-Path $foto ("storico\{0:yyyyMMdd_HHmmss_fff}" -f (Get-Date))
  foreach ($n in 1..3) {
    $old = Join-Path $foto "zona_$n.png"
    if (Test-Path $old) {
      New-Item -ItemType Directory -Force -Path $backup | Out-Null
      Copy-Item -LiteralPath $old -Destination $backup -ErrorAction Stop
    }
  }
  $inizio = Get-Date
}
$a = '"' + $root + '\LaGola.uproject" /Game/LaGola/Maps/Gola -game -windowed ' + $(if ($Qualita -eq 'gioco') { '-ResX=1600 -ResY=900 ' } else { '-ResX=960 -ResY=540 ' }) + $Modo +
     ' -nosplash -nosound -unattended ' + $RHI + ' ' + $Extra + ' -log=' + $Log + $(if ($Qualita -eq 'gioco') { ' -ExecCmds="scalability 2,r.Streaming.PoolSize 900' + $Cmds + '"' } else { ' -ExecCmds="scalability 0,r.Streaming.PoolSize 300,r.SkeletalMeshLODBias 1,t.MaxFPS 30"' })
if ($Extra -match '(?i)(^|\s)-GolaLeggera(\s|$)') {
    . "$PSScriptRoot\profilo_ram.ps1"
    $a = $a -replace '(?i)-ExecCmds="[^"]*"',''
    $parametri = (Get-GolaArgomentiRidotti -MemoriaRidotta:$MemoriaRidotta) -join ' '
    $comandi = Get-GolaComandiRidotti -MemoriaRidotta:$MemoriaRidotta
    $a += ' ' + $parametri + ' -ExecCmds="' + $comandi + '"'
}
if (-not (Test-Path "$root\Content\LaGola\Maps\Gola.umap")) { throw "Mappa Gola assente" }
$opzioni = @{}
if ($Extra -match '(?i)-RenderOffscreen') { $opzioni.WindowStyle = 'Hidden' }
$env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
$avvioProva = Get-Date
$p = Start-Process -FilePath $exe -ArgumentList $a -PassThru @opzioni -ErrorAction Stop
Start-Sleep 3
try { $p.PriorityClass = 'BelowNormal' } catch {}
$t0 = Get-Date; $minimo = 99
$stat = Join-Path $root "Saved\Logs\$Log.ram.csv"
$null=New-Item -ItemType Directory -Force -Path "$root\Saved\Logs"
'secondi,processoMiB,piccoMiB,privatiMiB,liberiMiB' | Set-Content -LiteralPath $stat -Encoding Ascii
while (-not $p.HasExited) {
  if ($p.WaitForExit(3000)) { break }
  $p.Refresh()
  if ($p.HasExited) { break }
  $lib = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB
  if ($p.HasExited) { break }
  $sample = @([int]((Get-Date)-$t0).TotalSeconds,[int]($p.WorkingSet64/1MB),[int]($p.PeakWorkingSet64/1MB),[int]($p.PrivateMemorySize64/1MB),[int]($lib*1024))
  ($sample -join ',') | Add-Content -LiteralPath $stat -Encoding Ascii
  if ($lib -lt $minimo) { $minimo = $lib }
  if ($lib -lt $SogliaGB) { "RAM BASSA ({0:N1} GB): chiuso" -f $lib; Stop-Process -Id $p.Id -Force; exit 1 }
  if (((Get-Date) - $t0).TotalSeconds -gt $Timeout) { "TIMEOUT: chiuso"; Stop-Process -Id $p.Id -Force; exit 1 }
}
"Fine. RAM libera minima durante la prova: {0:N1} GB, durata {1:N0} s" -f $minimo, ((Get-Date) - $t0).TotalSeconds
if ($FotoModello) {
  foreach ($n in 1..3) {
    $shot = Get-Item (Join-Path $foto "zona_$n.png") -ErrorAction Stop
    if ($shot.LastWriteTime -lt $inizio -or !$shot.Length) { throw "Scatto $n mancante" }
  }
  $registro = Join-Path $root "Saved\Logs\$Log"
  if (!(Select-String -LiteralPath $registro -SimpleMatch '[FOTO] FINE' -Quiet)) { throw "Prova incompleta" }
  $atteso = if ($FotoModello -le 10) { 'QuarryTimberSet' } else { 'riftroot_tangle' }
  if (!(Select-String -LiteralPath $registro -Pattern "\[ZONA\].* / SM_$atteso " -Quiet)) { throw "Modello $atteso non rilevato dai raggi" }
}
if ($Modo -eq '-provaatelier' -and $p.ExitCode -eq 0) {
  # Una chiusura regolare non basta se Unreal ha usato il materiale di riserva.
  $registro = Get-Item -LiteralPath (Join-Path $root "Saved\Logs\$Log") -ErrorAction Stop
  if ($registro.LastWriteTime -lt $avvioProva) { throw 'Registro del Portatore precedente alla prova' }
  $verifiche = @(
    '\[PROVA_ATELIER\] PASS profili=30 errori=0\b',
    '\[PROVA_ATELIER\] arrivo=Soglia piano=0 OK\b',
    '\[PROVA_ATELIER\] arrivo=Cripte piano=1 OK\b',
    '\[ARREDO\] piano=1 bioma=1 richieste=([1-9]\d*) istanze=\1 mancanti=0\b'
  )
  $righe = Select-String -LiteralPath $registro.FullName -Pattern '\[PROVA_ATELIER\]|\[ARREDO\]|Sale_nero/|Failed to compile Material' -ErrorAction Stop | ForEach-Object Line
  foreach ($condizione in $verifiche) {
    if (!($righe -match $condizione)) { throw "Controllo Portatore mancante o fallito in $Log ($condizione)" }
  }
  if ($righe -match 'Sale_nero/.*(missing usage flag|Default Material will be used)|Failed to compile Material.*(Sale_nero|Protagonista)') {
    throw "Controllare i materiali del Portatore e delle stele in $Log"
  }
  foreach ($indice in '00','05','10','15','20','25','27','30','31') {
    $immagine = Get-Item -LiteralPath (Join-Path $root "Saved\Foto\atelier_$indice.png") -ErrorAction Stop
    if ($immagine.LastWriteTime -lt $avvioProva -or !$immagine.Length) { throw "Scatto $indice mancante o precedente" }
  }
  'Portatore verificato. 30 profili, Soglia, piano 1 e 9 scatti nuovi.'
}
exit $p.ExitCode
