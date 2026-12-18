# Fogli di miniature dei fotogrammi delle prove: 20 per foglio (5x4), col nome sotto. Così si guarda TUTTA la prova spendendo poco.
# Uso: Tools\foglio_foto.ps1 -Cartella D:\LaGola\Saved\Video\collaudo -Passo 10            (1 fotogramma ogni 10 = 1 al secondo col video a 10 fps)
#      Tools\foglio_foto.ps1 -Da 1200 -A 1260 -Passo 1                                       (un tratto a 10 fps)
param([string]$Cartella = "D:\LaGola\Saved\Video\collaudo", [string]$Filtro = "*.png", [string]$Uscita = "D:\LaGola\Saved\Video\fogli",
      [int]$Passo = 10, [int]$Da = 0, [int]$A = 999999, [int]$Col = 5, [int]$Rig = 4, [int]$W = 384)
Add-Type -AssemblyName System.Drawing
New-Item -ItemType Directory -Force $Uscita | Out-Null
Get-ChildItem $Uscita -Filter "foglio_*.png" -ErrorAction SilentlyContinue | Remove-Item -Force
$tutte = @(Get-ChildItem $Cartella -Filter $Filtro | Sort-Object Name)
$foto = @(); for ($j = [Math]::Max(0, $Da); $j -lt [Math]::Min($tutte.Count, $A + 1); $j += $Passo) { $foto += $tutte[$j] }
$per = $Col * $Rig; $H = [int]($W * 9 / 16); $n = 0
for ($i = 0; $i -lt $foto.Count; $i += $per) {
  $bmp = New-Object System.Drawing.Bitmap ($Col * $W), ($Rig * ($H + 18))
  $g = [System.Drawing.Graphics]::FromImage($bmp); $g.Clear([System.Drawing.Color]::Black)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBilinear
  $font = New-Object System.Drawing.Font "Arial", 10
  for ($k = 0; $k -lt $per -and ($i + $k) -lt $foto.Count; $k++) {
    $f = $foto[$i + $k]; $x = ($k % $Col) * $W; $y = [math]::Floor($k / $Col) * ($H + 18)
    try { $im = [System.Drawing.Image]::FromFile($f.FullName); $g.DrawImage($im, $x, $y, $W, $H); $im.Dispose() } catch {}
    $g.DrawString($f.BaseName, $font, [System.Drawing.Brushes]::Yellow, $x + 4, $y + $H + 1)
  }
  $out = Join-Path $Uscita ("foglio_{0:D3}.png" -f $n); $bmp.Save($out, [System.Drawing.Imaging.ImageFormat]::Png); $g.Dispose(); $bmp.Dispose(); $n++
}
"$($tutte.Count) fotogrammi, $($foto.Count) nei fogli, $n fogli in $Uscita"
