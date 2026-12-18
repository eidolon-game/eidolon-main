@echo off
REM LA GOLA - crea i comandi (WASD, mouse, tasti) senza GPU e poi apre leditor
set UE=D:\Epic Games\UE_5.8
set PROJ=D:\LaGola\LaGola.uproject
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%PROJ%" -run=pythonscript -script="D:/LaGola/Content/Python/gola_input.py" -nullrhi -unattended -nosplash -nopause -stdout > "D:\LaGola\Saved\prova_input.log" 2>&1
echo INPUT_FINITO %ERRORLEVEL% %DATE% %TIME% >> "D:\LaGola\Saved\prova_stato.txt"
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%PROJ%"
