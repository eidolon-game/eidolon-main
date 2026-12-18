# La Gola — Resoconto notte 2→3 novembre 2026

## Stato in una riga
Tutto il gioco è **scritto** (C++ + script Python per l'editor), le texture provvisorie sono **generate**, Blender è **installato**. Unreal 5.8.4 è **scaricato ed estratto** su `D:\Epic Games\UE_5.8`, ma la fase finale ("prerequisiti") si è fermata su una **richiesta di Windows (UAC)** che io non posso vedere né cliccare. Senza **Visual Studio 2022** il C++ non si compila: per questo ho preparato un progetto "guscio" Blueprint che si apre comunque e costruisce città e dungeon dagli script.

## Cosa devi fare tu (5 minuti)
1. **Epic Games Launcher → Download**: se c'è una finestra Windows "Vuoi consentire…" premi **Sì**. L'installazione di UE 5.8 si completa.
2. **Installa Visual Studio 2022 Community** (gratis): https://visualstudio.microsoft.com/it/vs/community/ → spunta **"Sviluppo di giochi con C++"** → cambia il percorso su **D:** (una parte resterà su C:, inevitabile).
3. Apri `D:\LaGola\Tools\enable_cpp.py` con un doppio clic (serve Python; se non ce l'hai, dimmelo e lo faccio io) — oppure lascia fare a me quando mi dici "vai".
4. Doppio clic su `D:\LaGola\LaGola.uproject` → sì a "ricompilare" → in editor: **Tools → Execute Python Script → `Content/Python/gola_setup.py`** (io posso farlo da remoto).

## Cosa ho fatto
### Codice (D:\LaGola\Source\LaGola) — 11 file, ~1.400 righe
- **GolaCharacter**: WASD + mouse, **prima/terza persona (V)**, 4 classi (1–4), **parry MGR** (direzione verso il nemico + attacco, finestra 0,30 s, perfetto ≤0,10 s → stordimento + contrattacco ×2,5 + rallentatore), **scudo** (guardia perfetta 0,15 s, stamina, rottura guardia), **rotolata** con i-frame per classi a distanza, arco caricato, archibugio 6 colpi + ricarica, **afferra/lancia oggetti alla Skyrim (Q/R)**, **XP e livelli** (+3 punti, Vita/Stamina/Forza/Destrezza/Spirito), **Vuoto** (Sussurri/Crepe/Erosione/Consumato, sussurri, allucinazioni), **Lacerazione** permanente (+5 morte, +1 erba, +1 ogni 10 min giù) e **Doni del Grigiore** (Shift/F/G), erbe amare (H).
- **GolaFoe**: nemici con telegraph **arancione = parabile / rosso = imparabile**, attacchi Normale/Pesante/Imparabile/Proiettile/Onda/Carica, elite, fantasmi del Vuoto, voci degli Erranti, **portachiavi** (il mostro che ha la Chiave del Piano è dorato e più grande).
- **GolaGameMode**: database di **18 mostri** dal folklore e **6 boss** (3 miniboss + 3 boss) nei 3 blocchi; **città Soglia** (Gilda, Fucina, Erborista, Locanda, Tempio, Stalla, Quartiere esuli, Argano, fuoco, mura, torri, lampioni, casse fisiche); **piani 64×64 tile** (più grandi di Dark Cloud) con 12–17 stanze; **boss erranti** (Inquietudine, viaggio 8 s/piano, divorano mob, tornano alla tana) ed **evoluzione esistenziale** a 60 punti; **Gilda a ranghi F→S** con piano massimo autorizzato; **Chiave del Piano** obbligatoria per scendere (50% in una cassa grande lontana, 50% addosso a un mostro); **casse grandi** (oggetto / materiali / **Mimic** / trappola — apri con E, colpisci con LMB, calcia con Spazio: ogni scelta cambia l'esito) e **forzieri piccoli** (sempre sicuri); **nebbia di guerra** sulla minimappa stile Dark Cloud (si scopre a raggio 5 tile); materiali e forgia/evoluzione da Brannock; bivacco ogni 5 piani; Pietra del Ritorno.
- **GolaHUD**: vita con tetto grigio, stamina, barra Vuoto, Grigiore%, livello/XP, rango, arma, doni con cooldown, barra boss, minimappa, log, mirino in prima persona.
- **GolaChest / GolaProjectile**: casse e proiettili (riflessi col parry perfetto).

### Editor / asset
- `Content/Python/gola_setup.py`: crea materiale master PBR, importa le texture, crea le 8 istanze materiali, input (Enhanced Input), mappa **Soglia** (città completa con luci, atmosfera, nebbia, post-process desaturato) e mappa **Gola_Piano3** (piano di prova delle Cripte del Sale con muri, scale, forzieri, casse, detriti fisici, torce).
- `Content_Raw/Textures/`: 8 set PBR 1024px tileabili (albedo+normal+roughness) — Pietra di Soglia, Sale delle Cripte, Ossario, Corteccia Rovesciata, Roccia Bagnata, Terra della piazza, Legno delle case, Ghiaccio della Caldera — ognuno con il suo `.prompt.txt` per rigenerarlo in alta qualità con l'AI.
- `Tools/blender_placeholders.py`: script Blender che genera 20 modelli provvisori (Chimera a 3 teste, Gashadokuro, Nuckelavee, Annis, Coro degli Annegati, Pellegrino a 6 braccia, Erranti, Barghest, Kelpie, 3 cavalcature, casse, forziere, spada, scudo, criovulcano) ed esporta FBX. Blender si è avviato ma la finestra non mi è apparsa (probabile schermata di primo avvio): da eseguire quando mi dici "vai".

### Installazioni
- UE 5.8.4 → `D:\Epic Games\UE_5.8` (bloccato alla fine da UAC).  Blender → `D:\SteamLibrary\steamapps\common\Blender`.  Niente su C:.  Nessun acquisto.

## Prossimi passi (quando mi dici "vai")
1. Completare UE, abilitare C++, compilare, eseguire gola_setup, **registrare il video** del prototipo.
2. Blender: generare i 20 modelli e collegarli ai mostri.
3. ComfyUI: creare un'istanza locale (serve scaricare un modello ~6 GB) per texture/concept AI.
4. Cavalcatura giocabile, dialoghi veri con Sela/Ghorza/Brannock, esame di promozione della Gilda, Caldera Bianca (criovulcano).

---

## Tornata delle 01:38 (5 novembre) — SALTATA, PC occupato da un'altra sessione Claude

- Alle 01:38 un'altra sessione Claude (quella della notte 4→5 novembre, che ha scritto `RESOCONTO_NOTTE_5_NOV.md`) stava ancora lavorando sul PC: `Saved\ciclo_stato.txt`, `collaudo.txt` e `inventario_citta.txt` venivano riscritti ogni ~15 minuti (giri di `Tools\ciclo.bat` alle 01:35 e 01:52).
- Ho aspettato e riprovato tre volte fino alle 01:53: il controllo del computer restava occupato ("Another Claude session is currently using this computer").
- Per non far girare due sessioni insieme (doppia compilazione, due app pesanti, modifiche concorrenti ai sorgenti) **non ho toccato niente**: nessuno screenshot, nessuna app aperta o chiusa, nessun file di gioco modificato, nessun acquisto.
- Lo stato vero del progetto è in `RESOCONTO_NOTTE_5_NOV.md` e `RESOCONTO_POMERIGGIO_4_NOV.md` (si compila, si gioca con `GIOCA.bat`, collaudo automatico tutto OK): le istruzioni di questa tornata (UE bloccato da UAC, Visual Studio mancante) sono superate.

Da fare al mattino: aggiornare il testo dell'attività programmata notturna, che punta ancora a `RESOCONTO_NOTTE_2-3_NOV.md` e allo stato di inizio settimana, e decidere se tenere una sola sessione notturna per evitare sovrapposizioni.

---

## Tornata delle 02:38 (5 novembre) — SALTATA DI NUOVO, PC ancora occupato dall'altra sessione

- Alle 02:38 il ciclo automatico dell'altra sessione Claude era in piena attività: `Saved\ciclo_stato.txt` riportava "INIZIO 05/11/2026 2:38:25" e `ciclo_compila.log` veniva scritto in quel momento (compilazione di LaGolaEditor con Visual Studio 2022 + UBA in corso; `collaudo.txt` e `inventario_citta.txt` aggiornati alle 02:32–02:33).
- Il controllo del computer non era disponibile per questa sessione (nessuna app concessa), e comunque avviare un'altra app pesante o toccare i sorgenti durante una compilazione avrebbe rischiato di rompere il giro dell'altra sessione.
- **Non ho toccato niente**: nessuno screenshot, nessuna app aperta o chiusa, nessun file di gioco modificato, nessun acquisto. Ho solo aggiunto questa nota.
- Le istruzioni di questa attività programmata (UE 5.8 bloccato da UAC, Visual Studio mancante) sono superate: dal log di compilazione risultano installati UE 5.8 in `D:\Epic Games\UE_5.8`, Visual Studio 2022 Community su `D:\Program Files\Microsoft Visual Studio\18\Community` e il Windows SDK su `D:\Windows Kits\10`; il progetto si compila ed è giocabile (vedi `RESOCONTO_NOTTE_5_NOV.md`).

**Consiglio per il mattino**: disattivare o riscrivere questa attività programmata oraria (è duplicata rispetto alla sessione che lavora davvero e fa riferimento a uno stato vecchio), così la notte lavora una sola sessione.

---

## Tornata delle 03:38 (5 novembre) — SALTATA, PC ancora occupato dall'altra sessione

- Alle 03:38 (ora italiana) l'altra sessione Claude aveva appena chiuso un giro del ciclo automatico: `Saved\ciclo_stato.txt` riportava "FINE 05/11/2026 3:38:08" e `Saved\partita.txt` una partita automatica delle 03:35 (piano 1, 7 nemici uccisi, 0 morti, 14 "blocchi" contro nemici, 10 monete); `ciclo_compila.log` e `collaudo.txt` erano stati scritti pochi minuti prima.
- Il controllo del computer era ancora negato a questa sessione ("Another Claude session is currently using this computer").
- **Non ho toccato niente**: nessuno screenshot, nessuna app aperta o chiusa, nessun file di gioco modificato, nessun acquisto. Ho solo aggiunto questa nota.
- Osservazione dai log (da verificare al mattino, non ho modificato il codice): nella partita automatica il personaggio resta spesso "BLOCCATO … — nemico" nello stesso punto (coordinate 2040–2128, 92) per oltre 40 s e poi fermo per 75 s davanti a un Berretto Rosso a 1 m senza ucciderlo: il collaudo automatico potrebbe aver bisogno di una regola "se bloccato dallo stesso nemico per più di N secondi, attacca o aggira".

**Resta valido il consiglio**: disattivare o riscrivere questa attività programmata oraria, che si sovrappone alla sessione che lavora davvero e fa riferimento a uno stato vecchio (UAC/Visual Studio, ormai risolti).

---

## Tornata delle 04:38 (5 novembre) — SALTATA, PC ancora occupato dall'altra sessione

- Alle 04:38 (ora italiana) il ciclo automatico dell'altra sessione Claude era appena ripartito: `Saved\ciclo_stato.txt` riportava "INIZIO 05/11/2026 4:36:23 — COMPILA_OK 4:36:59" (ricompilazione di `GolaCharacter.cpp` riuscita in 35 s con Visual Studio 2022 + UBA, perché `DefaultEngine.ini` era stato modificato) e `ciclo_mat.log` / `ciclo_comandi.log` venivano scritti in quel momento (04:37).
- Il controllo del computer era ancora negato a questa sessione ("Another Claude session is currently using this computer").
- **Non ho toccato niente**: nessuno screenshot, nessuna app aperta o chiusa, nessun file di gioco modificato, nessun acquisto. Ho solo aggiunto questa nota.
- Dai log, la partita automatica delle 04:26 (`Saved\partita.txt`): piano 1, **10 nemici uccisi** (erano 7 alle 03:35), 0 morti, 8 "blocchi" da nemico, 18 monete; il personaggio non resta più fermo a lungo davanti allo stesso nemico, quindi la sessione principale sembra aver già ritoccato il collaudo. Resta un'osservazione da verificare al mattino: in 3 minuti non scende mai oltre il piano 1 (chiave 0), forse perché il mostro con la Chiave del Piano non viene cercato attivamente.

**Resta valido il consiglio**: disattivare o riscrivere questa attività programmata oraria (quattro tornate consecutive saltate: 01:38, 02:38, 03:38, 04:38), perché si sovrappone alla sessione che lavora davvero e punta a uno stato vecchio (UAC/Visual Studio, risolti da giorni).

---

## Tornata delle 05:38 (5 novembre) — SALTATA, PC ancora occupato dall'altra sessione

- Alle 05:37 (ora italiana) il ciclo automatico dell'altra sessione Claude era appena ripartito: `Saved\ciclo_stato.txt` riportava "INIZIO 05/11/2026 5:37:20" e `ciclo_compila.log` veniva scritto in quel momento (UnrealBuildTool su `LaGolaEditor`, 4 azioni con UBA; il file risultava aperto/bloccato da un'altra applicazione).
- Per non sovrapporre due sessioni durante una compilazione **non ho toccato niente**: nessuno screenshot, nessuna app aperta o chiusa, nessun file di gioco modificato, nessun acquisto. Ho solo aggiunto questa nota.
- **Osservazione dai log, da verificare al mattino** (non ho modificato il codice): la partita automatica delle 05:24 (`Saved\partita.txt`) è peggiorata rispetto a quella delle 04:26 (10 uccisi): **0 nemici uccisi, 0 monete, 0 "blocchi"**, vita ferma a 93/100 per tutti i 3 minuti con un *Ratto di sale* a 1 m dal secondo 15 fino alla fine. Sembra che il personaggio di collaudo non attacchi più (o che il ratto sia dentro/sotto una collisione): possibile regressione introdotta dalle modifiche a `GolaCharacter.cpp` / `DefaultEngine.ini` delle 04:36.

**Resta valido il consiglio**: disattivare o riscrivere questa attività programmata oraria (cinque tornate consecutive saltate: 01:38, 02:38, 03:38, 04:38, 05:38), perché si sovrappone alla sessione che lavora davvero e punta a uno stato vecchio (UAC/Visual Studio, risolti da giorni).

---

## Tornata delle 06:38 (5 novembre) — SALTATA, PC ancora occupato dall'altra sessione

- Alle 06:38 (ora italiana) il ciclo automatico dell'altra sessione Claude aveva appena finito un giro: `Saved\ciclo_stato.txt` riportava "INIZIO 06:29:09 — COMPILA_OK 06:30:08" (ricompilazione di `GolaGameMode.cpp` riuscita in 59 s; resta un avviso C4701, variabile `C` potenzialmente non inizializzata in `AGolaGameMode::TintByName`, riga 936) e la serie di foto `[FOTO]` si è chiusa alle 06:35:54; `collaudo.txt` e `inventario_citta.txt` sono stati scritti alle 06:33–06:34.
- Per non sovrapporre due sessioni **non ho toccato niente**: nessuno screenshot, nessuna app aperta o chiusa, nessun file di gioco modificato, nessun acquisto. Ho solo aggiunto questa nota.
- **Osservazione dal collaudo delle 06:31** (`Saved\collaudo.txt`): **64 OK, 1 KO**. L'unico KO è *"Scale: scendere al piano 2"* — il personaggio arriva alla porta d'uscita del piano 1 ("Porta d'uscita — Piano 2" a fuoco) ma resta al piano 1. È coerente con l'osservazione delle 04:38 (in partita automatica non scende mai oltre il piano 1): da verificare al mattino se la discesa richiede la Chiave del Piano (il collaudo la ottiene solo più avanti, al passo "Chiave dal mostro ucciso") o se l'interazione con la porta non parte. Il resto è a posto: la regressione sospettata alle 05:38 (nessun attacco) non compare nel collaudo (colpire un mostro, combo, parata, fumo+monete tutti OK).

**Resta valido il consiglio**: disattivare o riscrivere questa attività programmata oraria (sei tornate consecutive saltate: 01:38, 02:38, 03:38, 04:38, 05:38, 06:38), perché si sovrappone alla sessione che lavora davvero e punta a uno stato vecchio (UAC/Visual Studio, risolti da giorni).

---

## Tornata delle 07:38 (5 novembre) — SALTATA, PC ancora occupato dall'altra sessione

- Alle 07:38 (ora italiana) il ciclo automatico dell'altra sessione Claude aveva appena chiuso un giro: `Saved\ciclo_stato.txt` riportava "INIZIO 07:26:58 — COMPILA_OK 07:27:31 — FINE 07:37:01" (ricompilazione riuscita in 33 s); `collaudo.txt` e `inventario_citta.txt` scritti alle 07:30–07:31, `partita.txt` alle 07:37.
- Per non sovrapporre due sessioni **non ho toccato niente**: nessuno screenshot, nessuna app aperta o chiusa, nessun file di gioco modificato, nessun acquisto. Ho solo aggiunto questa nota.
- **Buone notizie dal collaudo delle 07:30** (`Saved\collaudo.txt`): **64 OK, 0 KO** — il KO *"Scale: scendere al piano 2"* segnalato alle 06:38 è risolto; passano anche "Chiave dal mostro ucciso", "Aggancio del bersaglio (Tab)", "Bacheca" e "Esame di promozione" (rango F→E, piano massimo 8).
- **Partita automatica delle 07:33** (`Saved\partita.txt`): per la prima volta il personaggio **scende al piano 2** (al secondo 45, dopo aver preso la chiave da un mostro), **11 nemici uccisi**, 1 morte, 5 "blocchi", 3 monete. Osservazioni da verificare al mattino (non ho modificato il codice): al piano 2 il collaudo resta **"BLOCCATO" 5 volte nello stesso punto (circa 3212,-3991) verso le scale (4420,-4940) con "percorso 2 punti parziale"** — la navigazione non trova una strada completa verso l'uscita del piano 2, e intanto un Goblin lo porta da 61 a 26 di vita fino alla morte; compaiono inoltre due "NON RIESCO A COLPIRE" (Ratto di sale a vita 25, Goblin a vita 34) — forse nemici dentro una collisione o troppo bassi per l'arco di colpo.

**L'utente si sveglia alle 9**: questa è probabilmente l'ultima tornata notturna. Resta valido il consiglio: disattivare o riscrivere questa attività programmata oraria (sette tornate consecutive saltate: 01:38 → 07:38), perché si sovrappone alla sessione che lavora davvero e punta a uno stato vecchio (UAC/Visual Studio, risolti da giorni). Lo stato vero del progetto è in `RESOCONTO_NOTTE_5_NOV.md`.

---

## Tornata delle 11:20 (5 novembre, in ritardo rispetto alle 08:37 previste) — SALTATA, PC ancora occupato dall'altra sessione

- L'attività programmata è partita alle 11:20 (ora italiana) invece che alle 08:37: a quest'ora l'utente è sveglio da un pezzo e l'altra sessione Claude sta ancora lavorando sul PC: `Saved\ciclo_stato.txt` riportava "INIZIO 10:49:09 — COMPILA_OK 10:49:13" e `ciclo_anim.log` veniva scritto alle 11:21.
- Essendo giorno e con il ciclo dell'altra sessione in corso, **non ho toccato niente**: nessuno screenshot, nessuna richiesta di controllo del computer, nessuna app aperta o chiusa, nessun file di gioco modificato, nessun acquisto. Ho solo aggiunto questa nota.
- **Stato dai log (ore 10:43–10:49)**: collaudo automatico **64 OK, 0 KO**; partita automatica delle 10:43: piano 2 raggiunto al secondo 136 (chiave presa da un mostro al piano 1), **17 nemici uccisi, 0 morti, 0 blocchi**, 9 monete, vita sempre al massimo. I "blocchi" al piano 2 segnalati alle 07:38 (percorso parziale verso le scale) non compaiono più.

**Consiglio definitivo**: disattivare questa attività programmata oraria. Da otto tornate (01:38 → 11:20) non ha mai potuto lavorare perché si sovrappone alla sessione che manda avanti il progetto, e il suo testo punta a uno stato vecchio (UE bloccato da UAC, Visual Studio mancante — risolti da giorni). Lo stato vero è in `RESOCONTO_NOTTE_5_NOV.md`.

---

## Tornata delle 00:38 (6 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md` (aggiornato il 5 novembre alle 22:00): il lavoro notturno è gestito dalla sessione principale tramite `Tools\guardiano.bat` (stato in `Saved\ciclo_stato.txt`). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera e non ho toccato `Source\` né `Content\`. Nessun acquisto.
- Resta valido il consiglio: disattivare questa attività programmata, ormai superata.

---

## Tornata delle 01:38 (6 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`): alle 01:36 (ora italiana) `Saved\ciclo_stato.txt` e `collaudo.txt` erano appena stati riscritti, quindi il ciclo era attivo. Non ho avviato Unreal o Blender, non ho usato mouse/tastiera, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 01:31** (`Saved\collaudo.txt`): **95 OK, 2 KO**. I due KO, da verificare al mattino (non ho modificato il codice): *Cavalcatura* (il personaggio in sella avanza solo 1 cm, velocità massima 35 contro un limite di 1150 — la cavalcatura non si muove) e *Boss fight* (19/20 padroni ok; il **Bukavac Urlante** non attacca pur essendo a 250 cm dal giocatore, stato 2, timer −11,2 s: probabile condizione d'attacco mai soddisfatta). Il resto passa (piano completo con chiave/porta/piano 2, città con 715 abitanti, fogne, pesca, taverna, negozi, abilità, famiglia).
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata.

---

## Tornata delle 02:38 (6 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`): alle 02:37 (ora italiana) `Saved\ciclo_stato.txt` riportava "INIZIO 02:23:32 — COMPILA_OK 02:25:39 — COLLAUDO_FINITO 02:36:38", quindi il ciclo era appena concluso e ripartirà a breve. Non ho avviato Unreal o Blender, non ho usato mouse/tastiera, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 02:30** (`Saved\collaudo.txt`): **100 OK, 1 KO**. Rispetto alle 01:31 (95 OK, 2 KO) i due KO *Cavalcatura* e *Boss fight* sono risolti (boss fight 20/20 padroni ok) e sono stati aggiunti nuovi passi (Setta/evocazione di Nyx, Taglia, Avamposto). L'unico KO rimasto, da verificare al mattino (non ho modificato il codice): *"Avamposto 20,5"* — avamposto presente, merce più cara in profondità e missioni della sede ai piani >20 funzionano (paga max 1302), ma **"sceso al 21" = 0**: il collaudo non riesce a scendere dal piano 20,5 al piano 21 (probabilmente la discesa dall'avamposto non trova la porta/scala, o manca la chiave).
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata.

---

## Tornata delle 03:38 (6 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`): alle 03:38 (ora italiana) `Saved\ciclo_stato.txt` riportava "INIZIO 03:29:44 — COMPILA_OK 03:36:03", quindi un giro del ciclo era in corso (compilazione appena riuscita, collaudo in partenza). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 03:14** (`Saved\collaudo.txt`): **102 OK, 4 KO** (alle 02:30 erano 100 OK, 1 KO: sono stati aggiunti passi nuovi, alcuni dei quali ancora da far passare). I KO, da verificare al mattino (non ho modificato il codice): *Scudo alzato (clic destro)* — danno 0 su 30 e stamina 73→73 con scudo visibile: la parata non assorbe/non consuma nulla, forse il colpo di prova non arriva; *Avamposto 20,5* — "sceso al 21" ancora 0 (come alle 02:30); *Borgo di Soglia* — contati piazze 6, edicole 14, botteghe 18, case private 4, campi 131, fattorie 21, abitazioni 140: probabilmente una soglia attesa non raggiunta (case private solo 4?); *Risse in città* — "chi reagisce a pugni 0, arciere con frecce e pugnale 0": gli abitanti non reagiscono ai pugni e manca l'arciere di prova.
- **Partita automatica delle 03:22** (`Saved\partita.txt`): la migliore finora — **piano 3 raggiunto** (piano 2 al secondo 90, piano 3 al 180), **14 nemici uccisi, 0 morti, 0 blocchi**, 11 monete, vita sempre al massimo.
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata.

---

## Tornata delle 04:38 (6 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`): alle 04:38 (ora italiana) `Saved\ciclo_stato.txt` riportava "INIZIO 04:35:13 — COMPILA_OK 04:38:01", quindi un giro del ciclo era appena partito (compilazione riuscita, collaudo in corso). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 04:22** (`Saved\collaudo.txt`): **105 OK, 1 KO**. Rispetto alle 03:14 (102 OK, 4 KO) sono risolti *Scudo alzato* (danno 4 su 30, stamina 100→74), *Avamposto 20,5* ("sceso al 21" = 1), *Borgo di Soglia* e *Risse in città*. L'unico KO rimasto, da verificare al mattino (non ho modificato il codice): *"Setta: base, covo, evocazione di Nyx"* — muro al piano 50, base, covo, cutscene e Nyx funzionano, ma **"indizi+lapide" = 0**: i 3 indizi sull'altare della base (o la lapide senza nome nel cimitero di Soglia) non vengono trovati/aperti dal collaudo.
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata.

---

## Tornata delle 05:38 (6 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`): alle 05:38 (ora italiana) `Saved\ciclo_stato.txt` riportava "INIZIO 05:21:42 — COMPILA_OK 05:24:53 — COLLAUDO_FINITO 05:35:58 — FINE 05:38:08", quindi un giro del ciclo era appena concluso (compilazione e collaudo riusciti) e ripartirà a breve. Non ho avviato Unreal o Blender, non ho usato mouse/tastiera, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 05:30** (`Saved\collaudo.txt`): **104 OK, 2 KO**. Rispetto alle 04:22 (105 OK, 1 KO) è ricomparso un KO. I due KO, da verificare al mattino (non ho modificato il codice): *Avamposto 20,5* — tutto presente, merce più cara in profondità e missioni della sede ai piani >20 ok (paga max 1354), ma **"sceso al 21" = 0** di nuovo: davanti alla scala il menu `avamposto_scendi` non compare (regressione rispetto alle 04:22, dove passava); *Setta: base, covo, evocazione di Nyx* — muro al piano 50, indizi 3, lapide 1, "indizi+lapide" ora = 1 (risolto rispetto alle 04:22), covo e cutscene ok, ma **Nyx = 0**: dopo la cutscene "riga −1, padrone attivo nessuno", cioè l'evocazione di Nyx non produce il padrone. Il resto passa (boss fight 20/20, piano completo, Soglia, Borgo, risse, Giorno della Fiamma, taverna, abilità, negozi, aree Monster Hunter).
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata.

---

## Tornata delle 06:39 (6 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Nota**: alle 06:39 (ora italiana) `Saved\ciclo_stato.txt` riportava ancora l'ultimo giro "INIZIO 05:21:42 — COMPILA_OK 05:24:53 — COLLAUDO_FINITO 05:35:58 — FINE 05:38:08" e `Saved\collaudo.txt` era quello delle 05:30: **nessun nuovo giro del ciclo nell'ultima ora** (dalle 05:38). Potrebbe essere normale (ciclo fermato o in pausa dalla sessione principale) o indicare che il guardiano si è fermato: da controllare al mattino.
- **Stato dal collaudo delle 05:30** (invariato): **104 OK, 2 KO** — *Avamposto 20,5* ("sceso al 21" = 0, menu `avamposto_scendi` assente davanti alla scala) e *Setta: evocazione di Nyx* (Nyx = 0 dopo la cutscene, "padrone attivo nessuno").
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata.

---

## Tornata delle 10:05 (6 novembre, in ritardo rispetto alle 08:37 previste) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro è della sessione principale (`Tools\guardiano.bat`). È giorno e il ciclo è attivo: alle 09:44 (ora italiana) `Saved\ciclo_stato.txt` riportava "INIZIO 09:21:58 — COMPILA_OK 09:27:36 — COLLAUDO_FINITO 09:42:40 — FINE 09:44:52". Quindi il guardiano è ripartito (il fermo notato alle 06:39 era temporaneo). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 09:42**: **103 OK, 3 KO**. Rispetto alle 05:30 (104 OK, 2 KO) restano *Avamposto 20,5* ("sceso al 21" = 0, menu `avamposto_scendi` assente davanti alla scala) e *Setta: evocazione di Nyx* (Nyx = 0 dopo la cutscene, "padrone attivo nessuno"); nuovo KO *Combo proprie di ogni padrone* — 19/20, generiche per **Erebo, l'Oscurità** (coerente con il "da decidere" su Erebo in `la-gola-notte-6-nov`).
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata (undici tornate consecutive saltate).

---

## Tornata delle 00:38 (7 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`): alle 00:38 (ora italiana) `Saved\ciclo_stato.txt` riportava "INIZIO 00:25:05 — COMPILA_OK 00:25:43" e `Saved\ciclo_in_corso.txt` era presente (giro partito alle 00:25:02), quindi un giro del ciclo era in corso: compilazione riuscita in 37 s (`ciclo_compila.log`: ricompilati GolaFishing, GolaFoe, GolaCharacter, GolaHUD, GolaShops; Visual Studio 2022 e UE 5.8 funzionano, nessun blocco UAC), e alle 00:33–00:35 giravano gli script di setup (SKINMAT, PPSOGLIA "esiste già"), con il collaudo ancora da fare. Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- `Saved\collaudo.txt` non esisteva in quel momento (probabilmente rimosso all'inizio del giro e riscritto a collaudo finito): l'esito dell'ultimo collaudo sarà nel file quando il giro termina. Ultimo stato noto (09:42 del 6 novembre): 103 OK, 3 KO (*Avamposto 20,5* "sceso al 21", *Setta: evocazione di Nyx*, *Combo proprie di ogni padrone* per Erebo).
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata (dodici tornate consecutive saltate).

## Tornata delle 01:38 (7 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`). Alle 01:38 (ora italiana) `Saved\ciclo_in_corso.txt` era presente (giro partito alle 01:05:02) e `Saved\ciclo_stato.txt` riportava "INIZIO 01:05:06 — COMPILA_OK 01:13:22 — COLLAUDO_FINITO 01:31:55": il giro era quindi in chiusura (foto/anteprime), con compilazione riuscita (Visual Studio 2022 e UE 5.8 funzionano, nessun blocco UAC). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 01:21–01:31**: **113 OK, 2 KO** — netto miglioramento rispetto alle 09:42 del 6 novembre (103 OK, 3 KO): risolti *Avamposto 20,5*, *Setta: evocazione di Nyx* e *Combo proprie di ogni padrone*; aggiunte prove nuove (Velluto, Casa del Peccato, Risse, Giorno della Fiamma, Finale, Veleno/Antidoto, Luccicanza, Polvere riparatrice, Olio d'arma, Canna da pesca, Succubi immortali) tutte OK. I due KO attuali sono *Fendente caricato (tieni premuto)* (stamina 100, messaggio vuoto) e *Schivata perfetta -> colpo critico* (critico pronto 1 ma vita 102, il colpo non ha fatto danno).
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata (tredici tornate consecutive saltate).

---

## Tornata delle 02:39 (7 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`). Alle 02:39 (ora italiana) `Saved\ciclo_stato.txt` riportava il giro delle 01:45 concluso: "INIZIO 01:45:06 — COMPILA_OK 01:52:56 — COLLAUDO_FINITO 02:11:55 — FINE 02:20:04 — GUARDIANO_FINE 02:20:04" (compilazione riuscita: Visual Studio 2022 e UE 5.8 funzionano, nessun blocco UAC; partita automatica: piano 2 raggiunto, 14 nemici uccisi, 0 morti, 0 blocchi, 22 monete). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 02:00–02:11**: **114 OK, 1 KO** — ancora meglio delle 01:31 (113 OK, 2 KO): risolti *Fendente caricato* e *Schivata perfetta -> colpo critico*. Unico KO rimasto: *Boss fight (tutti i padroni)* 19/20, **Nuckelavee mai comparso** (z=390).
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata (quattordici tornate consecutive saltate).

---

## Tornata delle 03:38 (7 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`). Alle 03:38 (ora italiana) `Saved\ciclo_in_corso.txt` era presente (giro partito alle 02:47:01) e `Saved\ciclo_stato.txt` riportava "INIZIO 02:47:05 — COMPILA_OK 03:18:57 — MODELLI_IMPORTATI 03:18:57": un giro era in corso, con la compilazione riuscita (Visual Studio 2022 e UE 5.8 funzionano, nessun blocco UAC) ma lenta, 32 minuti contro i 7-8 dei giri precedenti (probabile ricompilazione più ampia; da verificare in `ciclo_compila.log` se si ripete). Il collaudo di questo giro non era ancora iniziato. Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Ultimo collaudo noto (02:00–02:11)**: **114 OK, 1 KO** — unico KO *Boss fight (tutti i padroni)* 19/20, **Nuckelavee mai comparso** (z=390). Ultima partita automatica (02:16): piano 2 raggiunto, 14 nemici uccisi, 0 morti, 0 blocchi, 22 monete.
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata (quindici tornate consecutive saltate).

---

## Tornata delle 04:37 (7 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`). Alle 04:37 (ora italiana) `Saved\ciclo_in_corso.txt` era presente (giro partito alle 04:37:02) e `Saved\ciclo_stato.txt` riportava solo "INIZIO 04:37:05": un nuovo giro era appena partito, con la compilazione in corso (`ciclo_compila.log` mostra Visual Studio 2022 e UE 5.8 avviati su 5 azioni, nessun blocco UAC). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 03:56–04:08** (`Saved\collaudo.txt`): **115 OK, 0 KO** — per la prima volta nessun KO: risolto anche *Boss fight (tutti i padroni)* (il Nuckelavee ora compare). Partita automatica delle 04:15 (`Saved\partita.txt`): piano 2 raggiunto, 12 nemici uccisi, 0 morti, **1 blocco** (al secondo 174, piano 2, bloccato a (4118,1430,107) verso le scale con percorso parziale di 7 punti), 4 monete, vita scesa a 41/100. Da guardare al mattino: il blocco di percorso al piano 2 e la vita in calo (nei giri precedenti restava più alta).
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata (sedici tornate consecutive saltate).

---

## Tornata delle 05:38 (7 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`). Alle 05:38 (ora italiana) `Saved\ciclo_stato.txt` riportava il giro delle 04:37 concluso: "INIZIO 04:37:05 — COMPILA_OK 04:45:52 — COLLAUDO_FINITO 05:09:41 — FINE 05:24:56 — GUARDIANO_FINE 05:24:56" (compilazione riuscita in 9 minuti: Visual Studio 2022 e UE 5.8 funzionano, nessun blocco UAC; foto delle armi completate fino a `23_arma_Pm90`). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Stato dal collaudo delle 04:57–05:09** (`Saved\collaudo.txt`): **112 OK, 2 KO** — lieve passo indietro rispetto alle 04:08 (115 OK, 0 KO). I due KO: *Schivata perfetta -> colpo critico* (ricomparso: critico pronto 1, vita 97, il colpo non ha fatto danno) e *Affondo dopo la capriola* (nuovo: il messaggio mostrato è "Lama del Discensore sale a +1 e assorbe" invece di quello atteso, probabilmente un messaggio di livello arma che copre quello dell'affondo). Da guardare al mattino insieme al blocco di percorso al piano 2 segnalato alle 04:37.
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata (diciassette tornate consecutive saltate).

---

## Tornata delle 06:38 (7 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`). Alle 06:38 (ora italiana) `Saved\ciclo_in_corso.txt` era presente (giro partito alle 05:57:02) e `Saved\ciclo_stato.txt` riportava "INIZIO 05:57:06 — COMPILA_OK 06:08:27 — MODELLI_IMPORTATI 06:08:27": compilazione riuscita in 11 minuti (`ciclo_compila.log`: "Result: Succeeded", 681 s, Visual Studio 2022 e UE 5.8 funzionano, nessun blocco UAC), modelli importati, collaudo di questo giro non ancora iniziato. `Saved\foto_stanotte.txt` indica il compito fotografico in corso: "foto dei modelli del Velluto". Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Ultimo collaudo noto (04:57–05:09)**: **112 OK, 2 KO** — *Schivata perfetta -> colpo critico* (critico pronto 1, vita 97, il colpo non ha fatto danno) e *Affondo dopo la capriola* (messaggio "Lama del Discensore sale a +1 e assorbe" al posto di quello atteso). Da guardare al mattino insieme al blocco di percorso al piano 2 segnalato alle 04:37.
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata (diciotto tornate consecutive saltate).

---

## Tornata delle 07:38 (7 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`). Alle 07:38 (ora italiana) `Saved\ciclo_stato.txt` riportava il giro delle 05:57 concluso: "INIZIO 05:57:06 — COMPILA_OK 06:08:27 — MODELLI_IMPORTATI 06:08:27 — COLLAUDO_FINITO 07:20:38 — FINE 07:35:21 — GUARDIANO_FINE 07:35:21" (compilazione riuscita in 11 minuti: Visual Studio 2022 e UE 5.8 funzionano, nessun blocco UAC; `Saved\foto_stanotte.txt` ora vuoto, compito fotografico del Velluto terminato). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Collaudo delle 07:08** (`Saved\collaudo.txt`): **115 OK, 0 KO** — i due KO del giro precedente (*Schivata perfetta -> colpo critico* e *Affondo dopo la capriola*) non compaiono più. Partita automatica (`Saved\partita.txt`): piano raggiunto 2, 15 nemici uccisi, 0 morti, 0 blocchi, 8 monete — anche il blocco di percorso al piano 2 segnalato alle 04:37 non si è ripresentato in questo giro.
- Resta valido il consiglio: disattivare questa attività programmata oraria, ormai superata (diciannove tornate consecutive saltate).

---

## Tornata delle 08:38 (7 novembre) — tornata saltata: lavoro gestito dalla sessione principale

- Come indicato in `Docs\00_LEGGIMI_SESSIONI_NOTTURNE.md`, il lavoro notturno è della sessione principale (`Tools\guardiano.bat`). Alle 08:38 (ora italiana) `Saved\ciclo_stato.txt` riportava un giro in corso: "INIZIO 07:59:05 — COMPILA_OK 08:11:18 — MODELLI_IMPORTATI 08:11:18" (compilazione riuscita in 12 minuti: Visual Studio 2022 e UE 5.8 funzionano, nessun blocco UAC; il collaudo di questo giro non era ancora iniziato). Non ho avviato Unreal o Blender, non ho usato mouse/tastiera né chiesto il controllo del computer, non ho toccato `Source\` né `Content\`. Nessuno screenshot, nessun acquisto.
- **Ultimo collaudo noto (07:08)** (`Saved\collaudo.txt`): **115 OK, 0 KO**. Ultima partita automatica (07:32, `Saved\partita.txt`): piano raggiunto 2, 15 nemici uccisi, 0 morti, 0 blocchi, 8 monete, vita finale 63/100 (sul piano 1 la vita scende lentamente per Ratti di sale e Berretti Rossi a distanza ravvicinata mentre il numero di uccisioni resta fermo a 10 per circa 100 secondi: possibile spunto per il mattino, il giocatore automatico sembra cercare la chiave senza colpire i nemici vicini).
- Questa è l'ultima tornata prima del risveglio (ore 9): resta valido il consiglio di disattivare questa attività programmata oraria, ormai superata (venti tornate consecutive saltate).
