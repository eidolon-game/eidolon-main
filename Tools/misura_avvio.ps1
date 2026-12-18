# (24 nov) avvio cronometrato: tempo, RAM e fps. -Arg aggiunge opzioni, -Sec = secondi di gioco dopo l avvio
param([string]$Arg = "", [int]$Sec = 60, [string]$Log = "misura.log")
$cmd = 'gola.FpsMax 90,gola.Risoluzione 70,t.MaxFPS 90,r.VSync 0,sg.ShadowQuality 1,sg.EffectsQuality 2,sg.ViewDistanceQuality 1,sg.FoliageQuality 1,sg.GlobalIlluminationQuality 0,sg.ReflectionQuality 1,r.Lumen.Reflections.Allow 0'
$a = '"D:\LaGola\LaGola.uproject" /Game/LaGola/Maps/Gola -game -windowed -ResX=1600 -ResY=900 -nosplash -unattended -dx12 ' + $Arg + ' -log=' + $Log + ' -ExecCmds="' + $cmd + '"'
$lf = "D:\LaGola\Saved\Logs\$Log"; Remove-Item $lf -EA 0
$t = Get-Date; $p = Start-Process "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList $a -PassThru; $min = 99; $fin = $null
try { $p.PriorityClass = 'High' } catch {}
while (-not $p.HasExited -and ((Get-Date) - $t).TotalSeconds -lt 580) {
  Start-Sleep 3; $l = (Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB; if ($l -lt $min) { $min = $l }; if ($l -lt 0.35) { 'RAM finita'; break }
  if (-not $fin -and (Test-Path $lf) -and (Select-String $lf -Pattern 'Engine Initialization\)' -Quiet)) { $fin = Get-Date; $p.Refresh(); "avvio {0:N0} s, gioco {1:N1} GB (privata {2:N1})" -f ($fin - $t).TotalSeconds, ($p.WorkingSet64 / 1GB), ($p.PrivateMemorySize64 / 1GB) }
  if ($fin -and -not $mod) { $mod = 1; $p.Modules | % { $_.FileName } | ? { $_ -match "^D:" } | Sort-Object -Unique | Set-Content D:/LaGola/Saved/Precarica/dll.txt }
  if ($fin -and ((get-date) - $fin).totalseconds -gt $sec) { break } }
$p.Refresh(); "fine {0:N0} s, gioco {1:N1} GB (privata {2:N1}), libera minima {3:N1}" -f ((Get-Date) - $t).TotalSeconds, ($p.WorkingSet64 / 1GB), ($p.PrivateMemorySize64 / 1GB), $min
if (-not $p.HasExited) { Stop-Process -Id $p.Id -Force }
