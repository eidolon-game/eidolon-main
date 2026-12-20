# Il carro del sale

Il carro di Soglia ha ruote a dieci raggi, cerchi ferrati, fiancate in quercia, due botti, sacchi e un telo tinto di guado. Un solo modello per il cassone e uno per l'assale completo, montato due volte. I file usano gli strumenti per le superfici di Varn. La venatura del legno è generata insieme alla geometria.

Il terreno e il nastro stradale possono trovarsi a quote diverse. Il calcolo considera i triangoli visibili di entrambi e appoggia i due assali separatamente, tenendo conto della larghezza del cerchione. Il corpo segue i punti mediani degli assali. Il passaggio avviene una sola volta, dopo la costruzione delle strade. Le collisioni, le cure del carro medico e le interazioni restano legate all'attore originario.

## Produzione

Generare il gruppo con `python -B Tools/Blender/carro_cenere.py <cartella>`. Importare `CarroDelSale.glb` e `AsseDelSale.glb` in Unreal con `Tools/importa_arte.ps1 -Arte <cartella> -Gruppi Oggetti`. Conservare i perni originali e la scala in metri. Non occorre un passaggio materiali a parte.

## Prove

- Eseguire `tests/test_carro_cenere.py` con la variabile facoltativa `GOLA_CARRO_ARTE` puntata alla cartella di produzione. Verifica ingombri, triangoli, telo, file consegnati, cerchioni e aggancio al terreno.
- Compilare `tests/carro_cenere.cpp` come C++17. Usa lo stesso calcolo del gioco per 864 combinazioni di pendenze, direzioni, giunzioni del terreno e salti fra terra e selciato. Confronta il contatto su quaranta spigoli per ruota, verifica il piano di Soglia e scarta una parete.
- All'arrivo controllare il registro `[CARRI]`, i mozzi e il contatto di tutte e quattro le ruote, specialmente a destra del falò. Fotografare anche un carro dei Bassifondi e provare a parlare con il medico. Confrontare con `-nocarrosale`. Una sede non valida conserva l'allestimento preesistente. Lo scarto geometrico calcolato e quello misurato sulle immagini sono verifiche distinte.
