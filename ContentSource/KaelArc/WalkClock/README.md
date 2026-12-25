# Kael · il primo intervallo di Walk

[Camera](proof/game.mp4) · [Tallone e punta](proof/close.mp4) · [Pose](proof/contact.jpg) · [Misure](proof/checks.json) · [Studio](studio.blend) · [Rilievo di Sviluppo](https://github.com/eidolon-game/eidolon-main/issues/250#issuecomment-7993597753)

Sul tratto 5–9 s della [scheda di movimento](https://github.com/eidolon-game/eidolon-main/blob/1ddc1e81344d52432d4f31948a37ab74cf08a367/docs/studio/production/handoff/00-prova-movimento.md) il pilota può avanzare di 36 mm mentre entrambe le suole mantengono la stessa posa. L'A del [confronto di 15 s](../README.md) legge già dall'inizio del tratto animato. Qui si isola l'altra lettura possibile all'avvolgimento del ciclo. La fase è azzerata a 5 s per rendere visibili quattro riprese sullo stesso piano. Nessun cambio al master o al montaggio di gioco.

Nei filmati guardare F31–33. A mantiene la prima posa fino a 1/24 s. Il pannello B mostra il ciclo continuo con correzione degli appoggi. I due tratti verticali segnano le estremità della suola all'inizio dell'appoggio nominale. A F32 il sinistro nella variante continua ha già ricevuto il carico. Il piede misurato può quindi essere diverso. Camera da spalla 3,50 m, 45 cm laterali, quota 1,56 m, campo orizzontale 90°, illuminazione costante e lastricato di studio. Prima 1× poi ⅓× a 30 fps. Il numero in sovrimpressione è il picco di deriva nell'intervallo nominale fino a quel momento. Al cambio di piede il conteggio ricomincia.

### Tre azioni sul medesimo rig R02

| Azione in Blender | Intervallo | Sinistro e destro nominali in mm | Picco nella fascia di 2 mm |
|---|---|---:|---:|
| A_Attesa | 0–25/24 s, posa iniziale mantenuta | 36,404 e 36,333 | 46,607 mm |
| B_Continuo | Solo 1/24–25/24 s, controllo senza ulteriore intervento | 0,071 e 0,071 | 10,274 mm |
| C_Appoggi | Durata 1 s e gambe corrette, attiva nel file e nel pannello B | 0,018 e 0,018 | 0,234 mm |

Su ogni lato si seguono gli stessi 97 vertici di Guardolo a 480 Hz. Primo confronto come in #250, sinistro fra 0 e 13/24 s, destro fra 13/24 e 26/24, poi repliche di 25/24 s. Sul ciclo breve due metà da 0,5 s. Il secondo confronto misura ciascun vertice dal primo all'ultimo campione continuo entro 2 mm dal piano come per #208. Comprende gli istanti di ingresso e uscita dalla banda. Quel centimetro residuo è il motivo del terzo controllo.

La proposta C corregge la posizione della caviglia con cinematica inversa mantenendo orientamento del piede e torsione della gamba. Durante i primi e ultimi cinque campioni vicini all'appoggio la posizione orizzontale continua a compensare l'avanzamento. La correzione si esaurisce a 32 campioni dal contatto. Spostamento massimo della suola fra B e C di 15,77 mm in volo. Nessuna modifica alle 11 matrici dalla radice alle mani. La sovrapposizione di C con le 82 coppie selezionate fra arti, viso e abiti è nulla sul primo ciclo a 120 Hz. Non include tutte le cuciture. Nessuna verifica del cambio di luce.

- Si richiedono meno di 0,1 mm nel tratto nominale e meno di 0,5 mm nella fascia per la proposta C, sotto il centimetro di riesame. Minimo sopra −0,002 mm in C. Per A e il controllo continuo si conserva l'affondo del pilota fino a 0,566 mm. Massimo spostamento tra due campioni sotto 6 mm per il richiamo del piede, come nel riferimento. Matrici locali entro 0,000005 per precisione singola sul tratto originale A/B, alla riapertura e alla giunzione del ciclo.
- La funzione Footfalls di #252 è compilata separatamente con caviglie simulate e conteggio dei segnali. Stesse soglie di 15 e 11 cm. A 1× il primo segnale del destro a 480 Hz arriva al tick 231 con pausa o 211 senza. Il primo punto della suola scende entro 2 mm al tick 257 o 237. In entrambi i casi **54,17 ms** di anticipo della soglia. Con 100 fasi di partenza, 1× e 2×, 30, 60 e 120 Hz si osservano 9.600 segnali alternati per azione considerando anche il primo decimo di secondo di clip dopo otto cicli. A 30 Hz e 2× interrompendo esattamente sul confine, sette fasi su cento perdono il sedicesimo segnale con tutte e tre le azioni.
- Stato limitato a Blender e simulazione del rilevatore. Nessuna riproduzione del suono, esportazione o verifica UE. Brendon e Sviluppo, distinguere a 87,2 cm/s l'intervallo iniziale effettivo dalla fase di entrata a regime, poi verificare a 2× e in frenata il lato, il transiente audio e il primo contatto visibile. Tenere separati 400 e 650 cm/s, coperti dalle prove di corsa e sprint. Nessuna variazione al rilevatore prima della misura in gioco.

### Ripetere

Copia della bozza #226 con Blender 4.3.2 Linux, NumPy, Python 3.12 con NumPy, ModernGL EGL, Pillow, Open Sans, FFmpeg e g++ C++17. W è una cartella temporanea assoluta esistente. Conservare il [pilota autorizzato](https://github.com/eidolon-game/eidolon-tools/blob/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot/export/Kael.glb) nella cartella superiore. Verificare le impronte prima di rigenerare. La serializzazione di Blender può variare. Passo_R02.blend ricostruisce anche la pelle.

~~~bash
set -eu
sha256sum -c SHA256SUMS
git show 1ddc1e81344d52432d4f31948a37ab74cf08a367:Source/Eidolon/Private/FirstDescentScene/FirstDescentSceneComponent.cpp > "$W/Scene.cpp"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- --study "$W"
blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- --assemble "$W"
python -B review.py "$W"
~~~
