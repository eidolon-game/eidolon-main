# Analisi automatica dei fotogrammi delle prove (10 fps): trova i tratti sospetti da guardare a piena velocita.
#  - UNIFORME: quasi tutto lo schermo di un colore (camera dentro un muro/mostro, schermo nero/bianco)
#  - NERO: immagine buia
#  - FERMO: immagine identica per più di 3 secondi (gioco bloccato, personaggio incastrato, caricamento infinito)
# Uso: Tools\analizza_video.ps1 -Cartella D:\LaGola\Saved\Video\collaudo
param([string]$Cartella = "D:\LaGola\Saved\Video\collaudo", [string]$Uscita = "D:\LaGola\Saved\Video\analisi.txt")
Add-Type -AssemblyName System.Drawing
$foto = @(Get-ChildItem $Cartella -Filter "*.png" | Sort-Object Name)
$righe = New-Object System.Collections.Generic.List[string]; $prev = $null; $fermoDa = -1; $segnalati = @{}
$piccola = New-Object System.Drawing.Bitmap 32, 18; $g = [System.Drawing.Graphics]::FromImage($piccola)
for ($i = 0; $i -lt $foto.Count; $i++) {
  try { $im = [System.Drawing.Image]::FromFile($foto[$i].FullName); $g.DrawImage($im, 0, 0, 32, 18); $im.Dispose() } catch { continue }
  $v = New-Object double[] 576; $s = 0.0
  for ($y = 0; $y -lt 18; $y++) { for ($x = 0; $x -lt 32; $x++) { $c = $piccola.GetPixel($x, $y); $l = 0.3 * $c.R + 0.59 * $c.G + 0.11 * $c.B; $v[$y * 32 + $x] = $l; $s += $l } }
  $m = $s / 576; $q = 0.0; foreach ($l in $v) { $q += ($l - $m) * ($l - $m) }; $dev = [Math]::Sqrt($q / 576)
  $n = $foto[$i].BaseName
  if ($m -lt 10) { $righe.Add("NERO      $n  (luce media $([int]$m))") }
  elseif ($dev -lt 14) { $righe.Add("UNIFORME  $n  (luce $([int]$m), contrasto $([int]$dev))") }
  if ($prev) { $d = 0.0; for ($k = 0; $k -lt 576; $k++) { $d += [Math]::Abs($v[$k] - $prev[$k]) }; $d /= 576
    if ($d -lt 0.8) { if ($fermoDa -lt 0) { $fermoDa = $i - 1 } } else { if ($fermoDa -ge 0 -and ($i - $fermoDa) -gt 30) { $righe.Add("FERMO     $($foto[$fermoDa].BaseName) -> $n  ($([Math]::Round(($i - $fermoDa) / 10.0, 1)) s)") }; $fermoDa = -1 } }
  $prev = $v
}
if ($fermoDa -ge 0 -and ($foto.Count - $fermoDa) -gt 30) { $righe.Add("FERMO     $($foto[$fermoDa].BaseName) -> fine  ($([Math]::Round(($foto.Count - $fermoDa) / 10.0, 1)) s)") }
$g.Dispose(); $piccola.Dispose()
$righe.Insert(0, "ANALISI di $($foto.Count) fotogrammi ($([Math]::Round($foto.Count / 600.0, 1)) min) - $(Get-Date)")
$righe | Set-Content -Path $Uscita -Encoding utf8
"$($foto.Count) fotogrammi, $($righe.Count - 1) segnalazioni -> $Uscita"
