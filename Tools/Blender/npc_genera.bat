@echo off
rem La Gola - genera i corpi base degli NPC con MPFB2 (Blender in background). Istruzioni: Docs\NPC_GENERA_ISTRUZIONI.md
rem Uso:  npc_genera.bat [quanti=6] [seme=1000] [altre opzioni di npc_genera.py, es. --no-render --keep-blend]
rem       npc_genera.bat prova        (solo elenco di cosa farebbe: --dry-run)
rem Log:  D:\LaGola\Saved\npc_genera.log
setlocal
set "BLENDER=D:\SteamLibrary\steamapps\common\Blender\blender.exe"
set "SCRIPT=D:\LaGola\Tools\Blender\npc_genera.py"
set "LOG=D:\LaGola\Saved\npc_genera.log"
set "MPFB_ZIP=D:\Fab_Download\MakeHuman\add-on-mpfb-v2.0.18.zip"
rem Tutti i file utente di Blender (estensioni, dati delle estensioni, configurazione) su D:, non in AppData su C:
set "BLENDER_USER_RESOURCES=D:\Fab_Download\MakeHuman\blender_user"
if not exist "%BLENDER_USER_RESOURCES%" mkdir "%BLENDER_USER_RESOURCES%"
if not exist "D:\LaGola\Saved" mkdir "D:\LaGola\Saved"

if not exist "%BLENDER%" (
  echo [NPC] Blender non trovato: %BLENDER%
  exit /b 1
)

rem Mai Blender e Unreal insieme: 16 GB di RAM
tasklist /FI "IMAGENAME eq UnrealEditor.exe" 2>nul | find /I "UnrealEditor.exe" >nul
if not errorlevel 1 (
  echo [NPC] UnrealEditor.exe e' aperto: chiudilo prima di generare gli NPC.
  exit /b 1
)
tasklist /FI "IMAGENAME eq UnrealEditor-Cmd.exe" 2>nul | find /I "UnrealEditor-Cmd.exe" >nul
if not errorlevel 1 (
  echo [NPC] UnrealEditor-Cmd.exe e' in esecuzione ^(commandlet^): aspetta che finisca.
  exit /b 1
)

if /I "%~1"=="prova" (
  "%BLENDER%" -b --factory-startup --python-exit-code 1 --python "%SCRIPT%" -- --dry-run > "%LOG%" 2>&1
  type "%LOG%" | find "[NPC]"
  exit /b %errorlevel%
)

set "QUANTI=%~1"
if "%QUANTI%"=="" set "QUANTI=6"
set "SEME=%~2"
if "%SEME%"=="" set "SEME=1000"
set "ALTRI="
set "SALTA=0"
if not "%~1"=="" set "SALTA=1"
if not "%~2"=="" set "SALTA=2"
if %SALTA% GEQ 1 shift
if %SALTA% GEQ 2 shift
:altri
if "%~1"=="" goto via
set "ALTRI=%ALTRI% %1"
shift
goto altri
:via

rem RAM libera: almeno 4 GB (Blender + MPFB per un umano alla volta ne usa ~1,5-3)
for /f %%M in ('powershell -NoProfile -Command "[int]((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory/1024)"') do set "LIBERA=%%M"
if defined LIBERA (
  if %LIBERA% LSS 4000 (
    echo [NPC] RAM libera solo %LIBERA% MB: chiudi Chrome/Steam/Xbox e riprova.
    exit /b 1
  )
)

rem Prima volta: installa l'estensione MPFB dalla riga di comando di Blender (se non riesce, ci riprova lo script)
if not exist "%BLENDER_USER_RESOURCES%\extensions\user_default\mpfb\__init__.py" (
  echo [NPC] installo MPFB nel repository user_default ^(%BLENDER_USER_RESOURCES%^)
  "%BLENDER%" --factory-startup --command extension install-file -r user_default "%MPFB_ZIP%" > "%LOG%.installa.txt" 2>&1
)

echo [NPC] genero %QUANTI% tipi di corpo, seme %SEME% %ALTRI%  (log: %LOG%)
"%BLENDER%" -b --factory-startup --python-exit-code 1 --python "%SCRIPT%" -- --count %QUANTI% --seed %SEME% %ALTRI% > "%LOG%" 2>&1
set "ESITO=%errorlevel%"
type "%LOG%" | find "[NPC]" | find /V "  shape key" > "%LOG%.riassunto.txt"
echo [NPC] finito con codice %ESITO% (0 = tutto bene, 2 = qualche tipo fallito). Riassunto: %LOG%.riassunto.txt
exit /b %ESITO%
