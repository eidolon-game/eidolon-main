@echo off
REM cancella SOLO i fotogrammi dei collaudi (D:\LaGola\Saved\Video)
if exist "D:\LaGola\Saved\Video" rmdir /s /q "D:\LaGola\Saved\Video"
echo VIDEO_CANCELLATI %DATE% %TIME% >> "D:\LaGola\Saved\ciclo_stato.txt"
