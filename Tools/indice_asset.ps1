# (24 nov) rigenera l'indice degli asset: da lanciare dopo ogni pacchetto nuovo (senza, l'avvio del gioco rilegge tutto)
$p = Start-Process "D:\Epic Games\UE_5.8\Engine\Binaries\Win64\UnrealEditor.exe" -ArgumentList 'D:\LaGola\LaGola.uproject -unattended -nosplash -nullrhi -nosound -log=indice.log -ExecCmds="py D:/LaGola/Content/Python/gola_indice_asset.py"' -PassThru -WindowStyle Minimized
if (-not $p.WaitForExit(900000)) { Stop-Process -Id $p.Id -Force; 'tempo scaduto' }
Get-ChildItem D:\LaGola\Intermediate\CachedAssetRegistry | % { "$($_.Name) $($_.LastWriteTime)" }
