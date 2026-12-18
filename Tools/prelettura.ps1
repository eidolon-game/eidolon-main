# (24 nov) legge di fila le librerie del motore prima dell avvio: caricate da Unreal a pezzi sparsi sul disco meccanico costano ~1 minuto a freddo
$f = (Join-Path (Split-Path $PSScriptRoot) "Saved\Precarica\dll.txt"); if (-not (Test-Path $f)) { exit }
$b = New-Object byte[] (4MB); $t = Get-Date; $n = 0
foreach ($p in Get-Content $f) { if ($p -notlike "D:\UE_5.9\*") { continue }; try { $s = New-Object IO.FileStream($p, 'Open', 'Read', 'ReadWrite,Delete', 4096, 'SequentialScan'); while (($k = $s.Read($b, 0, $b.Length)) -gt 0) { $n += $k }; $s.Close() } catch {} }
"{0:N0} MB in {1:N1} s" -f ($n / 1MB), ((Get-Date) - $t).TotalSeconds
