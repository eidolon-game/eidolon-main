# Lo Strisciante riceve un colpo durante il preavviso

[Camera di combattimento](proof/game.mp4) · [Lama e stivale](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** per le coppie e le interruzioni qui sotto. Il [contratto discusso con Sviluppo](https://github.com/eidolon-game/eidolon-main/issues/209#issuecomment-7987199707) prevede che un danno non letale lasci proseguire il morso. Il danno del leggero avviene al comando. L'istante di passaggio della lama è successivo. La risposta locale proposta segue l'esito al comando, senza spostare il danno. Nessuna modifica al gioco.

![Reazione, passaggio della lama, mandibole e rimozione](proof/contact.jpg)

## I due lati dello scambio

In A lo Strisciante prosegue [la preparazione](../README.md) con [la regolazione di distanza di #236](https://github.com/eidolon-game/eidolon-main/issues/235#issuecomment-7987565609). Kael R02 ha il leggero e la risposta al morso di [Armed](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7992882542). In B lo Strisciante assorbe il danno con una rotazione del capo di 7,53° seguita dal ritorno delle mandibole. Il movimento si esaurisce entro 13 fotogrammi. La base delle sei zampe e il torace proseguono senza variazioni. La presa di [Heavy](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7996195977) è comune alle due versioni. Il polso di B accompagna il dorso in movimento regolando il filo fra −4,45° e −7,56°. La correzione torna a zero prima che Kael risponda al morso.

| Ingresso | Angolo di Kael | Comando a 60 Hz | Lama in B | Mandibole in B |
|---|---:|---:|---:|---:|
| Avvio · 140 cm | 0° | F64 | 0,390 mm a F77,811 | 0,019 mm a F97 |
| Stretto · 125 cm | 0° | F68 | 0,400 mm a F82,570 | 0,019 mm a F97 |
| Destra · 130 cm | +12° | F70 | 0,254 mm a F82,961 | 0,285 mm a F97 |
| Sinistra · 130 cm | −12° | F66 | 0,484 mm a F82,921 | 0,285 mm a F97 |
| Letale · 135 cm | 0° | F78 | bersaglio rimosso | nessun morso |
| Rifiuto · 130 cm | 0° | F68 | stamina 11,99 al comando, nessun taglio | 0,019 mm a F97 |

La presentazione letale A nasconde il bersaglio 14 fotogrammi dopo il comando per rendere misurabile il difetto di attendere il taglio. B lo rimuove a F78 con una chiave costante di scala zero sul riferimento esterno. Il confronto rappresenta la sparizione. Non prescrive una curva di scala sullo scheletro. Rifiuto è un controllo negativo identico sui due lati. La stamina resta una condizione del test di comando.

### Lettura delle prove

- F64–172, preavviso di 550 ms, risoluzione a F97 e recupero nominale di 1,25 s. I due filmati mostrano le stesse pose a 60 fps, a 1× e ⅓×. Inquadratura di combattimento della prova #246 a regime, simulata a 90° orizzontali, inclinazione −10°, 235 cm dietro, 160 cm a destra, quota 156 cm. Nel dettaglio la camera scende dal dorso alle mandibole. La parte finale conserva il respiro della risposta di Kael. Non è un ciclo.
- Contro lo Strisciante si misurano tutte le 12 parti dell'arma a 120 Hz e la lama anche a 3.000 Hz fra +10 e +19 fotogrammi dal comando, poi a 60.000 Hz intorno al minimo trovato. In A nessun punto di prova entra nella fascia di 11 mm. In B si richiede fra 0,12 e 0,70 mm, meno di un pixel in campo lungo e sopra il rumore numerico. I minimi vertice-superficie non garantiscono la distanza esatta degli spigoli. Le quattro correzioni sono tarate sui casi indicati.
- Geometria deformata di stivali e indumenti inferiori sotto 55 cm, BVH contro il mostro a 60 Hz, 240 Hz fra F88 e F118 e 480 Hz fra F92 e F102. F97 entro 0,31 mm come in #236. Al termine almeno 444 mm di separazione lungo l'asse avanti. Nessun incrocio campionato, neppure fra capo e zampe durante la reazione. Almeno tre appoggi. Soglia di 0,5 mm di deriva nella fascia dei primi 0,5 mm da terra come in #240. Si misurano 24 vertici per zampa.
- A 120 Hz nessun incrocio di spada e corpo di Kael o nelle coppie mano e abito del controllo di Armed. Avvio copre anche la risposta che gli altri ingressi non letali riusano identica da F97. Il letale riporta il braccio alla posa iniziale. Scarto matriciale massimo consentito di 0,000005 alla riapertura, sugli appoggi e sulle pose in comune. Deriva della presa entro 0,1 mm. Limiti di 5,6° sul polso e 2,5° sul capo del mostro per campione a 240 Hz, arrotondati sui picchi delle azioni. Al raccordo con il morso la variazione ammessa per il polso scende a 0,25°.
- Test C++ isolato della [preview](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonArenaEnemy.cpp#L35-L83) con attori e mondo simulati. Si eseguono Attack e LightAttack, Tick del nemico, TakeDamage di entrambi e i timer del protagonista. I test da 0 a 5 ripetono gli ingressi della tabella, da 6 a 9 copertura al taglio, uscita a 150 cm, copertura al morso e invulnerabilità. Dieci casi a 30, 60 e 120 Hz. Il conto alla rovescia parte prima del comando e il nemico aggiorna dopo Kael. La prova della copertura imposta il risultato della traccia. Mancano collisioni fisiche, istante effettivo di Destroy, segnali, audio ed effetti.

**Per Sviluppo e Brendon** resta da scegliere come rappresentare il danno immediato con taglio successivo, in particolare al letale. Confermare la possibilità di una reazione locale sul capo senza sottrarre tempo al preavviso. Prima dell'eventuale importazione separata verificare scheletro, posa iniziale, formato, assi, moto esterno, compressione e marker solo cosmetici. In UE a 30 e 60 fps registrare il colpo negli ultimi tick, la rimozione prima del morso, il mancato dietro copertura, la distanza residua e il primo comando di Kael dopo il danno. Il test di #244 rimane separato.

### Ripetere

Aprire studio.blend con Kael, CrawlerRig, Bersaglio e la spada. Scegliere sul primo l'azione A o B e sugli altri due Morso e Distanza con lo stesso suffisso. Il generatore salva anche Preavviso_R02.blend con la pelle del pilota in W. Lavorare su una copia di #234, con W assoluta ed esterna. Mettere il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow e ModernGL, EGL, Open Sans e FFmpeg. La serializzazione Blender può cambiare l'impronta.

~~~bash
set -eu
sha256sum -c SHA256SUMS
base=e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon
git show "$base/EidolonCharacter.cpp" > "$W/Character.cpp"
git show "$base/EidolonMeleeReach.h" > "$W/Reach.h"
git show "$base/EidolonArenaEnemy.cpp" > "$W/Enemy.cpp"
path=3d7f705c9d3d2cfd87dd54d02805b5ccd5c76f56:ContentSource/KaelContinuity
mkdir -p "$W/k/UpperBody" "$W/k/Armed" "$W/k/Heavy"
for file in motion.py UpperBody/motion.py UpperBody/verify.py Armed/glb.py Armed/build.py Armed/verify.py Armed/studio.blend Heavy/studio.blend Heavy/build.py Heavy/review.py Heavy/verify.py
do
    git show "$path/$file" > "$W/k/$file"
done
git show "$path/review.py" > "$W/stage.py"
git show 28d3706785a8804af66744230894e4f8f6a8044f:ContentSource/KaelHit/Reach/studio.blend > "$W/Reach.blend"
git show 85f59d4f70c459d58480673b0439415c10b3e83c:ContentSource/FirstDescentRig/SK_CrawlerStrike.glb > "$W/Crawler.glb"
git show c29429362a13ff53b868429ceea04cbe0a30da2d:ContentSource/ReviewRecruitSword/ValdrisRecruitSword.glb > "$W/ValdrisRecruitSword.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--cache" "--blade AB" "--exchange Avvio Stretto Destra Sinistra Letale Rifiuto" "--skin" "--assemble"
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
