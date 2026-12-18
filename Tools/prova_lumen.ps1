# Prova DX12 + Lumen Lite (Medium GI) senza toccare la configurazione del gioco. Uso: prova_lumen.ps1 -Modo "-foto -fotopiano=15" -Log foto_lumen.log
param([string]$Modo = "-foto -fotopiano=15", [string]$Log = "foto_lumen.log", [int]$Timeout = 9000)
$ex = '-ini:Engine:[/Script/Engine.RendererSettings]:r.DynamicGlobalIlluminationMethod=1,[/Script/Engine.RendererSettings]:r.ReflectionMethod=2,[/Script/Engine.RendererSettings]:r.GenerateMeshDistanceFields=True'
$cm = ',sg.GlobalIlluminationQuality 1,sg.ReflectionQuality 1,r.Lumen.Reflections.Allow 0'
& D:\LaGola\Tools\prova_leggera.ps1 -Modo $Modo -Log $Log -Timeout $Timeout -SogliaGB 1.0 -Qualita gioco -RHI "-dx12" -Extra $ex -Cmds $cm
