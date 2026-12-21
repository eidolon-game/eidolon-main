# Avvio singolo e silenzioso, solo nel turno concordato per Unreal.
param([Parameter(Mandatory)][string]$Originali,
      [string]$Motore='D:\UE_5.9')
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$exe = (Resolve-Path -LiteralPath "$Motore\Engine\Binaries\Win64\UnrealEditor-Cmd.exe").Path
$project = (Resolve-Path -LiteralPath "$root\LaGola.uproject").Path
$script = (Resolve-Path -LiteralPath "$root\Content\Python\gola_suolo_cenere.py").Path
$raw = (Resolve-Path -LiteralPath $Originali).Path
if ($root -notlike 'D:\*' -or $raw -notlike 'D:\*' -or $exe -notlike 'D:\*') { throw 'Usare D per progetto, motore e originali.' }
if (Get-Process -Name UnrealEditor,UnrealEditor-Cmd,UnrealBuildTool,cl,link,ShaderCompileWorker,Blender -ErrorAction SilentlyContinue) {
    throw 'Attendere il rilascio del PC.'
}
if ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3600000) { throw 'RAM insufficiente.' }
$logs = (New-Item -ItemType Directory -Force -Path "$root\Saved\Logs").FullName
$log = Join-Path $logs "suolo_cenere_$(Get-Date -Format yyyyMMdd_HHmmss_fff).log"
$oldRaw, $oldTemp, $oldTmp = $env:GOLA_ORIGINALI, $env:TEMP, $env:TMP
try {
    $env:GOLA_ORIGINALI = $raw
    $env:TEMP = $env:TMP = (New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
    $flags = @(('"{0}"' -f $project), '-run=pythonscript', ('-script="{0}"' -f $script),
        '-AllowCommandletRendering', '-dx12', '-RenderOffscreen', '-forceDisableDebugViewModes',
        '-ini:Engine:[SystemSettings]:r.Streaming.PoolSize=192', '-CoreLimit=3',
        '-AsyncStaticMeshCompilationMaxConcurrency=1', '-AsyncTextureCompilationMaxConcurrency=1',
        '-NoPythonPipInstall', '-NoLiveCoding', '-nop4', '-unattended', '-nosplash', '-nopause',
        '-nosound', '-AssetGatherAll=false', ('-abslog="{0}"' -f $log))
    $process = Start-Process -FilePath $exe -ArgumentList $flags -WorkingDirectory $root -WindowStyle Hidden -PassThru
    "PID $($process.Id) $log"
    try {
        if (!$process.HasExited) { $process.PriorityClass = 'BelowNormal' }
    } finally {
        $process.WaitForExit()
    }
    if ($process.ExitCode -ne 0) { throw "Errore Unreal $($process.ExitCode). Verificare $log" }
} finally {
    $env:GOLA_ORIGINALI = $oldRaw
    $env:TEMP = $oldTemp
    $env:TMP = $oldTmp
}
if (Select-String -LiteralPath $log -Pattern 'LogPython: Error|Fatal error:|LogInterchangeEngine: Error|Failed to compile Material .*Cenere' -Quiet) {
    throw "Errore durante l'importazione. Verificare $log"
}
if (!(Select-String -LiteralPath $log -Pattern '\[SUOLO_CENERE\] PASS 6 texture, 2 materiali, [012] creati' -Quiet)) {
    throw "Importazione incompleta. Verificare $log"
}
foreach ($name in 'M_SuoloCenere','M_VieCenere') {
    if ((Get-Item -LiteralPath "$root\Content\LaGola\Strade\$name.uasset").Length -lt 1024) { throw "Pacchetto incompleto $name" }
}
Select-String -LiteralPath $log -Pattern '\[SUOLO_CENERE\]' | ForEach-Object Line
