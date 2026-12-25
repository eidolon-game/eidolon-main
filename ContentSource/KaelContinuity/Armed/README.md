# Kael armato nella sala di Prima Discesa

[Camera di gioco simulata](proof/game.mp4) · [Profilo e presa](proof/close.mp4) · [Sorgente](studio.blend) · [Misure](proof/checks.json) · [Impronte](SHA256SUMS) · [Scena #244](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7991134869)

**Verificato in Blender, con difetti aperti.** Tre singole azioni di prova per Brendon e Sviluppo, sulla sola copia di #246. Nessuna correzione a #151, nessun rig privato, nessuna prova di integrazione. Le dita di R02 restano aperte. Il morso del rig della sala manca il corpo. La traccia può assegnare un colpo anche senza contatto visibile.

![Confronto delle quattro sequenze](proof/contact.jpg)

## Cosa misura il confronto

Le due colonne mostrano lo stesso R02, stessa arma, stesso montaggio #247, pavimento, movimento esterno, bersaglio e camera. Ogni filmato dura 20 s a 60 fps, prima 1× poi ⅓× per ripetizione dei fotogrammi. La base a sinistra isola ogni variazione. I numeri in basso sono fotogrammi del montaggio, quelli sotto le immagini sono locali alle singole azioni.

| Montaggio a 1× | A | B | Limite |
|---|---|---|---|
| 0–60 | Riferimento #208 a 17 giunti con spada | Q con apertura di braccio e gomito, ritardo del polso e rientro | Ingresso da F102. La velocità misurata prima di Q su Windows va ancora raccordata. |
| 61–129 | Corpo nella posa del morso | Reazione #236 senza difesa, sinistro arretra e ritrova la base | La reazione presuppone danno positivo, giocatore fermo, a terra e vivo. |
| 130–157 | Arma ferma | Fendente destro a 140 cm | Strisciante della sala in attesa. Il contatto del volume e la superficie sono distinti. |
| 158–185 | Arma ferma | Identico fendente a 230 cm | Manca il bersaglio. Nessuna correzione magnetica. |
| 186–253 | Salto #151 da F15 | Studio di spalla, gomito e polso contro il piano a 3 m | Tratto aereo di 0,773 s e ripresa da F76. Il segmento ambra di profilo indica la quota alla profondità X −45 cm. |
| 254–299 | Montaggio assegnato | Proposta separata sulla stessa posa, solo in questa inquadratura | Nessun cambiamento ai GLB, al socket di riferimento o al gioco. |

Camera senza ostacoli a quota 156 cm sulla base mobile, vista orizzontale 90°, 16:9. In coordinate avanti, destra, alto il braccio fuori combattimento è a −350, +72, 156 cm, inclinazione 0°. In combattimento a regime è a −235, +160, 156 cm, −10°. Nessuna ricostruzione delle collisioni della camera, del passaggio tra le due posizioni o della luce della sala. Nel dettaglio la camera è solidale all'avanzamento durante Q, esterna nelle altre prove. Vedi [misura di Sviluppo](https://github.com/eidolon-game/eidolon-main/issues/241#issuecomment-7992564837).

## Tre azioni per il collaudo isolato

| File | Ingresso e uscita | Campioni | Durata |
|---|---|---|---|
| [A_Kael_Dodge.glb](A_Kael_Dodge.glb) | #208 F102–162, stacco immediato, contatto fisico riallineato dalla scena | 241 a 240 Hz | 1 s |
| [A_Kael_Hit.glb](A_Kael_Hit.glb) | #236 F97–165, uscita su movimento, guardia o sconfitta | 273 a 240 Hz | 68/60 s |
| [A_Kael_Light.glb](A_Kael_Light.glb) | caricamento, apertura del fianco, taglio, arresto e ritorno alla stessa posa | 55 a 120 Hz | 0,45 s |

Conservati nodi, posa di riposo, gerarchia, scala, inverse di bind e marcatori geometrici QA del [formato #151](https://github.com/eidolon-game/eidolon-main/tree/2ad887bb0bdf1381e02682185f36e83bc6752758/ContentSource/KaelJump). Una sola azione, 16 rotazioni e traslazione locale del bacino. Root costante. Nessuna traccia arma o movimento dell'attore. Escludere la geometria QA in importazione. Non sostituire il corpo e non creare alias. Il tempo dei passi dipende dal terreno. FootLeft, FootRight, ContactFX e Recover restano riferimenti cosmetici, senza callback nel GLB. Annullare i segnali residui all'interruzione. Nessuna modifica al danno ordinario immediato.

**Appoggi.** Verifica delle pose e di 97 punti bassi per stivale a 480 Hz. La deriva XY confronta il punto più basso con lo stesso vertice a pianta distesa negli appoggi di #208, #236 e F76–96 per il salto. In Light si controlla l'intera azione. Limite 0,2 mm per mantenere l'inviluppo misurato in #208. Minimi ammessi −0,4 mm nelle tre azioni e −0,55 nel salto, corrispondenti agli estremi dei riferimenti con margine per l'interpolazione. Derive massime 0,1891, 0,0217, 0,0385 e 0,1850 mm rispettivamente in Q, Hit, Light e Jump. Nelle due revisioni del braccio le altre 14 ossa sono identiche tra A e B. Nella Q 23 occorrenze mesh-campione di attraversamento da parte della lama diventano zero. Confronto a 120 Hz della spada sulle superfici deformate, delle mani sulle zone selezionate del corpo e delle mani fra loro. L'impugnatura è contata a parte. Restano i limiti dell'orlo di R02 descritti in [#208](../README.md).

**Polso e compressione.** Il limite sul passo tra due campioni a 480 Hz è l'arrotondamento per eccesso al millimetro dei massimi misurati sul polso, 13, 6, 20 e 27 mm. Serve a rilevare regressioni, non a certificare la naturalezza. La riapertura delle tre azioni e il confronto con le matrici originali a 240 Hz richiedono scarto inferiore a 0,00001, maggiore dell'errore di conversione float, e radice entro 0,0000001. Togliendo semplicemente le chiavi intermedie a 60 Hz gli errori di picco salgono a 16,43 mm sul piede sinistro di Q e 30,47 mm in punta durante Light. A 120 Hz sul piede di Q restano 4,28 mm. Questi sono controlli di sensibilità. La compressione UE è da misurare.

## Contatto e limiti della sala

- **Mano.** Il centro della presa è 15 mm sopra l'origine della mesh lungo +Z. Con il socket RecruitGrip_R su Hand.R e arretramento del modello di 15 mm la matrice della spada segue il polso entro 0,000002. Resta l'incrocio pollice–cuoio, 95 coppie di triangoli in posa, e il mignolo a 13,445 mm. La sola proposta in fondo al filmato ruota anche l'asse. In riposo elimina gli incroci sulle dodici parti ma lascia 6,256 mm al mignolo. Non realizza la chiusura delle dita della [presa articolata](../Grip/README.md). Cambiare montaggio invaliderebbe anche le misure di contatto, punta e soffitto. Matrice alternativa in checks.json, coordinate Blender in metri.
- **Morso.** Nel rig SK_CrawlerStrike di #246, a 140 cm con l'azione a 0,55 s, la distanza minima vertice–faccia dal giocatore è 633,15 mm. Le proiezioni lungo l'avanzamento restano separate per tutta la risposta. Il segnale può arrivare col dente ancora lontano. Non confondere con la [coppia di #236](https://github.com/eidolon-game/eidolon-main/tree/28d3706785a8804af66744230894e4f8f6a8044f/ContentSource/KaelHit/Reach) con avanzamento diverso. Sviluppo deve scegliere il raccordo visuale del nemico e Brendon misurarlo sulla variante effettiva. Nessun aumento della portata.
- **Fendente.** La finestra è 0,20–0,32 s su #246. Intersezioni triangolo–triangolo a 3600 Hz fra F10 e F21, integrate a 60000 Hz tra F13,4 e F13,8. Nessun incrocio nei nove casi. Distanza vertice–faccia a 140 cm di 0,383 mm a F13,630, circa 227 ms. In avvicinamento rettilineo a 180 cm/s fino a F14 si arriva a 1,043 mm. Le soglie 0,75 e 1,5 mm distinguono un accosto submillimetrico e un bersaglio che si sposta di altri 0,5 mm tra due campioni della griglia di base. La misura non esclude un contatto spigolo–spigolo. A 125 cm e +4° restano 5,62 mm. In altre quattro configurazioni angolate la sfera risponde senza punti entro la fascia di ricerca di 10 mm. Un valore nullo di gap indica che non è stato trovato un minimo nella fascia. Nessun contatto col volume a 230 cm o a 50°.
- **Tempo.** La prova C++ usa Motion di #246 con 36 esecuzioni a 30, 60 e 120 Hz. Segmento 13–91 cm contro sfera ideale raggio 50 cm a Z 55 cm, in piano, con angolo, portata e copertura simulati. Una sola decisione. A 140 cm centrali i primi tick idonei cadono a 233,3, 216,7 e 208,3 ms. Si provano anche Q e guardia prima della decisione, ostacolo, scadenza, sconfitta, uscita su movimento e ricontatto anticipato. La cancellazione da guardia riproduce Stop del componente. Nessun mondo UE, tick di animazione effettivo, variazione salute o stamina.
- **Salto.** Nel modello di volo #247 il picco scende da 331,08 a 266,12 cm. Sul [campione 66 segnalato da Windows](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7992656864), F36,56 con centro 203,273 e semialtezza 96 cm, la stima passa da 333,751 a 273,348 cm. Nessuna modifica al salto concordato. La variante B resta disponibile in Blender, senza esportazione.

## Ripetere fuori motore

Blender 4.3.2 Linux con NumPy e SciPy, C++17, Python 3 con NumPy, SciPy, Pillow e ModernGL, EGL, FFmpeg e caratteri dello [studio originale](../README.md). Usare una copia di lavoro di questa cartella e i percorsi relativi intatti. Il pilota pubblico Kael.glb di [eidolon-tools](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) va nella cartella superiore al percorso assoluto W. Conservare le licenze del progetto. Le revisioni seguenti devono essere disponibili in Git.

~~~bash
sha256sum -c SHA256SUMS
mkdir -p "$W"
scene=85f59d4f70c459d58480673b0439415c10b3e83c
git show "$scene":ContentSource/FirstDescentRig/SK_CrawlerStrike.glb > "$W/Crawler.glb"
git show "$scene":Source/Eidolon/FirstDescentScene/SceneRules.h > "$W/SceneRules.h"
git show 2ad887bb0bdf1381e02682185f36e83bc6752758:ContentSource/KaelJump/A_Kael_Jump.glb > "$W/A_Kael_Jump.glb"
git show dfa47d449965f08076987fc55a63a5a9bb637571:ContentSource/KaelHit/Hit.blend > "$W/Hit.blend"
git show c29429362a13ff53b868429ceea04cbe0a30da2d:ContentSource/ReviewRecruitSword/ValdrisRecruitSword.glb > "$W/ValdrisRecruitSword.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
cp ../review.py "$W/stage.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- --cache --check --gait --strike --cuts "$W"
for name in Dodge Hit Light Jump
do
  blender -b -t 2 --factory-startup --python-exit-code 1 -P verify.py -- --contact "$name" "$W"
done
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- --assemble "$W"
python -B review.py "$W"
~~~

Aprire studio.blend per le curve, i due rig e l'arma. Il generatore salva anche Armato_R02.blend con il corpo completo nella cartella W. Per cambiare confronto nella console di Blender importare build dalla cartella Armed, poi eseguire per esempio `build.place(bpy.context.scene, "Hit", "B", 1.4, 0)`. L'ultimo argomento è l'angolo in gradi, il penultimo la distanza in metri. Azioni Dodge, Hit, Light, Jump. A ogni nuova generazione ripetere tutte le misure, poiché l'impronta binaria del file Blender può cambiare.

## Passaggio a Windows

Sulla sola copia separata di #246 verificare prima le impronte, il bind del destinatario, le 17 corrispondenze esatte e il socket. Se coerenti, tentare l'import della sola azione con lo scheletro esistente, mantenendo le frequenze. Riportare versione UE 5.9.0, rig, assi, scala, stato di compressione, curva della radice e durata entro 10 ms secondo #246. Misurare prima e dopo compressione alle stesse pose, registrando piedi, polso e punta. A 30 e 60 fps acquisire insieme comando, stato, posizione, cambio clip, primo e ultimo contatto, traccia, danno, annullamento, ripresa, camera e quota massima dell'arma. Provare 160 e 400 cm/s in ingresso, arresto, direzioni e muro, morso in moto e parato, attacco a vuoto, interruzione e tetto. Allegare il primo scarto e il massimo. Fino a quelle evidenze le prove in partita restano aperte.
