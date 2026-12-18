# Combattimento nuovo (26 nov) — mosse a dati, modelli sostituibili

Giudizio di Brendon: "omino che attacca male, sempre lo stesso colpo, legnosissimo, zero effetti, 4-6 generazioni fa".
Riferimento: **Black Myth: Wukong** (fotogrammi analizzati in memoria `combattimento-wukong.md`).

## 0. Modus operandi (regola fissa)
- Prima **gameplay e pattern**, su modelli provvisori (anche stilizzati) ma **riggati e animati**. Vale per giocatore, nemici e padroni.
- La logica non conosce mai una clip o un modello: chiede un **ruolo** ("attacco_pesante", "balzo"...). Ogni modello ha una tabella ruolo → clip.
- Quando arriva un modello bello si cambia **solo** il modello e la sua tabella.

## 1. Anatomia di una mossa (uguale per tutti)
| Fase | Cosa succede | Wukong (misurato) |
|---|---|---|
| **Carica** | animazione del ruolo rallentata/tenuta, segnale (lampo, polvere, ruggito, bagliore dell'elemento), il corpo si gira verso il bersaglio *solo qui* | colpo del giocatore 0,3 s; attacco del boss ~1 s + lampo bianco |
| **Attiva** | forma del colpo (arco, cerchio, linea, punto a terra, proiettile) controllata ogni fotogramma; **scatto** (cm in s); ogni bersaglio colpito una volta sola | il boss attraversa l'arena in 0,2 s |
| **Impatto** | fermo di entrambi 4-6 fotogrammi (60 fps), scossa di camera nella direzione del colpo, scintille/sangue sul punto, reazione del colpito (testa e busto anche se non barcolla), spinta | fermo ~0,1 s, scintille che si allargano |
| **Recupero** | finestra di punizione per il giocatore; per il giocatore: il tasto premuto resta in coda e parte qui; la schivata interrompe il recupero, mai l'attiva | ~0,4 s fra un colpo e l'altro |

L'ambiente reagisce alle mosse grandi: onda nell'acqua, polvere, crepe, braci, foglie (per bioma).

## 2. Ruoli di animazione
`idle, cammina, corre, leggero_1..4, pesante, carica_pesante, balzo, spazzata, schianto, ruggito, lancio, presa, schivata, reazione_davanti, reazione_dietro, barcolla, a_terra, rialzo, morte`
- Tabella: `Content_Raw/Dati/ruoli_modelli.txt` (`@modello <cartella>` poi `ruolo = clip`).
- Ruolo mancante → ruolo vicino (spazzata → pesante → leggero_1) + **posa procedurale** di supporto (impennata, inclinazione, scala del corpo durante la carica), così anche un modello con 2 clip ha mosse leggibili.
- La durata di ogni fase la decide la MOSSA; la clip viene adattata (rate) alla fase, mai il contrario.

## 3. File delle mosse
`Content_Raw/Dati/mosse.txt` (letto all'avvio, si cambia senza compilare):
```
@mossa gashadokuro.mano_della_fossa | Mano della fossa
ruolo schianto
carica 1.3 segnale cerchio_a_terra polvere ruggito
attiva 0.25 forma cerchio 260 sotto_bersaglio danno 1.8 spinta 0 lancia 700
impatto fermo 0.08 camera 14 effetto ossa
recupero 1.6
```
`@schema <chi>` elenca le mosse con distanza, peso e condizioni (fase, vita, distanza, ripetizioni vietate).

## 4. Giocatore
- Animazioni: **Paragon Aurora** (già in Content, 202 clip: combo di spada, abilità, schivate, reazioni) riadattate sullo scheletro del protagonista; poi Kwang/Greystone (da aggiungere col launcher, serve l'accesso Epic di Brendon).
- Leggero: catena di 4 colpi **diversi** (leggero_1..4) con scatto 60-120 cm ciascuno; il 4° più ampio.
- Pesante: carica tenibile (rilascio = più forza), poi le combo esistenti (Squarcio, Rintocco, Spezzaguardia, Mietitura) come mosse del file.
- Niente camminata durante l'attiva; rotazione morbida verso il bersaglio solo in carica.
- Scia della lama vera (traccia della punta), scintille/sangue sul punto di contatto, fermo e camera.

## 5. Nemici comuni per indole del corpo (2-3 mosse a testa)
- **Umanoide armato** (goblin, ghoul, pellegrini): fendente rapido (carica 0,35), affondo con scatto 250 cm (carica 0,6), a volte finta.
- **Bestia** (barghest, lupi): morso, balzo da 6 m (carica 0,8 con impennata), girata della coda/spinta laterale.
- **Grosso** (golem, orchi): schianto a terra a cerchio (carica 1,1, polvere), spazzata ad arco largo, presa.
- **Volante** (grifone, pipistrelli): picchiata in linea (segnale: si alza e grida), raffica d'ala che spinge.
- **Lanciatore** (stregoni, sputatori): proiettile con traccia a terra, ritirata quando sei vicino.
- **Strisciante** (ragni, serpi, kraken giovane): sputo a cono, scatto laterale, avvolgimento.

### Regole per tutti i nemici (Brendon: "divertenti da attaccare, e devono attaccarti con attacchi diversi")
- **Mai lo stesso attacco due volte di fila**; almeno 3 mosse per nemico, mescolate in catene (es. fendente → affondo, morso → balzo).
- **Divertenti da colpire**: reazione diversa secondo direzione e forza (testa scattata, piegato, spinto indietro, sbalzato in aria, a terra e rialzo); i piccoli si lanciano e si possono tenere in aria; la postura rotta apre il **colpo di grazia** con animazione; morti diverse (per spinta, in aria, decapitazione del colpo pesante).
- Ogni colpo a segno si sente: fermo, suono pesante, scintille o sangue nel punto preciso, pezzi di armatura o d'ossa che saltano.
- Varietà di distanza: ogni nemico ha almeno una mossa da vicino e una che ti raggiunge (balzo, affondo, proiettile).

## 6. Padroni (3-4 mosse firma ciascuno, una da "bocca aperta")
| Piano | Padrone | Mosse (★ = la spettacolare) |
|---|---|---|
| 5 | Annis Faccia Blu | artigli in tre tempi; velo e ricomparsa alle spalle; ★ canto: le dita si allungano dal buio in 6 linee a ventaglio |
| 10 | Gashadokuro | schiaffo a spazzata; mano della fossa (cerchio sotto i piedi); ★ crollo: si spezza in una pioggia di ossa e si ricompone dall'altra parte dell'arena |
| 15 | Leshy Antico | frustata di rami; radici in linea verso di te; ★ il bosco si chiude: anello di tronchi che si stringe, un solo varco |
| 20 | Chimera | tre teste a turno (fuoco a cono, veleno a pozze, carica di capra); ★ ruggito triplo con le tre armi insieme |
| 25 | Bukavac Urlante | carica a corna; tuffo e riemersione; ★ urlo che increspa l'aria (onda visibile, schivata nell'istante giusto) |
| 30 | Nuckelavee | galoppo in linea; scia di Grigiore; ★ si scortica: pioggia di sangue nero che lascia pozze |
| 35 | Cuore di Ghiaccio | spuntoni sotto e attorno; gelo se resti fermo; ★ battito: onde di gelo concentriche ritmate, salta nel vuoto fra due onde |
| 40 | Surtr Capovolto | pioggia di braci (5 cerchi); fendente di fiamma a terra; ★ cade verso l'alto: sale nel buio e piomba giù in una colonna di fuoco |
| 45 | Kraken Giovane | tentacoli dal suolo in fila; inchiostro; ★ risucchio: tira verso il becco, si corre contro |
| 50 | Hafgufa | isola che si muove; ondata; ★ apre la bocca-golfo: l'acqua dell'arena scorre verso di lei |
| 55 | Pastore Pietrificato | bastonata; pecore di pietra lanciate; ★ sguardo che pietrifica a cono (nasconditi dietro le pecore) |
| 60 | Madre di Pietra | figli dalle pareti; pugno-frana; ★ la parete partorisce: massi che rotolano dalla parete dell'arena |
| 65 | Camazotz | picchiata; morso che succhia; ★ notte di Xibalba: buio totale, solo il battito d'ali dice dov'è |
| 70 | Bakunawa | spire a terra; morso di luna; ★ ingoia la luna: arena al buio, poi fascio di luce dalla bocca |
| 75 | Cronomante Cieco | colpi ritardati (eco); riavvolge la tua posizione; ★ tempo fermo: proiettili sospesi che ripartono tutti insieme |
| 80 | Ouroboros di Cenere | anello di corpo che si stringe; morso alla coda; ★ si spezza in due serpenti |
| 85 | La Lingua | lingua che afferra a distanza; saliva acida; ★ assaggio: ti tira dentro, QTE per uscire |
| 90 | Falag | onde del ventre; inghiottire i piccoli per curarsi; ★ deglutizione: il pavimento scorre verso la gola |
| 95 | La Prima Gola | eco delle mosse dei padroni battuti; ★ tutte le bocche dell'arena si aprono a turno |
| 100 | Erebo | buio che cancella il terreno; tentacoli d'ombra; ★ notte senza fine (con Nyx: Sacro/Vuoto a turni) |

Le meccaniche firma già scritte (GolaBossFirme.cpp) restano: diventano mosse del file.

## 6b. Monster Hunter (Gogmazios, martello; fotogrammi 309-313 s)
- Il mostro è **enorme**: riempie lo schermo, il cacciatore lavora sotto la pancia e sulle zampe.
- Si colpiscono **parti del corpo** (zampe, testa, coda): ogni parte reagisce, si rompe, cambia le mosse (zampa rotta → zoppica, coda tagliata → niente spazzata).
- L'impatto del martello sulla zampa: scintille e braci sul punto, pezzi di catrame/roccia che saltano.
- Il mostro "perde" materiale del bioma (catrame e fuoco che colano), lava e fuoco attorno reagiscono.
- Da prendere per La Gola: **parti rompibili** dei padroni grandi (Gashadokuro: braccia; Kraken: tentacoli; Chimera: teste), posizione sotto/dietro che conta, collera (più veloce, segnali rossi) dopo una parte rotta.

## 7. Ordine dei lavori
1. Motore delle mosse (`GolaMosse.cpp`, nuovo file: niente campi negli header) + `mosse.txt` + `ruoli_modelli.txt`.
2. Giocatore con le clip di Aurora: colpo a tempo, fermo, camera, scia, scintille.
3. Un nemico comune per tipo, poi **Annis e Gashadokuro da vetrina**.
4. Ogni passo: video a 60 fps → foglio di fotogrammi accanto a Wukong, e lo giudica Brendon.
5. Poi gli altri padroni, uno alla volta.

## 8. Stato (27 nov mattina) — scritto, NON ancora compilato né provato
- **Colpo a tempo** (GolaCharacter.cpp, `GolaColpoInizia/GolaColpoTick`): carica 0,16 s (leggero) / 0,30 s (pesante) con rotazione morbida e scatto fino al bersaglio (si ferma contro di lui), danno alla fine della carica, recupero 0,14 s col tasto in coda, niente camminata durante la carica (25% nel recupero), la capriola annulla la carica. Fermo anche del giocatore all'impatto (0,065 s, ×1,6 pesante). Regolazioni da console: `gola.CaricaLeggero`, `gola.CaricaPesante`, `gola.RecuperoColpo`, `gola.ScattoLeggero`, `gola.ScattoPesante`, `gola.FermoGiocatore`, `gola.DurataLeggero`, `gola.MuoviRecupero`.
- **Catena leggera di 4 colpi diversi** (GolaPlayerBody.cpp): clip di Aurora se esistono (`Aur_Primary_Attack_A/B/C`, finale `Slow_B`), altrimenti Leggero1-3 + Attack3. Pesanti, picchiata, schivata (scatto avanti/indietro) e reazione: Aurora con ritorno alle vecchie.
- **Retarget di Aurora**: `Content/Python/gola_aurora_rt.py` (commandlet, 53 clip → `A_Gola_Corpo_Aur_*`). Da lanciare e controllare a occhio (pose giuste? piedi? spada nella mano destra?).
- **Nemici**: mai lo stesso attacco di fila; ogni attacco la sua clip (Attack/Attack1/Attack2/Attack3, Special per imparabili e onde); reazioni Hit/Hurt alternate.
- Da verificare al collaudo: la prova "Leggero e pesante" controlla il danno subito dopo il tasto, ora arriva 0,16-0,30 s dopo.
- **Giro di prova pronto**: `bash Tools/giro_combat.sh aur` (in sottofondo: >10 min) = retarget Aurora + compila + video `-foto -clipcombat` a 60 fps + fogli in `Saved/Video/combat_fogli` (+ `combattimento_60fps.mp4`). Senza `aur` salta il retarget, `nocomp` salta la compilazione, `piano=N` sceglie il piano.

## 9. 27 nov, 11:40 — compilato (DLL nuova), da provare
- **Arena dei padroni**: F10 → "ARENA DEI PADRONI < 1. Annis Faccia Blu (piano 5) >" → Invio (GolaArena.cpp). Cinematica 4,3 s, poi duello; battuto → il successivo; caduto → si riprova.
- **Mosse uniche** (GolaMosse.cpp) di Annis (Artigli, Balzo dal buio, Scarto e affondo, Mille Dita, Fuochi fatui) e Gashadokuro (Schiaffo d'ossa, Pugno della fossa, Carica delle ossa, Pioggia di ossa, Urlo della fame). Registro: righe `[MOSSA]` e `[ARENA]`.
- **Padroni**: 4 schemi di combo (+ Raffica, + Colpo Trattenuto), ritmo variabile degli attacchi singoli.
- Ancora da fare: retarget di Aurora (`gola_aurora_rt.py`), video a 60 fps con `bash Tools/giro_combat.sh aur nocomp arena=1`, collaudo.

## 10. Direzione di Brendon (27 nov sera) — "appariscente, divertente, bello da guardare, sfidante (abbastanza difficile)"
Riferimenti: **Metal Gear Rising** (Raiden: parata = attacco nella direzione del colpo, contrattacco istantaneo, Blade Mode/Zandatsu), **Stellar Blade** (parata e schivata perfette con rallentatore e contrattacco, combo appariscenti), **Black Myth: Wukong**, **Monster Hunter** (ogni arma un gioco diverso, parti rompibili), **Skyrim** (magie: carica, getto continuo, doppio lancio, rune), **archi** (tendere, mirare, rallentatore in aria, colpi deboli).
Ordine di Brendon: padroni a coppie (5+10, 15+20, …) fino a tutti, poi i mostri normali; protagonista e mob devono attaccare bene. Modelli stilizzati/provvisori ma riggati: animazioni, attacchi e pattern devono restare uguali col modello vero (cambia solo il modello, al massimo le proporzioni).

### Piano del protagonista
1. **Parata alla Raiden**: premi attacco + direzione verso il nemico nell'istante del colpo (finestra 0,15 s) → scintille enormi, fermo, il nemico rimbalza, **contrattacco gratis** (colpo pesante istantaneo). Tre parate perfette di fila o postura rotta → **Taglio di grazia** (esecuzione al rallentatore, "Zandatsu": cura un po' e riempie la stamina).
2. **Schivata perfetta alla Stellar Blade/Bayonetta**: rotolare nell'ultimo 0,15 s prima del colpo → mondo al 25% per 1 s, contrattacco con scatto dietro il nemico.
3. **Combo per arma** (Monster Hunter): spada (rapida, catene di 4 + pesanti), spadone (cariche a 3 livelli, colpi lenti devastanti, super-armatura durante la carica), lance (portata, affondi e parata frontale), pugnali (raffiche e scatti), martello (stordisce la testa). Ogni arma: leggero, pesante, pesante tenuto (carica), attacco dopo schivata, attacco in corsa, attacco in aria.
4. **Magie alla Skyrim**: tasto tenuto = carica (cerchio di energia in mano, più potente), getto continuo per il fuoco/gelo (consuma mana finché tieni), proiettili per tuono/vuoto, **doppio lancio** con magia in entrambe le mani (più grande, spinge indietro), **rune a terra** (trappole), mira con la camera.
5. **Arco**: tieni per tendere (zoom e mira precisa, più danno a corda piena), rilascio; **rallentatore** se tendi in aria o subito dopo una schivata; colpi alla testa/punti deboli ×2; frecce elementali.
6. **Difficoltà**: niente spam (la stamina finisce, un colpo a vuoto lascia scoperti), i mostri puniscono chi attacca a caso, i padroni leggono le schivate ripetute (colpo ritardato), danno alto: 3-5 colpi di padrone uccidono.

## 11. 27 nov sera — fatto (da compilare, il giro della sera ricompila dopo i video)
- **Padroni, tutti** (GolaMosse.cpp): mosse uniche per Annis, Gashadokuro, Leshy, Chimera, Bukavac, Nuckelavee, Cuore di Ghiaccio, Surtr, Kraken, Hafgufa, Pastore, Madre di Pietra, Camazotz, Bakunawa, Cronomante, Ouroboros, La Lingua, Falag, Prima Gola, Erebo/Nyx. Tipi: graffi, balzo, scarto+affondo, carica (anche tripla), mille dita, salve, spazzata, martello, pioggia dal soffitto, urlo ad anello, frusta, radici che corrono, gabbia con varco, soffio a ventaglio, coda a 360°, pozze di veleno, tuffo sottoterra, anelli a ritmo, risucchio, sguardo che pietrifica, eco del tempo.
- **Mostri normali**: mosse per famiglia e taglia, più rare (cooldown x2,2) e con segnali più lunghi (x1,15).
- **Protagonista**: parata alla Raiden per ogni arma da mischia; parata e schivata perfette con rallentatore (mondo al 20-25%, tu a velocità piena) e CONTRATTACCO alle spalle; magie alla Skyrim (getto, carica, rune, carattere per elemento); arco (rallentatore in aria/dopo schivata, zoom, colpo alla testa x2); stamina anche per il leggero.
- **Aurora**: 53 clip riadattate (`A_Gola_Corpo_Aur_*`), usate dalla catena leggera, pesanti, schivata, reazione e picchiata.
- **Musica**: sistema pronto (GolaMusica.cpp), 52 brani in generazione con ACE-Step 1.5 (`D:\AI\musica.ps1`, elenco `Content_Raw/Dati/musiche.txt`), import `gola_musica_import.py`.

## 12. Notte 27→28 nov (turno automatico, fermato alle 04:20 su richiesta)
- **Protagonista invisibile negli attacchi**: le clip di Aurora hanno la radice in scala 1 e SOLO il bacino in cm (le altre ossa in m come il corpo, radice ~97). `GolaAnimInstance` (`Normalizza`) riporta in scala solo le ossa con traslazione >10x quella del modello e mette la scala della radice del modello, clip per clip prima della fusione. Ora i fendenti di Aurora si vedono a figura intera.
- Protagonista in bilico sulla testa del padrone dopo un balzo: scivola di lato (GolaCharacter, `[COLPO] scivolato`); capsule dei mostri non calpestabili.
- Vecchia mezzaluna grigia del fendente spenta (`gola.Mezzaluna 1`); effetti grigi: MID con padre MID (GolaAI SpawnVFX) corretto.
- Camera da duello col bersaglio agganciato (`gola.CamDuello`), luce di riempimento sul protagonista nei piani (`gola.LuceEroe`), oggetti piccoli fra camera e protagonista nascosti (`gola.Copertura`).
- Arena: il padrone non attacca durante la cinematica; duello nel punto più aperto del piano, arredi piccoli entro 14 m tolti.
- HUD: riga del livello sotto la barra della Fame, etichette della mossa speciale sopra le barre, niente obiettivo/racconti nell'arena.
- Prova `-clipcombat`: camera vera di gioco (`-clipcamlato` per la vecchia), registro con camera, corpo, ossa, posizione a schermo e orientamento del padrone.
- **NON compilato** (ultimo commit): la prova sceglie il mostro più resistente e passa al successivo se muore; nome del mostro nelle righe `[MOSSA]` dei mostri comuni.
- Da guardare: nel video contro i mostri comuni (piano 3) il bersaglio era un ratto; le mosse dei mostri comuni partono (Scarto, Affondo, Balzo) ma vanno viste in video.

## 12. 28 nov, Brendon: "le stanze del boss siano sempre uguali esteticamente"
Ogni padrone ha la SUA stanza, identica ogni volta (non il punto aperto casuale del piano): arena costruita sempre con la stessa ricetta (forma, colonne, luci, materiali del bioma, ingresso), in un posto fisso fuori dalla mappa generata. Vale sia per l'arena di prova (F10) sia per la tana vera nel piano.

## 13. 28 nov pomeriggio
- **Musiche nel gioco**: 52 brani generati con ACE-Step 1.5 (D:\AI\musica.ps1, ~5 minuti l'uno, senza il modello linguistico che ne richiedeva 40) e importati in /Game/LaGola/Musica in loop. Calma/pericolo per Soglia, interni, 10 biomi, Velluto; tema unico per i 20 padroni.
- **Tana vera = stanza del padrone** (compilato 12:58), **stile per arma**, **super armatura** con armi pesanti, **posa di guardia** col bersaglio agganciato.

## 14. 28 nov sera (da compilare)
- **Capriola come Dark Souls**: invulnerabile 0,4 s (0,5 col talento), non tutta la capriola; armatura pesante = capriola lenta e meno protetta.
- **Parata come Raiden**: finestra piu larga per i colpi normali, perfetta sempre stretta con contrattacco automatico.
- **Esecuzione alla Zandatsu** a postura rotta: raffica di tagli, vita +15%, stamina piena.
- **Colpo forte caricato** (Triangolo/R tenuto, 3 livelli, super armatura mentre carichi).
- **Da fare stanotte**: pad identico a Revengeance (Quadrato leggero, Triangolo forte, X schivata, Cerchio interagisci, R1 corsa, L1 mossa speciale, R2 aggancio, L2 magia/scudo): prima `gola_comandi_elenco.py` per leggere IMC_Gola, poi riscrittura dei tasti e del codice (corsa su R1, mossa speciale su L1).

## 15. Notte 29 nov (fatto e provato)
- Pad come Revengeance in gioco (IMC_Gola riscritto, L1/R1/R2 nel codice); scritte del rampino "L1+Cerchio".
- Capriola indipendente dagli fps; Zandatsu solo sui nemici deboli.
- Parata dal momento della pressione di Quadrato (anche in coda al recupero del colpo precedente).
- Padroni: niente mosse durante la presentazione dell arena, una mossa ogni 2-3,5 s; camera della presentazione scalata sull altezza; stanza del padrone a 250 m dal piano (a 90 m nella Caldera entrava la roccia).
- Precarica in sottofondo senza modelli scheletrici (scatti in citta da 9-12 a 2 in 7 minuti).
- Collaudo 132/135. Arene viste: 1-8.
- **Prossimo**: riprovare l arena 7 (Cuore di Ghiaccio) e proseguire con le arene 9-20; togliere gli altri padroni del piano dall arena (Yuki-onna al 35); borseggio nel collaudo.

## 16. 29 nov giorno: giro di tutte e 20 le arene
- Segnali di pericolo: anello rosso (modello Anello_Cura tinto) al posto del cerchio runico; le sue linee lunghe, sovrapposte, coprivano il pavimento di righe (Hafgufa).
- Pietra (55): stanza troppo buia, luce dall alto da 9000 a 22000.
- Madre di Pietra (60): la camera da duello guardava solo la larghezza del padrone, ora anche l altezza (max 3,4 volte coi giganti).
- Bakunawa (70) ed Erebo (100): dopo una mossa a distanza il bersaglio si sganciava (limite 22 m in una stanza larga 44): per i padroni ora 50 m.
- Arene viste e senza difetti nuovi: Kraken Giovane, Camazotz, Cronomante Cieco, Ouroboros, La Lingua, Falag, La Prima Gola.
- Modelli provvisori (da sostituire, logica gia separata): Bukavac, Nuckelavee, Cuore di Ghiaccio, Hafgufa, Pastore Pietrificato, Madre di Pietra, Ouroboros, La Lingua, Falag, Erebo.
- **Prossimo**: i mostri normali (come attaccano e come si combattono), poi il borseggio nel collaudo.
