# Il parametro Originali punta a Content_Raw. Di base verifica senza scrivere pacchetti.
param([Parameter(Mandatory)][string]$Originali, [Parameter(Mandatory)][string]$Indice,
      [ValidateSet('Audio','Musica','Tutto')][string]$Lotto='Tutto', [switch]$Importa, [switch]$Ridotta)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$env:TMP=$env:TEMP=(New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
$null=New-Item -ItemType Directory -Force -Path "$root\Saved\Logs"
$env:GOLA_ORIGINALI=(Resolve-Path -LiteralPath $Originali).Path
$env:GOLA_INDICE_ORIGINALI=(Resolve-Path -LiteralPath $Indice).Path
$env:GOLA_LOTTO_AUDIO=$Lotto
$change=if($Importa){'1'}else{'0'}
if (Get-Process UnrealEditor, UnrealEditor-Cmd -ErrorAction SilentlyContinue){throw 'Editor attivo'}
$spenti=(((Get-Content "$PSScriptRoot\plugin_spenti.txt" -First 1) -split ',')| Where-Object {$_ -notin 'PythonScriptPlugin','EditorScriptingUtilities'}) -join ','
$script="$root\Content\Python\gola_unione_audio.py"
if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3100000){throw 'RAM'}
$env:GOLA_IMPORTA_AUDIO=$change
$log="$root\Saved\Logs\audio_gola_$($env:GOLA_LOTTO_AUDIO)_$($change)_$(Get-Date -Format yyyyMMdd_HHmmss_fff).log"
$flags=@(('"{0}\LaGola.uproject"' -f $root),'-run=pythonscript',('-script="{0}"' -f $script),
    '-nullrhi','-CoreLimit=3','-AsyncTextureCompilationMaxConcurrency=1','-NoPythonPipInstall','-NoLiveCoding','-nop4','-unattended','-nosplash','-nopause',
    '-nosound','-AssetGatherAll=false',"-DisablePlugins=$spenti",('-abslog="{0}"' -f $log))
if($Ridotta){
    $flags = @($flags | Where-Object {$_ -notmatch '^-DisablePlugins='})
    $flags += @('-NoEnginePlugins','-EnablePlugins=PythonScriptPlugin,EditorScriptingUtilities,Cascade,HairStrands,EnhancedInput,ProceduralMeshComponent,InterchangeAssets,Interchange,Niagara,ChaosSolverPlugin,ChaosCloth,AnimationData,ACLPlugin')
}
$p=Start-Process -FilePath 'D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe' -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru
"PID $($p.Id) $log"
$p.PriorityClass='BelowNormal'
while(!$p.WaitForExit(5000)){if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 1350000){if(!$p.HasExited){$p.Kill()};throw 'RAM insufficiente'}}
$lines = @(Select-String -LiteralPath $log -Pattern 'LogPython: Error|LogPython: Warning: \[AUDIO_GOLA\] PASS|LogInit: Display: Success - 0 error' | ForEach-Object Line)
$lines -match 'LogPython: Error|LogPython: Warning: \[AUDIO_GOLA\] PASS|Success - 0 error' | Select-Object -Last 10
if($p.ExitCode -ne 0 -or !($lines -match 'Success - 0 error')){throw "Controllare $log"}
foreach($name in 'Audio','Musica'){
    if($Lotto -ne 'Tutto' -and $Lotto -ne $name){continue}
    $num=if($name -eq 'Audio'){1082}else{52}
    $pattern="\[AUDIO_GOLA\] PASS $name verificati $num, salvati "
    if(!$Importa){$pattern+='0$'}
    if(!($lines -match $pattern)){throw "Lotto $name incompleto in $log"}
}
