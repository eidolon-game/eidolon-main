# Le tre prove di casa Veyr

[Scena riapribile](studio.blend) · [Avvicinamento e ispezione](proof/game.mp4) · [Dettaglio della postura](proof/close.mp4) · [Controlli](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** per le tre ispezioni di ch_02_sc_007, a casa già pronta e dopo la conferma dell'incontro. Studio di movimento e di camera a C6. Nessun comando di raccolta, nessuna rotazione del registro, nessuna modifica alle prove già lette in partita. Le posizioni degli oggetti provengono dal [catalogo di Prima Discesa](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/docs/studio/production/prima-discesa-catalogo-3d.md). Le dimensioni del tavolo e delle due sedie provengono dal kit. Le loro superfici sono ingombri di studio.

![A e B per disegno, abiti, registro e uscita anticipata](proof/contact.jpg)

## Cosa guardare

Il confronto riguarda la postura, l'orientamento al reperto e il ritorno al controllo. A tiene la posa d'arresto di #212. B muove il bacino fino a 40 mm, distribuisce la flessione tra dorso e torace e accompagna la lettura con testa, spalle e polsi. Lo sguardo torna alla posizione provvisoria di chi risponde. Gli oggetti rimangono sulla superficie d'appoggio. Non sono presenti i rig della famiglia, il testo localizzato o la logica di salvataggio.

| Battute e reperto | Punti della superficie controllati | Scarto a F93 del caso principale A → B | Varianti di ingresso X, Y in cm e orientamento |
|---|---|---|---|
| J · 001–002, [disegno](https://github.com/eidolon-game/eidolon-main/issues/155) | Volto della figura grande, poi tratto azzurro della spada | 36,45° → 0,79° | −107, −103, 148° · −132, −86, 130° · −95, −114, 150° |
| K · 003–004, [abiti](https://github.com/eidolon-game/eidolon-main/issues/157) | Lino della manica destra e bordo ricamato del polsino | 44,38° → 0,36° | 129, −99, −94° · 144, −138, −112° · 115, −122, −107° |
| L · 005–006, [registro](https://github.com/eidolon-game/eidolon-main/issues/158) | Tre punti da sinistra a destra nel campo riservato della pagina destra | 39,70° → 0,32° | 110, −99, −149° · 134, −88, −128° · 99, −115, −151° |

Assegnare al rig Kael R02 17 la traccia A o B e a Percorso l'azione Mondo dello stesso suffisso. Centro è l'ingresso principale di J. Gli altri due si chiamano K e L. Per ciascuna lettera sono disponibili anche Lato ed Esci, con angoli e distanze propri. In ciascun video le tre sequenze principali occupano 180 fotogrammi ciascuna. Seguono le tre interruzioni da F57 a F140 locale. Dopo la visione a 30 fps si ripete tutto a ⅓×. Nello studio si rilascia a F137 e si riprende la svolta a F149. In Esci si rilascia a F94 e si riprende a F106. La [regia](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/docs/studio/art/animation/first_descent_shots.json) lascia il tempo delle risposte all'interazione.

### Orientamento e camera

Per F63, F79 e F93 delle nove varianti si confrontano asse della testa e raggi dalle due cornee. Il secondo controllo avanza di 3 cm lungo il raggio per uscire dalla cornea e include il resto della pelle. Si verifica il primo triangolo incontrato con materiale e coordinate UV0 ricostruite per interpolazione baricentrica. Su J si verifica il disegno nelle due zone della texture, su K il passaggio da Linen a Braid, su L il materiale Folio, U crescente entro 0,19–0,80 e V entro 0,43–0,57. Nessun nome, numero o carattere fittizio. Su ogni lato 27 riscontri su 27. Come nella [Gilda](../Guild/README.md), il massimo consentito è 3° dal punto medio e 4° per lato per l'ampiezza dei due occhi. Picco per lato 2,31°. Lo scheletro non consente di animare le pupille.

La camera libera simulata mantiene braccio di 350 cm, scarto di 45 cm, campo orizzontale di 90° e formato 16:9. Nelle tre mire di ciascun percorso il primo impatto corrisponde al reperto solo 3 volte su 27 da ciascuna spalla. Al taglio di esame, F57–104, il video passa a 50 mm. In A si usano le posizioni d'ispezione del catalogo. In B si avvicina la camera del 15% della distanza al punto centrale conservando asse e focale. I raggi utili passano da 21 a 27 su 27. Il 6% lascia cinque sovrapposizioni. Il 15% è il primo dei quattro avanzamenti campionati che libera tutti i riferimenti. Questa è una **proposta di ripresa**. Nessuna modifica alla camera UE.

La seconda verifica incrocia entrambe le pose con entrambe le distanze della camera per isolare le due variabili. Per ogni fotogramma del taglio traccia i tre riferimenti di mira, inclusi quelli ripetuti, e controlla il centro e gli angoli del piano vicino. Il ritaglio di proiezione a 5 cm può far sparire nei video un pezzo di volto che interseca l'asse. Il dato geometrico resta nei controlli anche quando la pagina sembra libera. Nelle uscite J ed L dalla camera originaria la prima superficie incontrata in A è a 7–11 mm su parte delle mire. Il video segnala il viso sull'asse anche se il primo piano si trova prima del limite di proiezione. Sui 2.592 raggi verso gli oggetti per distanza, 528 sono interrotti a distanza piena e nessuno al 15% di avanzamento. I cinque raggi ausiliari sul piano vicino incontrano il volto 783 volte nella prima posizione e zero nella seconda. L'esito riguarda i punti provati e lascia aperta la collisione continua del volume della camera.

### Ripresa e regressioni

Il test riapre la scena e cambia realmente le azioni nelle sei permutazioni di J, K e L. Per ciascun ordine interrompe ogni reperto, lo riseleziona e alla fine ripete tre volte il primo. Nei nove campioni di ciascuna delle 54 selezioni la posa coincide con la traccia originale. Le matrici dei reperti e dei supporti restano identiche. Il test copre la selezione delle azioni. Spostamenti tra un punto e l'altro, conferma delle battute e persistenza richiedono la stanza interattiva.

I test della Gilda usano chiavi a 120 Hz, verifica a 240 Hz e soglia di riapertura di 0,000005 sui coefficienti. Entro 2 mm dal suolo si segue ciascuno dei 97 vertici per suola. Deriva sotto 0,036 mm e affondo sotto 0,139 mm, con tolleranze 0,1 e 0,5 mm per l'interpolazione. Rimangono i limiti di 6 mm per i polsi, 12 mm per le caviglie e 1,5° di rotazione della testa per campione, superiori ai picchi del passo riusato. Il confronto visivo riusa fotogrammi con camera identica e differenze delle matrici inferiori a 0,000001. Le misure usano i dati di Blender.

A 60 Hz nessun incrocio nelle 82 coppie selezionate fra mani, viso, indumenti e gambe, esclusi gli strati sullo stesso stivale. Limite inferiore di 53,35 mm fra i volumi delle 17 mesh di Kael e gli intervalli dei triangoli di oggetti e supporti. La soglia di 35 mm supera due avanzamenti a 87,2 cm/s in un campione a 60 Hz. Restano da verificare la capsula del giocatore, i mobili definitivi e il corpo di chi parla.

Sviluppo, Regia e Brendon, in copia separata a 30 e 60 fps verificare entrambi i lati del tavolo, le due lingue, la ripresa prima della risposta, la rilettura di J, l'ordine L prima di J, il fallimento di scrittura e l'abilitazione di M solo dopo tre conferme distinte. La funzione Advance isolata consente di proporre il passaggio C6–C7 con l'evento finale corretto. Non collauda le tre ricevute, la scelta o il salvataggio.

### Ripetere

Copia della bozza #208, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. W è una cartella esterna assoluta esistente. Collocare il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Verificare le impronte prima di rigenerare. La serializzazione Blender può variare. Reperti_R02.blend ricostruisce anche la pelle.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:ContentSource/FirstDescentVeyrDrawing/SM_Veyr_Disegno.glb > "$W/Drawing.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:ContentSource/FirstDescentVeyrClothes/SM_Veyr_Abiti.glb > "$W/Clothes.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:ContentSource/FirstDescentVeyrRecord/SM_Veyr_Nascite.glb > "$W/Record.glb"
git show 7b843f896cca25a83cd39648a95be9f93de57015:ContentSource/KaelPivot/Pivot.blend > "$W/Pivot.blend"
git show 7b843f896cca25a83cd39648a95be9f93de57015:ContentSource/KaelPivot/motion.py > "$W/legs.py"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Quest/EidolonFirstDescentRules.h > "$W/Rules.h"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--study" "--hit Centro" "--hit J_Lato" "--hit J_Esci" "--hit K" "--hit K_Lato" "--hit K_Esci" "--hit L" "--hit L_Lato" "--hit L_Esci" "--space" "--sight" "--detail" "--reading" "--replay" "--assemble"
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
