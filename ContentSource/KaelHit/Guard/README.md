# Guardia di Kael sul morso dello Strisciante

[Camera di studio](proof/game.mp4) · [Profilo e peso](proof/close.mp4) · [Pose](studio.blend) · [Controlli](proof/checks.json) · [Distanze di Reach](../Reach/README.md)

![Ingresso in guardia, morso, reazione e rientro](proof/contact.jpg)

Due risposte non letali allo stesso affondo a 130 cm e 0°. Kael è fermo e a mani libere. In A si vede la ferita senza guardia di #236, con aggiunta delle dita di #208. In B, con guardia valida, piega le ginocchia, alza gli avambracci e guarda in basso. Al morso il peso passa verso destra mentre il busto cede, poi reagiscono gomiti e polsi. Le suole restano ferme. I denti arrivano comunque allo stivale. Nessuna deviazione con le mani e nessun nuovo attacco. Questa è una proposta di recitazione, da rivedere con Regia.

[Regola di riferimento](https://github.com/eidolon-game/eidolon-main/blob/e99cb82b59bc14a30250f8c1a18ce4c5254b8806/Source/Eidolon/EidolonCharacter.cpp#L533-L541) · F o dorsale sinistro attiva la guardia e ferma lo sprint. Completamento e annullamento la tolgono. Se il danno passa e la stamina al colpo è almeno 12, la difesa spende 12 e riduce a 3 un danno di 12. Il test seleziona l'azione a partire da questi esiti forniti. Nessuna clip decide danno, disponibilità o priorità dei comandi.

| Azione | Ingresso | Risposta |
|---|---|---|
| A_SenzaGuardia | libero | F97 morso, passo di sottrazione e ritorno |
| B_Guardia | F66, risorsa 12 | F97 colpo ridotto, F103 carico, F127 rilascio, F147 distensione |
| B_Esaurito | F66, risorsa 11,99 | la guardia visiva cede sul danno pieno e il sinistro arretra |
| B_Rilascio | F66, rilascio F80 | ritorno prima del morso e risposta senza protezione |
| B_Tenuta | F66 mantenuto | conserva la guardia al termine dello studio |
| B_UltimoIstante | F95, risorsa 12 | a F97 le mani sono ancora in salita, l'assorbimento parte senza saltare alla posa finale |

## Esito e limiti

Il morso avviene a F97. B_Guardia è campionata con lo Strisciante a 125, 130, 135, 140 cm e ±12° a 130 cm. Le altre cinque azioni sono controllate in coppia a 130 cm, 0°, da F92 a F102. Il test delle superfici inferiori riprende Reach a 480 Hz attorno al colpo, a 240 Hz durante il resto della correzione di B_Guardia, a 60 Hz altrove. Zero incroci sulle superfici selezionate. La distanza minima dei vertici dei denti dallo stivale varia tra 0,018 e 0,285 mm, sotto il limite di 0,5 mm usato per il contatto visivo. Le inquadrature di studio sono a 60 fps a velocità reale e a un terzo. Dalla spalla a 3,50 m Kael copre parte dell'avversario. Usare il profilo per valutare la ricezione.

- Misura a 240 Hz su 194 vertici delle suole. Spostamento massimo sotto 0,001 mm nelle tre difese efficaci. Tolleranza di 0,1 mm, ben sotto la soglia d'appoggio di 2 mm. Per il danno pieno la misura comprende il passo volontario. Penetrazione tollerata nel piano sotto 0,25 mm in tutte le risposte.
- A F97 il polso sinistro è 41,38 cm avanti nella B centrale e 12,97 cm nella B tardiva. Picco di spostamento inferiore a 19 mm per campione sulle sei azioni. L'allarme a 22 mm equivale a circa due volte il passo massimo del polso nella ferita di controllo. Valutare visivamente anche il raccordo nella guardia esaurita.
- Il confronto A con le 17 ossa originali e la riapertura di B usano 5e-6 come soglia numerica sulle matrici. Alle pose di guardia, esaurimento, rilascio e ingresso tardivo si applicano anche le 103 coppie di autocontatto di #208 a 60 Hz. Fuori controllo l'orlo contro lo stivale, le altre superfici e gli intervalli fra campioni.
- Con Sviluppo e Brendon, dopo #92, controllare 11,99 e 12 di stamina al tick del danno, annullamento, pressione tardiva, priorità di sconfitta e primo input dopo F. Provare anche bersaglio in movimento, variazione continua del lato e differenze fra 30 e 60 fps. Il mancato su Q in allontanamento è in Reach. La presente prova non valida intercettazione, danno o ripristino in UE. Nessuna esportazione.

## Riproduzione

studio.blend conserva entrambi i rig, la mesh dello Strisciante e le azioni. Selezionare le armature nell'Outliner. La scena completa Guardia_R02.blend con la pelle di Kael si genera in W. Per cambiare distanza e angolo scegliere la corrispondente azione di Reach sullo Strisciante e impostare posizione e orientamento di Kael come in Reach. Il controllo automatico trasforma i vertici nello stesso spazio di prova.

Usare una copia di #236 con la cartella Reach. Blender 4.3.2 Linux con NumPy e SciPy, Python 3.12 con NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. W è una cartella temporanea assoluta esistente con [Kael.glb autorizzato](https://github.com/eidolon-game/eidolon-tools/tree/4b893e2a3794a4bb720dc89da84a5ed3e80f5676/pilot) nella cartella superiore. Rispettare le licenze del pilota. La sola copia di lavoro del renderer estende il limite a 72 matrici per ospitare 47 + 22 ossa e il terreno. Controllare le impronte prima di rigenerare, la serializzazione di Blender può variare.

```bash
sha256sum -c SHA256SUMS
mkdir -p "$W/UpperBody"
git show 0f18b00005c75f173fc768fc65f87b2b61fba87d:ContentSource/CrawlerWarning/Warning.blend > "$W/Warning.blend"
U=a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity
git show "$U/review.py" > "$W/stage.py"
git show "$U/motion.py" > "$W/motion.py"
git show "$U/UpperBody/motion.py" > "$W/UpperBody/motion.py"
git show "$U/UpperBody/verify.py" > "$W/UpperBody/verify.py"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py | sed 's/m\[50\]/m[72]/;s/,50,axis=0/,72,axis=0/' > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
