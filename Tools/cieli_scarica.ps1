# Cieli degli strati (15 nov): scarica i cieli fotografici Poly Haven (CC0, versione JPG già tonemappata) e li riduce a 8192x4096.
# Uscita: D:\Fab_Download\PolyHaven\cieli\<id>.jpg  (poi Content\Python\gola_cieli.py li importa in /Game/LaGola/Cieli)
Add-Type -AssemblyName System.Drawing
$out = "D:\Fab_Download\PolyHaven\cieli"; New-Item -ItemType Directory -Force $out | Out-Null
$ids = "kloofendal_misty_morning_puresky","qwantani_late_afternoon_puresky","kloofendal_overcast_puresky","qwantani_night_puresky","kloppenheim_02_puresky",
       "wasteland_clouds_puresky","qwantani_moonrise_puresky","the_sky_is_on_fire","industrial_sunset_02_puresky","qwantani_dusk_2_puresky"
foreach ($id in $ids) {
  $dst = Join-Path $out "$id.jpg"; if (Test-Path $dst) { "gia' presente $id"; continue }
  $tmp = Join-Path $out "_orig_$id.jpg"
  try { Invoke-WebRequest "https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/$id.jpg" -OutFile $tmp -UserAgent "GolaClient" -UseBasicParsing } catch { "ERRORE download $id"; continue }
  $img = [System.Drawing.Image]::FromFile($tmp); $w = [Math]::Min(8192, $img.Width); $h = [int]($w / 2)
  $bmp = New-Object System.Drawing.Bitmap $w, $h; $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic; $g.DrawImage($img, 0, 0, $w, $h)
  $enc = [System.Drawing.Imaging.ImageCodecInfo]::GetImageEncoders() | ? { $_.MimeType -eq "image/jpeg" }; $ep = New-Object System.Drawing.Imaging.EncoderParameters 1
  $ep.Param[0] = New-Object System.Drawing.Imaging.EncoderParameter ([System.Drawing.Imaging.Encoder]::Quality), 92L
  $bmp.Save($dst, $enc, $ep); $g.Dispose(); $bmp.Dispose(); $img.Dispose(); Remove-Item $tmp
  "ok $id ${w}x$h"
}
