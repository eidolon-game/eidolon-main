# Kael R02 · tornare a correre durante il recupero

[Vista ravvicinata](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Quattro pose A/B](proof/contact.jpg) · [Misure](proof/checks.json) · [Manifest](manifest.json) · [Riserva #231](https://github.com/eidolon-game/eidolon-main/issues/231)

**Revisione 2 · prova fuori motore.** A F120 Kael è ancora basso dopo la schivata. Cosa succede alla punta sinistra se il giocatore chiede di avanzare subito? Guardare tra F120 e F132, da 2,00 a 2,20 s. Nella ripetizione a un terzo della velocità lo stesso intervallo va da 9,63 a 10,23 s.

![Due uscite dal recupero con lo stesso movimento esterno](proof/contact.jpg)

## Leggere la ripresa

In entrambe le metà Kael usa il corpo pilota e l'azione B della seconda revisione di [#208](https://github.com/eidolon-game/eidolon-main/pull/208) fino a F120 incluso. La stessa richiesta W e la stessa traiettoria alimentano entrambe le versioni. Il tratto di ripartenza è un'ipotesi di studio. La preview e99cb82 non esegue questi due raccordi.

- **A** usa una fusione locale di 0,20 s tra il recupero a riposo e la corsa di #208. La fase d'ingresso porta il destro a terra a F128 nella corsa di destinazione. La miscela segue 3u² − 2u³. I quaternioni percorrono il ramo corto con interpolazione lineare normalizzata.
- **B** mantiene a terra la punta sinistra mentre si alza il tallone, muove il bacino verso il nuovo appoggio e rallenta il tallone destro prima del contatto. La catena di ogni gamba è risolta analiticamente, senza cambiare la lunghezza delle ossa. Le braccia compensano il movimento delle spalle. Le dita rimangono solidali alla mano.
- **Per vedere l'esito senza W**, confrontare la metà B di questo studio con la metà B di [#208 allo stesso tempo](https://github.com/eidolon-game/eidolon-main/blob/3a5be88daa39874aa0e137aac2926f11a76a337c/ContentSource/KaelContinuity/proof/close.mp4) fino a F168. Lì Kael torna a riposo. Qui riparte in avanti.

| F a 60 Hz | Comando e appoggi nella versione B |
|---|---|
| 0–72 | Due cicli consecutivi di corsa a 400 cm/s |
| 72–102 | Il sinistro frena. Arresto a F84 e passaggio di peso a destra da F85 |
| 102–120 | Q e impulso in avanti. Suola nella fascia di 2 mm a F114,125. Primo campione sul piano a F114,25 |
| 120 | W mentre il bacino è a 64,26 cm e si trova 7,90 cm verso sinistra |
| 124 | Fine della spinta sulla stessa punta. In A la suola è già a 22,72 mm dal suolo |
| 124,375–127,625 | Entrambi i piedi superano i 2 mm dal piano |
| 128–139 | Tallone destro, carico a F132 con bacino a 75,1 cm e 3,9 cm verso destra, poi spinta |
| 146–218 | Due cicli identici a quelli iniziali. F218 chiude il raccordo e resta escluso dai video |

Il turchese indica il sinistro, l'ambra il destro. L'anello rimane sulla posizione media della suola al primo fotogramma intero del contatto rilevato. Da F112 a F145 il riquadro mostra la stessa regione della vista di profilo nelle due metà. Segue il sinistro fino a F125 e poi il destro. La quota minima negativa indica un affondamento. Il grafico segue il bacino di B come indicatore del trasferimento del peso. Non misura le forze.

## Risultato e limiti

`verify.py` riapre il sorgente Blender, reimporta il GLB R02, riassegna le due azioni e valuta 97 vertici deformati per suola a 480 Hz. La deriva orizzontale è la distanza massima dal punto iniziale dello stesso vertice finché resta sotto la soglia di 2 mm dal piano. La misura si azzera all'uscita dalla fascia o all'inizio del tratto. Considera anche il rotolamento su punta o tallone. L'errore rispetto all'impronta a suola distesa è registrato separatamente in `B.plants`.

| Raccordo F120–146 | Deriva sinistra | Deriva destra | Quota minima |
|---|---:|---:|---:|
| A · 12 fotogrammi, fase destra a F128 | 16,505 mm | 314,696 mm | −12,065 mm |
| Fusione con la minore deriva massima fra 25 prove | 20,149 mm | 8,498 mm | −6,510 mm |
| B · ripartenza con appoggi corretti | 0,485 mm | 0,521 mm | −0,174 mm |

La prima riga descrive soltanto la fusione mostrata nel video. Il controllo [A.sensitivity](proof/checks.json) incrocia durate di 6, 9, 12, 15 e 18 fotogrammi con cinque allineamenti del destro fra F126 e F130. Il miglior risultato per la peggiore delle due derive è a 9 fotogrammi e F128. Nessuna delle 25 varianti è un'acquisizione del gioco. Nel video la misura «Punta sx» segue il vertice più avanzato a F120, anche se perde il contatto. Il valore è la massima distanza XY dalla sua posizione iniziale fino a F124, poi rimane visibile fino a F145. La punta sinistra si sposta di 28,292 mm in A e di 0,053 mm in B. La tabella considera invece tutti i vertici entro la fascia di appoggio.

[Prima revisione](https://github.com/eidolon-game/eidolon-main/tree/55cc24d00bd050b7b1b4cf3aeb70c07929b23ee8/ContentSource/KaelReentry) e revisione 2 misurate a 480 Hz. Nell'intera sequenza la deriva massima di B scende da 2,852 a 0,521 mm. Sul sinistro in frenata passa da 2,059 a 0,364 mm e sul destro prima dell'impulso da 2,852 a 0,247 mm. Nella seconda revisione il tallone sinistro finisce di avanzare prima del contatto che riapre la corsa. La rotazione del piede passa gradualmente da punta a tallone mentre la gamba è in aria. Una controprova a 960 Hz conferma il massimo di 0,521 mm. La quota minima di B sull'intero tratto è −0,364 mm a F114,375.

Le 17 ossa conservano le matrici di riposo. Root ferma e scala invariata. Le matrici rilette di B coincidono con quelle riassegnate al corpo importato. Tutte le matrici di B coincidono con la seconda revisione di #208 a 480 Hz fino a F120 compreso e per i due cicli finali. Su A lo scarto massimo per componente resta sotto 0,000001. Nessun incrocio rilevato tra gli stivali o tra polsini e busto a 60 Hz. In B la verifica mani contro zone selezionate di panno, cuoio, pelle e spalline a 120 Hz non ha rilevato incroci. Controllo separato locale dell'orlo contro le pareti degli stivali con lo stesso metodo di [#208](https://github.com/eidolon-game/eidolon-main/blob/3a5be88daa39874aa0e137aac2926f11a76a337c/ContentSource/KaelContinuity/README.md). Incroci su 219 fotogrammi su 219 su R02 e nessuno su Fit. Le matrici e le suole di B coincidono nei 1 745 campioni di entrambi i modelli. Fit rimane fuori dal repository. Restano fuori le altre coppie, gli ostacoli e gli intervalli tra campioni.

**Conservare le chiavi di contatto.** Il test di riduzione di [#230](https://github.com/eidolon-game/eidolon-main/pull/230) su una copia temporanea di B perde 31 campioni di appoggio a 30 Hz e 14 a 60 Hz su una griglia di misura a 480 Hz. Il minimo a 30 Hz è −17,235 mm all'atterraggio. Mantenendo le chiavi del bacino e della gamba interessata a 240 Hz durante ogni appoggio e per mezzo fotogramma ai due estremi, con il resto a 60 Hz, nessun campione viene aggiunto o perso. La prova usa 24 253 chiavi scalari. Il sorgente ne conserva 58 491 per azione. Verificare separatamente la compressione reale e gli intervalli in volo.

## Cosa confermare in gioco

[MoveForward](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.cpp#L404-L409) invia la richiesta di movimento con controller attivo e personaggio vivo. Non attende che termini la posa. [Dodge](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.cpp#L571-L579) ha condizioni proprie. F120 è il momento scelto per W, distinto dalla [soglia nominale per una seconda Q](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7964404758).

Qui la velocità esterna alla pressione è ancora 322,88 cm/s. Cresce fino a 400 cm/s in 0,10 s con una curva cubica integrata. Rispetto alla variante senza W, a F121 Kael è 5,94 mm più avanti, a F124 la differenza è 94,94 mm e a F128 arriva a 329,35 mm. L'indicatore dei millisecondi nel filmato parte da W simulata e segue il tempo della sequenza anche al rallentatore. I 26 fotogrammi del raccordo non rappresentano una finestra di blocco del controllo.

- **Sviluppo** deve confermare velocità effettiva, direzione, montage, spostamento esterno, marker e interruzioni prima dell'export. Provare anche W anticipata o ritardata, rilascio e cambio di direzione.
- **Qualità** può confrontare prima il ritmo a 1×, poi F124 e F128 a ⅓× e infine la diversa risposta di #208 senza W.
- **Brendon**, terminato il collaudo corrente, può concordare formato, frequenza e compressione. Poi verificare import, aggancio, primo input, primo cambiamento di velocità e prima posa visibile in UE 5.9.0.

Nessun export di gioco o test Unreal eseguito. Nessuna modifica a capsule, combat, input o collisioni. Rattoppo nella chat “Create animated zombie assets” non era accessibile per un confronto diretto.

## Riprodurre la prova

Usare una copia dedicata con il commit di #208 disponibile. Il generatore riscrive i file della prova. Il solo [pilota pubblico autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) va in una directory esterna indicata dal percorso assoluto PILOT_DIR, come Kael.glb. Eseguire da ContentSource/KaelReentry.

~~~sh
sha256sum -c SHA256SUMS
WORK="$(mktemp -d "${PILOT_DIR}/reentry.XXXXXXXX")"
BASE=3a5be88daa39874aa0e137aac2926f11a76a337c
git show "$BASE:ContentSource/KaelContinuity/Kael.blend" > "$WORK/Kael.blend"
git show "$BASE:ContentSource/KaelContinuity/motion.py" > "$WORK/reference.py"
git show "$BASE:ContentSource/KaelContinuity/review.py" > "$WORK/stage.py"
blender -b -t 4 --python-exit-code 1 -P motion.py -- "$PILOT_DIR/Kael.glb" "$WORK"
blender -b -t 4 --python-exit-code 1 -P verify.py -- "$PILOT_DIR/Kael.glb" "$WORK"
python -B review.py "$WORK"
~~~

Linux, Blender 4.3.2 con NumPy e SciPy, Python 3.12, NumPy, Pillow, ModernGL con EGL, Open Sans e FFmpeg con libx264. La scena completa Reentry_R02.blend rimane in WORK per la revisione interna. Il sorgente Git contiene armatura e due azioni. Nuove serializzazioni o codifiche possono avere impronte diverse. Le riprese applicano le matrici Blender ai triangoli e alle texture originali del pilota con luce di studio. Vista posteriore a 3,50 m e vista laterale a tre quarti riprese da #208. Con i fotogrammi già disponibili, aggiungere --compose prima di WORK.
