# Kael R02 · tornare a correre durante il recupero

[Vista ravvicinata](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Quattro pose A/B](proof/contact.jpg) · [Misure](proof/checks.json) · [Manifest](manifest.json) · [Riserva #231](https://github.com/eidolon-game/eidolon-main/issues/231)

A F120 Kael è ancora basso dopo la schivata. Cosa succede alla punta sinistra se il giocatore chiede di avanzare subito? Guardare tra F120 e F132, da 2,00 a 2,20 s. Nella ripetizione a un terzo della velocità lo stesso intervallo va da 9,63 a 10,23 s.

![Due uscite dal recupero con lo stesso movimento esterno](proof/contact.jpg)

## Leggere la ripresa

In entrambe le metà Kael usa il corpo pilota e l'azione B di [#208](https://github.com/eidolon-game/eidolon-main/pull/208) fino a F120 incluso. La stessa richiesta W e la stessa traiettoria alimentano entrambe le versioni. Il tratto di ripartenza è un'ipotesi di studio. La preview e99cb82 non esegue questi due raccordi.

- **A** usa una fusione locale di 0,20 s tra il recupero a riposo e la corsa di #208. La fase d'ingresso porta il destro a terra a F128 nella corsa di destinazione. La miscela segue 3u² − 2u³. I quaternioni percorrono il ramo corto con interpolazione lineare normalizzata.
- **B** mantiene a terra la punta sinistra mentre si alza il tallone, muove il bacino verso il nuovo appoggio e rallenta il tallone destro prima del contatto. La catena di ogni gamba è risolta analiticamente, senza cambiare la lunghezza delle ossa. Le braccia compensano il movimento delle spalle. Le dita rimangono solidali alla mano.
- **Per vedere l'esito senza W**, confrontare la metà B di questo studio con la metà B di [#208 allo stesso tempo](https://github.com/eidolon-game/eidolon-main/blob/0c373f7dd3cca067172fe3ba43138d38cf60edf8/ContentSource/KaelContinuity/proof/close.mp4) fino a F168. Lì Kael torna a riposo. Qui riparte in avanti.

| F a 60 Hz | Comando e appoggi nella versione B |
|---|---|
| 0–72 | Due cicli consecutivi di corsa a 400 cm/s |
| 72–102 | Il sinistro frena. Arresto a F84 e passaggio di peso a destra da F85 |
| 102–120 | Q e impulso in avanti. Primo campione sul sinistro a F114,25 |
| 120 | W mentre il bacino è a 64,26 cm e si trova 7,90 cm verso sinistra |
| 124 | Fine della spinta sulla stessa punta. In A la suola è già a 23,17 mm dal suolo |
| 124,5–127,5 | Entrambi i piedi superano i 2 mm dal piano |
| 128–139 | Tallone destro, carico a F132 con bacino a 75,1 cm e 3,9 cm verso destra, poi spinta |
| 146–218 | Due cicli identici a quelli iniziali. F218 chiude il raccordo e resta escluso dai video |

Il turchese indica il sinistro, l'ambra il destro. L'anello rimane sulla posizione media della suola al primo fotogramma intero del contatto rilevato. Da F112 a F145 il riquadro mostra la stessa regione della vista di profilo nelle due metà. Segue il sinistro fino a F125 e poi il destro. La quota minima negativa indica un affondamento. Il grafico segue il bacino di B come indicatore del trasferimento del peso. Non misura le forze.

## Risultato e limiti

`verify.py` riapre il sorgente Blender, reimporta il GLB R02, riassegna le due azioni e valuta 97 vertici deformati per suola a 240 Hz. La deriva orizzontale è la distanza massima dal punto iniziale dello stesso vertice finché resta sotto la soglia di 2 mm dal piano. La misura si azzera all'uscita dalla fascia o all'inizio del tratto. Considera anche il rotolamento su punta o tallone. L'errore rispetto all'impronta a suola distesa è registrato separatamente in `B.plants`.

| Raccordo F120–146 | Deriva sinistra | Deriva destra | Quota minima |
|---|---:|---:|---:|
| A · 12 fotogrammi, fase destra a F128 | 15,771 mm | 329,685 mm | −12,065 mm |
| Fusione con la minore deriva massima fra 25 prove | 18,383 mm | 0,692 mm | −7,962 mm |
| B · ripartenza con appoggi corretti | 0,589 mm | 0,397 mm | −0,0006 mm |

La prima riga descrive soltanto la fusione mostrata nel video. Il controllo [A.sensitivity](proof/checks.json) incrocia durate di 6, 9, 12, 15 e 18 fotogrammi con cinque allineamenti del destro fra F126 e F130. Il miglior risultato per la peggiore delle due derive è a 9 fotogrammi e F129. Nessuna delle 25 varianti è un'acquisizione del gioco. La soluzione B mantiene la punta sinistra entro 0,0004 mm dalla posizione di F120 fino a F124. Sull'intera sequenza il massimo nella fascia di 2 mm resta 1,911 mm, allo stacco precedente la schivata di #208.

Le 17 ossa conservano le matrici di riposo. Root ferma e scala invariata. Le matrici rilette di B coincidono con quelle riassegnate al corpo importato. Rispetto a #208 la differenza massima per componente resta sotto 0,000001 sia all'inizio, fino a F120, sia nei due cicli finali. Nessun incrocio rilevato tra gli stivali o tra polsini e busto a 60 Hz. In B la verifica mani contro zone selezionate di panno, cuoio, pelle e spalline a 120 Hz non ha rilevato incroci. Restano fuori le altre coppie, gli ostacoli e gli intervalli tra campioni.

**Conservare le chiavi di contatto.** Il test di riduzione di [#230](https://github.com/eidolon-game/eidolon-main/pull/230) su una copia temporanea di B perde 15 campioni di appoggio a 30 Hz e 11 a 60 Hz. Il minimo a 30 Hz è −16,58 mm all'atterraggio. Mantenendo le chiavi del bacino e della gamba interessata a 240 Hz durante ogni appoggio e per un campione ai due estremi, con il resto a 60 Hz, nessun campione viene aggiunto o perso. La prova usa 23 799 chiavi scalari. Il sorgente ne conserva 58 491 per azione. Verificare separatamente la compressione reale e gli intervalli in volo.

## Cosa confermare in gioco

[MoveForward](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.cpp#L404-L409) invia la richiesta di movimento con controller attivo e personaggio vivo. Non attende che termini la posa. [Dodge](https://github.com/eidolon-game/eidolon-main/blob/e99cb82/Source/Eidolon/EidolonCharacter.cpp#L571-L579) ha condizioni proprie. F120 è il momento scelto per W, distinto dalla [soglia nominale per una seconda Q](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7964404758).

Qui la velocità esterna alla pressione è ancora 322,88 cm/s. Cresce fino a 400 cm/s in 0,10 s con una curva cubica integrata. Il percorso cambia nell'intervallo F120–121. I 26 fotogrammi del raccordo non rappresentano una finestra di blocco del controllo.

- **Sviluppo** deve confermare velocità effettiva, direzione, montage, spostamento esterno, marker e interruzioni prima dell'export. Provare anche W anticipata o ritardata, rilascio e cambio di direzione.
- **Qualità** può confrontare prima il ritmo a 1×, poi F124 e F128 a ⅓× e infine la diversa risposta di #208 senza W.
- **Brendon**, terminato il collaudo corrente, può concordare formato, frequenza e compressione. Poi verificare import, aggancio, primo input, primo cambiamento di velocità e prima posa visibile in UE 5.9.0.

Nessun export di gioco o test Unreal eseguito. Nessuna modifica a capsule, combat, input o collisioni. Rattoppo nella chat “Create animated zombie assets” non era accessibile per un confronto diretto.

## Riprodurre la prova

Usare una copia dedicata con il commit di #208 disponibile. Il generatore riscrive i file della prova. Il solo [pilota pubblico autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) va in una directory esterna indicata dal percorso assoluto PILOT_DIR, come Kael.glb. Eseguire da ContentSource/KaelReentry.

~~~sh
sha256sum -c SHA256SUMS
WORK="$(mktemp -d "${PILOT_DIR}/reentry.XXXXXXXX")"
BASE=0c373f7dd3cca067172fe3ba43138d38cf60edf8
git show "$BASE:ContentSource/KaelContinuity/Kael.blend" > "$WORK/Kael.blend"
git show "$BASE:ContentSource/KaelContinuity/motion.py" > "$WORK/reference.py"
git show "$BASE:ContentSource/KaelContinuity/review.py" > "$WORK/stage.py"
blender -b -t 4 --python-exit-code 1 -P motion.py -- "$PILOT_DIR/Kael.glb" "$WORK"
blender -b -t 4 --python-exit-code 1 -P verify.py -- "$PILOT_DIR/Kael.glb" "$WORK"
python -B review.py "$WORK"
~~~

Linux, Blender 4.3.2 con NumPy e SciPy, Python 3.12, NumPy, Pillow, ModernGL con EGL, Open Sans e FFmpeg con libx264. La scena completa Reentry_R02.blend rimane in WORK per la revisione interna. Il sorgente Git contiene armatura e due azioni. Nuove serializzazioni o codifiche possono avere impronte diverse. Le riprese applicano le matrici Blender ai triangoli e alle texture originali del pilota con luce di studio. Vista posteriore a 3,50 m e vista laterale a tre quarti riprese da #208. Con i fotogrammi già disponibili, aggiungere --compose prima di WORK.
