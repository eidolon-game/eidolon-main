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
| Prove | 59 pacchetti A/B, 80 casi su 16 riferimenti. Ai 18 iniziali si aggiungono le dita di #208, il rientro di #232, il contatto e la schivata di #236, il passaggio di #214, parete, presa, Q da fermo, Q in frenata, Q contro ostacolo e Q posteriore di #208, la guardia di #236 e le prove della Zecca contro pietra e con Kael di #216, oltre alle coppie Mantide–Kael di #218, Ariete–Kael di #220, Sanguisuga–Kael di #222 e Perforatore–Kael di #224. Il [confronto armato](../Armed/README.md) aggiunge quattro casi di #244. Seguono [Q ripetuta e deviazione](../Chain/README.md), [morso in movimento](https://github.com/eidolon-game/eidolon-main/issues/235#issuecomment-7993323662) e [passaggio armato](https://github.com/eidolon-game/eidolon-main/issues/213#issuecomment-7993727160). |

Le 1.028 righe comprendono anche suoni, luoghi, obiettivi e varianti. Totali per livello in evidence.json. **80** verifiche limitate a Blender, **2** studi locali da fare, **765** blocchi e **181** esclusioni motivate. Zero pronti all'import, importati in UE o verificati in gameplay a questa revisione. La verifica del file non sostituisce la revisione artistica. Un caso Blender può avere documentato un limite, ad esempio un impatto a distanza fissa o un ritardo di inseguimento.

### Decisioni aperte e lavoro indipendente

1. Prima Discesa. [Q da fermo](../Direction/README.md) e [guardia](https://github.com/eidolon-game/eidolon-main/issues/235#issuecomment-7988842630) hanno casi dedicati. [Q in frenata](../Brake/README.md) include tre uscite. [Q contro ostacolo](../Obstacle/README.md) richiede una parete già nota al lancio. [Q nel settore posteriore](../Rear/README.md) include due diagonali e i due versi del mezzo giro. Verificare lo yaw in UE. [Presa della mano destra](../Grip/README.md) verificata col sostegno di studio. Per la sola sala di #244 è previsto un aggancio di prova. Veyr resta chiusa in #126. Non aggiungere un'apertura o un gesto di raccolta senza evento. Tenere separati i tre indizi J–L.
2. Avversari. Sul piano 2 la [parete](https://github.com/eidolon-game/eidolon-main/issues/215#issuecomment-7988579739) e la [coppia Zecca–Kael](https://github.com/eidolon-game/eidolon-main/issues/215#issuecomment-7989628851) distinguono i due recuperi. Al colpo il passo è già concluso. Il ritardo visivo di 43–47 ms e il bersaglio ancora in moto all’impatto richiedono confronto con lo sweep di gioco. Sul piano 3 la [risposta di Kael alla Mantide](https://github.com/eidolon-game/eidolon-main/issues/217#issuecomment-7990690521) è condizionata alla discesa visiva dopo il blocco. La decisione sull’altezza spetta a Sviluppo. Sul piano 5 il [rientro dell’Ariete](https://github.com/eidolon-game/eidolon-main/issues/219#issuecomment-7991186593) usa una corsia libera. La variante interrotta è documentata più avanti. Sul piano 7 il [raccordo proposto per la lancia](https://github.com/eidolon-game/eidolon-main/issues/221#issuecomment-7991483748) usa la fascia del codice e destinazioni preparate per i casi di copertura e bersaglio. Sul piano 21 il [blocco del Perforatore](https://github.com/eidolon-game/eidolon-main/issues/223#issuecomment-7992161272) confronta il contatto su muro e ginocchio, la schivata e il rientro. Per il piano 1 verificare prima la scelta del lato, la risoluzione immediata e la scomparsa alla sconfitta. Nessun prolungamento del danno per seguire le animazioni.
3. Per Regia, Asset 3D e Sviluppo le righe bloccate specificano il dato mancante e il controllo. Confermare le corrispondenze tra ruoli, attori, rig, segnali e posizioni prima di validare la singola scena. Una dipendenza di integrazione non esclude un ulteriore studio locale. Le proposte restano distinte dal comportamento attivo. Gli obiettivi di produzione non generano identità o mosse fittizie.
4. [Scena manuale #244](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7991134869) · Revisione 85f59d4f, indipendente dalla preview. [Richiesta a Animazione](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7990730854) per Dodge, Hit e Light. Per questa sola variante si misura la lama durante la finestra di contatto, mentre nella preview il danno è immediato. [Presa e rischio al soffitto](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7991565196) in salto. I tre GLB di prova nel pacchetto 208A riguardano il solo collaudo isolato, 240 Hz per Dodge e Hit e 120 per Light. La variante di salto resta in Blender. Verificare anche la mancata chiusura delle dita, il divario tra mandibole e giocatore sul rig della sala e il danno possibile con lama staccata dal dorso. [Sviluppo e Windows sul salto](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7992656864). Le prove locali sono separate dai controlli UE. [Windows](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7990550017) chiede un GLB ad azione unica sul posto, 17 giunti compatibili, radice fissa e nessun cambio al corpo. Verificare frequenza e compressione sul destinatario. La [traccia assistita](https://github.com/eidolon-game/eidolon-main/issues/207#issuecomment-7990878312) su R03Fit riguarda le azioni preesistenti. A 160 cm/s prima di Q, la posa osservata rimane Walk. I due brevi passaggi per Idle non dimostrano la resa delle nuove clip.
5. Il [riscontro di Brendon in #91](https://github.com/eidolon-game/eidolon-main/issues/91#issuecomment-7988948409) riguarda il solo riferimento Windows #92. Per le altre famiglie occorre ancora fissare con Sviluppo scheletro, scala, formato, frequenza, movimento esterno, marker cosmetici, compressione e casi prima di esportare. Conservare commit, impronta, livello, log di importazione e prova su build UE 5.9.0. Per la partita richiedere video e tracce con input, tick, esito e rientro a 30 e 60 fps. Il verificatore attuale rifiuta promozioni senza estensione del formato di evidenza.

### Raccordi da verificare

Il [salto in corsa](https://github.com/eidolon-game/eidolon-main/issues/211#issuecomment-7994307099) confronta la traccia esistente con la regola di #246. [Sviluppo sul varco](https://github.com/eidolon-game/eidolon-main/issues/213#issuecomment-7992337352) conferma il ripiego anche al ritorno e il ripristino senza nuova apertura. La prova della lama con 99 percorsi include 69 scomparse da segnalare. Per #252 tenere separata la grafia delle ossa di prova Hand_R e Foot_L/R da quella del GLB e dalla versione #246. Restano da misurare [fase e suono dei passi](https://github.com/eidolon-game/eidolon-main/issues/250#issuecomment-7993466778). Per lo Strisciante, [conferma Sviluppo](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7993397719) del solo caso frontale a 140 cm. Servono ancora i dati di Brendon prima di esportare. La curva locale della radice muove il torace. Nessuna sua estrazione e nessuna doppia traslazione dell’attore.

### Dalla parete alla casa

La sequenza [C](../Arch/README.md) riprende la posa alla parete e arriva all’arco per tre corsie. La quarta prova si arresta in anticipo. Il [controllo del passo](https://github.com/eidolon-game/eidolon-main/issues/225#issuecomment-7994408843) distingue la pausa di 1/24 s dalla deriva ai margini dell’appoggio. Non risolve il segnale anticipato. La matrice separa gli studi di posa successivi D–E, F–G e J, K, L dalle verifiche sugli attori, la luce e le conferme. Per H–I e M servono la decisione sul battente e i rig degli interpreti prima di provare l'apertura e l'abbraccio con entrambi i corpi.

### Dalla Gilda ai tre reperti

- [D–E · banco](../Guild/README.md). Tre posizioni e un rilascio anticipato. La mira di Kael parte dal punto medio delle cornee. Il passaggio fisico del rapporto attende l'oggetto e il funzionario. A C5 la regola del cursore non applica la condizione del rapporto.
- [F–G · dormitorio](../Dormitory/README.md). Distinte la mira al cuscino inferiore e la visibilità dalla camera. Vicino alla testata il legno ne copre il centro. Lo scarto laterale di 15 cm resta una proposta per la prova in UE.
- [J–L · casa](../Evidence/README.md). Nove ingressi, passaggio dalla figura alla spada, dalla manica al polsino e scorrimento della voce sul registro. Sei ordini di selezione e ripetizione in Blender. La camera avanzata del 15% libera le mire di prova. Regia deve valutarla. Verificare in partita su entrambe le lingue, con i rig e gli arredi definitivi e il ripristino delle letture.

### Colpo e risposta

- [Pesante](../Heavy/README.md). Cinque tagli contro la superficie e un mancato. Al comando il nemico riceve 40 danni. Il gesto arriva dopo 416–462 ms. Il secondo pesante richiede un tick oltre F57 nel test isolato a 60 Hz. La sala di prova non autorizza un'esportazione di questa azione.
- [Preavviso sotto attacco](https://github.com/eidolon-game/eidolon-main/issues/233#issuecomment-7996556427). Il leggero resta distinto dal pesante. Il danno non letale conserva il segnale e il morso. Con stamina insufficiente Kael non attacca. Al letale il mostro viene tolto dalla scena. La verifica del segnale di sconfitta e del comando di ritorno in UE è ancora aperta.

- [Uscite dopo il morso](https://github.com/eidolon-game/eidolon-main/issues/235#issuecomment-7996975032). Sei risposte a F e leggero. Le azioni K correggono testa e zampa a breve distanza. La correzione non è incorporata nei vecchi file di #233 e #235.
- [Q e rincorsa](https://github.com/eidolon-game/eidolon-main/issues/239#issuecomment-7997326552). Quattro percorsi in rettilineo. Lo Strisciante riprende la distanza di attacco. In C++ isolato il preavviso successivo comincia uno o due tick dopo l'ultimo passo misurabile.
- [Sconfitta](https://github.com/eidolon-game/eidolon-main/issues/235#issuecomment-7997614264). Due guardie e due passi laterali. Il codice arresta il movimento e toglie la guardia. La risposta di peso e il rientro delle mandibole sono proposte da valutare. Nessuna nuova regola di ripresa.

### Cambi di direzione e guardia

- [F durante lo sprint](https://github.com/eidolon-game/eidolon-main/issues/229#issuecomment-7997920057) mantiene il passo quando la spada sale. Le quattro prove includono il tocco breve e il rilascio di Shift a passo iniziato.
- [Inversione senza Q](https://github.com/eidolon-game/eidolon-main/issues/225#issuecomment-7998402080) verifica l'appoggio e il rientro nel ciclo per otto percorsi. L'orientamento dopo il rilascio resta da misurare.
- [Passo in guardia contro il morso](https://github.com/eidolon-game/eidolon-main/issues/235#issuecomment-7998671381) riusa le gambe di Moving, conserva la presa e corregge il passaggio della testa fra le zampe in movimento. Include la rincorsa dopo l'uscita dalla portata. Separare le verifiche di danno in gioco dalle curve di risposta.

### Copertura per sequenza

| Scena o piano di origine | Pacchetti | Righe verificate in Blender |
|---|---:|---:|
| Prima Discesa e movimenti comuni | 45 | 58 |
| Abisso 2 · Zecca | 4 | 6 |
| Abisso 3 · Mantide | 2 | 3 |
| Abisso 5 · Ariete | 3 | 5 |
| Abisso 7 · Sanguisuga | 2 | 3 |
| Abisso 21 · Perforatore | 3 | 5 |

Ogni coppia è assegnata una sola volta al piano di origine. Le righe di Kael e dell'avversario distinguono i due lati quando la prova li descrive separatamente. Gli altri piani e le altre scene non hanno un collaudo di animazione attribuito. La tabella riassume i codici di summary.by_sequence in evidence.json.

- [Preavviso ravvicinato](https://github.com/eidolon-game/eidolon-main/issues/233#issuecomment-8000189471). Dal leggero al morso, tre tagli e un rifiuto. La correzione di Exit innestata su Counter elimina i 58 istanti di incrocio fra testa e zampa con la lama e i denti agli stessi tempi.
- [Zecca sul passo](https://github.com/eidolon-game/eidolon-main/issues/215#issuecomment-7999269715). Alla presa la caviglia si muove a 122–134 cm/s. Con il passo che esce dalla mira resta un margine di almeno 157 mm. Il ritardo dopo il blocco continua a richiedere confronto con lo sweep.
- [Ritorno dell’Ariete](https://github.com/eidolon-game/eidolon-main/issues/219#issuecomment-8000136903). Tre arresti e un transito libero. Una ripresa anticipata a −5° mostra ancora 65 istanti di incrocio. L’apertura delle spalle riguarda solo il rientro e attende valutazione sul rig.
- [Rincorsa in curva](https://github.com/eidolon-game/eidolon-main/issues/239#issuecomment-8000638865). Tre sterzate in movimento e un blocco su pietra. Restano 21 casi su 63 simulazioni libere senza nuovo preavviso entro tre secondi alla soglia di 140 cm.
- [Piastra del Perforatore](https://github.com/eidolon-game/eidolon-main/issues/223#issuecomment-8000953782). Da 1.922 istanti di incrocio a zero nei cinque percorsi di Stop con la deformazione di studio. Il metodo per la mesh di produzione è da concordare.
- [Rincorsa rettilinea](https://github.com/eidolon-game/eidolon-main/issues/239#issuecomment-8001347546). Su quattro ingressi da 562 istanti di incrocio fra zampe a zero. Per il cambio di mira dopo il mancato passare a Corner a F143,25 sul mostro e a F146 sul giocatore.

Prossimi studi locali sulla Mantide contro Kael in movimento e sul contatto fra testa e spalle dell’Ariete durante la carica. Filtrare studio locale per le rispettive righe. Le verifiche di danno in preview devono mantenere la risoluzione immediata. La sala di #244 usa regole di prova diverse. Gli stati bloccati per l'integrazione rimangono separati.

## Riproduzione

Usare Python 3 e Git in una copia di #208. Servono gli oggetti delle revisioni in sources.json, compresi i rami delle bozze, codex/eidolon-preview-integrata e codex/regia-produzione-campagna, in sola lettura. Su un clone completo con tutte le teste disponibili eseguire dalla cartella Tracking.

```sh
python3 -B test_matrix.py
```

Il test ricostruisce tutto in memoria, confronta i file salvati e ricalcola da Git gli SHA-256 di sorgente, misure e due video per pacchetto contro SHA256SUMS. Verifica anche gli ID, le quantità e la separazione fra proposte ed esiti. Le prove fisiche si ripetono con i comandi dei singoli README. Per aggiornare in una copia di lavoro riservata aggiungere la revisione e le righe pertinenti, poi eseguire python3 -B matrix.py e ripetere il test. Il registro non riscrive le consegne di partenza.

Limiti del censimento. Le classificazioni dei file storici seguono nome, provenienza e confronto coi cataloghi. L'associazione a un attore resta da verificare. I candidati, le soglie e gli studi di posa non attestano assegnazione o uso nella build. Le quantità approvate, compresi 325 posti di bestiario, superano le identità definite dalle fonti. Le scene prive di rig o regole restano richieste di produzione. Non si può dedurre una percentuale di completamento del gioco dal rapporto fra le righe.
