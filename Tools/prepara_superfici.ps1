# Il parametro Originali punta a Content_Raw. Di base verifica senza scrivere pacchetti.
param([Parameter(Mandatory)][string]$Originali, [Parameter(Mandatory)][string]$Indice,
      [switch]$Importa)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$env:TMP=$env:TEMP=(New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
$null=New-Item -ItemType Directory -Force -Path "$root\Saved\Logs"
$env:GOLA_ORIGINALI=(Resolve-Path -LiteralPath $Originali).Path
$env:GOLA_INDICE_ORIGINALI=(Resolve-Path -LiteralPath $Indice).Path
$change=if($Importa){'1'}else{'0'}
if (Get-Process UnrealEditor, UnrealEditor-Cmd -ErrorAction SilentlyContinue){throw 'Editor attivo'}
$script="$root\Content\Python\gola_unione_superfici.py"
if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3100000){throw 'RAM'}
$env:GOLA_IMPORTA_SUPERFICI=$change
$log="$root\Saved\Logs\superfici_$($change)_$(Get-Date -Format yyyyMMdd_HHmmss_fff).log"
$flags=@(('"{0}\LaGola.uproject"' -f $root),'-run=pythonscript',('-script="{0}"' -f $script),
    '-AllowCommandletRendering','-dx12','-RenderOffscreen','-forceDisableDebugViewModes','-ini:Engine:[SystemSettings]:r.Streaming.PoolSize=192','-CoreLimit=3','-AsyncStaticMeshCompilationMaxConcurrency=1','-AsyncTextureCompilationMaxConcurrency=1','-NoPythonPipInstall','-NoLiveCoding','-nop4','-unattended','-nosplash','-nopause',
    '-nosound','-AssetGatherAll=false',('-abslog="{0}"' -f $log))
$flags += @('-NoEnginePlugins','-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities,Cascade,HairStrands,EnhancedInput,ProceduralMeshComponent,InterchangeAssets,Interchange,Niagara,ChaosSolverPlugin,ChaosCloth,AnimationData,ACLPlugin,InterchangeEditor')
$p=Start-Process -FilePath 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru
"PID $($p.Id) $log"
$p.PriorityClass='BelowNormal'
while(!$p.WaitForExit(5000)){if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1350000){if(!$p.HasExited){$p.Kill()};throw 'RAM insufficiente'}}
$lines = @(Select-String -LiteralPath $log -Pattern 'LogPython: Error|LogPython: Warning: \[SUPERFICI\] PASS|LogInit: Display: Success - 0 error' | ForEach-Object Line)
$lines -match 'LogPython: Error|LogPython: Warning: \[SUPERFICI\] PASS|Success - 0 error' | Select-Object -Last 10
if($p.ExitCode -ne 0 -or !($lines -match 'Success - 0 error')){throw "Controllare $log"}

$pattern='\[SUPERFICI\] PASS 54 texture e 4 master, salvate '
if(!$Importa){$pattern+='0 texture$'}
if(!($lines -match $pattern)){throw "Verificare il lotto $log"}
