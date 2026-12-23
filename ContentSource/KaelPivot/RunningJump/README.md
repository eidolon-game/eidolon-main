# Dal passo al salto e di nuovo in moto

[Camera](proof/game.mp4) · [Profilo](proof/close.mp4) · [Pose](proof/contact.jpg) · [Controlli](proof/checks.json) · [Blender](studio.blend) · [Ticket #211](https://github.com/eidolon-game/eidolon-main/issues/211)

### Cosa osservare

I due video mostrano in sequenza quattro arrivi diversi sullo stesso R02 di 17 giunti, prima a 1× e poi a ⅓×. Un segmento dura 115 fotogrammi a 60 Hz. A usa un taglio verso F15 di [#151](https://github.com/eidolon-game/eidolon-main/pull/151), contatto su F76, uscita su conferma del movimento da F81. È una ricostruzione delle pose di riferimento di #246 con locomozione di studio. B mantiene l'ultimo passo allo stacco e scioglie la rotazione dalle spalle ai polsi in volo. Porta la gamba di carico avanti prima dell'impatto. Il bacino scende ancora dopo il contatto. Le ginocchia seguono gli stivali in cinematica inversa mentre il peso si trasferisce. Il percorso esterno è identico nei due casi.

- **Traccia** da 155 cm/s. Da [Windows #207](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7990878312) provengono i tempi, le velocità orizzontali e le quote del centro ai frame 59, 60, 81, 82, 83 e 99. Lo Spazio è F24 locale. Primo campione in aria dopo 34 ms, quota 114,3 cm e velocità verticale 467,3 cm/s. A terra dopo altri 773 ms a 24,2 cm/s. Pausa e ripresa a 84,2 cm/s, poi 160 cm/s prima di Q. Il video si ferma prima di Q. Per l'uscita in A ipotizzo input di movimento al secondo campione dopo l'arrivo, a 943 ms da Spazio. B conserva i due appoggi mentre la velocità passa per zero. La distanza deriva dall'integrazione di una curva monotona a tratti. Quota interpolata con vertice ipotizzato di 102 cm sopra la partenza a 390 ms. Il log originale riporta Walk e un breve Idle su R03Fit. Le nuove pose non sono state eseguite su quel corpo.
- **Corsa e sprint** a 400 e 650 cm/s con fase opposta. **Breve** a 400 cm/s con arrivo a 600 ms. Tre ipotesi a input mantenuto. Il volo è una parabola di studio a velocità iniziale 5 m/s, durata 773 o 600 ms. Nessuna deduzione sulla gravità reale o sull'urto al soffitto. B adatta la fase al tempo di arrivo già noto. Nel caso breve è una prova di un ricontatto previsto. Un urto imprevisto richiede ancora verifica alla notifica di atterraggio.
- **Continuità**. Le pose prima dello stacco e da 16 fotogrammi dopo l'atterraggio sono quelle degli stessi cicli di locomozione. L'oscillazione di #212 segue la distanza per il passo, quella di [#230](https://github.com/eidolon-game/eidolon-main/pull/230) include i due cicli di #208 e lo sprint. Al lancio e all'uscita non sono stati aggiunti tempi di attesa. Sulla prima traccia la discesa del bacino si esaurisce a +16 e non viene troncata a +11. Nessuna sostituzione di #151, nessun aggancio della spada in questa prova.

### Misure in Blender

| Percorso | Deriva massima suola A → B in mm | Picco polso A → B in mm per 1/480 s | Bacino B al contatto e dopo 4 e 10 fotogrammi in mm |
|---|---:|---:|---:|
| Traccia | 218,003 → 0,023 | 836,60 → 13,29 | 821 → 774 → 824 |
| Corsa | 324,673 → 0,501 | 602,17 → 13,50 | 812 → 738 → 855 |
| Sprint | 527,590 → 0,528 | 667,61 → 15,22 | 807 → 746 → 882 |
| Breve | 325,006 → 0,503 | 557,10 → 11,06 | 812 → 738 → 855 |

Si misura ogni vertice dei 97 per suola dal suo primo campione continuo entro 2 mm dal piano. Scarto richiesto sotto 1 mm come nella corsa di #230. Per il minimo verticale tolleranza 0,5 mm di interpolazione tra le chiavi. In B il minimo è −0,235 mm arrotondato e la suola più bassa è entro 0,018 mm al contatto. A 480 Hz lo spostamento dei polsi in spazio attore resta sotto i 16 mm di #208 Chain. Per la caviglia si richiedono meno di 18 mm, poco più dei 13,54 mm percorsi dal corpo in sprint in un campione, così da distinguere il richiamo del piede da un salto di posa. Confronto delle matrici a 0,000005 per la precisione singola. Sulle quattro B zero incroci nelle 73 coppie selezionate fra mani, polsini, busto, volto e indumenti a 120 Hz. Non è un controllo esaustivo dei vestiti. Resta escluso il difetto noto all'orlo di R02. Pavimento decorativo. Camera libera di #246, peso di combattimento zero, 3,50 m, 72 cm laterali, quota 1,56 m relativa, campo orizzontale 90°, ritaglio 16:9. Rendering esterno.

**Regola separata**. 24 casi C++ sulla sola Motion.Sample di #246, due tempi fra primo campione in volo e atterraggio, a 30, 60, 120 e 240 Hz. Modo 0 in movimento, 1 ripresa 136 ms dopo l'arrivo, 2 fermo. Controllo anche l'uscita per sconfitta. Nessuna attesa dell'animazione per lo spostamento. Registrare in UE il primo frame effettivo in aria e a terra, velocità, input, Idle breve, appoggio, suono e sgancio, anche a quota ridotta, con Q o parata subito dopo. A Sviluppo la scelta del raccordo su atterraggio non previsto. A Brendon la misura sul destinatario dopo compressione, a 30 e 60 fps. Stato limitato a Blender. Nessun export, import UE o partita.

### Ripetere

Nel sorgente aprire le coppie di azioni A o B e Mondo con lo stesso suffisso, su Kael e Percorso rispettivamente. La B Traccia è già allineata. La copia locale Salto_R02.blend ricostruisce anche la pelle. Lavorare su copia della bozza con Blender 4.3.2 Linux, NumPy e SciPy, g++ C++17, Python 3.12, ModernGL EGL, Pillow, Open Sans e FFmpeg. W è una cartella temporanea assoluta esistente. Conservare il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Verificare le impronte prima di rigenerare. La serializzazione Blender può variare.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git show 6032bc5afb3110bbb481b1d32c3c51f688285a91:ContentSource/KaelSprint/Sprint.blend > "$W/Sprint.blend"
git show 2ad887bb0bdf1381e02682185f36e83bc6752758:ContentSource/KaelJump/A_Kael_Jump.glb > "$W/Jump.glb"
git show 85f59d4f70c459d58480673b0439415c10b3e83c:Source/Eidolon/FirstDescentScene/SceneRules.h > "$W/SceneRules.h"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
for run in "--study" "--hit Traccia" "--hit Corsa" "--hit Sprint" "--hit Breve" "--assemble"
do
    blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- $run "$W"
done
python -B review.py "$W"
~~~
