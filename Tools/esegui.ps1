# LA GOLA - avvia Unreal e lo chiude se resta appeso oltre il tempo limite (es. DLL bloccata da Smart App Control)
param([string]$Args2, [int]$Timeout = 900, [string]$Stato = "D:\LaGola\Saved\ciclo_stato.txt")
$exe = "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe"
$p = Start-Process -FilePath $exe -ArgumentList $Args2 -PassThru
if (-not $p.WaitForExit($Timeout * 1000)) {
  Add-Content -Path $Stato -Value ("TIMEOUT dopo {0} s: Unreal appeso, chiuso a forza ({1})" -f $Timeout, (Get-Date))
  Get-Process UnrealEditor -ErrorAction SilentlyContinue | Stop-Process -Force
}
