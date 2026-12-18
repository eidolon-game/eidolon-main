# Eidolon · Criterio Cinema per i modelli 3D

Proposta di revisione → Integrazione, regia, reparti 3D, animazione, pipeline e QA. Applicazione proposta a tutti gli asset, inclusi quelli recuperati da La Gola. Il riferimento di qualità viene dalla direzione. Le soglie numeriche sotto sono proposte di misura da calibrare con Integrazione. Non cambiano il canone, le direttive, la build congelata o i budget esistenti.

## Che cosa trasferire

Per Eidolon cercare lo stesso grado di osservazione. Il bordo di una manica deve avere spessore, la cucitura deve seguire la tensione, il ferro deve prendere luce in modo diverso dal legno. Un volume importante resta riconoscibile anche spegnendo l'emissione. Preservare identità, linguaggio visivo e canone di Eidolon. Nessun trasferimento del personaggio, del genere horror, delle sue risorse o del numero di poligoni.

## Quattro prove per ogni asset chiave

1. **File effettivo.** Registrare origine, diritti, SHA di sorgente ed esportato, versione, unità, assi e pivot. Importare in scena vuota il GLB o il formato concordato per la produzione, ad esempio FBX e PNG. Verificare anche la consegna di destinazione quando differisce dal GLB. Zero mappe necessarie mancanti, zero UV collassate sulle facce texturizzate visibili, zero superfici chiuse invertite. Dichiarare esplicitamente fogli a doppia faccia e trasparenze. Una normal map richiede una base tangente verificata oppure un ricalcolo dimostrato all'import. Verificare colore, roughness, metallo, normali e canali impacchettati.
2. **Lettura.** Produrre quattro viste minime per versione, dettaglio e camera di gioco sotto luce neutra diffusa e radente. A e B usano stessa posa, focale, esposizione, scala e gestione colore. Il dettaglio deve distinguere forma, struttura del materiale e usura motivata. Da gioco devono restare riconoscibili sagoma e segnale d'uso in entrambe le luci. Identificare prima due particolari fisici e un segnale di gioco da cercare. Zero segnali essenziali persi. La radente rivela cuciture e riflessi spezzati che la luce frontale può nascondere. Non scurire il difetto. Aggiungere la luce di scena appena disponibile.
3. **Movimento e contatto.** Per elementi animati reimportare e riprodurre almeno un ciclo completo e la transizione più critica, in entrambi i versi quando previsti. Controllare ogni fotogramma dei contatti. Per elementi statici muovere camera e luce, provare accostamenti, suolo e ingombro con le parti confinanti. Registrare fotogramma, coordinate e unità di ogni problema. Una posa ferma non verifica una deformazione.
4. **In Unreal.** Su una copia autorizzata della build confermata da 00, verificare gli attori caricati, luci di scena, mip, compressione, ombre, controllo di camera e collisione. Per un asset con più distanze d'uso fare avanti e indietro sulle transizioni LOD o sulla soluzione di dettaglio effettiva. Segnalare salti di sagoma oltre 2 pixel a 1080p, scalati alla risoluzione di prova, su immagini allineate senza jitter. È una soglia di ispezione per stacchi leggibili. Ogni perdita di segnale di gioco resta bloccante. Acquisire hardware, risoluzione, preset, tempo CPU/GPU, memoria e punti di misura. I budget competono a 00 e QA. Nessun limite universale di triangoli o promessa di frame rate.

## Soglie proposte per categoria

| Categoria | Prova e soglia | Perché |
|---|---|---|
| Personaggi | Verificare volto, mani, spalla, anca, ginocchio e abito in riposo, passo e posa estrema. Nessuna inversione visibile o volume articolare collassato. Riesaminare una deriva della suola oltre 1 cm nella fase dichiarata di appoggio fermo su piano rigido. | Un centimetro corrisponde a circa 2,4 px a 4 m con campo orizzontale 90° e 1.920 px di larghezza. Escludere rotolamento e scivolamento intenzionali. |
| Creature | Annotare anatomia e appoggi previsti. Verificare attesa, preparazione, azione e recupero. Zero attraversamenti non voluti della sagoma o scatti alla chiusura del ciclo. Il segnale previsto deve leggersi all'inizio, al centro e alla fine della sua finestra, da due direzioni giocabili. | L'appoggio può essere diverso da quello umano. Controllare tre istanti evita di approvare una sola posa favorevole. Tenere conto delle occlusioni intenzionali. |
| Ambienti e moduli | Verificare assemblaggio reale e misura rispetto a capsula e porte. Segnalare scarto oltre 1% sulla misura di riferimento o 5 mm su un giunto rigido dichiarato a filo, scegliendo il limite più stretto. Zero fessure luminose, sfarfallio o ostacoli indesiderati sul percorso. Controllare venatura, stratificazione, umidità e usura nei punti di contatto. | L'1% intercetta errori di scala. Un limite assoluto evita di tollerare centimetri sui moduli lunghi. Escludere giunti di espansione progettati e terreno deformabile. R7 usa 8× di deformazione UV come richiamo alla verifica, non come giudizio artistico. |
| Equipaggiamento e oggetti | Esaminare profilo, spessore, nodi, fissaggi e distinzione dei materiali in mano, a riposo e in movimento previsto. Zero elementi staccati o attraversamenti visibili. Riesaminare oltre 5 mm di deriva relativa su un attacco rigido. Richiedere segni di uso coerenti con presa e attrito, senza aggiungere usura a un oggetto nuovo. | In primo piano 5 mm a un metro valgono circa 5 px a 1080p e 90°. Per le armi valutare soltanto forma, resa e animazione di gioco. |

## Decisione e tracciabilità

Registrare separatamente **file**, **arte**, **movimento**, **UE** e **prestazioni** come superato, da rivedere, bloccato, non eseguito o non applicabile con motivo. Un placeholder riggato può servire alla giocabilità provvisoria. Il suo impiego, un concept, uno screenshot o una sola prova DCC non attestano qualità finale. Le stesse evidenze valgono per un recupero da La Gola anche quando esiste una vecchia approvazione. Conservare il risultato del ramo d'origine e ripetere sul derivato dove cambia il contratto. Nessuno stato finale è automatico.

**Scheda da copiare**

| Asset e provenienza | SHA e file reimportato | Camere, luci e clip | File / arte / movimento / UE / prestazioni | Evidenza, eccezione e owner |
|---|---|---|---|---|
| R16, telaio da kit di cava, impiego provvisorio dichiarato per 1–10 | 6461adbf…ad89e7, QuarryTimberSet-iron-study.glb | Dettaglio 51 mm e camera simulata 18 mm, diffusa e radente, statico | Da rivedere / da rivedere / non applicabile al rig / non eseguito / non eseguito | 6 fasce corrette. UV dei perni, usura, LOD e resa in scena da controllare con 12, 18, 20 e 00. Nessuna equivalenza UE presunta. |

Riferimenti di progetto da allineare con 00 prima dell'uso operativo. Docs studio/cloud-foundation bfd1fdc, art/asset-fidelity-review.md. Docs integration/studio de96384, production/release-criteria.md. Docs comunicazione cf01bd8, ASSET.md ed EREDITA_LA_GOLA.md §13. Le indicazioni di versione e formato di questi rami non sono tutte coincidenti.
