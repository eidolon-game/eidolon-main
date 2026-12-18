# Da fare quando Brendon dice di ripartire (9 nov)

## Video "AI Tried To Make A Boss Fight In Unreal Engine 5" (Clydiie, 10 nov) — idee da prendere
Il video è una pubblicità di "Aura", un plugin con intelligenza artificiale per Unreal: a pagamento (10-200 $ al mese), quindi non si compra. Il risultato mostrato è un boss in stile Souls, "The Ashen Warden": 12 ore di lavoro e circa 400 $. Idee utili per La Gola:
- cartello d'ingresso del padrone a tutto schermo (nome grande con le lettere spaziate e un sottotitolo, es. "Custode della Cattedrale Cremisi"), con la barra del boss in basso al centro;
- arena del padrone gotica con cristalli rossi luminosi e bracieri (l'arena è stata fatta con uno script di Blender);
- schermata di morte con "Riprova" e "Menu";
- menu impostazioni con sensibilità della camera, campo visivo, assi invertiti e icone del controller;
- modalità foto (muovi la camera libera e scatti).
Il video è in `D:\Programmi\yt-dlp\video_boss_ai\video.mp4`. I sottotitoli YouTube non si sono scaricati (troppe richieste).

## Segnalazioni di Brendon (9 nov, pomeriggio)
- Il joystick DS4 non funziona nel gioco.
- Con "Continua", all'avvio la camera è dentro un oggetto enorme marrone a spire (sembra una corda arrotolata gigante), in città vicino alla partenza.
- Premendo il tasto della prima persona (V) mezzo schermo diventa una lastra grigia: la camera è dentro il pavimento o il corpo.
- **K apre due menu insieme** (abilità personali e albero dei talenti uno sopra l'altro). Brendon: "vanno testati TUTTI i tasti dopo ogni modifica". Da fare: nel collaudo, una prova che preme ogni tasto (tastiera e controller) e controlla che si apra UNA cosa sola e quella giusta.
- **La porta della Gilda non funziona**: si entra dal retro, e c'è sempre un NPC fermo sull'ingresso (illuminato, dentro la porta).
- Dal video della città (9 nov, 14:21):
  - il segnalino dell'obiettivo con i metri resta fermo nello stesso punto dello schermo (a sinistra, "10 m") anche quando giri la camera, e a volte finisce sopra i muri;
  - la scritta "[E] Parla — …" cambia di continuo: ci sono NPC dappertutto e la folla è troppo fitta attorno al giocatore;
  - un'icona bianca a forma di farfalla o fantasmino compare sul bordo sinistro dello schermo;
  - camera molto vicina e bassa dietro il personaggio, con le case che coprono la visuale.
- **Mappa della città (M) quasi tutta nera**: si vedono solo i quadratini delle etichette e qualche pezzo di tetto. Manca la foto dall'alto (prima si vedeva la città), non c'è il cerchio della Gola e ci sono quadratini senza nome, ammucchiati attorno al giocatore e a Sela. Brendon: "che è sta roba?"
- **Brendon: "fatti un giro completo in città e risolvi i bug"**, quando riparto: un giro di prova vero per tutta Soglia (porte, NPC, tasti, menu).

1. **Megascans di nuovo gratis su Fab** (annuncio Quixel del 5 nov 2026): tutta la libreria Quixel Megascans e Megaplants è gratuita su Fab. Usarla per pareti, rocce, terreni e props realistici dei biomi, al posto delle texture provvisorie. Prima Brendon deve sbloccare l'Epic Launcher, fermo sulla finestra "File di progetto non associati": un clic su "No, grazie".
2. **Il minerale-meteorite (pallasite, tipo il meteorite di Fukang)**: roccia metallica scura con cristalli dorati e ambrati che si illuminano controluce. Brendon lo vuole nel gioco sia come estetica sia come lore. Idee da proporre:
   - un minerale raro della Gola (nome da decidere) che si trova nelle vene profonde e brilla quando lo attraversa la luce;
   - nella lore: un frammento "più vecchio della Gola", caduto dal cielo prima del gigante Varn (legarlo alla Fiamma Vigile, a Erebo che cancella la luce, ai cristalli che i padroni mangiano nella tana);
   - in gioco: materiale per gemme ed evoluzioni delle armi, cristallo nelle tane dei padroni, decorazione delle caverne (texture da Megascans o resa in Blender);
   - chiedere a Brendon dove e quanto raro, e passarlo all'aiutante della lore.

## Goblin 3D al massimo della fedeltà (interrotto l'11 nov, da riprendere)
Brendon vuole "il risultato maggiore possibile" per un solo goblin, quello della foto `Content_Raw\Modelli\goblin_ref_3a.png`. Lavoro in `Content_Raw\Modelli\goblin_confronto\`.
- Fatto: TRELLIS 2 (`D:\Trellis2_Gola`, avvio con `Tools\Arte2D\trellis2_avvia.ps1`, invio con `trellis2_goblin.py`, formato `sdnq_int8_svd32`, pipeline 512, 2 h 21 min sulla 1660 Ti) → `goblin_trellis2.glb`, colori corretti in `goblin_trellis2_colori.glb`. È il migliore finora. Il formato GGUF richiede ComfyUI-GGUF (bloccato dal controllo automatico).
- In corso all'interruzione: TripoSG (`D:\TripoSG_Gola`, `Tools\Arte2D\triposg_goblin.py`) → `goblin_triposg_forma.glb` (solo forma; i colori vanno proiettati). Render HD delle 4 viste di TRELLIS (`goblin_viste.py ... 90 hd`).
- Da fare, in ordine:
  1. viste di lato e di dietro coerenti: img2img SDXL (ComfyUI_Gola) dai render HD di TRELLIS, eventualmente ControlNet depth (xinsir union, Apache);
  2. TRELLIS 2 multivista (nodo MultiViews) con foto + viste nuove, a risoluzione più alta se la memoria regge;
  3. proiezione della foto sul davanti e delle viste sui lati, colori corretti zona per zona (pelle, orecchie e naso, straccio, cintura, lama, unghie). Brendon: "è un po' grigio sulla schiena" (TRELLIS) → la pelle della schiena deve avere lo stesso verde oliva del petto;
  4. capelli radi nuovi in Blender al posto dei ciuffi grigi, normal map delle rughe dalla foto;
  5. render finale, confronto con la foto, invio a Brendon.

## Richieste di Brendon (13 nov, notte)
- Interni degli edifici più grandi; persone dentro gli edifici (un po' NPC comuni, un po' personaggi importanti).
- Vegetazione nella Soglia, molto cupa.
- Porte vere sugli edifici, edifici migliorati.
- Persone migliori e sistema di creazione del personaggio migliorato.
- **Casa del Peccato** come uno strip club: palco con pali, ballerine (sempre vestite, mai porno), bancone, stanzini privati con tenda; non mille divani; un'area abbastanza grande per una boss fight.
- Ogni azione deve avere un tasto da tastiera (fatto: X mossa speciale, T modalità, ora nella lista F1).
