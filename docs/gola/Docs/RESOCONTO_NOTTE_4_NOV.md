# Resoconto della notte (3 → 4 novembre)

Tutto è già in `D:\LaGola`. Anteprime in `Docs/Anteprime/`.

## 1. Bug grosso trovato e corretto: i corpi "tutti grassi e vecchi"

In Blender 5 ogni shape key nuova nasce con valore **1.0**. Per questo tutti i mostri umanoidi e gli NPC venivano cotti con **tutte le 46 morph al massimo insieme** (grasso + magro + vecchio + seno + pancia...). Ho messo le morph a 0 alla creazione e ho rifatto tutti gli umanoidi.

Secondo bug: le morph spostavano il corpo ma **non lo scheletro**. Le ossa restavano sul corpo neutro, quindi capelli, corna e armi finivano fuori posto e le articolazioni piegavano male. Ora lo scheletro viene ricalcolato come fa MakeHuman (giunture = baricentro dei vertici-giuntura con le stesse morph applicate). Rifatti di nuovo tutti gli umanoidi.

## 2. Asset nuovi (Blender → FBX)

**Mostri unici.** 38 mostri dei piani 11-100 non riusano più le mesh di altri. Tra questi:
- Granchio di Soffitto, Mantide di Quarzo e Jorogumo, con un nuovo rig da **artropode**: zampe a 3 segmenti e andatura a tripode;
- Statua che Respira, Ombra Staccata, Clessidra Vivente (vetro, sabbia, ottone);
- Coro di Bocche, Il Patto (albero di volti con cuore d'oro), Surtr Capovolto con crepe di lava;
- Cuore di Ghiaccio, Mimic...

**Altri mostri e boss nuovi.**
- Bukavac (anfibio a sei corna).
- Coro degli Annegati (sei corpi fusi sotto una campana di bronzo).
- Kraken dalle Cento Braccia (forma evoluta, 12 braccia con ventose e relitti).

**Miglioramenti sui mostri esistenti.**
- Quadrupedi: muscoli di spalle e cosce; **pelo a ciuffi** per Barghest, Capobranco, Lupo, Nue e ratti; cavalli, Kelpie e Cervo con collo vero e **criniera**.
- Camazotz: **ali di pipistrello** vere sulla schiena.
- Pesta: cappuccio.

**NPC.**
- 13 NPC di Soglia riggati con vestiti, capelli e oggetti di mestiere (Brannock col martello, Dorn con scudo e mantello rosso, Nerys con le ali, Padre Aldo col bastone del sole...).
- 6 cittadini generici per la folla.

**Ambienti.**
- Soglia: casa a graticcio, torre, tempio del Concilio, bancarella, pozzo, lampione, staccionata, carro.
- Bocca: pavimento e muro di carne con denti, colonna-dente.
- Mare: pavimento di assi, scoglio.
- Selva di Brace: pavimento di cenere con crepe di lava, roccia lavica, muro.
- Biomi profondi: statue pietrificate, obelisco del Sole Nero, specchio rotto, ingranaggi, orologio a pendolo storto, sacche del Ventre, radici pendenti.

**Poteri.** 19 mesh VFX: fendente, fendente di sangue, onda d'urto, sfera, scia, spuntoni di ghiaccio, colonne di fuoco caldo e freddo, catene, cupola-scudo, cerchio runico, tentacoli, meteora, fulmine, lame orbitanti, bocca del vuoto, ali d'ombra, mano della Gola, anello di cura.

## 2b. Dopo le 3: altri asset

**Mostri v8.** Fuoco Freddo, Coro di Bocche (bocche vere lungo il corpo), Feto di Pietra, **La Lingua** (lingua enorme con papille, saliva e gengiva con denti).

**Forme evolute dei boss: 19 corpi nuovi.** Quando un boss evolve ora cambia aspetto davvero:
- Annis dalle Mille Dita: ventagli di dita lunghe un braccio e una gabbia di dita che le si chiude sopra la testa.
- Leshy dalle Radici Nere: corteccia nera, occhi rossi, radici a raggiera con nodi di linfa che brillano.
- Bukavac delle Sei Corna: corna enormi con le punte accese, sacco vocale che brilla, alghe e catene.
- Chimera dai Tre Cuori: tre cuori che pulsano fuori dal petto, tra le costole aperte.
- Re delle Ossa Cave: ossa annerite, corona d'oro, fuochi d'anime.
- Cronomante che Vede: dodici occhi in cerchio come le ore.
- Il Patto Spezzato: schegge d'oro che gli orbitano attorno.
- Surtr dalla Fiamma Nera: corona di fiamme viola-nere.
- Madre dai Mille Figli: figli di pietra aggrappati addosso, con gli occhi accesi.
- Hafgufa l'Arcipelago: torri annegate, alberi morti e fuochi di naufraghi sul dorso.
- Altre nove con palette e materiali nuovi: Cuore di Ghiaccio Rovente (vetro fuso), Ouroboros Spezzato (scaglie di brace), Pastore che Cammina, Prima Gola Sazia, Nuckelavee Scorticato, Camazotz di Xibalba (ossidiana e giada), Bakunawa Mangialune, Falag che Inghiotte, Lingua che Assaggia.

Anteprime: `Docs/Anteprime/forme_evolute.jpg` e `forme_evolute_boss.jpg`.

**Mostri rifiniti.** Sette umanoidi sembravano corpi nudi qualunque. Ora: la Statua che Respira ha crepe da cui esce luce calda; la Madre di Pietra crepe d'ambra; il Tuo Riflesso è uno specchio incrinato; il Cieco Luminoso ha un'aureola di occhi-luce; il Ricordo Mangiato perde frammenti che gli fluttuano attorno; il Dente del Patto ha carne di gengiva e denti d'osso; La Prima Gola ha al posto del viso un buco nero con due corone di denti (`Docs/Anteprime/mostri_rifiniti.jpg`). Poi altri cinque: la Yuki-onna ha un kimono lungo con l'obi, brina e ghiaccioli; le due Annegate hanno pelle bagnata, vene scure e alghe che pendono; i Ghoul hanno chiazze di carne marcia e ossa che affiorano, e l'Anziano occhi gialli di fame (`mostri_rifiniti_2.jpg`). Il Re dei Goblin ha ora un mantello rosso strappato e una cintura di teschi-trofeo (`re_dei_goblin.png`).

**Fauna del dungeon.** Pipistrelli (colonie che si alzano in volo se fai rumore), lucciole, braci volanti. Ora anche: scarabei (cripte, statue), granchietti (lago, mare) e vermi (Ventre) che scappano quando ti avvicini e si rifanno la tana altrove; falene (bosco, caldera) e farfalle d'ottone meccaniche (Tempo) che svolazzano attirate dalla tua luce.

**Effetti che non venivano usati.** Quattro mesh di effetti erano pronte ma mai chiamate. Ora sono collegate: la cupola dello scudo quando lo Scudiero alza lo scudo, le catene che inchiodano il nemico dopo una parata perfetta, il lampo dove colpiscono frecce e proiettili, la meteora sotto di te negli attacchi ad area dei boss demoni.

**Famigli rifatti.** Erano blocchi grigi. Ora: il corvo di Sela ha le ali spiegate penna per penna e gli occhi d'ambra, e batte le ali; la lucciola ha l'addome che brilla e le ali di vetro; la salamandra di Brannock ha zampe vere e una cresta di fuoco; lo spettro ha cappuccio, maniche e mani d'ossa. Guardano dove vanno (`Docs/Anteprime/famigli.jpg`).

**Erranti e fonte benedetta.** Gli Erranti in piazza sono ora persone vere, svuotate: curve, braccia abbandonate, la testa che pende, nel sudario grigio. La fonte benedetta del dungeon è una vasca ottagonale con la coppa, il sole d'oro del Concilio, l'acqua che cade e le candele sul bordo.

**Rocce e cristalli fluttuanti.** Rifatti: grappoli di cristallo viola del Vuoto, e rocce con crepe che brillano e radici che pendono. Non vengono più tinte di grigio dal codice.

**Proiettili dei mostri.** Non più sfere grigie: aculei d'osso (bestie), teschi con fiamma azzurra (non morti, spiriti), palle di fuoco (demoni), schegge di ghiaccio, gocce di bile (draghi, erranti). Se ne rifletti uno con la parata perfetta, si gira davvero.

**Trappole e arredo (kit 4).** Piastra a punte, lama a pendolo, gabbia appesa con scheletro, catene a muro, ossario, candele, altare di sangue.

**Biomi che avevano poco arredo (kit 5 e 6).**
- Lago: barca affondata, canneto, pontile marcio.
- Caldera: cristalli di ghiaccio, **esploratore congelato** (corpo vero, torcia alzata, ghiaccio fino alla vita), stalattiti.
- Mare: ancora gigante, costole di balena, conchiglia gigante con perla.
- Ventre: prato di villi, pozza acida con ossa ed elmo che si sciolgono, cuore incastrato nel muro.
- Tempo: il pavimento mancava (usava la pietra generica), ora è una lastra scura con un quadrante d'ottone incassato e una lancetta spezzata.
- **La Bocca**: ugola che pende, dente cariato grande come una casa, **gli Inghiottiti** (tre discensori incastrati nella gengiva con le braccia alzate), fili di saliva.

**Animazioni nuove.**
- **Command** (si impenna e ruggisce) su 50 creature non umanoidi: i capi bestia ora danno gli ordini con un gesto, e i boss urlano quando evolvono.
- Per il tuo personaggio: tiro con l'arco, colpo di pistola col rinculo, ricarica, bere la pozione (hanno sostituito una vecchia `Drink` che non portava la mano alla bocca). Partono da sole quando spari, ricarichi, bevi o usi i Doni (Passo Grigio → Cast, Mano di Cenere → CastAOE, Ultima Forma → urlo).

**Capelli.** Tutti e 7 gli stili avevano la calotta *dentro* il cranio: il personaggio sembrava calvo con una coda che galleggiava dietro. Rifatti sul cuoio capelluto vero, con un'attaccatura misurata sulla testa: corti, lunghi, coda, cresta, treccine, chignon, selvaggi (`Docs/Anteprime/capelli.png`).

**Corna.** Fluttuavano 5-15 cm sopra la testa. Ora le radici sono sul cranio; le corna d'ariete sono state rifatte perché si arricciano di lato (`Docs/Anteprime/corna.png`).

**Vestiti di classe.** Spallacci ed elmo galleggiavano sopra il corpo, e il cappuccio dell'Arciere non si vedeva. Ora spallacci, elmo con il nasale e cappuccio seguono la pelle (`Docs/Anteprime/set_giocatore.jpg`).

**Barbe.** Il creatore aveva 6 barbe ma un solo modello, e quello stava sul collo invece che sul mento. Ora sono 6 barbe vere che seguono la pelle del viso: corta, pizzetto, baffi, folta, lunga, da nano con le trecce (`Docs/Anteprime/barbe.png`).

**La tua aura.** Anche il tuo personaggio ora "farma aura": una luce discreta del colore della classe (blu acciaio, oro, verde, brace) che vira al viola grigio man mano che sale la Lacerazione, pulsa di rosso quando stai per morire, ed esplode viola nell'Ultima Forma. Anche ogni NPC di Soglia ha una sua aura tenue, sempre della stessa tinta.

**Élite.** I mostri élite (anche quelli diventati élite mangiando) hanno un'aura d'oro pulsante.

**Soglia ha i suoi edifici.** Prima ogni bottega era la stessa casa. Ora ci sono la **Gilda dei Discensori** (pietra, stendardi coi denti della Gola, picconi incrociati, campanile dell'adunata), la **Fucina** (aperta sul davanti, camino grande, braci, incudine, armi appese, barile per temprare), la **Locanda** (balconata, insegna col boccale, barili), l'**Erborista** (erbe a seccare sotto la gronda, vasi, porta verde), la **Stalla** (portoni aperti, fieno, abbeveratoio) e le **baracche degli esuli** (assi e telo) (`Docs/Anteprime/ambienti_kit8.jpg`).

**Porte del dungeon e bivacco.** L'uscita di ogni piano era un cubo scuro, l'ingresso un cubo chiaro, il fuoco del bivacco un cilindro arancione. Ora l'uscita è un arco di pietra con le scale che scendono nel buio, l'ingresso un arco con la porta di legno chiodata, e il bivacco un falò fra le pietre con il giaciglio. Gli archi si appoggiano al muro della loro casella come i pezzi del kit (se i muri sono girati, `gola.KitYaw` gira anche loro).

**L'Argano della Gola.** Al posto del cubo c'è la gru di legno con il tamburo e la catena, sopra la bocca del pozzo: anello di pietra, vuoto nero con un filo di luce rossa in fondo, ringhiera con catene, sigillo del Concilio. Si scende dal varco della ringhiera vicino alla gru.

**Tane dei boss.** Erano stanze vuote. Ora hanno un pezzo centrale secondo il bioma: trono di teschi con la corona abbandonata sul sedile, nido di rami con uova che brillano, oppure cerchio rituale con monoliti e rune viola. In più bracieri agli angoli, ossari, e il cancello sigillato con le rune nel muro di fondo, dietro il trono: la via verso il blocco successivo.

**Cavalcature.** Le cavalcature ora sono quelle riggate, che camminano e galoppano insieme a te. Alla stalla premi E per salire, e di nuovo E per cambiare animale: cavallo, **cervo bianco** (più veloce, travolge poco) o **cinghiale da guerra** (lento, travolge fortissimo). Il tasto 1 ti fa smontare. Il tuo personaggio ha una nuova animazione `Ride` (in sella, mani alle redini, rimbalzo del trotto).

**Bug trovati e corretti.**
- Un commento aveva "mangiato" il codice che sceglie i gregari delle bande profonde. I capi sarebbero arrivati da soli, e il file non avrebbe compilato (graffa in più).
- Tutte le **catene** (muri, gabbie, Argano, ancora, pontile, pozzo, Coro degli Annegati, Bukavac) erano anelli impilati come rondelle. Ora sono maglie vere che si incastrano.
- Le **casse** cercavano il modello nella cartella e col nome sbagliati: sarebbero rimaste blocchi colorati. Ora usano `SM_Cassa_Grande` e `SM_Cassa_Piccola` con i loro materiali.
- I **famigli** caricavano il modello di Blender e poi lo schiacciavano con la scala della sfera segnaposto (il corvo era 0,35 × 0,2 × 0,2). Corretto.
- Lo **scudo** dello Scudiero non esisteva: ora c'è (`SM_Scudo`, scudo a mandorla con l'emblema dei denti della Gola).
- Sette mostri del folklore avevano il modello pronto ma non erano collegati: Grootslang, Qalupalik, Nuckelavee, Hafgufa, Camazotz, Bakunawa, Falag. Sarebbero apparsi come blocchi. Ora sono collegati, e c'è un ripiego automatico per nome (`Nome del Mostro` → `SK_Nome_del_Mostro`).

**Kit di Soglia ricostruito.** Dopo la correzione della spada e della lanterna, tutti i pezzi della città sono stati rigenerati (casa, torre, tempio, bancarella, pozzo, lampione, staccionata, carro). Anteprima: `Docs/Anteprime/soglia_kit_v2.jpg`.

**Bestiario completo, versione 2.** Tutti i 125 modelli riggati, resi dal file Blender finale (dopo tutte le rifiniture della notte): `Docs/Anteprime/bestiario_completo_v2.jpg`. È la foto di gruppo da cui partire per dirmi cosa non ti piace.

**Vecchio Bambino rifinito.** Era un nudo generico. Ora: camicia da notte strappata (toppe scure), bambola di pezza con bottoni stretta nella mano, ciuffi bianchi ai lati della testa calva, occhi neri. `Docs/Anteprime/vecchio_bambino.png`.

**Golem di Muschio rifinito.** Pietra grigio-verde a chiazze di muschio, crepe scure, lastre di roccia incastrate su spalle/avambracci/schiena, muschio che pende da braccia e petto, occhi di muschio che brilla. `Docs/Anteprime/golem_muschio.png`.

**Ombra Staccata rifinita.** Brandelli di buio che pendono da braccia e schiena, fumo nero che sale da spalle e testa, occhi bianchi accesi. `Docs/Anteprime/ombra_staccata.png`.

**Cavalcature con la sella.** Cavallo, cervo e cinghiale hanno sella di cuoio con pomo e paletta, sottopancia, staffe di ferro, briglia e redini fino alla sella (misurate sul corpo vero di ciascuno). `Docs/Anteprime/cavalcature_sella.jpg`. Lo script di rifinitura ora si rifiuta di girare due volte sullo stesso modello (prima accumulava i pezzi).

**Il Patto rifinito.** Il tronco pallido del piano 100 ha venature d'oro che brillano (il patto scritto nella corteccia), due catene di ferro a spirale che lo cingono, cavità buie e il cuore che pulsa più forte. `Docs/Anteprime/il_patto.png`.

**Esploratore Smarrito e Pellegrino Senza Volto rifiniti.** Cappuccio vero con visiera e pellegrina (prima il cappuccio 'seconda pelle' veniva a pezzi); l'esploratore ha mantello logoro, corda a tracolla e fango addosso; il pellegrino ha il saio, un rosario di pietre e — sotto il cappuccio — solo buio. `Docs/Anteprime/cappucci.jpg`.

**Pastore Pietrificato rifinito** (e la sua forma che cammina): cappuccio di pietra, licheni, crepe scure, una colomba di pietra sulla spalla.

**Jotun della Caldera rifinito.** Crepe di ghiaccio azzurre che brillano sulla pelle, cristalli sulle spalle e sulla schiena, barba di ghiaccioli.

**Sirena Rovescia rifinita.** Creste di pinne dietro avambracci e polpacci, squame che brillano a chiazze.

**Strzyga, Fata Spenta, Berretto Rosso rifiniti.** La strzyga ha piume scure su torso e braccia, occhi d'oro da gufo e artigli ai piedi; la fata spenta ha venature grigie dove brillava e un vestito di petali secchi; il berretto rosso ha sangue fresco fino ai gomiti, sul cappello, e pelle piagata. `Docs/Anteprime/strzyga_fata_berretto.jpg`.

**Cronomante Cieco rifinito** (e il Cronomante che Vede): cappuccio della tunica, benda sugli occhi, rune d'ottone che brillano sulla veste, ingranaggi appesi alla cintura, quadranti che orbitano. `Docs/Anteprime/cronomante.jpg`.

**Discensori e Soldato di Domani rifiniti.** Il Discensore Gelato ha brina a chiazze, ghiaccioli che pendono da braccia e mento, occhi bianchi; il Rango S ha fregi d'oro sulla corazza, cicatrici di luce viola e un mantello corto rosso; il Soldato di Domani ha fessure da cui esce la luce del tempo e cavi lungo le braccia. `Docs/Anteprime/discensori.jpg`.

**Kelpie ed Each-uisge rifiniti.** Alghe e gocce d'acqua che pendono da ventre, collo e criniera, pelle lucida di bagnato, occhi verdi di palude.

**Surtr Capovolto rifinito** (e Surtr dalla Fiamma Nera): pelle a crosta di lava con crepe che brillano, fumo nero che sale da spalle e testa, corona di brace. `Docs/Anteprime/surtr.jpg`.

**Qalupalik rifinita.** Cappuccio dell'amauti con bordo di pelliccia, alghe gelate che gocciolano da maniche e fianchi, mani palmate.

**Annis Faccia Blu rifinita.** Scialle a cappuccio di stracci neri, capelli grigi e radi, verruche scure, denti di ferro.

**Leshy Antico rifinito.** Corteccia screpolata con linfa verde che brilla, muschio che pende da braccia e petto, funghi su spalle e testa.

**Hobgoblin rifinito.** Pittura di guerra rossa, collana di teschi, cicatrici chiare.

**Goblin rifinito.** Fango a chiazze, strisce di pittura gialla, orecchino d'osso, denti gialli (resta verde).

**Capitano d'Ossa rifinito.** Mantello lacero rosso scuro con l'orlo strappato, ruggine sulle piastre, sale cristallizzato sulle ossa.

**Scheletro di Sale rifinito.** Cristalli di sale che crescono da spalle, costole e cranio; ossa incrostate di bianco.

**Salamandra di Brina rifinita.** Cresta di cristalli di ghiaccio lungo schiena e coda, brina a chiazze, ghiaccioli sotto il mento.

**Gashadokuro rifinito** (e il Re delle Ossa Cave): catene arrugginite che pendono dalle costole, terra e muschio sulle ossa, occhi di fuoco fatuo.

**Barghest e Lupo di Basalto rifiniti.** Il barghest ha fumo nero che sale dalla schiena, occhi di brace e zampe che bruciano; il lupo di basalto ha crepe di lava sulla pelle di pietra e occhi arancio.

**Cittadini di Soglia vestiti.** I sei cittadini della folla avevano vestiti sottili come pelle dipinta. Ora: tunica o camicia con gilet, gonna rigida al ginocchio con pieghe per le donne, cintura di cuoio, grembiule per l'oste e la vecchia, cappuccio con pellegrina e mantello per il vecchio, mantello per il facchino. Anteprima: `Docs/Anteprime/cittadini_v2.jpg`.

## 2c. Audio (il gioco era muto)

Non c'era un solo suono. Ho generato **31 WAV procedurali** con uno script (`Tools/Blender/gen_sfx.py`, numpy: niente da scaricare, niente da comprare) in `Content_Raw/Audio/`:
- **12 ambienti in loop** (stereo, 12 s, senza cuciture): uno per bioma — vento tra i cristalli di sale, fronde del Bosco Rovesciato, gocce del Lago, rombo di lava e bolle della Caldera, onde del Mare Pensile, bordone della Selva di Pietra, ronzio del Sole Nero, tic-tac e ingranaggi del Rovescio del Tempo, battito cardiaco del Ventre, respiro e saliva della Bocca — più Soglia (vento, brusio, una campana) e la **Selva di Brace** che crepita (suono 3D, lo senti avvicinandoti).
- **19 effetti** (mono, 3D con attenuazione: pieno entro 6 m, sfuma a 30 m): colpo su carne, colpo su pietra/metallo, parata di scudo, freccia, sparo, ruggito, morte del mostro, urlo di goblin, passo, pozione, magia, esplosione, cassa, porta, colpo subìto, fuoco freddo, livello, corno del boss, cavalcatura.

Dove suonano (tutto "se l'asset c'è", altrimenti silenzio senza errori — `Source/LaGola/GolaAudio.h`):
- entri in città o in un piano → parte il loop del bioma (dissolvenza 2,5 s) e un "porta" che si apre;
- ogni mostro colpito (carne o pietra a seconda del tipo), ogni morte (boss più gravi e lenti), goblin che urlano un terzo delle volte, ruggito al caricamento di un attacco pesante per boss/miniboss/mostri grossi;
- il boss ti vede → corno di guerra;
- ogni VFX dei poteri porta il suo suono (fuoco freddo, esplosione, fulmine, magia);
- te: parata, guardia, freccia/sparo, pozione, Passo Grigio, Mano di Cenere, colpo subìto, livello, salire a cavallo, **passi** (ritmo che segue la velocità, zoccoli a cavallo); cassa che si apre.

`gola_import3.py` importa anche i WAV e mette in loop gli `S_Amb_*`. Sono suoni sintetici: puliti ma semplici. Se un giorno vuoi campioni veri basta sostituire i WAV con lo stesso nome.

## 3. IA (dettagli in `Docs/IA_MOSTRI_E_MONDO.md`)

**Percezione.** I mostri non sanno più dove sei: vedono, sentono (corsa, colpi, spari), fiutano. Gli stati sono ignaro, sospetto, allerta e caccia, con `?`, `!` e `z` sopra la testa. L'allarme si passa tra alleati. Se colpisci chi dorme fai danno doppio.

**Vita propria.** Quando non ti vedono:
- i capi pattugliano e i gregari li seguono in formazione;
- le bestie annusano il terreno;
- i non morti fanno la guardia;
- gli spiriti fluttuano.

**Selva di Brace.** Su alcuni piani 11-60 una stanza ha alberi di fuoco. Brucia chi non è di fiamma, e puoi attirarci dentro i mostri.

**Regista della Gola.** Alterna quiete, crescita, picco e respiro: manda cacciatori se è tutto troppo calmo e si ferma quando stai crollando. Ci sono 10 eventi di bioma (lapidi che sussurrano, eclissi, statue che si spostano, contrazioni del Ventre...).

**Comportamenti unici.**

| Mostro | Comportamento |
|---|---|
| Statua che Respira | Si muove solo se non la guardi |
| Granchio di Soffitto | Ti cade addosso dal soffitto |
| Ombra Staccata | Riappare nella tua ombra |
| Vecchio Bambino | Piange e chiama tutti |
| Clessidra Vivente | Riavvolge il tempo |
| Eco Solido | Ti restituisce i colpi |
| Il Tuo Riflesso | Para quando pari |
| Cieco Luminoso | Sente al triplo |

**Fasi dei boss.** A 2/3 di vita: frase propria e rinforzi. A 1/3: disperazione.

**Soglia viva.**
- Gli NPC riggati fanno l'animazione di ciò che stanno facendo e ti seguono con lo sguardo.
- La folla passeggia, chiacchiera, ti saluta, scappa se sei ricercato e ti evita se sei grigio.
- Bug corretto: gli NPC non si spostavano mai, perché `NpcActors` veniva svuotato dopo averli creati.

**Ambienti in gioco.** I muri e i pavimenti del dungeon usano il kit di Blender del bioma, istanziato (leggero). I cubi restano come collisione invisibile. Soglia usa case, tempio e torri veri, più l'arredo della piazza. Le armi usano il loro modello `SM_W_<Nome>`.

**Trappole vive.** Nei corridoi ci sono piastre a punte e lame a pendolo. Feriscono te e i mostri stupidi (Wits < 2); boss e mini-boss non ci cadono.

**Tattiche dei furbi.** Jorogumo, Strzyga, Annis, Yuki-onna, il Riflesso, i Discensori, Kelpie e altri cacciatori solitari ora:
- **ti tendono un'imboscata**: invece di venirti incontro si nascondono dietro un angolo vicino a dove ti hanno sentito, e il primo colpo arriva quasi senza preavviso;
- **ti attirano sulle punte**: si mettono dall'altra parte di una piastra carica e ti fanno cenno di avvicinarti.

**Nemesi.** Il mostro che ti uccide prende un nome ("Ghoul Spezzalame"), diventa più forte e ti aspetta sul suo piano. Ti deride quando ti vede, ha la sua barra della vita, e ogni volta che ti uccide cresce. Ucciderlo vale molto. Si salva con la partita.

**Colpi di stato.** Nelle bande con un re, un capo ambizioso può tradire il re ferito: la banda si spacca in due e combatte. Chi vince prende la corona.

**Chi scappa torna.** Un mostro che fugge si cura, raduna fino a tre compagni e torna a cercarti dove ti ha visto l'ultima volta.

**Evoluzione dei boss.** La trasformazione si vede: cerchio runico, colonna di fuoco freddo, onda d'urto, urlo. Il boss cresce davvero del 25%.

## 3b. Il tuo personaggio ha il corpo vero

Al posto del manichino Manny c'è **SK_Gola_Corpo**.
- **Morph:** gli slider del creatore muovono le 46 morph (muscoli, grasso, seno, glutei, spalle, mascella, naso, età...) e la specie aggiunge i suoi tratti (orecchie elfiche, mascella orchesca...).
- **Testa:** capelli, barba e corna di Blender si agganciano all'osso della testa. Lo stile 7 dei capelli è rasato; i demoni hanno le corna di default.
- **Animazioni:** seguono lo stato del personaggio: fermo, cammina, corre, combo d'attacco a 3 colpi, parata, schivata, colpito, morte.

**Vestiti per classe:** Spadaccino (giubba di cuoio, pettorale, spallacci), Scudiero (cotta, tabarro rosso, elmo), Arciere (tunica verde col cappuccio), Pistolero (spolverino, gilet rosso, cappello a tesa larga). Sono skeletal mesh sullo stesso scheletro: seguono le animazioni e anche le morph del creatore.

Codice in `GolaPlayerBody.cpp`. Se il corpo non è ancora importato resta il manichino, così non si rompe niente.

## 4. Revisione del codice

Un secondo controllo ha riletto tutto il C++ cercando errori di compilazione e ne ha corretti 5:
- `FRandRange` con interi, che è ambiguo;
- `GKitYaw` usato prima di essere dichiarato;
- `Look` usato sia come variabile sia come funzione (ora la funzione si chiama `LookInput`);
- `NearChest` era protetta;
- mancava un `#include`.

Un terzo controllo (alle 5) sul codice nuovo non ha trovato errori. Ha segnalato:
- un parametro `Lair` che oscurava un membro (con le impostazioni V7 è un errore) → rinominato;
- l'unity build disattivata, per evitare scontri tra helper con nomi di una lettera;
- tre bug di logica corretti: la crescita del boss evoluto veniva annullata; un mostro poteva iniziare l'esca a metà attacco; la lama a pendolo poteva uccidere i boss.

Un quinto controllo (alle 7) sul codice audio ha trovato un errore vero (`EGolaFam::Costrutto`, un tipo che non esiste) → corretto. Un quarto controllo (alle 6:40) sulle modifiche successive (famigli, cancello del boss, rocce fluttuanti, cavalcatura) non ha trovato errori; ha segnalato che il corvo forzava la scala anche senza modello → corretto.

Il codice **non è ancora stato compilato**: è il prossimo passo.

## 5. Cosa fare stamattina (in ordine)

1. **Doppio clic su `D:\LaGola\Tools\compila.bat`** (compila senza aprire Visual Studio e scrive `Saved\compila.log`; a fine corsa stampa solo le righe con "error"). Oppure apri `LaGola.sln` → Compila (Development Editor). Se ci sono errori, mandami `compila.log` o incolla le righe.
2. Apri l'editor → console Python: `exec(open(r'D:/LaGola/Content/Python/gola_import3.py').read())`. Reimporta solo gli FBX cambiati: la prima volta sono tanti, ci vorrà un po'.
3. Gioca:
   - Piano 1: muoviti piano, guarda i `?`/`!`.
   - Spara: tutto il piano viene a cercarti.
   - In città: guarda la folla e gli NPC.
4. Se i muri del dungeon guardano dalla parte sbagliata: console `gola.KitYaw 180`.
5. Se l'arma in mano è storta: console `gola.ArmaP`, `gola.ArmaY`, `gola.ArmaR` (gradi) e `gola.ArmaX`, `gola.ArmaZ` (cm). Cambiano dal vivo. Prova per primo `gola.ArmaP 90` oppure `gola.ArmaR 90`. Quando è giusta dimmi i numeri e li metto come default.
6. Prova le animazioni nuove: tiro con l'arco e con la pistola, ricarica, pozione (bevi), i tre Doni, e a cavallo (stalla in città).
7. **Se tiro con l'arco e pistola non animano**: era un bug dell'import (`gola_import3.py` tagliava i nomi con `_`: `Shoot_Bow` diventava `Bow`). Corretto; le animazioni già importate con il nome vecchio vanno rinominate a mano (`A_Gola_Corpo_Bow` → `A_Gola_Corpo_Shoot_Bow`, idem `Pistol`) oppure cancella la cartella `Creatures/Gola_Corpo` e rilancia lo script.
8. Alza il volume: in città deve partire il vento con la campana; nel piano 1 il vento tra i cristalli. Se gli ambienti non vanno in loop, apri un `S_Amb_*` nell'editor e spunta **Looping** (lo script lo fa da solo, ma controlla).
9. Quando vuoi che compili e provi io: ri-approva l'accesso al computer (la lista delle app approvate si è svuotata di notte). Senza, posso solo scrivere file.
10. **(Opzionale, sperimentale)** `exec(open(r'D:/LaGola/Content/Python/gola_textures.py').read())` mette le texture PBR (quelle già in `Content_Raw/Textures`) sui muri, pavimenti ed edifici importati da Blender, con un materiale **triplanare** (non servono UV) e una tinta per bioma: sale, carne, ghiaccio, roccia bagnata, legno, tegole, ossa… È il passo che fa il salto verso il realistico. Se qualcosa viene rosa o brutto: tocca gli FBX in `Content_Raw/Env` (o cancella le mesh) e rilancia `gola_import3.py` → tornano i colori piatti.
