# Kael · una svolta a sinistra senza fermarsi

[Vista ravvicinata](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Azione Blender](Arc.blend) · [Misure](proof/checks.json) · [Riserva #225](https://github.com/eidolon-game/eidolon-main/issues/225)

![Partenza, passaggio del carico in curva e frenata di Kael R02](proof/contact.jpg)

**Guarda il destro fra 10,23 e 10,74 s.** In A si sposta rispetto all'impronta ambra mentre il corpo gira. In B il sinistro tiene la linea interna e il destro disegna un passo più lungo all'esterno. A 10,50 s i due piedi si trovano a terra per il passaggio del carico. Nel rallentatore la stessa posa è al secondo 46,50.

La [prova di 15 secondi](../../docs/studio/production/handoff/00-prova-movimento.md) segue Kael R02 su un piano libero. Il filmato ripete la sequenza continua prima a 1× e poi a ⅓×, con luce, tempi, percorso e camere comuni alle due versioni. La svolta sul posto e il salto di [#212](https://github.com/eidolon-game/eidolon-main/pull/212) sono una prova separata.

- **A** ricostruisce [la selezione di Idle e Walk](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L210-L221) della preview sul pilota pubblico R02. Soglia 5 cm/s, frequenza fra 0,35 e 2× rispetto a 87,2 cm/s. Al cambio di azione si riparte dalla prima posa. Il confronto usa la stessa traiettoria simulata di B.
- **B** conserva le 17 ossa e riprende respirazione e oscillazione delle braccia da R02. La testa anticipa la svolta, il torace segue, il bacino si sposta sul sostegno. Il controllo analitico delle due gambe di #212 risolve le pose rispetto alle impronte nel mondo. Le rotazioni e la traslazione del bacino sono registrate nell'azione. Nessun cambio di scala, assi, nomi o pesi. Nessuna curva sulla Root.

## Come leggere le impronte

Il riquadro dall'alto segue la posizione dell'attore mantenendo fisso l'orientamento del mondo. Una casella misura 25 cm. Il punto bianco segue la proiezione del bacino. Turchese per il sinistro e ambra per il destro. Il riempimento fissa la sagoma della suola al primo fotogramma intero del contatto rilevato. Il profilo bianco mostra dove si trova ora. Durante il volo del piede rimane solo il profilo colorato. Il normale cambio di inclinazione fra tallone e punta modifica la proiezione.

Sul piano 3D l'anello resta sull'impronta iniziale. Il punto colorato segue la media dei vertici entro 0,75 mm dalla quota più bassa quando la suola è vicina al terreno. Può essere coperto dallo stivale. Il grafico indica la quota del bacino in B. Sono riferimenti cinematici. Massa, forze e pressione al suolo restano sconosciute.

| Frame a 60 Hz | Movimento e verifica in B |
|---|---|
| 0–180 | Respiro, entrambi i piedi a terra. Il bacino è a 92 cm alla partenza e alla chiusura del ciclo. |
| 180–240 | Il bacino passa 5,98 cm a destra e scende a 88,1 cm a F210, prima di avanzare. Si alza il sinistro. Il suo tallone arriva a F240 e il destro si stacca a F245. |
| 300–540 | Quattro cicli da 87,2 cm a 87,2 cm/s. Passi alternati ogni 30 frame, con 5 frame di sovrapposizione degli appoggi. Tallone, pianta, spinta sull'avampiede. |
| 540–720 | Tre cicli in curva per 261,6 cm, velocità costante. Il sinistro sostiene da F600 a F635, piatto da F606 a F625. Il bacino è 5,41 cm verso sinistra a F615. Il destro arriva a F630 e sostiene fino a F665. A F645 il bacino è 3,49 cm verso destra. |
| 630 | Attore a 45°, testa a 64,17°, torace a 54,58°, bacino a 50,94°. Per osservare l'anticipo a 1× confrontare il bordo delle spalle con l'orientamento delle suole. |
| 720–750 | Frenata sul sinistro in 21,8 cm. Il bacino scende a 86,7 cm a F726, poi si sposta 5,2 cm verso sinistra a F736. Il destro arriva a F750 a velocità nulla. |
| 750–900 | Rientro del bacino fra gli appoggi. Ripresa di Idle da F782. La posa locale a F900 coincide entro tolleranza con F0. L'attore ha percorso 7,412 m e cambiato direzione. |

## Risultati fuori motore

Blender 4.3.2, riapertura di Arc.blend e assegnazione dell'azione a un import pulito di Kael.glb. Matrici di riposo identiche. Scarto massimo fra sorgente e riassegnazione nullo a 120 Hz. A 240 Hz la Root resta ferma. Scarto massimo fra le matrici dei cicli F300–360 e F360–420 inferiore a 0,0000009. Alla giunzione F900/F0 inferiore a 0,00000004. Lo scarto massimo di quota del bacino fra due frame a 60 Hz è 0,34 cm.

Per ciascuno dei 97 vertici deformati di ogni suola si misura la distanza XY dal primo campione di ogni intervallo continuo sotto i 2 mm di quota, con traiettoria e rotazione esterne applicate. Per la sola curva gli intervalli vengono tagliati a F540 e F720 prima della misura. I massimi dei due casi possono cadere su vertici e istanti diversi. Il dettaglio è in `arc_worst_vertex`. I contatti rilevati per prossimità in `detected_contacts` includono i bordi dell'appoggio e possono precedere i marker intenzionali di `contact_windows`.

| Riscontro a 240 Hz | A | B |
|---|---:|---:|
| Deriva massima sull'intera prova | 218,742 mm | 0,198 mm |
| Curva, sinistro | 82,934 mm | 0,198 mm |
| Curva, destro | 102,382 mm | 0,196 mm |
| Quota minima delle suole | −0,5649 mm | −0,0352 mm |

Nella curva il massimo di A è sul vertice 91 del destro da F613,50 a F644,25. In B è sul vertice 93 del sinistro da F605,25 a F635,25. In B almeno una suola rimane in appoggio per tutta la prova. Durante le finestre a pianta piena la deriva massima di B è 0,01709 mm. Il vertice più basso, confrontato con se stesso a pianta piena, si scosta al massimo di 0,02106 mm nelle finestre di carico previste.

Nella prima prova gli stivali si intersecavano a F614–615 e le mani toccavano i pantaloni in 11 pose. La correzione apre il passo esterno del destro di altri 32 mm al massimo e sposta lateralmente le braccia fino a 3,2°. Dopo la correzione, a 60 Hz, nessuna intersezione BVH fra gli stivali, fra polsini e centro della camicia o, per B, fra le mani e le zone selezionate di pantaloni, cintura e cuoio. Il controllo non copre gli altri strati, le dita individuali, la perdita di volume o il terreno di gioco.

## Uso in gioco ancora da concordare

**Sviluppo** · Confermare traslazione e rotazione esterne, 87,2 cm/s, rampe di mezzo secondo, marker Plant/Lift, transizioni e interruzioni a metà passo o curva. Il carico da F180 a F210 è preparato per la ripresa. Non va imposto come ritardo all'input. Anche l'assestamento dopo F750 deve poter cedere al primo comando valido. Latenza, altre velocità e arresti anticipati restano da provare. Capsule, collisioni, controlli e combattimento invariati.

**Qualità** · Esaminare a 1× partenza, incrocio a F614, sguardo e arresto. A ⅓× confrontare le impronte e l'assestamento delle spalle. Il filmato di Rattoppo non era accessibile per un confronto diretto.

**Brendon** · Dopo il collaudo corrente, concordare formato, assi, scheletro, frequenza e compressione prima dell'export. In UE 5.9.0 verificare separatamente import, aggancio al pawn e ripresa dalla camera di gioco con telemetria delle suole e dei comandi. Restano aperti il terreno irregolare, i cambi di luce, i materiali, la spada e la compatibilità con R03Fit. Export per il gioco, import UE e prova in partita in attesa.

## Riproduzione

Linux Cloud, Blender 4.3.2 con NumPy e SciPy, Python 3.12, NumPy 2.3.5, ModernGL 5.13 con EGL, Pillow 13, Open Sans e FFmpeg 7.1.5 con libx264. Il visualizzatore usa le matrici valutate in Blender e i triangoli pesati di R02 con materiali semplificati. Unica luce di studio fissa nel mondo. Origine (0, 0), avanti −Y, alto +Z, arrivo (1,8011, −6,1611) m. La funzione `path(f)` in motion.py fornisce il moto esterno, escluso dalla sorgente sul posto.

Le camere seguono la rotazione dell'attore. Vista posteriore a 3,50 m longitudinali, scarto laterale 45 cm, quota 1,56 m, campo verticale 58,72° equivalente a 90° orizzontali in 16:9 con inquadratura laterale ridotta per il confronto. Vista vicina obliqua con campo verticale 40,10°. File 1600 × 960, 30 fps, frame pari F0–898 e poi tre ripetizioni di ciascuna posa. F900 serve al controllo di chiusura.

Operare in una copia di prova di questa directory. Servono gli oggetti Git delle PR #208 e #212 e [Kael.glb](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) conforme alle [licenze del pilota](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Impostare WORK a una directory assoluta vuota esterna al repository, con Kael.glb nella cartella superiore. Per misurare il file consegnato saltare il comando motion.py. La ricostruzione genera anche la scena di lavoro completa Arc_R02.blend in WORK. A parità di pose Blender può scrivere byte diversi.

```bash
set -eu
sha256sum -c SHA256SUMS
git show 7b843f896cca25a83cd39648a95be9f93de57015:ContentSource/KaelPivot/motion.py > "$WORK/pivot.py"
git show 0c373f7dd3cca067172fe3ba43138d38cf60edf8:ContentSource/KaelContinuity/review.py > "$WORK/base.py"
blender -b -t 4 --python-exit-code 1 -P motion.py -- "$WORK/../Kael.glb" "$WORK"
blender -b -t 4 --python-exit-code 1 -P verify.py -- "$WORK/../Kael.glb" "$WORK"
python -B review.py "$WORK"
```
