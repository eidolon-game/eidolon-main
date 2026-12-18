# chiude il ComfyUI della musica/immagini (cerca il processo python di main.py in D:\ComfyUI_Gola)
Get-CimInstance Win32_Process -Filter "Name = 'python.exe'" | Where-Object { $_.CommandLine -like ("*Comfy" + "UI_Gola*main.py*") } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
