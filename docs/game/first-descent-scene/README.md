# Prima Discesa · una sala giocata a mano

[Consegna e revisione #244](https://github.com/eidolon-game/eidolon-main/issues/244) · [Percorso di base #103](../first-descent-minute.md) · [Riscontro Windows sul riferimento](https://github.com/eidolon-game/eidolon-main/issues/92#issuecomment-7990197986)

**Prova di aggancio [#250](https://github.com/eidolon-game/eidolon-main/issues/250)** sulla base [#246](https://github.com/eidolon-game/eidolon-main/pull/246) a `85f59d4f70c459d58480673b0439415c10b3e83c`. La variante richiede la mappa preparata, il corpo compatibile e gli asset locali indicati sotto. Occorrono un nuovo modulo e una nuova ripresa. La DLL del riferimento non contiene questi agganci. Nessun driver di input di #99 richiesto.

## 1. Preparazione riservata al team Windows di Brendon

1. Creare un checkout pulito su D dedicato allo SHA della [consegna #250](https://github.com/eidolon-game/eidolon-main/issues/250) del ramo `codex/scena-01-ossa`. Conservare separati #246, #92, preview e pacchetti di riferimento. Niente merge. Chiudere le altre sessioni prima di usare questa copia. Tenere privati profili, immagini, log integrali e asset del corpo.
2. Dalla radice verificare i sorgenti pubblici. Lo script legge blob Git alle revisioni esatte, controlla SHA-256, struttura e formato ed estrae solo in una nuova directory esterna. Non invoca Unreal.

~~~powershell
git fetch --no-tags origin codex/asset-quality-valdris-02 codex/kael-jump-source-01 codex/eidolon-minuto-s3
if ($LASTEXITCODE) { throw 'Dipendenze Git' }
$fonti = Join-Path $env:TEMP ('FontiScena-' + [guid]::NewGuid().ToString('N'))
git fetch --no-tags --depth=1 origin a60d0f991c8039e4d8a960cde1314e60955c62fc
if ($LASTEXITCODE) { throw 'Dipendenza #208' }
python -B Tools/FirstDescentScene/sources.py --armed --out $fonti
if ($LASTEXITCODE) { throw 'Verificare le revisioni delle fonti' }
~~~

3. Ricompilare da questa copia con UE 5.9.0, Win64 Development, target **LaGolaEditor**. Adeguare soltanto la radice dell’installazione. Preparare sulla copia i pacchetti autorizzati come da [README](../../../README.md#preparazione-locale), controllare `AbyssFloor001`, illuminazione, collisioni, grata, Kael R03Fit con otto sequenze di base, Strisciante con rig da 22 ossa e ambiente in ciclo. Usare le verifiche di [B1](https://github.com/eidolon-game/eidolon-main/issues/93#issuecomment-7960002596) e [B2](https://github.com/eidolon-game/eidolon-main/issues/94#issuecomment-7989505785) su quella copia. Non copiare DLL o ricevute del riferimento.

~~~powershell
$ue = 'D:\UE_5.9\Engine'
$project = (Resolve-Path .\LaGola.uproject).Path
& "$ue\Build\BatchFiles\Build.bat" LaGolaEditor Win64 Development "-Project=$project" -WaitMutex
if ($LASTEXITCODE) { throw 'Fermarsi al primo errore Editor' }
~~~

### Contratto di montaggio locale

Tutti i nuovi pacchetti sono sotto `/Game/Eidolon/FirstDescent/Scene/`. Una sola azione per GLB, radice fissa, posa di riposo, gerarchia e scala del destinatario. Confrontare tracce prima e dopo compressione, piedi e polso a 30 e 60 fps. Escludere marcatori geometrici e sostituzione del corpo. L’identità del rig va controllata prima dell’import. L’aggancio rifiuta sequenze di altro scheletro, durata fuori tolleranza di 10 ms o root motion attivo.

| Pacchetto o elemento | Origine fissata e operazione | Limite attuale |
|---|---|---|
| `SM_ValdrisRecruitSword` | [#115, Valdris 02](https://github.com/eidolon-game/eidolon-main/blob/c29429362a13ff53b868429ceea04cbe0a30da2d/ContentSource/ReviewRecruitSword/acceptance.md), `ValdrisRecruitSword.glb`. Combinare le 12 mesh in una statica mantenendo le trasformazioni, pivot originale, 4 materiali, 12 immagini, tangenti e colori. Lunghezza lungo +Z 102,2 cm. | Uso nella sola prova, nessun cambio all’inventario. Verificare assi, ombre, peso e impugnatura vicina e in corsa. |
| Socket `RecruitGrip_R` | Solo sul destinatario locale, associato a `Hand_R`. Origine nel centro del cuoio, +Z verso punta. Il codice arretra la mesh di 1,5 cm lungo Z a scala unitaria. [Calibrazione #247](https://github.com/eidolon-game/eidolon-main/blob/de6292b2d23bd3d8f2c2708a491673381454f0c5/docs/game/first-descent-scene/presa.md). | Il destinatario esaminato ha 17 giunti, lo studio con dita ne ha 47. Nessuna garanzia sulle dita. Se nome, orientamento o scala divergono, riportare il dato reale senza creare alias o aggancio alla radice. |
| `A_Kael_Jump` | [#151](https://github.com/eidolon-game/eidolon-main/blob/2ad887bb0bdf1381e02682185f36e83bc6752758/ContentSource/KaelJump/README.md), 1,60 s. Partenza allo stacco F15, volo inizialmente tarato sui 0,773 s di #92. Il primo rientro fisico a terra riallinea F76. Assorbimento fino a F81 anche con comando di moto. | [Corrispondenza dei 17 giunti](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7990955781) riferita da Windows. Import e riproduzione su questo candidato da verificare. |
| `A_Kael_Dodge` | #208, F102–162, 241 campioni a 240 Hz, 1,00 s. Una sola traslazione da LaunchCharacter. | Verificare appoggi, direzioni e mano contro la pietra. La ripartenza su W non richiede una nuova Q. |
| `A_Kael_Light` | #208, fendente destro, 55 campioni a 120 Hz, 0,45 s. Il segmento di lama si controlla fra 0,20 e 0,32 s. | Verificare contatto e danno in asse a 140 cm, attacco a vuoto a 230 cm e scarto fra volume e superficie in angolo. |
| `A_Kael_Hit` | #208, risposta di #236 F97–165, 273 campioni a 240 Hz, 68/60 s. Solo danno positivo non letale, fermo a terra e senza parata efficace. | Movimento e guardia interrompono il recupero visivo. Controllare separatamente il contatto fra denti e stivale. |
| Undici `sfx_*` | [#105](https://github.com/eidolon-game/eidolon-main/blob/643abaf041ee120336fbdf90a75607d6006f8965/ContentSource/FirstDescentAudio/manifest.json), SoundWave mono 48 kHz senza loop, nome file senza estensione. [Regole #154](https://github.com/eidolon-game/eidolon-main/blob/8d7800ee37cbcfbc7bbbffadd8155284f24af52b/Source/Eidolon/Private/Audio/EidolonMinuteAudio.h) riprese identiche. | I passi usano la quota dei piedi con isteresi a 11/15 cm. Calibrare sugli appoggi reali. Confermare mix, distanza, direzione e dissolvenza del preavviso all’interruzione. |

**Blocco del duello** · Se mancano presa, arma o azione leggera, il suggerimento in sala avvisa e l’attacco non spende stamina né produce danno invisibile. Si possono collaudare ingresso, camera, movimento e preavviso su copia parziale. Per attestare la scena completa occorrono tutti gli agganci. Il solo colpo previsto nella variante è il leggero. Le regole di campagna e il minuto senza `-EidolonScene` restano separati.

**[Tre azioni di prova #208](https://github.com/eidolon-game/eidolon-main/issues/244#issuecomment-7992886378)** · `--armed` aggiunge alle 13 sorgenti di #246 i tre GLB fissati a `a60d0f991c8039e4d8a960cde1314e60955c62fc`. Confronta le matrici inverse di riposo con #151 e controlla i tempi delle 17 tracce. Usare ciascun GLB solo per il collaudo di import della singola azione sulla copia dedicata. Escludere `QA_joint_markers_only`. Conservare il salto #151. Misurare anche le tracce dopo compressione, senza imporre una riduzione a 60 Hz. In [studio](https://github.com/eidolon-game/eidolon-main/blob/a60d0f991c8039e4d8a960cde1314e60955c62fc/ContentSource/KaelContinuity/Armed/README.md) restano aperti chiusura delle dita, altezza della spada nel salto, distanza del morso e contatto visivo del taglio. Nessuna correzione magnetica o variazione di portata.

### Riscontro degli indici e degli appoggi

I GLB mantengono `Hand.R`, `Foot.L`, `Foot.R`, figli di `Forearm.R`, `Shin.L`, `Shin.R` in #151. La variante usa esclusivamente le tre ossa `Hand_R`, `Foot_L`, `Foot_R` osservate da Windows sul destinatario. Confrontare i genitori effettivi e il lato prima del montaggio. Il controllo Cloud `python3 -B tests/first_descent_scene/test_rig.py` compila il codice di selezione e rilevamento con ossa simulate. Richiede Python 3 e un compilatore C++17.

1. Sulla nuova copia avviare il comando sotto con `-Measure` aggiunto. Nel log locale leggere le tre righe `EIDOLON_RIG bone=` con indici UE, genitori e indici dei nomi sorgente. Un indice −1 sul nome puntato è compatibile con la conversione. Se manca un osso di destinazione o la gerarchia diverge, registrare lo scarto e fermare l’accettazione.
2. Controllare `EIDOLON_RIG socket=RecruitGrip_R exists=1 bone=Hand_R`, poi `event=equipped`. Verificare anche la presa e la posizione della punta sulla posa effettiva. Un socket sul lato sinistro o sulla radice deve impedire l’equipaggiamento.
3. Camminare e fermarsi. Confrontare per entrambi i lati le righe `EIDOLON_RIG step=` in cm mondo con l’appoggio ripreso, `sound_spawned detail=step` e l’ascolto. La posizione è quella del campione che rileva l’appoggio. Un piede senza indice non deve emettere passi. Il controllo generale degli eventi da solo non distingue i due lati.

## 2. Avvio manuale e prova continua

Brendon sostituisce il segnaposto con lo SHA **pubblicato su #250**. Il lanciatore controlla HEAD e i file versionati, crea un nuovo profilo e stampa le impronte di mappa e DLL. Non verifica da solo che la build provenga dai sorgenti. Annotare anche build, risoluzione, impostazioni, macchina, PID e input. Tenere disattivato l’aiuto che nasconde Kael. Audio di gioco attivo. Nessuna apertura automatica.

~~~powershell
$sha = '<SHA completo della consegna #250>'
.\Tools\FirstDescentScene\Editor.ps1 -Revision $sha -Editor "$ue\Binaries\Win64\UnrealEditor.exe" -Language it
~~~

Verificare `event=begin`, equipaggiamento e quattro `clip_bound`. Con lo stesso percorso far provare separatamente Simone e Brendon, un nuovo processo per tentativo. Registrare localmente video continuo e audio di sistema sincronizzato, dalla prima immagine alla seconda traversata del varco. Usare la stessa camera del giocatore senza tagli, visuali libere o input assistito. Obiettivo di almeno 60 s giocati. Lo ZIP non serve.

1. Ingresso (100, 500) verso +X. Controllare strada, figura e spada. Muoversi, saltare con Spazio / A, atterrare, premere Q / B in avanti, passare per (500, 500). Verificare stacco, peso all’arrivo e ripresa su W. In altra prova schivare vicino al muro.
2. Fermarsi entro 40 cm da (1100, 500). Seguire il tratto di 15 s di #103 con arresto, cammino, svolta di 90° e frenata. Attendere `ready`. Attaccare a vuoto con mouse sinistro / RB. Nessun danno. Fermarsi a più di 92 cm dalla comparsa (1500, 500), E / X una volta.
3. Guardare l’unico Strisciante sull’asse della grata. Lasciare arrivare un morso da fermi senza parare. Confrontare preparazione, mandibola, reazione, suono e salute 100 → 88. Provare anche F / LB, poi spostarsi fuori portata. Lasciare spazio al recupero. Avvicinarsi, mirare e colpire con la spada quattro volte a segno. Provare una cancellazione su Q e un colpo ostacolato in riprese distinte.
4. Al colpo letale controllare rilascio del volume, movimento delle sbarre, passaggio al centro a X=2000 e uscita oltre X=2055 (Y=500 ± 33 cm). Tornare e ripassare. Una sola uscita e nessun nuovo credito o salvataggio. Provare separatamente sprint, arresto e deviazione verso il perno.
5. Confrontare il log con la ripresa. `python -B Tools/FirstDescentScene/events.py "<Scene.log locale>"` verifica la sequenza tecnica di una visita completa. Registrare eventuali scarti anche se il processo termina con zero. Nessuna cattura pesante nella misura di prestazioni separata.

### Come leggere il risultato

- `input` è la richiesta. `accepted` attesta l’avvio. `clip_requested` e `clip_advanced` distinguono la selezione dall’avanzamento del nodo visibile. Solo il video permette di giudicare la posa sullo schermo.
- `blade_contact` misura un segmento di lama da 13 a 91 cm, contro la collisione del bersaglio, con portata, cono e linea libera verificati a parte. `sword_result` riporta il danno effettivo. Il modello non testa il contatto triangolo per triangolo. Un frame lungo può saltare la finestra, da registrare come difetto. L’impatto ritardato e il vincolo di contatto sono proposte esclusive della variante. Fuori da essa #103 risolve subito il danno.
- `windup` e `bite` delimitano la verifica singola a 0,55 s, distanza XY ≤ 140 cm, dislivello < 180 cm, recupero 1,25 s. La clip attuale resta quella di #94. [#234](https://github.com/eidolon-game/eidolon-main/tree/0f18b00005c75f173fc768fc65f87b2b61fba87d/ContentSource) è uno studio da valutare separatamente.
- `gate_released` è la conferma logica. L’apertura riprende la curva breve di [#214](https://github.com/eidolon-game/eidolon-main/blob/ae0d975c868b10a4b47e90656c4bb9d254570d40/ContentSource/GrateOpening/Crossing/README.md) sul battente di #103. La mesh di studio è diversa. L’inviluppo a 46 cm protegge la capsula al campione osservato, senza garantire mani o lama. Su rischio il battente si nasconde senza ritardare il giocatore. `gate_fallback` è uno scarto visivo da riesaminare.
- `sound_spawned` attesta il componente audio. Verificare davvero gli undici effetti e il fondo in cuffia, senza doppio passo all’arrivo. Registrare clipping, silenzi e ritardi. Per parata e annullamento usare anche tentativi separati.

## 3. Prove mirate e responsabilità

- **#241, Brendon Windows** · Ripetere con `-Measure -CameraA` e poi `-Measure` a parità di percorso. A conserva la camera di base. B prova una spalla da 72 cm che in combattimento passa a 160 cm, si avvicina fino a 115 cm e inclina di 10° con controllo ostacoli. Comparare lo stesso frame di simulazione, posa, ottica e illuminazione, cambiando solo la trasformazione da testare. Per ogni posizione congelare poi la camera e confrontare la profondità e la testa con e senza sagoma in diagnosi. Controllare ingresso, centro, spalle, preavviso e contatto. Nel video finale Kael deve restare visibile.
- **#242, Brendon Windows** · A parità di frame, posa e camera esaminare separatamente colore base, normali e illuminazione sui giunti e sul profilo dei pilastri. La ricetta usa sei luci e un basamento dietro alle file di pietre. Controllare profondità e saturazione prima di attribuire la causa. Vista laterale ed esposizione fissa solo diagnostiche. Nessuna variazione globale a luce, materiali o esposizione.
- **#206, Sviluppo e Testi IT/EN** · Confrontare `-Language it`, `en`, `default` su profili distinti. Verificare primo frame, Salute/Vigore, pausa e tutti i suggerimenti. Il ripiego locale segue la cultura esplicita solo in questo profilo. La localizzazione globale resta aperta.
- **Qualità** · Valutare a velocità reale e rallentata la ripresa di gioco, segnalare il primo scarto per frame e allegare solo impronte o materiale condivisibile. Rattoppo non disponibile in forma autorizzata qui. Nessun confronto diretto eseguito.

Per il ritorno su #244 indicare separatamente **giocabilità manuale**, **spada e interazioni**, **movimenti**, **materiali e luci**, **audio**, **prestazioni** (hardware, risoluzione, frame time mediano, p95 e picchi con posizione). Documentare per ciascuna voce esito, evidenza, limite e referente. Distinguere compilazione, avvio, import, riproduzione e partita. Il PASS assistito del riferimento non si trasferisce a queste voci.
