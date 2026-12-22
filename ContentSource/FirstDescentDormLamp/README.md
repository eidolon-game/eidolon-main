# Lampada a olio · trovare la cuccetta

**F · 02:30–02:55** nella [regia #111](https://github.com/eidolon-game/eidolon-main/blob/ecc81672d209046dd999cc84a1860a8d53000ad2/docs/game/prima-discesa-regia-cinque-minuti.md#storyboard). Il riferimento è `env.dormitory`, con lampade a olio nel [catalogo ambienti](../../docs/studio/art/environment/location-catalog.json#L60-L70). ID proposto `env_asset_dorm_oil_lamp` · [ticket #152](https://github.com/eidolon-game/eidolon-main/issues/152) · [catalogo del percorso](../../docs/studio/production/prima-discesa-catalogo-3d.md).

[Blender editabile](SM_Dorm_Lume.blend) · [GLB visivo](SM_Dorm_Lume.glb) · [Volumi separati](UCX_SM_Dorm_Lume.glb) · [Misure e SHA-256](manifest.json) · [Distinta completa](SHA256SUMS)

![Lampada sul montante, dettaglio del GLB reimportato](proof/vicino.png)

Il serbatoio in ottone ha una spalla brunita e un tappo di rabbocco decentrato. La lamiera ripiegata dietro la coppa protegge il montante. Otto costole cingono lo schermo ambrato e lasciano sfogare il calore sotto la cappa. La losanga si ripete sulle facce della gabbia. In distanza rimane una macchia calda accanto al cuscino.

## Prova dalla corsia

| Due letti identici | Stessa camera con lume e luce di studio a destra |
|---|---|
| ![Controllo](proof/senza.png) | ![Vista simulata da spalla](proof/gioco.png) |

[Apri la vista a 1920 × 1080](proof/gioco.png) · [Campioni misurati](proof/confronto.json)

**Misura del confronto.** Sul cuscino inferiore di destra la media passa da 0,051 a 0,176 (3,46 volte), sul sinistro da 0,0920 a 0,0924. Risultato circoscritto alla luce di studio. La misura riguarda la luminanza relativa di porzioni dei PNG dopo AgX. Non misura illuminamento fisico o tempi di riconoscimento del giocatore. La regia dovrà ancora distinguere esplicitamente il piano del letto con l’invito all’ispezione.

- GLB di [#137 a 36ff34a](https://github.com/eidolon-game/eidolon-main/blob/36ff34aa7a9d71231da6467c493475c724c127dc/ContentSource/ReviewGuildBunk/GuildBunk.glb) letto con SHA-256 `a3d243859621383736f8fd009e80f9614aaf2383071b4592d25d929c60701bb0`, usato solo nei render. Due istanze dal [piano di posa](../../Content/Eidolon/Environment/FirstDescent/assembly-studies.json#L413-L437) a X ±270, Y 190 cm. Pareti, montanti e luci sono un set temporaneo. Posizione proposta del fissaggio (187, 310, 104) cm.
- [Camera di riferimento](../../Source/Eidolon/EidolonCharacter.cpp#L63-L73) con braccio 350 cm e scarto 45/60 cm. Camera simulata in (45, −169, 156) cm, mira (45, 280, 106) cm. Assunti 90° orizzontali, sensore da 36 mm e focale 18 mm. Distanza dal centro dello schermo circa 4,85 m. Dettaglio a circa 86 cm, focale 54 mm. Stessa luce nelle due viste con il lume. L’attore e la retrazione del braccio esulano dalla prova.
- Cycles CPU in bpy 4.3.0 con denoising, 32 campioni, AgX Medium High Contrast. Il controllo spegne insieme mesh e luci di accompagnamento. Nessun ritocco. Il bagliore sulla stanza richiede una luce locale. Il GLB contiene solo l’emissione statica sul diffusore, nessuna luce o fiamma animata.

## Contratto del modello

| Voce | Valore controllato |
|---|---|
| Sorgente | 95 parti editabili, 3 volumi nascosti. 1 unità = 1 m, Z alto. Nessun rig o clip richiesto per un arredo fisso |
| Visivo | 1 mesh, 9.504 triangoli. Ingombro XYZ 17,42 × 25,31 × 49,808 cm. Pivot sul piano della parete al fissaggio inferiore, fronte −Y. Fondo 9,604 cm sotto il pivot |
| Materiali | Ferro, ottone e mica. Nove PNG originali 512² inclusi nel blend e nel GLB. BaseColor sRGB, ORM lineare con R neutro, G rugosità, B metallicità, Normal tangente +Y. La mica riusa BaseColor in emissione con fattore 3,1 |
| UV | UV0 cilindriche e per profilo, tappi planari, ripetizioni intenzionali. Nessuna UV per luce precalcolata. Generare UV1 se serve |
| Collisione proposta | 3 inviluppi convessi, 152 triangoli complessivi, staccati dal visivo. Lasciare liberi Pawn e Camera. Valutare solo query se necessarie. Non generare collisione complessa |

Team Simone, progetto Eidolon, [tutti i diritti riservati](../../COPYRIGHT.md). Modellazione e mappe realizzate da codice originale per questa consegna. Geometria, rig, immagini e animazioni di terzi assenti. Lo studio del letto del progetto resta alla sua revisione e non è incorporato nell’asset. Nessun asset da La Gola.

## Ripetere i controlli

Dalla cartella della consegna, con Blender 4.3.2 e Python 3. Verificare su copia pulita prima di rigenerare.

```sh
sha256sum -c SHA256SUMS
blender -b --factory-startup --python-exit-code 1 -P verify.py
python compare.py
```

[Verifica](inspect_asset.py) riapre il blend e i due export. Controlla chiusura, orientamento, aree 3D e UV, basi tangenti, scale, materiali, byte delle immagini, posizioni esatte e convessità. I giunti tra pezzi possono compenetrarsi come in un assemblaggio. Non è stato eseguito un test esaustivo di autointersezione. Khronos glTF Validator 2.0.0-dev.3.10 su entrambi i GLB, zero errori e zero avvisi. L’esportatore Blender avvisa della condivisione del campionatore ORM, con identiche impostazioni sui canali.

Rigenerazione facoltativa in copia separata con NumPy 2.3.5, SciPy 1.17 e Pillow 13 per le mappe. Per i render usare Python 3.11 con bpy 4.3.0, NumPy 1.26 e il blob pubblico di #137 già disponibile in Git. [room.py](room.py) controlla l’impronta prima del render. Una seconda generazione in una directory vuota ha restituito le medesime impronte per i due GLB e per le nove texture. La serializzazione Blender può cambiare le impronte delle copie ricostruite.

```sh
python surfaces.py
blender -b --factory-startup --python-exit-code 1 -P build.py
blender -b --factory-startup --python-exit-code 1 -P verify.py
git show 36ff34aa7a9d71231da6467c493475c724c127dc:ContentSource/ReviewGuildBunk/GuildBunk.glb > /tmp/GuildBunk.glb
python3.11 render.py -- /tmp/GuildBunk.glb
python compare.py
```

## Verifica richiesta

**Qualità** · Confrontare le due viste dalla corsia prima del dettaglio. Indicare se la cuccetta a destra si trova a colpo d’occhio, se si confondono i due piani e se rimangono leggibili montanti e losanghe. Nessuna approvazione presunta.

**Brendon · UE 5.9.0** · Import **NON ESEGUITO**. Riproduzione in gioco **NON ESEGUITA**. Dopo la presa in carico su #152, importare solo il visivo come Static Mesh in una scena isolata, senza collisione automatica. Verificare centimetri, pivot, canale verde della normale, emissione e alte luci con esposizione reale. Provare una luce calda locale vicino allo schermo, A/B con due letti identici e camera libera. Annotare lato riconosciuto, livello, eventuale abbagliamento e costo. Tenere separati import ed esito giocato.
