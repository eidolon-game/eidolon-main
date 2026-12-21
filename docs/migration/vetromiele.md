# Vetromiele di Soglia

Le case Cenere conservano i vetri scuri originali dietro un secondo telaio di legno e scisto. Le losanghe di vetro riflettono il cielo di giorno. Fra le 17 e le 20.30 alcune si accendono a orari diversi. Fra le 5 e le 8 tornano fredde. Le imposte hanno cerniere in ferro, borchie di ottone e un angolo di apertura che dipende dalla posizione della casa.

I due gruppi di elementi ripetuti seguono posizione, scala e orientamento delle dodici varianti. Sono privi di collisioni, ombre proiettate e luci puntiformi. La tinta usa l'ora di gioco e un solo materiale condiviso. Nessun tiro casuale viene sottratto agli incontri. Con `-noinfissi` restano le facciate originali. Se manca un file, la scala è errata o il materiale non supporta le istanze si conserva il modello di partenza.

## Produzione locale

1. Eseguire `python -B Tools/Blender/vetromiele_cenere.py <cartella>` in una cartella di lavoro su D. Usa solo la libreria standard. I due file sono in `OggettiDungeon/Cenere` e una seconda esecuzione protegge i file diversi.
2. Nel turno di importazione eseguire `Tools/importa_arte.ps1 -Arte <cartella> -Gruppi Oggetti`. Servono VetroMiele e ImpostaCenere con un solo materiale ciascuno, alti rispettivamente 140,8 e 122 centimetri.
3. Nello stesso lotto di preparazione dei materiali, eseguire nel Python di Unreal `runpy.run_path(percorso_gola_vetromiele)["prepare"]()` sul file `Content/Python/gola_vetromiele.py`. Il percorso di destinazione è `/Game/LaGola/Materiali/M_GolaVetromiele`. Il codice conserva i materiali già presenti.
4. Compilare il gioco, attendere gli shader e verificare nel registro `[INFISSI] case=... vetri=... ante=... sera=...`. Confrontare il primo vicolo e una casa ruotata al mattino, al tramonto e di notte, da vicino e in movimento. Rientrare dalle Cripte e verificare che la quantità non sia raddoppiata. Controllare che sia possibile raggiungere la porta e che non restino vetri sospesi in lontananza.

## Controlli ripetibili

`python -B tests/test_vetromiele.py -v` verifica le forme, la gronda, la distanza dalla porta e l'intero giorno. Con `GOLA_CASE_CENERE` puntato alla cartella degli esterni verifica le coordinate di tutte le 240 aperture nei dodici originali. `GOLA_FINESTRE_ARTE` punta alla cartella di produzione e abilita il confronto dei due modelli. `GOLA_DXC` punta al compilatore DirectX e verifica il codice del materiale in isolamento. Le foto di Unreal e la misura del tempo dei fotogrammi restano necessarie.
