@echo off
REM ============================================================
REM  LA GOLA - prepara e avvia: compila, importa asset, apre leditor
REM  Log: D:\LaGola\Saved\prova_compila.log e prova_import.log
REM ============================================================
setlocal
set UE=D:\Epic Games\UE_5.8
set PROJ=D:\LaGola\LaGola.uproject
set S=D:\LaGola\Saved
if not exist "%S%" mkdir "%S%"
echo [1/3] Compilo LaGolaEditor...
echo INIZIO %DATE% %TIME% > "%S%\prova_stato.txt"
call "%UE%\Engine\Build\BatchFiles\Build.bat" LaGolaEditor Win64 Development -Project="%PROJ%" -WaitMutex -NoHotReload > "%S%\prova_compila.log" 2>&1
if errorlevel 1 (
  echo COMPILA_FALLITA %DATE% %TIME% >> "%S%\prova_stato.txt"
  echo [ERRORI] Compilazione fallita: vedi Saved\prova_compila.log
  findstr /i /c:"error" "%S%\prova_compila.log"
  pause
  exit /b 1
)
echo COMPILA_OK %DATE% %TIME% >> "%S%\prova_stato.txt"
echo [2/3] Importo modelli, animazioni e suoni (puo' volerci parecchio)...
"%UE%\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%PROJ%" -run=pythonscript -script="D:/LaGola/Content/Python/gola_import3.py" -unattended -nosplash -nopause -stdout > "%S%\prova_import.log" 2>&1
echo IMPORT_FINITO %ERRORLEVEL% %DATE% %TIME% >> "%S%\prova_stato.txt"
echo [3/3] Apro leditor...
start "" "%UE%\Engine\Binaries\Win64\UnrealEditor.exe" "%PROJ%"
echo EDITOR_AVVIATO %DATE% %TIME% >> "%S%\prova_stato.txt"
echo Fatto. Nelleditor premi Play.
timeout /t 10
