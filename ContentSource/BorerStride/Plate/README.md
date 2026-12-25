# Perforatore · passaggio del muscolo sotto la piastra destra

[Camera di studio](proof/game.mp4) · [Dettaglio](proof/close.mp4) · [Scena](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS) · [Movimento di riferimento](../Stop/README.md)

![Contatto con Kael, apertura, rilascio del tessuto e chiusura](proof/contact.jpg)

**Abisso 21, studio verificato in Blender.** La zampa destra posteriore passa attraverso il bordo della piastra già a riposo. Nel confronto A si mantengono le azioni di Stop. In B la parte alta del muscolo si abbassa e si allarga sotto il bordo. Quando la piastra si solleva il profilo si distende. L’apertura, il criterio di vulnerabilità e il primo passo di ritorno rimangono invariati.

## Risultati riaprendo la coppia

| Percorso | Arresto del centro | Istanti di incrocio in A | In B | Contatto di Stop riprovato |
|---|---:|---:|---:|---|
| Vicino, −9° | 207,78 cm | 307 su 605 | 0 | ginocchio a 0,232 mm |
| Passo a 49,42 cm/s | 488,89 cm | 404 su 702 | 0 | ginocchio a 0,249 mm |
| Obliquo, +9° | 488,89 cm | 404 su 702 | 0 | ginocchio a 0,255 mm |
| Parete e Q laterale | 207,78 cm | 307 su 605 | 0 | pietra a 0,250 mm |
| Uscita in Q | 770 cm | 500 su 798 | 0 | corsia libera |

In totale 1.922 istanti di incrocio in A su 3.412 controllati. Il conteggio usa i tempi di ogni posa a 60 Hz da F0 fino a tre fotogrammi dopo l'arrivo, più i due estremi frazionari di impatto e rientro e le due finestre di otto fotogrammi di apertura e chiusura a 1.200 Hz. Le durate apparenti del difetto nel video non vanno ricavate da questo totale. A 60 Hz soltanto, Passo ha 270 istanti di incrocio nella finestra di questo controllo. L'intervallo campionato in Stop comprendeva anche altri estremi frazionari.

## Raccordo

- In studio.blend sono conservati entrambi i rig a 17 ossa, la geometria del Perforatore e la risposta di Kael. La chiave di forma **Ventre del muscolo** è sul corpo. Cambia la posizione di 562 vertici sui 1.575 del muscolo. Solo sopra quota 1,12 m nello spazio di riposo. La correzione cresce con raccordo cubico fino a 65 mm lungo la direzione normalizzata (−0,65, 0,45, −1). Fra 7° e 60° di apertura della piastra si azzera gradualmente, recuperando la superficie del modello a dorso aperto. Parametri scelti sulla copia per avere a riposo una luce di 4,231 mm, tra 1 e 6 mm per consentire il movimento senza allontanare visibilmente i due profili. La misura è vertice-superficie nei due sensi, non un minimo esatto tra spigoli.
- La piastra conserva il perno e la rotazione del [manifest](../../MineBorer/manifest.json). Il confronto delle venti azioni di Stop controlla nomi, canali, chiavi e interpolazione lineare delle due armature e dei due percorsi. Impronte dei canali in actions. I 103 punti di appoggio restano fuori dal muscolo modificato. La deriva inferiore a 0,035 mm deriva dalla verifica a 720 Hz di Stop sulle medesime curve.
- Si misura tutta la zampa posteriore destra contro la piastra e l’attacco al tronco. L'attacco mantiene contatto. Si esaminano i triangoli modificati contro le altre regioni candidate. Nessuna nuova intersezione rilevata, nessun ribaltamento di normale fra campioni. Escursioni delle aree fra 0,444 e 2,189 volte la superficie di riposo arrotondando a tre decimali. Limiti da 0,30 a 2,25 come in Stop, inclusa la piega in Obliquo da riesaminare sul materiale di destinazione. Restano escluse le intersezioni all’interno di un singolo gruppo e gli intervalli non campionati.
- Verifica della superficie mostrata da Blender contro il calcolo dai pesi a 600 Hz sulle due transizioni, sugli estremi e su entrambe le versioni. Errore massimo per componente inferiore a 0,00052 mm su 1.670 pose. Soglia di 0,002 mm per posizione esterna e precisione singola. Errore ammesso di 0,0004 sul coefficiente tra chiavi, equivalente a 0,026 mm alla massima compressione. Alla base si ritrova il profilo chiuso entro 0,001 mm.
- Kael e l’ambiente sono ricontrollati sulle stesse 2.727 pose di Stop a 60, 600 e 6.000 Hz, compresa la punta del muso, per tutte e cinque le traiettorie. Identici anche i nove casi C++ isolati a 30, 60 e 120 Hz. Restano gli arresti preparati e la risposta di peso impostata prima dell’urto. La prova non copre il primo sweep imprevisto o la morte durante il rientro.

## Lettura

Il montaggio segue Passo a 30 fps, 1× e ⅓× da F45,659 a F375,659. La camera dietro Kael a 3,50 m, spostata di 45 cm e alta 1,56 m è quella di Stop. In questa vista il dorso è quasi interamente nascosto. Il dettaglio segue l'attacco destro del muscolo e riporta il numero di coppie di triangoli che si incrociano esattamente alla posa mostrata. Il rendering usa i quattro GLB, un riempimento frontale per il sottosquadro e le matrici della scena riaperta. Quando la piastra è tutta aperta le due superfici coincidono.

Selezionare le azioni del percorso con lo stesso suffisso di caso su BorerMotion, Percorso, Kael e Giocatore. Sul corpo scegliere Tessuto_Originale oppure Tessuto seguito dal nome del caso. Per allineare anche la rotazione di Kael e la visibilità della parete usare activate(scene, caso, lato) di build.py. La scena completa Piastra_R02.blend è ricostruibile in W col pilota autorizzato.

**Decisione richiesta ad Asset 3D e Sviluppo.** Verificare che il componente del corpo possa deformarsi in sincronia con il perno, scegliere il proprietario della curva e valutare l’ingombro a piastra chiusa. Nessun segnale aggiuntivo di danno. Brendon dovrà controllare rig, compressione dei pesi e del profilo, orientamento, apertura e recupero in UE a 30 e 60 fps. Nessun export o intervento sui GLB.

## Riproduzione

Da una copia del ramo di #224 con le revisioni sotto e i lettori originali in Studio/Tools/scripts/review_visual. W indica una directory di lavoro esterna assoluta. Collocare [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nella cartella superiore di W. Linux con Blender 4.3.2, NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans e FFmpeg. Verificare le impronte prima della rigenerazione, che può cambiare la serializzazione di Blender.

```bash
sha256sum -c SHA256SUMS
git show 12bc76ff008d7780d00986b2465d9ef3c4ba90db:ContentSource/ReviewBorerHead/Head.glb > "$W/Head.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/motion.py > "$W/continuity.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--poses" "--counts" "--pair Passo Parete Q_Lato Obliquo Vicino" "--muscle Passo Parete Q_Lato Obliquo Vicino" "--surfaces" "--summary"
do
    blender -b -t 1 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W" || exit 1
done
python -B review.py "$W"
```
