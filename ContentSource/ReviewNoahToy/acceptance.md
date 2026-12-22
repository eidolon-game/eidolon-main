# Verifica in Unreal · cavallino di Noah

**Stato alla consegna** — Import in UE 5.9.0 **NON ESEGUITO**. Partita, ripresa, profilo GPU e packaging Win64 **NON ESEGUITI**. La macchina Linux di studio dispone di Blender CPU. Il risultato visivo e le intersezioni misurate riguardano i GLB in Blender.

Simone è il referente unico dell’eventuale integrazione dei sorgenti della bozza. Brendon è il referente di import e collaudo su host autorizzato, in una finestra compatibile con [#91](https://github.com/eidolon-game/eidolon-main/issues/91) e il playtest. Il master, il manifest di Prima Discesa, la mappa e la procedura di ripresa restano intatti.

## Identificazione

1. Dal commento **CONSEGNATO** nel [ticket #116](https://github.com/eidolon-game/eidolon-main/issues/116) ricavare il commit completo. Controllare `ContentSource/ReviewNoahToy/NoahToy.glb`, 1 631 872 byte, SHA-256 `d303b8360d6e7cc47a8047173c519be073baa8b3c93b29a0bad7b47a777fa036`. Il passaggio **PRESO IN CARICO** spetta a Brendon sullo stesso ticket, collegando la consegna e identificando il file.
2. Confrontare con `ContentSource/FirstDescent/SM_Descent_Toy.glb`, 813 740 byte, SHA-256 `12716ccce9ec088abbdf3fde4059bba214f0359315e0fa031be9c58006aca459`. I due file contengono lo stesso nome di nodo. Importarli in percorsi di prova distinti, evitando sovrascritture e sostituzioni nel pacchetto verificato.

## Prove richieste a Brendon

| Prova | Atteso e riscontro da riportare |
| --- | --- |
| Import | Registrare build UE, opzioni Interchange, percorsi di prova e messaggi. Una mesh statica per file, stessa scala e pivot. Confrontare orientamento e limiti con [manifest Toy](../FirstDescent/manifest.json) dopo la conversione degli assi di [first_descent_art.py](../../scripts/first_descent_art.py). Controllare che i quattro slot rimangano distinti e la collisione sia disattivata. |
| Colore | Verificare UV0 a ripetizione, tangenti, normale e canali lineari G rugosità e B metallo. Nel candidato la base sRGB decodificata viene moltiplicata per il colore lineare dei vertici. Ispezionare la tinta di occhi, zampe e ruote anche a mip ridotto. Se il colore manca, riportare l’import come difettoso. |
| Contatto | Nella scena di prova leggere la trasformazione effettiva rispetto alla [casa Veyr](../../scripts/create_valdris_prologue.py#L112-L113). Acquisire vista laterale delle quattro ruote, retro del muso e traversa, con ombre e in sezione. Verificare la distanza dalla seduta e l’eventuale compenetrazione. Il test geometrico di [70 mm verso il bordo](proof/checks.json) riguarda solo gli assi Blender. Prima di proporre una posa, controllare ingombro dei perni, appoggio, inquadratura e linea di vista. Nessuno spostamento proposto è applicato al gioco. |
| Lettura | A pari posa, esposizione, camera e qualità, confrontare i due modelli sulla soglia, alla distanza di gioco e mentre la camera si sposta lateralmente. Allegare catture e una breve clip. Controllare la separazione del muso dalla persiana, i bordi dello smalto e la stabilità della grana. |
| Sequenza | In una successiva prova di gioco autorizzata, rispettare [ShowFamilyEvidence](../../Source/Eidolon/Quest/EidolonDescentScene.h#L20-L24), [HasVeyrEvidence](../../Source/Eidolon/EidolonCampaignSubsystem.cpp#L697-L701) e la [regia esistente](../../Source/Eidolon/World/EidolonValdrisPrologueGameMode.cpp#L160-L205). Prima della rivelazione nessun cavallino né ombra rivelatrice. Dopo il settimo evento `noah_reveal`, verificare il capitolo previsto, Noah presente e memoria originale, la comparsa e l’ispezione. Ripetere dopo ripresa con il percorso QA già autorizzato. Lasciare invariati #95 e #96. |
| Costo | A risoluzione, preset, hardware e scena equivalenti, registrare LOD effettivo, sezioni, chiamate di disegno, memoria delle texture residenti e tempo GPU su più passaggi a cache calda. Confrontare a parità di visibilità. Distinguere i costi del file da quelli misurati in partita. |

Registrare **ESITO** nel ticket con ambiente, revisione, metodi, prove e limiti. Separare import, resa in partita e ripresa. Usare **NON ESEGUITO** se manca una prova. Il successivo **RICEVUTO** spetta a Simone. Nessuna approvazione o integrazione implicita.
