@echo off
rem Avvia ComfyUI locale (GTX 1660 Ti) per i concept 2D de La Gola. Tutto su D:.
cd /d D:\ComfyUI_Gola\ComfyUI
set PYTHONNOUSERSITE=1
"D:\ComfyUI_Gola\standalone-env\python.exe" D:\LaGola\Tools\Arte2D\avvia.py --listen 127.0.0.1 --port 8188 --output-directory D:\ComfyUI_Gola\output --temp-directory D:\ComfyUI_Gola\temp --user-directory D:\ComfyUI_Gola\user --disable-auto-launch --fp8_e4m3fn-unet --disable-dynamic-vram --disable-pinned-memory --disable-mmap %* > D:\ComfyUI_Gola\comfy.log 2>&1
