@echo off
REM LA GOLA - riprende limportazione SENZA scheda video (-nullrhi: niente crash della GPU), poi apre leditor
setlocal
set UE=D:\Epic Games\UE_5.8
set PROJ=D:\LaGola\LaGola.uproject
set S=D:\LaGola\Saved
echo INIZIO_IMPORT %DATE% %TIME% > "%S%\prova_stato.txt"
echo Importo i modelli che mancano (senza GPU, la finestra resta nera: e normale)...
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%PROJ%" -run=pythonscript -script="D:/LaGola/Content/Python/gola_import3.py" -nullrhi -unattended -nosplash -nopause -stdout > "%S%\prova_import.log" 2>&1
echo IMPORT_FINITO %ERRORLEVEL% %DATE% %TIME% >> "%S%\prova_stato.txt"
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%PROJ%"
echo EDITOR_AVVIATO %DATE% %TIME% >> "%S%\prova_stato.txt"
timeout /t 5
