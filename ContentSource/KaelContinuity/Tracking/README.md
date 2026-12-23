# Registro animazioni · Eidolon

[Matrice filtrabile](matrix.tsv) · [Consegne e impronte](evidence.json) · [Revisioni](sources.json) · [Indice #207](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7970778223)

## Leggere il checkpoint

Filtrare per **asset** e **caso** insieme. La colonna tipo separa la sequenza verificata dalla regola che deve ancora essere provata in partita. Ogni prova rinvia ai controlli e alla sorgente. In evidence.json cercare il codice della sequenza per aprire i due video, il file Blender, il commit e la consegna. Per un blocco usare ticket e limite_o_prossimo_test. La sezione related_studies_only di evidence.json collega le richieste di gameplay agli studi pertinenti mantenendo separato il loro esito. Le risposte di [Sviluppo su Kael](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7987173296) e [sullo Strisciante](https://github.com/eidolon-game/eidolon-main/issues/209#issuecomment-7987199707) prevalgono sulle ipotesi delle prime prove.

| Unità | Copertura di questo checkpoint |
|---|---|
| Riferimenti di catalogo o di scena | 269 identificativi o ruoli, 199 animabili o candidati, 38 statici interattivi, 32 statici. Un ruolo, una specifica e il suo modello possono avere ID diversi. |
| File storici e preview | 147 impronte dell'inventario Tools e 51 percorsi 3D della preview. Le versioni e i duplicati restano tracciabili a parte. |
| Specifiche | 27 identità o posti a catalogo, 46 archetipi proposti, 81 articoli inclusi i 63 alias RPG riconciliati, 22 contratti di clip. |
| Regia e ambienti | 84 scene incluse le 19 di storyboard, 30 voci cinematografiche, 200 contesti di piano, 47 elementi di livello, 13 profili NPC. |
| Prove | 34 pacchetti A/B, 39 casi su 10 riferimenti. Ai 18 iniziali si aggiungono le dita di #208, il rientro di #232, il contatto e la schivata di #236, il passaggio di #214, parete, presa, Q da fermo, Q in frenata, Q contro ostacolo e Q posteriore di #208, la guardia di #236 e le prove della Zecca contro pietra e con Kael di #216, oltre alle coppie Mantide–Kael di #218, Ariete–Kael di #220 e Sanguisuga–Kael di #222. |

Le 981 righe comprendono anche suoni, luoghi, obiettivi e varianti. Totali per livello in evidence.json. **39** verifiche limitate a Blender, **1** caso da fare, **760** blocchi e **181** esclusioni motivate. Zero in lavorazione, pronti all'import, importati in UE o verificati in gameplay a questa revisione. La verifica del file non sostituisce la revisione artistica. Un caso Blender può avere documentato un limite, ad esempio un impatto a distanza fissa o un ritardo di inseguimento.

### Decisioni aperte e lavoro indipendente

1. Prima Discesa. [Q da fermo](../Direction/README.md) e [guardia](https://github.com/eidolon-game/eidolon-main/issues/235#issuecomment-7988842630) hanno casi dedicati. [Q in frenata](../Brake/README.md) include tre uscite. [Q contro ostacolo](../Obstacle/README.md) richiede una parete già nota al lancio. [Q nel settore posteriore](../Rear/README.md) include due diagonali e i due versi del mezzo giro. Verificare lo yaw in UE. [Presa della mano destra](../Grip/README.md) verificata col sostegno di studio. Nessun aggancio assegnato alla spada da #114. Veyr resta chiusa in #126. Non aggiungere un'apertura o un gesto di raccolta senza evento. Tenere separati i tre indizi J–L.
2. Avversari. Sul piano 2 la [parete](https://github.com/eidolon-game/eidolon-main/issues/215#issuecomment-7988579739) e la [coppia Zecca–Kael](https://github.com/eidolon-game/eidolon-main/issues/215#issuecomment-7989628851) distinguono i due recuperi. Al colpo il passo è già concluso. Il ritardo visivo di 43–47 ms e il bersaglio ancora in moto all’impatto richiedono confronto con lo sweep di gioco. Sul piano 3 la [risposta di Kael alla Mantide](https://github.com/eidolon-game/eidolon-main/issues/217#issuecomment-7990690521) è condizionata alla discesa visiva dopo il blocco. La decisione sull’altezza spetta a Sviluppo. Sul piano 5 il [rientro dell’Ariete](https://github.com/eidolon-game/eidolon-main/issues/219#issuecomment-7991186593) usa una corsia libera. Verificare anche la fase degli appoggi se il ritorno si arresta e la sovrapposizione fra testa e spalla destra. Sul piano 7 il [raccordo proposto per la lancia](https://github.com/eidolon-game/eidolon-main/issues/221#issuecomment-7991483748) usa la fascia del codice e destinazioni preparate per i casi di copertura e bersaglio. Per il piano 1 verificare prima la scelta del lato, la risoluzione immediata e la scomparsa alla sconfitta. Nessun prolungamento del danno per seguire le animazioni.
3. Per Regia, Asset 3D e Sviluppo le righe bloccate specificano il dato mancante e il controllo. Confermare le corrispondenze tra ruoli, attori, rig, segnali e posizioni prima di validare la singola scena. Una dipendenza di integrazione non esclude un ulteriore studio locale. Le proposte restano distinte dal comportamento attivo. Gli obiettivi di produzione non generano identità o mosse fittizie.
4. Il [riscontro di Brendon in #91](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7988948409) riguarda il solo riferimento Windows #92. Il collaudo delle animazioni rimane successivo. Fissare con Sviluppo scheletro, scala, formato, frequenza, movimento esterno, marker cosmetici, compressione e casi prima di esportare. Conservare commit, impronta, livello, log di importazione e prova su build UE 5.9.0. Per la partita richiedere video e tracce con input, tick, esito e rientro a 30 e 60 fps. Il verificatore attuale rifiuta promozioni senza estensione del formato di evidenza.

## Riproduzione

Usare Python 3 e Git in una copia di #208. Servono gli oggetti delle revisioni in sources.json, compresi i rami delle bozze, codex/eidolon-preview-integrata e codex/regia-produzione-campagna, in sola lettura. Su un clone completo con tutte le teste disponibili eseguire dalla cartella Tracking.

```sh
python3 -B test_matrix.py
```

Il test ricostruisce tutto in memoria, confronta i file salvati e ricalcola da Git gli SHA-256 di sorgente, misure e due video per pacchetto contro SHA256SUMS. Verifica anche gli ID, le quantità e la separazione fra proposte ed esiti. Le prove fisiche si ripetono con i comandi dei singoli README. Per aggiornare in una copia di lavoro riservata aggiungere la revisione e le righe pertinenti, poi eseguire python3 -B matrix.py e ripetere il test. Il registro non riscrive le consegne di partenza.

Limiti del censimento. Le classificazioni dei file storici seguono nome, provenienza e confronto coi cataloghi. L'associazione a un attore resta da verificare. I candidati, le soglie e gli studi di posa non attestano assegnazione o uso nella build. Le quantità approvate, compresi 325 posti di bestiario, superano le identità definite dalle fonti. Le scene prive di rig o regole restano richieste di produzione. Non si può dedurre una percentuale di completamento del gioco dal rapporto fra le righe.
