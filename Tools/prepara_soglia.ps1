# Genera il filtro originale di Soglia solo se manca nella copia locale.
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$target = Join-Path $root 'Content\LaGola\PP\M_PP_Soglia.uasset'
if (Test-Path -LiteralPath $target) { "Filtro gia presente in $target"; return }
if (!(Test-Path -LiteralPath "$root\Binaries\Win64\UnrealEditor-LaGola.dll")) { throw 'Compilare prima LaGolaEditor' }
if (Get-Process UnrealEditor, UnrealEditor-Cmd -ErrorAction SilentlyContinue) { throw 'Editor attivo' }
$null = New-Item -ItemType Directory -Force -Path "$root\Saved\Logs"
$env:TMP = $env:TEMP = (New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
$spenti=(((Get-Content "$PSScriptRoot\plugin_spenti.txt" -First 1) -split ',')| Where-Object {$_ -notin 'PythonScriptPlugin','EditorScriptingUtilities'}) -join ','
$script="$root\Content\Python\gola_pp_soglia.py"

if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3100000){throw 'RAM'}
$log="$root\Saved\Logs\filtro_soglia_$(Get-Date -Format yyyyMMdd_HHmmss_fff).log"
$flags=@(('"{0}\LaGola.uproject"' -f $root),'-run=pythonscript',('-script="{0}"' -f $script),
    '-AllowCommandletRendering','-dx12','-RenderOffscreen','-forceDisableDebugViewModes','-ini:Engine:[SystemSettings]:r.Streaming.PoolSize=300','-CoreLimit=3','-AsyncTextureCompilationMaxConcurrency=1','-NoPythonPipInstall','-NoLiveCoding','-nop4','-unattended','-nosplash','-nopause',
    '-nosound','-AssetGatherAll=false',"-DisablePlugins=$spenti",('-abslog="{0}"' -f $log))
$p=Start-Process -FilePath 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru
"PID $($p.Id) $log"
$p.PriorityClass='BelowNormal'
while(!$p.WaitForExit(5000)){if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1350000){if(!$p.HasExited){$p.Kill()};throw 'RAM insufficiente'}}
Select-String -Path $log -Pattern 'LogPython: Error|PPSOGLIA|Success - 0 error'|Select-Object -Last 9|ForEach-Object Line
if($p.ExitCode -ne 0 -or !(Select-String -Path $log -Pattern 'PPSOGLIA creato' -Quiet) -or !(Select-String -Path $log -Pattern 'Success - 0 error' -Quiet)){throw 'Controllare i materiali'}
if (!(Test-Path -LiteralPath $target)) { throw 'Filtro non salvato' }
