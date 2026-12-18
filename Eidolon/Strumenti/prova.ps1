# Compila ed esegue (senza Unreal, senza finestre) la prova dei piani e le prove delle regole di Simone.
$radice = Split-Path (Split-Path $PSScriptRoot)
$vcvars = Get-ChildItem 'D:\Program Files\Microsoft Visual Studio\*\*\VC\Auxiliary\Build\vcvars64.bat','C:\Program Files\Microsoft Visual Studio\*\*\VC\Auxiliary\Build\vcvars64.bat' -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $vcvars) { Write-Output 'Compilatore Microsoft non trovato'; exit 2 }
$out = Join-Path $radice 'Saved\prove_unione'; New-Item -ItemType Directory -Force $out | Out-Null
$riga = @("@echo off", "call `"$($vcvars.FullName)`" >nul", "cd /d `"$out`"")
$prove = @(Get-Item "$radice\Eidolon\Prove\*.cpp") + @(Get-Item "$radice\Eidolon\tests\*.cpp")
foreach ($p in $prove) { $riga += "cl /nologo /std:c++20 /EHsc /W4 /we4456 /we4457 /we4458 /we4459 /utf-8 /O2 `"$($p.FullName)`" /Fe:$($p.BaseName).exe /Fo:$($p.BaseName).obj > $($p.BaseName).log 2>&1" }
Remove-Item "$out\*.exe" -ErrorAction SilentlyContinue
Set-Content "$out\compila.bat" $riga -Encoding Default
cmd /c "$out\compila.bat" | Out-Null
Set-Location $radice; $ko = 0
foreach ($p in $prove) { $e = "$out\$($p.BaseName).exe"
  if (-not (Test-Path $e)) { Write-Output "KO compila  $($p.BaseName)"; Get-Content "$out\$($p.BaseName).log" | Select-String 'error' | Select-Object -First 4; $ko++; continue }
  $a = @(); if ($p.BaseName -eq 'prova_piani') { $a = @("$radice\Eidolon\piani_autore.txt", "$out\piani_posati.txt") }
  $r = & $e @a; if ($LASTEXITCODE) { Write-Output "KO $($p.BaseName): $r"; $ko++ } else { Write-Output "ok $($p.BaseName)"; if ($a) { $r } } }
Write-Output "prove $($prove.Count), fallite $ko"; exit $ko
