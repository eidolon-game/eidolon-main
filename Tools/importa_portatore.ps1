param([Parameter(Mandatory)][string]$Originali,
    [string]$Blender='D:\SteamLibrary\steamapps\common\Blender\blender.exe',
    [switch]$Preparato, [switch]$Ricollega)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$env:TMP=$env:TEMP=(New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
$null=New-Item -ItemType Directory -Force -Path "$root\Saved\Logs"
$env:GOLA_ATELIER=(Resolve-Path -LiteralPath $Originali).Path
if (Get-Process UnrealEditor, UnrealEditor-Cmd -ErrorAction SilentlyContinue){throw 'Editor attivo'}
$env:GOLA_PORTATORE_RIPARA=if($Ricollega){'1'}else{'0'}
if (!$Preparato -and !$Ricollega) {
    & $Blender -b -t 2 -noaudio --factory-startup --python-exit-code 1 --python "$root\Tools\Blender\portatore.py" -- $env:GOLA_ATELIER "$root\Saved\Portatore"
    if ($LASTEXITCODE){throw 'Conversione accessori'}
}
$script="$root\Content\Python\gola_portatore.py"
if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3100000){throw 'RAM'}
$log="$root\Saved\Logs\portatore_$(Get-Date -Format yyyyMMdd_HHmmss_fff).log"
$flags=@(('"{0}\LaGola.uproject"' -f $root),'-run=pythonscript',('-script="{0}"' -f $script),
    '-ini:Engine:[ConsoleVariables]:Interchange.FeatureFlags.Import.FBX=False','-ExecCmds="Interchange.FeatureFlags.Import.FBX 0"',
    '-AllowCommandletRendering','-dx12','-RenderOffscreen','-forceDisableDebugViewModes','-ini:Engine:[SystemSettings]:r.Streaming.PoolSize=192','-CoreLimit=3','-AsyncStaticMeshCompilationMaxConcurrency=1','-AsyncTextureCompilationMaxConcurrency=1','-NoPythonPipInstall','-NoLiveCoding','-nop4','-unattended','-nosplash','-nopause',
    '-nosound','-AssetGatherAll=false',('-abslog="{0}"' -f $log))
$flags += @('-NoEnginePlugins','-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities,Cascade,HairStrands,EnhancedInput,ProceduralMeshComponent,InterchangeAssets,Interchange,Niagara,ChaosSolverPlugin,ChaosCloth,AnimationData,ACLPlugin,InterchangeEditor')
if ($Ricollega) {
    $flags = @($flags | Where-Object { $_ -notin @('-AllowCommandletRendering','-dx12','-RenderOffscreen','-CoreLimit=3') })
    $flags += @('-nullrhi','-CoreLimit=2','-AsyncSkinnedAssetCompilationMaxConcurrency=1')
}
$p=Start-Process -FilePath 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru
"PID $($p.Id) $log"
$p.PriorityClass='BelowNormal'
$p.WaitForExit()
$lines = @(Select-String -LiteralPath $log -Pattern 'LogPython: Error|\[PORTATORE\]|LogInit: Display: Success - 0 error' | ForEach-Object Line)
$lines | Select-Object -Last 10
if($p.ExitCode -ne 0 -or !($lines -match 'Success - 0 error') -or !($lines -match '\[PORTATORE\] PASS')){throw "Controllare $log"}
