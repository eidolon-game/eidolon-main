# (20 nov) Prova "da giocatore vero": stesse impostazioni di GIOCA.bat (DX12, 90 fps, ombre medie), priorita alta come il gioco di Brendon,
# finestra 1600x900 in primo piano. Modo di default: -camminata (a piedi dalla Gilda alla Gola e per il borgo, si guarda intorno).
# Risultati: Saved\osservatore.txt (scatti >50 ms, fps, personaggi che appaiono/spariscono), Saved\camminata.txt, Saved\Video\camminata\*.png
param([string]$Modo = "-camminata", [int]$Timeout = 1300, [string]$Log = "umana_run.log", [string]$Extra = "", [double]$SogliaGB = 1.0)
$root = Split-Path $PSScriptRoot
if (Get-Process UnrealEditor,UnrealEditor-Cmd -ErrorAction SilentlyContinue) { throw "Unreal aperto" }
$exe = "D:\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe"
$a = '"' + $root + '\LaGola.uproject" /Game/LaGola/Maps/Gola -game -windowed -ResX=1600 -ResY=900 ' + $Modo + ' -osserva -nosplash -unattended -dx12 -AssetGatherAll=false -DisablePlugins=' + (Get-Content "$root\Tools/plugin_spenti.txt") + ' ' + $Extra + ' -log=' + $Log +
     ' -ExecCmds="gola.FpsMax 90,gola.Risoluzione 70,t.MaxFPS 90,r.VSync 0,sg.ShadowQuality 1,sg.EffectsQuality 2,sg.ViewDistanceQuality 1,sg.FoliageQuality 1,sg.GlobalIlluminationQuality 0,sg.ReflectionQuality 1,r.Lumen.Reflections.Allow 0"'
if (-not (Test-Path "$root\Content\LaGola\Maps\Gola.umap")) { throw "Mappa Gola assente" }
$p = Start-Process -FilePath $exe -ArgumentList $a -PassThru
Start-Sleep 3
try { $p.PriorityClass = 'High' } catch {}
$t0 = Get-Date; $minimo = 99
while (-not $p.HasExited) {
  Start-Sleep 5
  $lib = [math]::Round((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB, 1); if ($lib -lt $minimo) { $minimo = $lib; try { $p.Refresh(); $giocoGB = [math]::Round($p.WorkingSet64 / 1GB, 1); $privGB = [math]::Round($p.PrivateMemorySize64 / 1GB, 1) } catch {} }
  if ($lib -lt $SogliaGB) { "RAM quasi finita ($lib GB, gioco $giocoGB GB, privata $privGB GB): chiudo il gioco"; Stop-Process -Id $p.Id -Force; exit 1 }
  if (((Get-Date) - $t0).TotalSeconds -gt $Timeout) { "Tempo scaduto: chiudo"; Stop-Process -Id $p.Id -Force; exit 1 }
}
"Fine. RAM libera minima: $minimo GB (gioco $giocoGB GB, privata $privGB GB), durata $([int]((Get-Date) - $t0).TotalSeconds) s"
exit $p.ExitCode
