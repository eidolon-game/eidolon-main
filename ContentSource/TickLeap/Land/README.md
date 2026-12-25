# Zecca d'ossario · arresto in volo sulla pietra

[Camera di studio](proof/game.mp4) · [Mandibole e appoggio](proof/close.mp4) · [Scena completa](studio.blend) · [Controlli](proof/checks.json) · [Balzo libero](../README.md)

![Contatto, contraccolpo e rilascio](proof/contact.jpg)

Confronto a 60 fps, 1× e ⅓× da F16 a F136. A conserva la coda del balzo a vuoto di #216 interrompendo la sola traslazione orizzontale. In B, allo stesso arresto, lo scudo arretra rispetto alle zampe. Il corpo scende senza spostare il punto finale della corsa. Il risolutore precedente ricalcola ginocchia e uncini durante il contraccolpo. La prima coppia tocca a F58,2, tutte le zampe sostengono il carico entro F62. La coda di recupero si riassorbe entro 1,35 s dall'urto. Il segnale di disponibilità resta di competenza del codice.

| Azione | Spazio spazzato | Normale ruotata | Land ideale a 60 Hz | Quota minima all'urto | Ready nominale |
|---|---:|---:|---:|---:|---:|
| B_Prima | 137,2 cm | −2° | F47,4 | 172,23 mm | F128,4 |
| B_Land | 156,8 cm | 0° | F48,6 | 179,06 mm | F129,6 |
| B_Dopo | 196 cm | +2° | F51 | 174,07 mm | F132 |

La parete di #113 è un ostacolo di studio. Si usa il tratto centrale, traslato in quota e calibrato sulla mandibola più vicina all'istante di arresto con una luce nominale di 0,65 mm. Il contatto dipende da questa costruzione. Manca la corrispondenza fra superficie, sweep e collisione UE. I tempi fra due fotogrammi si controllano nel file Blender. La camera ricostruita a 3,50 m è di tre quarti dal lato libero della parete. Il piano indicato in sovrimpressione è nominale. La misura di contatto usa i triangoli originali. Il terreno di riferimento è piano, le lastre di #113 sono scenografia.

## Esito e soglie

- 1.441 campioni a 600 Hz per azione. Sul rig a 29 ossa la posa coincide con la sorgente fino a Land. Nel rientro delle tre B errore massimo sulle matrici inferiore a 0,00000025. Soglia 0,000002 per tollerare le operazioni in singola precisione.
- Verifica BVH a 60 Hz e all'istante d'urto contro la parete. Nella coppia centrale 30 campioni di intersezione in A, zero in B. Zero anche nelle due varianti oblique. Distanza minima campionata mandibola–pietra sotto 1 mm al contatto e oltre 5 mm nella posa finale, per separare contatto visivo e rilascio. Nessun incrocio selezionato fra zampe e mandibole a 60 Hz. Esclusi interno del corpo, giunti fra gruppi e istanti fra campioni.
- Sugli uncini sotto 0,5 mm dal piano la deriva massima XY è 0,151 mm arrotondata per eccesso. Richiesti meno di 0,2 mm per restare vicini al balzo libero, con penetrazione nel suolo sotto 0,1 mm. Il rapporto fra area deformata e di riposo dei triangoli con più pesi resta fra 0,547 e 1,423. Estremi di controllo 0,50 e 1,45 ricavati dal balzo libero. Per individuare scatti nel recupero da F60, soglia 30 mm per fotogramma sull'origine deformata dello scudo contro 26,65 mm nel controllo.
- Il test C++ di #216 legge il contratto della preview a 30, 60 e 120 Hz su mancato, arresto contro un ostacolo e arrivo sul giocatore. A 60 Hz l'arresto centrale è al tick 49 e il ritorno al tick 130 sul muro, 88 sul giocatore. Il caso sul giocatore è solo una verifica delle fasi. Mancano ancora coppia con Kael, danno e recupero breve, bersaglio in movimento e sweep UE. Nessuna modifica di gameplay, esportazione o verifica in partita.

## Riproduzione

studio.blend riapre il confronto centrale con le mesh incluse. L'azione A conserva il nome B_Tick_LeapMiss della consegna di origine. Sul rig TickRig si possono alternare A e B_Land. Per provare un caso obliquo aggiornare anche parete e traslazione esterna. Nella console di Blender da una copia aperta eseguire le righe seguenti.

```python
import sys, bpy
sys.path.insert(0, bpy.path.abspath("//"))
import build
build.inspect_case("B_Prima")
build.inspect_case("B_Dopo")
build.inspect_case("B_Land")
```

Per ripetere i controlli in una copia di #216 usare Linux, Blender 4.3.2 con NumPy e SciPy, g++ C++17, Python 3.12 con NumPy, Pillow, ModernGL EGL, Open Sans e FFmpeg. W è una cartella temporanea assoluta esistente. Verificare le impronte prima di rigenerare, la serializzazione di Blender può variare.

```bash
sha256sum -c SHA256SUMS
git show 327d9a5a400ebf68b244e2d5b73ca2a13af395a4:ContentSource/ReviewOssuaryTick/OssuaryTick.glb > "$W/Tick.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Parete.glb > "$W/Wall.glb"
git show 084083948a30fbfc6e3acc910560b31b86f2fe99:ContentSource/FirstDescentStone/SM_A01_Lastricato.glb > "$W/Floor.glb"
git show e99cb82b59bc14a30250f8c1a18ce4c5254b8806:Source/Eidolon/Dungeons/EidolonOssuaryTickRules.h > "$W/rules.h"
git show a8f984820c2a9675ed7ae90acf84baf57bdd5d92:ContentSource/KaelContinuity/review.py > "$W/stage.py"
git show ae0d975c868b10a4b47e90656c4bb9d254570d40:ContentSource/GrateOpening/Crossing/review.py > "$W/paired.py"
blender -b -t 3 --factory-startup --python-exit-code 1 -P build.py -- "$W"
blender -b -t 3 --factory-startup --python-exit-code 1 -P verify.py -- "$W"
python -B review.py "$W"
```
