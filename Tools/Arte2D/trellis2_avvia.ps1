# Avvia il ComfyUI di TRELLIS 2 (D:\Trellis2_Gola) sulla porta 8189, senza finestra del browser, log in D:\Trellis2_Gola\comfy.log
. D:\LaGola\Tools\Arte2D\trellis2_env.ps1
Set-Location "$T2\ComfyUI"
& $PY main.py --port 8189 --disable-auto-launch --disable-pinned-memory --output-directory "$T2\output" *>&1 | Out-File -Encoding utf8 "$T2\comfy.log"
