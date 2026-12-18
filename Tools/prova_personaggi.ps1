$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
$env:GOLA_LAB="$root\Saved\ProvaKael"
$env:GOLA_PORTATORE=(Resolve-Path "$root\..\Soglia_3D\Protagonista").Path
$env:TEMP=$env:TMP=(New-Item -ItemType Directory -Force -Path "$root\Saved\Temp").FullName
if(Get-Process UnrealEditor,UnrealEditor-Cmd -EA SilentlyContinue){throw 'Unreal aperto'}
if((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory -lt 3600000){throw 'Memoria insufficiente'}
$lab=$env:GOLA_LAB
if(!(Test-Path "$lab\Kael.glb")){throw 'Posizionare Kael.glb in Saved\ProvaKael'}
New-Item -ItemType Directory -Force -Path "$lab\Content","$lab\Config" | Out-Null
if(!(Test-Path "$lab\ProvaKael.uproject")){
    '{"FileVersion":3,"EngineAssociation":"5.9","Plugins":[{"Name":"PythonScriptPlugin","Enabled":true},{"Name":"EditorScriptingUtilities","Enabled":true}]}' | Set-Content "$lab\ProvaKael.uproject" -Encoding ASCII
    "[Zen.AutoLaunch]`nDataPath=D:/EidolonBuild/DDC/Zen`n[/Script/Engine.RendererSettings]`nr.Nanite.ProjectEnabled=False" | Set-Content "$lab\Config\DefaultEngine.ini" -Encoding ASCII
}
$cmd='D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe'
& $cmd "$lab\ProvaKael.uproject" -run=pythonscript "-script=$root\Eidolon\Strumenti\prova_personaggi.py" -nullrhi -NoShaderCompile -NoPythonPipInstall -NoLiveCoding -nop4 -unattended -nosplash -nopause -nosound -stdout "-abslog=$lab\import.log" > "$lab\console.log" 2>&1
$rc=$LASTEXITCODE
Select-String -Path "$lab\import.log" -Pattern 'GOLA_LAB|LogPython: Error' | Select-Object -Last 10 | ForEach-Object Line
if(!(Select-String -Path "$lab\import.log" -Pattern 'GOLA_LAB.*FINE 31 parti 20 accessori 0 errori' -Quiet)){throw "Verificare $lab\import.log"}
exit $rc
