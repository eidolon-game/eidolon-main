# Cieli Poly Haven CC0. Preserva i JPEG originali senza una seconda compressione.
# Il limite a 4096 pixel è applicato sul contenuto del gioco da gola_cieli.py.
param([string]$Cartella='D:\Fab_Download\PolyHaven\cieli',
      [switch]$SoloLocale)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$base = [System.IO.Path]::GetFullPath($Cartella)
if ($base -notlike 'D:\*') { throw 'Usare una cartella su D.' }
$originali = (New-Item -ItemType Directory -Force -Path $base).FullName
$elenco = @(Get-Content -LiteralPath "$PSScriptRoot\cieli_polyhaven.json" -Raw | ConvertFrom-Json)
if ($elenco.Count -ne 10 -or ($elenco.id | Sort-Object -Unique).Count -ne 10) { throw 'Elenco dei dieci strati incompleto.' }
$ua = 'LaGola/1.0 (https://github.com/eidolon-game/eidolon-main; local game assets)'

function Test-GolaOriginaleCielo($Percorso, $Voce) {
    $file = Get-Item -LiteralPath $Percorso
    if ($file.Length -ne $Voce.size -or (Get-FileHash -LiteralPath $Percorso -Algorithm MD5).Hash -ne $Voce.md5) {
        throw "Consegna Poly Haven incompleta o differente. Conservato $Percorso"
    }
}

foreach ($voce in $elenco) {
    $id = $voce.id
    if ($id -cnotmatch '^[a-z0-9_]+$' -or $voce.md5 -cnotmatch '^[a-f0-9]{32}$' -or $voce.size -lt 4096 -or $voce.size -gt 85MB) {
        throw 'Dati del catalogo non validi.'
    }
    $src = Join-Path $originali "$id.jpg"
    if (!(Test-Path -LiteralPath $src)) {
        if ($SoloLocale) { throw "Manca l'originale $id" }
        $uri = "https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/$id.jpg"
        $download = "$src.$([guid]::NewGuid().ToString('N')).part"
        Invoke-WebRequest -Uri $uri -OutFile $download -UseBasicParsing -UserAgent $ua -MaximumRedirection 0 -TimeoutSec 120
        Test-GolaOriginaleCielo $download $voce
        [IO.File]::Move($download, $src)
    } else {
        Test-GolaOriginaleCielo $src $voce
    }
    "Poly Haven verificato $id"
}
