# Kael · spalle, braccia e mani

[Confronto ravvicinato](proof/close.mp4) · [Distanza di gioco](proof/game.mp4) · [Sorgente Blender](KaelArms.blend) · [Controlli](proof/checks.json) · [Manifest](manifest.json) · [Ticket #207](https://github.com/eidolon-game/eidolon-main/issues/207)

![Cinque confronti della mano destra e ricezione della schivata](proof/contact.jpg)

**Studio fuori motore su Kael R02.** A è l'azione B della [revisione 2](https://github.com/eidolon-game/eidolon-main/tree/3a5be88daa39874aa0e137aac2926f11a76a337c/ContentSource/KaelContinuity) riprodotta con le dita in posa di riposo del modello. B è la nuova azione con le dita articolate. Stessa mesh, stessa luce, stesso percorso e stesso tempo per le due colonne. Prima a velocità normale, poi a un terzo. Il dettaglio segue l'avambraccio destro e isola la mano con il polsino. Il valore in cm misura la distanza tra le estremità delle ossa di pollice e indice, non lo spazio libero tra le superfici. Il gomito indica la flessione rispetto all'estensione completa. Nella vista da dietro gli anelli segnano le impronte di R2 e i pallini si riempiono quando la suola scende sotto 2 mm dal terreno.

## Cosa guardare

| F a 60 fps | Gesto |
| --- | --- |
| 0–72 | Due cicli di 36 fotogrammi a 400 cm/s. Le spalle ruotano in opposizione alle anche. Il gomito si piega nella risalita e il palmo si orienta verso il busto. Le dita si raccolgono in successione. |
| 72–95 | Il sinistro frena sulla stessa impronta. Dopo l'arresto a F84 il braccio sinistro finisce la sua corsa mentre il peso passa a destra. Il pollice si allontana dall'indice. |
| 96–114 | Carico nella fermata preparata. L'impulso su Q a F102 coincide con la spinta del destro. Il braccio destro sale, l'altro resta indietro. |
| 115–125 | Il sinistro assorbe la ricaduta. Le spalle si inclinano, i gomiti si allargano, i polsi cedono e le mani si aprono. A F118 il bacino è a 62,8 cm. |
| 126–168 | Il destro controbilancia il rientro. Le 17 ossa ritrovano la posa di R2 a F162. Le dita conservano una leggera flessione. |

La distanza pollice–indice a destra passa da 1,3 cm a F102 a 6,7 cm a F118, poi si assesta a 5,1 cm a F162. In A è 9,7 cm in tutte e tre le pose. Il confronto con il filmato di Rattoppo non è disponibile.

## Azioni e compatibilità

Il file Git contiene il rig di studio e quattro azioni. La copia locale `KaelArms_R02.blend` include corpo e materiali del pilota e si apre su B. La traslazione è esterna, come nella [proposta di R2](../README.md). Premere Spazio riproduce l'azione sul posto. L'armatura Kael nella scena completa è nascosta per la visione. Per modificare le curve renderla visibile e selezionarla nell'Outliner, poi scegliere l'azione nell'Action Editor.

- `A_Continuity_R2` conserva le 67 curve precedenti e azzera la rotazione locale delle dita.
- `B_Kael_Arms_47` è la versione mostrata nei filmati. Il movimento della cintura scapolare usa Chest, con compensazione dello sguardo su Head. Le curve di Arm, Forearm e Hand separano oscillazione, pronazione e risposta del polso. Il rig pubblico non ha articolazioni per le dita. Su una copia, tre ossa figlie per dito sotto Hand.L e Hand.R restituiscono la flessione della mano. Solo i pesi di mano e dita su Oliva cambiano. Nessuna modifica alla topologia, agli assi, ai nomi o alle pose di riposo delle 17 ossa.
- `Kael_Arms_R02_17` si può collegare direttamente al pilota originale mediante Append dell'azione. Spalle, braccia e polsi riproducono B. Le dita restano solidali al palmo. Provare questa azione sul rig a 17 ossa, perché cambiando azione sul rig esteso i canali assenti potrebbero conservare l'ultima posa.
- `Kael_Idle_Hands_47` contiene soltanto le curve costanti delle dita per raccordare B a Idle sul rig esteso. Usarle sui soli canali delle dita. Prima di usare B nel gioco occorre concordare con Asset 3D e Brendon lo scheletro, i pesi, l'assegnazione della posa alle clip precedenti e gli eventuali vincoli di presa. Nessuna sostituzione del GLB o delle prove #230 e #232.

## Verifiche e limiti

Blender 4.3.2 su Linux, chiavi ogni quarto di fotogramma. [verify.py](verify.py) riapre il sorgente, riaggancia l'azione da 17 ossa a un nuovo import del GLB e ricostruisce la variante estesa su un altro import. Su 1.345 campioni a 480 Hz coincidono le matrici delle 17 ossa rispetto a B, i due cicli di B e le posizioni A/B dei 97 vertici per suola. Le 35 curve di bacino, Spine e gambe conservano tutte le 23.555 chiavi. Radice fissa. Il controllo riguarda la differenza rispetto a R2. La [deriva propria di R2](../proof/checks.json) resta invariata.

Su B, 337 istanti a 120 Hz e 103 coppie di superfici selezionate senza intersezioni rilevate. I test BVH riguardano mani, parti distali delle dita, palmi, polsini, viso e parti di indumenti, spalline e cintura. Non coprono ogni triangolo, le pieghe fra falangi dello stesso dito, gli oggetti impugnati o gli ostacoli. Rimane il difetto già documentato di orlo e stivale su R02. Le altre sequenze usano ancora la loro versione delle braccia.

I tempi di controllo restano proposti su #207. A F120 sono trascorsi 300 ms dall'impulso. Una seconda Q richiede anche le condizioni di gioco. Nessun blocco generale aggiunto. Sviluppo deve verificare traiettoria, transizioni, interruzioni e comandi. A Brendon, dopo #92, accordo sul formato e prova di import, assegnazione e camera UE 5.9.0. Export di gioco, prova Unreal, test Windows e valutazione di Qualità ancora da eseguire.

## Riproduzione

Usare la [sorgente pubblica autorizzata](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) secondo le [licenze del pilota](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/LICENZE.md). Servono i file della cartella superiore in questa PR. Verificare le impronte prima di rigenerare in una copia di lavoro. Blender può produrre byte diversi per le stesse pose. Impostare PILOT al percorso assoluto di Kael.glb e WORK a una cartella temporanea esterna esistente.

~~~sh
sha256sum -c SHA256SUMS
blender -b -t 4 --factory-startup --python-exit-code 1 -P motion.py -- "$PILOT" "$WORK"
blender -b -t 4 --factory-startup --python-exit-code 1 -P verify.py -- "$PILOT" "$WORK"
python -B review.py "$PILOT" "$WORK"
~~~

Blender con NumPy e SciPy. Per il video, Python 3.12 con NumPy, SciPy, Pillow, ModernGL con EGL, Open Sans e FFmpeg/libx264. [review.py](review.py) applica le matrici di Blender ai triangoli originali con i pesi della copia, colori e texture di base di R02. Luci e materiali semplificati. Vista posteriore a 3,50 m, spostamento laterale 45 cm, altezza 1,56 m. Vista a tre quarti stabilizzata sulla quota del bacino.
