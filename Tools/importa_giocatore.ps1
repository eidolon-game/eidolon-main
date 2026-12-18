param([string]$Originali='D:\LaGola\Content_Raw')
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$env:GOLA_ORIGINALI = (Resolve-Path $Originali).Path
$env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
if (Get-Process UnrealEditor,UnrealEditor-Cmd -EA SilentlyContinue) { throw 'Unreal aperto' }
if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3400000) { throw 'Memoria insufficiente' }
$nome = "rig_$(Get-Date -Format yyyyMMdd_HHmmss)"
$cmd = 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $cmd "$root\LaGola.uproject" -run=pythonscript "-script=$root\Eidolon\Strumenti\importa_giocatore.py" -nullrhi -NoShaderCompile -NoPythonPipInstall -NoLiveCoding -nop4 -unattended -nosplash -nopause -nosound -AssetGatherAll=false -stdout "-log=$nome.log" > "$root\Saved\$nome.txt" 2>&1
$rc = $LASTEXITCODE
$log = "$root\Saved\Logs\$nome.log"
Select-String -Path $log -Pattern 'GOLA_RIG|LogPython: Error' | Select-Object -Last 12 | ForEach-Object Line
if (!(Select-String -Path $log -Pattern 'GOLA_RIG.*FINE corpo' -Quiet)) { throw "Import incompleto, verificare $log" }
exit $rc
