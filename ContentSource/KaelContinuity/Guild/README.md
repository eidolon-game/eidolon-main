# Il rapporto alla Gilda · Kael R02, banco e registro

[Blender](studio.blend) · [Camera a spalla](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS)

**Verificato in Blender** per le pose di Kael sul banco. Nessun export. D–E della [regia](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/docs/game/prima-discesa-regia-cinque-minuti.md), rapporto dopo il ritorno C5. Il banco di #139 porta il registro aperto di #141 a (−33, −6, 105) cm, rotazione 7°. Gesto del funzionario e passaggio del rapporto richiedono la controparte, il documento e una decisione sulla presa. Il registro rimane sul banco.

![Confronto fra attesa e risposta](proof/contact.jpg)

## Regia della prova

La variante A arresta il passo di #212 a F150 del sorgente. B lavora solo nella sosta. Sul passo in entrata e sulla svolta di 90° in uscita le due pose coincidono entro 0,000001 per coefficiente. Le gambe reggono il peso mentre il bacino si sposta fino a 37 mm. Lo sguardo anticipa il busto di quattro fotogrammi. La spalla sinistra precede la destra, mani e avambracci accompagnano la domanda su casa. Kael guarda il registro, alza la testa verso il funzionario, la abbassa al ricordo del mal di testa e si orienta al corridoio prima di tornare a chi parla. Il funzionario e il corridoio sono coordinate provvisorie, visibili come valori in build.py. La direzione misurata segue la rotazione di Head e parte dal centro fra le due cornee, senza occhi o labiale animati.

Simulazione con R02 a 17 giunti, camera a spalla da 3,50 m, 45 cm di scarto, 90° orizzontali su 16:9 e dettaglio laterale. In ciascun video il caso centrale è ripetuto a un terzo della velocità. Otto secondi di movimento, marker locali di posa per le cinque battute. In [ch_02_sc_005](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/docs/studio/art/animation/first_descent_shots.json) sono previsti due campi da 50 e 65 mm su 420 fotogrammi indicativi. Mantenere le pause interattive e tutto il parlato localizzato. Tempi di attesa, sincronia e riprese narrative restano da collaudare.

| Caso | Arresto locale in cm, yaw | Corridoio a F134, scarto A → B | Distanza minima garantita dal banco nei campioni B |
|---|---|---|---|
| Centro | −21, −98, 180° | 41,95° → 0,15° | 185 mm |
| Obliquo | −46, −106, 169° | 46,61° → 0,17° | 260 mm |
| Vicino | −8, −85, 192° | 34,64° → 0,11° | 50 mm |
| Rinuncia | −21, −98, 180° | esce prima dell'indicazione | 185 mm |

Assegnare al rig A o B e a Percorso l'azione Mondo con il medesimo suffisso. La centrale B è attiva. In Rinuncia la distensione parte a F104 e riprende la svolta a F116, invece di F210. Al nuovo ingresso si può rieseguire Centro. Il tragitto di rientro e un'interruzione libera a qualsiasi fotogramma restano da provare. Nessuna attesa imposta ai comandi.

### Criteri e limiti

- Posa a 120 Hz, riesame a 240 Hz del rig pubblicato e della copia con pelle. Tolleranza di riapertura 0,000005 sui coefficienti per precisione singola. La deriva dal primo campione di ciascun intervallo entro 2 mm dal piano riguarda gli stessi 97 vertici per suola. Richiesti meno di 0,1 mm di deriva e 0,5 mm di affondo per la discretizzazione del passo. Massimi in B 0,036 e 0,139 mm.
- Nei punti di mira espliciti occorrono meno di 3° di scarto, pari a circa 5 cm a un metro e compatibili con il cenno residuo a fine frase. Escluso il gesto a testa bassa durante il dolore. Partendo dal perno del collo, una prima versione lasciava fino a 12,88° dal singolo occhio verso il registro. B compensa lo spostamento del centro degli occhi durante la rotazione. Due raggi dalle cornee deformate incontrano prima il registro a F59 e nessun arredo verso le altre mire. Limite per singolo occhio 4° per includere lo scarto fra i due lati del viso. Picco osservato 2,89°. Picchi a 240 Hz sotto 1,5° di rotazione della testa e 6 e 12 mm di spostamento locale di polsi e caviglie, margine rispetto al perno e al passo originali da 0,91°, 4,17 e 8,90 mm. Nessun vincolo sul moto degli occhi.
- A 60 Hz nessun incrocio in 82 coppie selezionate fra mani, polsini, vestiti, viso e gambe opposte. Esclusi gli strati sullo stesso stivale. Per ciascun triangolo degli arredi si confrontano gli intervalli con l'involucro delle 17 mesh di Kael. Sotto i 50 mm si stringe l'involucro con tutti i vertici deformati. Margine richiesto 35 mm, oltre il doppio dell'avanzamento in un campione a 87,2 cm/s. Il controllo discreto lascia fuori capsula, spada e movimenti imprevisti fra campioni.
- Il test C++ isolato esegue dodici combinazioni su Advance, dichiarate in verify.py. A C5 non passa una seconda iscrizione. Il riposo valido può già avanzare a C6. Anche il [codice di Valdris](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp) associa C5 al dormitorio. Sviluppo e Regia devono definire il vincolo del rapporto di sessione e la ripresa al banco. Brendon, in copia separata a 30 e 60 fps, provare portata e visuale, ritiro prima della 005, ripetizione, nuovo ingresso a C5 e riposo senza duplicare premi. Nessuna verifica del salvataggio o del gameplay in questo pacchetto.

### Ripetere

Copia della bozza #208, Blender 4.3.2 Linux con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. W è una cartella esterna assoluta esistente. Collocare il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Verificare le impronte prima di rigenerare. La serializzazione Blender può variare. Gilda_R02.blend ricostruisce anche la pelle.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git show c86348d4f3979f2aada21353f7a402f353cf881e:ContentSource/ReviewGuildDesk/GuildDesk.glb > "$W/Desk.glb"
git show 35eac87ef53e0a6466f2b3b37e7c10b2f99f2117:ContentSource/ReviewGuildLedger/GuildLedger.glb > "$W/Ledger.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show 7b843f896cca25a83cd39648a95be9f93de57015:ContentSource/KaelPivot/Pivot.blend > "$W/Pivot.blend"
git show 7b843f896cca25a83cd39648a95be9f93de57015:ContentSource/KaelPivot/motion.py > "$W/legs.py"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Quest/EidolonFirstDescentRules.h > "$W/Rules.h"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--study" "--hit Centro" "--hit Obliquo" "--hit Vicino" "--hit Rinuncia" "--space" "--sight" "--assemble"
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
