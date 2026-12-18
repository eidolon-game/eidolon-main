# (22 nov) Sposta nel progetto le cartelle del Medieval Village Megascans Sample scaricato dal launcher (stessi percorsi /Game/...).
$src = 'D:\Fab_Download\VaultCache\MedievalGame_5.3\data\Content'
$dst = 'D:\LaGola\Content'
foreach ($f in 'Megascans', 'MSPresets', 'Meshes', 'Materials', 'Textures') {
    $s = Join-Path $src $f; $d = Join-Path $dst $f
    if (-not (Test-Path $s)) { "manca $s"; continue }
    $gb = [math]::Round(((Get-ChildItem -Recurse -File $s | Measure-Object Length -Sum).Sum) / 1GB, 2)
    "$f : $gb GB"
    robocopy $s $d /E /MOVE /NFL /NDL /NJH /NP /MT:4 | Select-Object -Last 3
}
$free = [math]::Round((Get-PSDrive D).Free / 1GB, 1); "D: libero $free GB"
