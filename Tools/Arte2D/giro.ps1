# Genera i concept di un file di lavori, riavviando ComfyUI se si chiude (crash per poca RAM).
# Uso: powershell -File giro.ps1 -Lavori D:\LaGola\Tools\Arte2D\lavori.json [-Log D:\ComfyUI_Gola\giro.log]  (salta le immagini gia' presenti)
param([string]$Lavori = "D:\LaGola\Tools\Arte2D\lavori.json", [string]$Log = "D:\ComfyUI_Gola\giro.log", [int]$Tentativi = 6)
$py = "D:\ComfyUI_Gola\standalone-env\python.exe"
function Pronto { try { Invoke-WebRequest -UseBasicParsing http://127.0.0.1:8188/system_stats -TimeoutSec 3 | Out-Null; $true } catch { $false } }
$args2 = @("-u", "D:\LaGola\Tools\Arte2D\genera.py", $Lavori)
for ($t = 1; $t -le $Tentativi; $t++) {
    if (-not (Pronto)) {
        Get-CimInstance Win32_Process -Filter "name='python.exe'" | Where-Object { $_.CommandLine -like '*Arte2D\avvia.py*' } | ForEach-Object { Stop-Process -Id $_.ProcessId -Force }
        Start-Sleep 5
        Start-Process -WindowStyle Hidden cmd.exe -ArgumentList '/c', 'D:\LaGola\Tools\Arte2D\avvia_comfy.bat'
        while (-not (Pronto)) { Start-Sleep 10 }
    }
    & $py @args2 *>> $Log
    if ($LASTEXITCODE -ne 2) { break }   # 2 = server non raggiungibile
    "--- server caduto, riavvio (tentativo $t) ---" | Add-Content $Log
    Start-Sleep 20
}
"FINE GIRO" | Add-Content $Log
