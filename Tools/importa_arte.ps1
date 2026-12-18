param([string]$Arte="D:\EidolonBuild\Soglia_3D",
      [ValidateSet('Oggetti','Esterni','Interni','Vivi','Kit','Natura','Monumenti','Diario')][string[]]$Gruppi=@('Oggetti','Esterni','Interni','Vivi','Kit','Natura','Monumenti','Diario'))
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$env:GOLA_ARTE=(Resolve-Path $Arte).Path
$env:GOLA_GRUPPI=$Gruppi -join ','
$env:TEMP=$env:TMP=(New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
if(Get-Process UnrealEditor,UnrealEditor-Cmd -EA SilentlyContinue){throw 'Unreal aperto'}
if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3600000){throw 'Memoria insufficiente'}
$nome="arte_$(Get-Date -Format yyyyMMdd_HHmmss)"
$cmd='D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $cmd "$root\LaGola.uproject" -run=pythonscript "-script=$root\Eidolon\Strumenti\importa_arte.py" -nullrhi -NoShaderCompile -NoPythonPipInstall -NoLiveCoding -nop4 -unattended -nosplash -nopause -nosound -AssetGatherAll=false -stdout "-log=$nome.log" > "$root\Saved\$nome.txt" 2>&1
$rc=$LASTEXITCODE
$log="$root\Saved\Logs\$nome.log"
Select-String $log -Pattern 'GOLA_ARTE.*FINE|LogPython: Error' | Select-Object -Last 8 | ForEach-Object Line
if(!(Select-String $log -Pattern 'GOLA_ARTE.*FINE [1-9]\d* modelli, 0 errori' -Quiet)){throw "Import incompleto, verificare $log"}
if(Select-String -Path $log -Pattern 'LogInterchangeEngine: Error|LogPython: Error|Fatal error:' -Quiet){throw "Errori Unreal in $log"}
exit $rc
