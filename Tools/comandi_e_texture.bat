@echo off
REM LA GOLA - comandi + texture sugli ambienti (senza GPU), poi apre leditor
set UE=D:\Epic Games\UE_5.8
set PROJ=D:\LaGola\LaGola.uproject
set S=D:\LaGola\Saved
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%PROJ%" -run=pythonscript -script="D:/LaGola/Content/Python/gola_input.py" -nullrhi -unattended -nosplash -nopause -stdout > "%S%\prova_input.log" 2>&1
echo INPUT_FINITO %ERRORLEVEL% %DATE% %TIME% >> "%S%\prova_stato.txt"
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%PROJ%" -run=pythonscript -script="D:/LaGola/Content/Python/gola_textures.py" -nullrhi -unattended -nosplash -nopause -stdout > "%S%\prova_texture.log" 2>&1
echo TEXTURE_FINITO %ERRORLEVEL% %DATE% %TIME% >> "%S%\prova_stato.txt"
