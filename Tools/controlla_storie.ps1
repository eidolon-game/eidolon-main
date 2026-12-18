# Controllo automatico di Content_Raw\Dati\storie.txt (21 nov): trova gli errori di scrittura senza aprire il gioco.
# - dialoghi rivolti a chi non esiste (né personaggio con un nome né comparsa della storia)
# - scelte che portano a un nodo che non c'è
# - "fase N" verso fasi che non esistono
# - "comparsa X <luogo>" / "luogo X" / "parte X" su comparse non dichiarate
# - storie senza fase 1 (gli eventi hanno la fase 1 implicita)
# Uso: powershell -File Tools\controlla_storie.ps1
$file = "D:\LaGola\Content_Raw\Dati\storie.txt"
$npc = @('sela','ghorza','brannoc','ysolde','oste','orwen','maud','vedova_irma','padre_aldo','tam','dorn','nerys','hilde')
$righe = Get-Content $file -Encoding UTF8
$storie = @(); $cur = $null; $dial = $null; $n = 0; $errori = 0
function Nuova($id, $ev) { return [pscustomobject]@{ Id=$id; Evento=$ev; Fasi=@{}; Comparse=@{}; Dialoghi=@(); Azioni=@(); Riga=0 } }
foreach ($r in $righe) {
  $n++; $t = $r.Trim()
  if ($t -eq '' -or $t.StartsWith('#')) { continue }
  if ($t -match '^@(storia|evento)\s+([^|]+)') { $cur = Nuova $matches[2].Trim() ($matches[1] -eq 'evento'); $cur.Riga = $n; if ($cur.Evento) { $cur.Fasi['1'] = $true }; $storie += $cur; $dial = $null; continue }
  if ($t.StartsWith('@battute') -or $t.StartsWith('@sezione') -or $t.StartsWith('@intermezzo')) { $cur = $null; continue }
  if (-not $cur) { continue }
  if ($t -match '^comparsa\s+([a-z_0-9]+)\s*\|') { $cur.Comparse[$matches[1]] = $true; continue }
  if ($t -match '^@fase\s+(\d+)') { $cur.Fasi[$matches[1]] = $true; $dial = $null; continue }
  if ($t -match '^dialogo\s+([a-z_0-9]+)') { $dial = [pscustomobject]@{ Chi=$matches[1]; Nodi=@{}; Scelte=@(); Riga=$n }; $cur.Dialoghi += $dial; continue }
  if ($dial -and $t -match '^(\d+)\.\s') { $dial.Nodi[$matches[1]] = $true; continue }
  if ($dial -and $t -match '^-\s.*->\s*(\S+)') { $dial.Scelte += [pscustomobject]@{ Dest=$matches[1]; Riga=$n } }
  if ($t -match '\{(.*)\}') { $cur.Azioni += [pscustomobject]@{ Testo=([regex]::Replace($matches[1], '"[^"]*"', '')); Riga=$n } }   # il testo tra virgolette (messaggi, voci) non contiene azioni
}
foreach ($s in $storie) {
  if (-not $s.Fasi['1']) { Write-Output "[$($s.Id)] riga $($s.Riga): manca la fase 1"; $errori++ }
  foreach ($d in $s.Dialoghi) {
    if (($npc -notcontains $d.Chi) -and (-not $s.Comparse[$d.Chi])) { Write-Output "[$($s.Id)] riga $($d.Riga): dialogo con '$($d.Chi)' che non è né un personaggio né una comparsa"; $errori++ }
    foreach ($c in $d.Scelte) { if ($c.Dest -match '^\d+$' -and -not $d.Nodi[$c.Dest]) { Write-Output "[$($s.Id)] riga $($c.Riga): la scelta porta al nodo $($c.Dest) che non c'è"; $errori++ } }
  }
  foreach ($a in $s.Azioni) {
    foreach ($m in [regex]::Matches($a.Testo, '(?:^|\s)fase\s+(\d+)')) { if (-not $s.Fasi[$m.Groups[1].Value]) { Write-Output "[$($s.Id)] riga $($a.Riga): 'fase $($m.Groups[1].Value)' non esiste"; $errori++ } }
    foreach ($m in [regex]::Matches($a.Testo, '(?:^|\s)(comparsa|luogo|parte|muore)\s+([a-z_0-9]+)')) { $id = $m.Groups[2].Value; if (($npc -notcontains $id) -and (-not $s.Comparse[$id])) { Write-Output "[$($s.Id)] riga $($a.Riga): '$($m.Groups[1].Value) $id' su chi non esiste"; $errori++ } }
  }
}
Write-Output ("{0} storie ed eventi controllati, {1} errori" -f $storie.Count, $errori)
