@echo off
setlocal
set "UE=D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
if not exist "%UE%" exit /b 2
start "" "%UE%" "%~dp0LaGola.uproject" /Game/LaGola/Maps/Gola -game -fullscreen -unattended -dx12 -AssetGatherAll=false -NoLiveCoding -ExecCmds="gola.FpsMax 90,gola.Risoluzione 70,t.MaxFPS 90,r.VSync 0,sg.ShadowQuality 1,sg.GlobalIlluminationQuality 0"
