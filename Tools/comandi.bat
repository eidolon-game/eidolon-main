@echo off
setlocal
pushd "%~dp0.."
if not exist Saved\Temp mkdir Saved\Temp
set "TEMP=%CD%\Saved\Temp"
set "TMP=%TEMP%"
tasklist /NH | findstr /I /B "UnrealEditor" >nul && (popd & exit /b 2)
"D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor-Cmd.exe" "%CD%\LaGola.uproject" -run=pythonscript -script="%CD%\Content\Python\gola_unione_base.py" -nullrhi -AssetGatherAll=false -unattended -nosplash -nopause -nosound -stdout -log=base_unione.log > "Saved\base_unione_stdout.log" 2>&1
set "RC=%ERRORLEVEL%"
popd
exit /b %RC%
