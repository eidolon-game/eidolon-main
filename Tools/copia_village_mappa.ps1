# (22 nov) Copia nel progetto la mappa del Medieval Village e i suoi attori esterni (World Partition), per leggerne le case pezzo per pezzo.
$src = 'D:\Fab_Download\VaultCache\MedievalGame_5.3\data\Content'
robocopy (Join-Path $src 'Maps') 'D:\LaGola\Content\Maps' MedievalVillage_P_WP.umap /NFL /NDL /NJH /NP | Select-Object -Last 2
robocopy (Join-Path $src '__ExternalActors__\Maps\MedievalVillage_P_WP') 'D:\LaGola\Content\__ExternalActors__\Maps\MedievalVillage_P_WP' /E /NFL /NDL /NJH /NP /MT:4 | Select-Object -Last 2
robocopy (Join-Path $src '__ExternalObjects__\Maps\MedievalVillage_P_WP') 'D:\LaGola\Content\__ExternalObjects__\Maps\MedievalVillage_P_WP' /E /NFL /NDL /NJH /NP /MT:4 | Select-Object -Last 2
"fatto"
