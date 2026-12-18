@echo off
rem ============================================================================
rem  GAMEPLAY -> FOGLI DI ANTEPRIMA per l'analisi di Claude (La Gola)
rem  Uso:  gameplay_fogli.bat "D:\LaGola\Video\gioco.mp4"            (passata veloce: 1 fotogramma ogni 10 s, fogli 4x4)
rem        gameplay_fogli.bat "D:\LaGola\Video\gioco.mp4" 3:12:00 120 (dettaglio: 2 minuti da 3:12:00, 4 fotogrammi al secondo)
rem  Uscita: D:\LaGola\Saved\Gameplay\<nome>\ (JPG piccoli, pochi MB in tutto). Non tocca il video originale.
rem ============================================================================
setlocal
set "IN=%~1"
if "%IN%"=="" ( echo Trascina un video su questo file. & pause & exit /b 1 )
set "FF=ffmpeg"
where ffmpeg >nul 2>nul || if exist "D:\LaGola\Tools\ffmpeg\bin\ffmpeg.exe" set "FF=D:\LaGola\Tools\ffmpeg\bin\ffmpeg.exe"
set "OUT=D:\LaGola\Saved\Gameplay\%~n1"
if not exist "%OUT%" mkdir "%OUT%"
set "FONT=C\:/Windows/Fonts/arial.ttf"
if "%~2"=="" (
  "%FF%" -hide_banner -loglevel error -i "%IN%" -vf "fps=1/10,scale=320:-2,drawtext=fontfile=%FONT%:text='%%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=4x4" -q:v 4 "%OUT%\foglio_%%04d.jpg"
) else (
  set "DUR=%~3"
  if "%~3"=="" set "DUR=120"
  "%FF%" -hide_banner -loglevel error -ss %~2 -t %DUR% -i "%IN%" -vf "fps=4,scale=480:-2,drawtext=fontfile=%FONT%:text='%~2 +%%{pts\:hms}':x=6:y=6:fontsize=18:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=4x4" -q:v 4 "%OUT%\dettaglio_%~2_%%04d.jpg"
)
echo Fatto: %OUT%
endlocal
