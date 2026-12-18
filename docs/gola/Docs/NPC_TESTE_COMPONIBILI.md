# NPC con corpo unico e teste componibili — ricerca e proposta

*12 nov 2026 — ricerca solo sul web, niente Unreal/Blender lanciati.*

**Richiesta di Brendon:** "per gli NPC crea il corpo e poi attacca teste diverse; per le teste crea elementi singoli unici così puoi comporli, tipo un certo naso o una bocca; proporzioni giuste per un umano".
**Vincoli:** GTX 1660 Ti 6 GB, DX11, niente Nanite/Lumen, budget 0, fino a 40 corpi animati in scena, obiettivo a lungo termine realistico (non cartoon). Oggi: cittadini fatti in Blender (`/Game/LaGola/Creatures/Cittadino_1..6`, animazioni a nodo singolo Idle/Walk/Run/Attack/Sit) e modelli Quaternius CC0.

---

## In breve

1. **L'idea giusta è quella di Brendon, realizzata con i morph target, non con pezzi separati.** Un naso o una bocca come mesh separate lasciano cuciture visibili (vedi §3). Si fa invece **una sola testa base con 40-60 morph target** ("naso largo", "naso aquilino", "labbra grosse", "mento in fuori"…). In C++ ogni NPC prende un seme e imposta i pesi con `SetMorphTarget`: le combinazioni sono infinite e l'asset resta uno solo.
2. **Lo strumento: MPFB2** (MakeHuman per Blender). Gratis, gira offline, i modelli che esporta sono **CC0**, le proporzioni sono umane per costruzione, ha già centinaia di target per naso, bocca, occhi, mento, orecchie, età, peso ed etnia, e ha uno scheletro "Game engine" con nomi simili al manichino UE. Si guida da Python senza interfaccia.
3. **MetaHuman è da scartare come base per la folla** su questa GPU. È bellissimo, ma per creare un personaggio servono account Epic e rete (autorig e texture si fanno sui server Epic). È pesante (testa LOD0 da 24.000 vertici e 713 ossa, skin cache alta anche da lontano) e ogni personaggio occupa centinaia di MB. Può servire più avanti per **pochi personaggi chiave** (Abel, Brannock, le donne del Velluto) quando ci sarà una GPU migliore.
4. **Corpo + testa in UE:** un corpo "leader" e testa, capelli e vestiti come componenti "follower" (`SetLeaderPoseComponent`). Per i 40 della folla si va oltre: **fusione in una mesh sola** (`USkeletalMergingLibrary`) e **teste "cotte"** (varianti già calcolate) per chi è lontano. I morph dal vivo restano solo agli NPC vicini (entro 10-15 m).
5. **Mutable** (Customizable Object) è diventato *Production-Ready* in UE 5.8. È potente ma pesante da imparare e da compilare con 16 GB di RAM. Per ora non serve: lo rivalutiamo quando ci saranno armature visibili e vestiti a strati.

---

## 1. MPFB2 (MakeHuman Plugin for Blender)

### Licenza
- **Codice** di MPFB: GPLv3 (MakeHuman: AGPL). Non ci riguarda: non distribuiamo il plugin.
- **Asset di base** (mesh base, target, proxy, scheletri, materiale pelle): **CC0** dal cambio di licenza del 2020. Anche i **modelli esportati** sono CC0: si possono usare, modificare e vendere senza obbligo di citazione.
- **Attenzione agli asset pack della comunità** (pelli, capelli, vestiti): alcuni sono **CC-BY** (obbligo di citare l'autore nei crediti) e pochissimi hanno licenze diverse. Va controllato pacchetto per pacchetto. Regola pratica: teniamo un file `Docs/CREDITI_ASSET.txt` con autore e licenza di ogni pacchetto usato.

### Realismo
- La mesh base (circa 13.000 vertici, quad puliti, ~26.000 triangoli, occhi, denti e lingua separati) ha proporzioni anatomiche corrette. È il punto forte rispetto a un modello fatto a mano.
- Il look "di serie" è da **semi-realistico a realistico mediocre**: le pelli incluse sono a 1-2K e senza pori, le ciglia sono piatte, i capelli sono mesh a ciocche grosse.
- Il **realismo vero lo danno texture e shader**, non la forma. Strada a costo zero: pelle con albedo e normal di dettaglio (micro-pori in tiling), roughness variabile (naso e fronte più lucidi), subsurface in UE (`MSM_SubsurfaceProfile` funziona su DX11 senza Lumen), occhi con cornea a parte. Il nostro `M_GolaSkin4` si può estendere in questo senso. Il grosso del lavoro sulla pelle è "estetica": lo facciamo per ultimo, come vuole Brendon, ma la **geometria e i morph non andranno rifatti** quando arriverà la GPU nuova.

### Modificatori disponibili (target MakeHuman)
Sono tutti già nel pacchetto base, con valori da -1 a +1 o da 0 a 1:
- **Macro**: genere, età (1-90), muscolatura, peso, altezza, proporzioni, etnia (miscela africana/asiatica/caucasica: cambia forma del viso e tono della pelle).
- **Naso**: lunghezza, larghezza (punta, narici, ponte), sporgenza, gobba, punta all'insù o all'ingiù, setto, curvatura, compressione, altezza delle narici, "naso greco"…
- **Bocca e labbra**: larghezza, spessore del labbro superiore e inferiore, arco di cupido, sporgenza, angoli su o giù, filtro (solco sotto il naso).
- **Occhi**: dimensione, distanza, altezza, inclinazione, palpebra superiore e inferiore, plica epicantica, profondità (occhi infossati).
- **Mento e mascella**: larghezza della mascella, angolo mandibolare, sporgenza e altezza del mento, fossetta, mento appuntito o quadrato.
- **Guance e zigomi**: volume, altezza e sporgenza degli zigomi, guance scavate (utili per i poveri della Gola).
- **Fronte e sopracciglia**: arcata sopraccigliare (sporgente nei bruti), inclinazione della fronte, tempie.
- **Orecchie**: dimensione, sporgenza (a sventola), lobo, forma della punta (si può spingere fino all'orecchio a punta per razze fantasy).
- **Testa e collo**: forma del cranio, età della testa, collo grosso o sottile.
- **Corpo**: busto, spalle, fianchi, pancia, braccia, gambe, mani e piedi, ognuno con più target.

In tutto sono **più di 1.000 target**. Ce ne servono 40-60 ben scelti per la testa (§3) e 6-10 per il corpo.

### Generare N teste e corpi da Python senza interfaccia
MPFB2 è un'estensione di Blender 4.2+ e si può usare come libreria. Esempio di principio (da verificare sulla versione installata: le firme sono cambiate tra le versioni 2.0.x):

```python
# blender -b --factory-startup --python Tools/Blender/mpfb_batch.py -- --n 40 --seed 7
import bpy, random, sys
from bl_ext.blender_org.mpfb.services.humanservice import HumanService
from bl_ext.blender_org.mpfb.services.targetservice import TargetService

for i in range(N):
    rnd = random.Random(seed + i)
    basemesh = HumanService.create_human()              # mesh base
    TargetService.set_target_value(basemesh, "nose-width1-decr|incr", rnd.uniform(-.6, .6))
    # ... macro: età, genere, peso con HumanService/TargetService (macro targets)
    HumanService.add_builtin_rig(basemesh, "game_engine")   # scheletro
    # proxy a bassa risoluzione, occhi, sopracciglia, capelli, vestiti: HumanService.add_mhclo_asset(...)
    # esporta: bpy.ops.export_scene.fbx(..., add_leaf_bones=False, use_armature_deform_only=True)
```

- Dalla 2.0.16 il repository ha degli **script di esempio "standalone"** per usare MPFB come API (`github.com/makehumancommunity/mpfb2`). Il primo passo è leggerli e adattare lo script.
- L'interfaccia ha già un **randomizzatore** e un **batch** ("Batch" sotto "Randomize", con un seme per personaggio). Possiamo imitarne la logica nello script.
- Funziona in `blender -b`, senza finestra: **si può far girare di notte** dentro `giro_claude.ps1`. Prima va però controllata la RAM: Blender in background con 40 personaggi va salvato e svuotato a ogni giro.

### Pelli, occhi, capelli, sopracciglia, vestiti gratis
- **Inclusi in MPFB / "System assets"** (CC0): materiale pelle procedurale "layered" (tono da chiaro a scuro, macchie, vene; si cuoce in texture), occhi (iride a colori), sopracciglia, ciglia, denti, alcune capigliature e vestiti base.
- **Asset pack della comunità** (`static.makehumancommunity.org/assets/assetpacks`): pelli giovani e vecchie per le tre etnie (molte CC0, alcune CC-BY), capelli, barbe, abiti. **Abiti medievali veri ce ne sono pochi**: tuniche, camicie, mantelli e stivali vanno presi altrove (§5) o fatti con `mhclo`. Un vestito MakeHuman (`.mhclo`) si adatta da solo a qualsiasi corpo e segue i target: è il motivo principale per restare nel loro formato.

### Poligoni e LOD
- Mesh base completa: ~13k vertici (~26k triangoli) con occhi e denti. È già **troppo per 40 NPC** con anche capelli e vestiti.
- **Proxy a bassa risoluzione** inclusi (ad es. "proxy741" e altri topologie ridotte): da ~2.000 a ~6.000 triangoli. I target si trasferiscono anche sul proxy.
- LOD in UE: LOD0 = mesh base (solo i 4-6 NPC vicini), LOD1 = proxy medio, LOD2 = proxy basso o riduzione automatica di UE (*Skeletal Mesh Reduction*, inclusa nell'engine). Abbiamo già `Content\Python\gola_lod.py`: si può estendere ai cittadini.
- Bersaglio per la folla: **~15k triangoli LOD0 tutto compreso** (corpo, testa, vestiti, capelli), 5k a LOD1, 1,5k a LOD2. Texture: corpo e testa 2K a LOD0, 1K in streaming da lontano. Sono valori ragionevoli sulla 1660 Ti con 40 personaggi.

### Scheletri
- **Default** (163 ossa, con dita e viso), **Default no toes**, **Game engine** (circa 53 ossa, nomi tipo UE4: `pelvis`, `spine_01`, `clavicle_l`, `upperarm_l`…; nessun osso del viso), **CMU MB**, **Mixamo** (nomi `mixamorig:*`, compatibile con le animazioni Mixamo), **Rigify** (per animare in Blender).
- **Scelta per La Gola: "Game engine"**. Ha poche ossa (economico per la folla) ed è quasi identico al manichino UE4, quindi il retarget è semplice. Il viso si anima con i morph o con 2-3 ossa aggiunte (mascella, occhi), non con 100 ossa facciali.

### Esportazione in UE e retarget
1. FBX dal batch: scala 1.0, unità in cm (oppure "Apply Unit" in UE), `add_leaf_bones=False`, shape key incluse ("Export Morph Targets"), smoothing a facce.
2. Import in UE con *Import Morph Targets* attivo e **lo stesso Skeleton per tutti** (il primo import crea `SK_Gola_Umano_Skeleton`, gli altri lo riusano). Con proporzioni diverse si usa *Use Translation Retargeting = Skeleton* sulle ossa del bacino in giù, così uno stesso Walk va bene per un nano e per un gigante.
3. **IK Retargeter** (UE 5.8): IK Rig sul nostro scheletro e IK Rig sul manichino UE5 (o sugli scheletri Cittadino e Quaternius), catene uguali (spine, arms, legs, head) e retarget in blocco delle animazioni esistenti (Idle, Walk, Run, Attack, Sit). Si fa una volta sola e poi vale per tutti gli NPC.
4. Le nostre animazioni a nodo singolo (`PlayAnimation`) continuano a funzionare: cambia solo l'asset di animazione puntato.

---

## 2. MetaHuman in UE 5.6+ / 5.8

| Domanda | Risposta |
|---|---|
| Funziona offline? | **No, non del tutto.** Il Creator ora è un plugin dentro l'editor e la sessione è locale, ma servono **account Epic, login e il "MetaHuman Core Data"** (scaricato dal Launcher). Senza il Core Data la modifica della pelle è disabilitata. **Autorig e texture si fanno sui server Epic.** Ci sono segnalazioni di timeout da fuori USA in 5.6-5.8. Brendon dovrebbe fare lui il login (noi non possiamo). |
| Licenza in un gioco | Dalla 5.6 vale la **EULA di Unreal Engine**. Gratis sotto 1 M$ di ricavi; ora si può usare anche fuori da UE. Per noi va bene. |
| Costo su GTX 1660 Ti | Alto. Testa: LOD0 da 24.000 vertici, 713 ossa e 669 blendshape; LOD3 da 2.500 vertici e 283 ossa; LOD5 da 560 vertici e 70 ossa. Corpo: LOD0 da 30.500 vertici, LOD3 da 1.507. Le grooms a ciocche (strand) sono da evitare: solo cards a LOD2+. Secondo una prova sul forum, con 50 MetaHuman la skin cache resta a ~140 MB anche da lontano e scende a ~31 MB forzando il LOD3. Il "Control Rig" e il post-process del viso costano CPU per ogni personaggio. |
| Folla con LOD3-5 | Si può fare: Epic ha un **MetaHuman Crowd** (con Mass), con un tetto di personaggi per ogni LOD. Ma 40 MetaHuman, anche a LOD3, restano più pesanti di 40 corpi MPFB da 5-15k triangoli, e il lavoro su Mass sarebbe un sistema nuovo da imparare. |
| Controlli corpo e viso | Corpo parametrico (altezza, peso, muscoli, proporzioni) dalla 5.6. Viso: miscela di preset, scolpitura per regioni, "Conform" da mesh. Ottimo, ma si lavora a mano nell'editor, non con un batch notturno (c'è un'API Python del Creator, che però passa sempre dai servizi Epic). |
| Dimensioni | Ogni MetaHuman pesa **centinaia di MB** di asset (texture 4-8K, LOD, grooms), anche se le parti comuni sono condivise. Per un PC con 16 GB e il disco D: è un costo serio. |
| Teste scambiabili e morph a runtime | Il viso usa i **RigLogic/DNA** (ossa + blendshape guidati da curve). Cambiare la forma dell'identità a runtime non è previsto: ogni identità è un asset a sé. Si può scambiare la testa intera tra corpi compatibili, ma non comporre "naso A + bocca B" dal vivo. |

**Verdetto:** MetaHuman **non adesso e non per la folla**. È da riprendere, con la GPU nuova, per 5-10 personaggi principali da vedere da vicino nei dialoghi. MPFB ora, per tutti.

---

## 3. "Pezzi del viso componibili": perché no mesh separate, e come fare bene

### Perché naso e bocca separati non funzionano
- **Cuciture:** il bordo del naso dovrebbe combaciare vertice per vertice con il buco nella faccia. Basta un naso più largo e il bordo non coincide più. Anche quando coincide, le **normali** ai due lati del bordo sono calcolate separatamente e si vede una riga di luce.
- **Pelle discontinua:** texture, UV, pori, subsurface e ombre si interrompono sul bordo, e il tono della pelle cambia di poco ma in modo visibile.
- **Skinning e animazione:** quando la bocca parla o la testa ruota, i due pezzi si deformano con pesi diversi e si aprono fessure.
- **Proporzioni:** un naso "da gigante" su una faccia piccola esce dalle proporzioni umane. Con i morph possiamo invece **limitare le combinazioni** entro intervalli umani.
- **Costo:** ogni pezzo è un componente in più (draw call, aggiornamento delle ossa). 40 NPC × 5 pezzi = 200 componenti in più.

### La tecnica corretta: una testa base con morph target
Una sola mesh di testa (anzi un solo corpo intero, vedi §4) con **shape key** in Blender, che in UE diventano **morph target**. Ogni morph è un "elemento unico" nel senso che chiede Brendon: "naso aquilino", "naso a patata", "labbra sottili", "mento sfuggente". Si **sommano** sulla stessa pelle continua: niente cuciture, texture unica e proporzioni garantite dalla mesh MakeHuman.

**A runtime, per istanza:** `USkeletalMeshComponent::SetMorphTarget(FName, float Weight)` (ereditato da `USkinnedMeshComponent`). Ogni componente ha i suoi pesi, quindi 40 NPC con la stessa mesh possono avere 40 facce diverse.

### Elenco proposto (circa 48 morph)
Ognuno è bipolare (due shape key, `_neg` e `_pos`) o unipolare:

- **Naso (9):** lunghezza, larghezza delle narici, larghezza del ponte, sporgenza, gobba (aquilino), punta su/giù, punta grossa (a patata), naso storto (rotto: per i soldati), naso schiacciato.
- **Bocca (7):** larghezza, labbro superiore spesso, labbro inferiore spesso, sporgenza, angoli giù (bocca triste o severa), arco di cupido, filtro lungo.
- **Mascella e mento (6):** larghezza della mascella, angolo mandibolare, sporgenza del mento, altezza del mento, mento appuntito o quadrato, fossetta.
- **Zigomi e guance (4):** altezza degli zigomi, sporgenza degli zigomi, guance scavate, guance piene.
- **Occhi (7):** dimensione, distanza, altezza, inclinazione, palpebra pesante, occhi infossati, plica epicantica.
- **Fronte e sopracciglia (4):** arcata sporgente, fronte inclinata, fronte alta, tempie scavate.
- **Orecchie (4):** dimensione, a sventola, lobo grande, punta (fantasy, per razze a parte).
- **Cranio e collo (3):** cranio lungo o largo, collo grosso, doppio mento.
- **Età e peso del viso (4):** età (rughe di forma, pelle che cede), grasso del viso, magrezza (fame), asimmetria leggera (rende tutto più vero).

### Come produrli da MPFB2 in un FBX solo
1. Script Blender (in background): crea un umano **medio** (genere 0,5, età 30, peso 0,5) con lo scheletro Game engine e il proxy scelto.
2. Per ogni morph della lista: azzera tutto, imposta il target MakeHuman corrispondente a +1 (e poi a -1), **cattura la forma risultante come shape key** sulla mesh base (`shape_key_add(from_mix=True)` dopo aver applicato il target, o calcolando la differenza dei vertici), poi rimetti a zero. In MPFB i target sono già shape key, quindi basta copiarle con nomi nostri (`N_Gobba`, `B_LabbroSup`…).
3. **Genere ed età vanno trattati a parte.** Sono "macro" che cambiano tutto il corpo e interagiscono con gli altri target (in MakeHuman un naso "maschio-vecchio" è diverso da uno "femmina-giovane"). Soluzione pulita: **2-4 mesh base** (uomo, donna, eventualmente vecchio e vecchia), ognuna con i suoi ~48 morph. Il peso del corpo e l'età fine diventano anch'essi morph.
4. Gli **abiti** (`.mhclo`) e i capelli ricevono gli stessi morph trasferiti (MPFB lo fa; in alternativa il modificatore *Surface Deform* o *Data Transfer* prima dell'esportazione), così il colletto segue il collo grosso.
5. Esporta un FBX per mesh base con tutte le shape key. In UE: import con *Import Morph Targets*, sullo scheletro condiviso.

### Pilotarli in C++ con un seme
Schema (da mettere per esempio in `GolaBorgo.cpp`/`GolaCity.cpp` dove nascono i cittadini):

```cpp
/* Volto deterministico: lo stesso cittadino ha sempre la stessa faccia */
void GolaVoltoDaSeme(USkeletalMeshComponent* Corpo, int32 Seme, int32 Etnia /*0..2*/)
{
    FRandomStream Vr(Seme);
    static const TCHAR* VtMorph[] = { TEXT("N_Lunghezza"), TEXT("N_Larghezza"), TEXT("N_Gobba"), /* ... */ };
    for (const TCHAR* VtNome : VtMorph)
    {
        /* distribuzione a campana: quasi tutti nella media, pochi estremi */
        const float VtPeso = FMath::Clamp((Vr.FRand() + Vr.FRand() + Vr.FRand() - 1.5f) * 0.9f, -1.f, 1.f);
        Corpo->SetMorphTarget(FName(VtNome), VtPeso);
    }
    /* regole di coerenza: naso rotto solo per soldati/minatori, orecchie a punta mai per gli umani, ecc. */
}
```

- I morph bipolari si risolvono così: se il peso è negativo, si imposta `X_neg` a −peso e `X_pos` a 0.
- **Distribuzione a campana**, non uniforme: con valori uniformi metà della folla sembra deforme.
- Per somiglianze di famiglia (la Gilda, i fratelli, gli abitanti di un quartiere): seme di famiglia + piccola variazione individuale.
- Il seme si salva con l'NPC: chi torna in città ritrova le stesse facce.

### Costo dei morph per la folla e rimedi
- In UE 5 i morph sono calcolati sulla **GPU** (compute shader) **a ogni frame** per ogni componente con pesi diversi da zero. Il costo cresce con il numero di vertici e il numero di morph attivi. Su una testa da ~5-8k vertici con 20-30 morph attivi il costo è piccolo per 5-10 NPC, ma su 40 si sente (e consuma memoria di skin cache). Inoltre un componente con morph attivi non può condividere il calcolo con gli altri.
- **Rimedi:**
  1. **Morph dal vivo solo vicino** (< 12-15 m e massimo 8-10 NPC). Più lontano, il LOD1/LOD2 **senza morph**: in UE i morph si possono escludere per LOD (impostazione del LOD nella mesh). Il cambio non si nota da 15 m, perché le differenze di naso non si vedono.
  2. **Varianti cotte:** di notte lo script Blender produce 12-20 **teste già deformate** (nessun morph attivo) da usare per la folla lontana e per le comparse. Così ci sono tante facce a costo zero.
  3. **Non aggiornare i morph se l'NPC non si vede** (`VisibilityBasedAnimTickOption = OnlyTickPoseWhenRendered`, già comune) e animazione a frequenza ridotta da lontano (*Update Rate Optimizations*).
  4. Non mettere mai morph sulle mesh dei vestiti per la folla lontana: solo sul corpo.

---

## 4. Corpo + testa in UE: come si attaccano

### Leader Pose (ex Master Pose): semplice, va bene subito
- Un `USkeletalMeshComponent` "Corpo" fa l'animazione. Testa, capelli, vestiti e (in futuro) armature sono componenti figli con `SetLeaderPoseComponent(Corpo)`: copiano le ossa e non hanno un AnimInstance proprio, quindi il costo di animazione è uno solo.
- Costo: ogni componente è comunque **una mesh skinned in più** (draw call, skinning sulla GPU, ombre). 40 NPC × 4 pezzi = 160 componenti skinned: al limite per la 1660 Ti, soprattutto con le ombre dinamiche.
- **Morph e Leader Pose:** i follower ricevono le curve e i morph del leader **per nome**. È più sicuro impostare il morph sul componente corpo (o mettere i morph del viso direttamente nella mesh unica corpo+testa). Va provato in UE 5.8 con un caso semplice prima di costruirci sopra.
- È la scelta giusta per la **fase 1** e per gli NPC importanti (personaggi di negozio, dialoghi).

### Skeletal Mesh Merge a runtime: per la folla
- `USkeletalMergingLibrary::MergeMeshes(FSkeletalMeshMergeParams)` (modulo `SkeletalMerging`, plugin incluso nell'engine) unisce corpo, testa, vestiti e capelli **in una sola USkeletalMesh** con lo stesso scheletro: un componente, meno draw call (i materiali restano sezioni separate, quindi conviene un **atlante** pelle+vestiti).
- Si fa al caricamento della città o del piano, una volta per **combinazione**, non per NPC. Con 40 cittadini bastano 10-15 combinazioni unite e riusate (varietà = mesh unita × seme dei morph × colore dei vestiti dal materiale dinamico).
- **Limiti:** i morph target nella fusione vanno controllati (la libreria li unisce se i nomi coincidono e se `bNeedsCpuAccess`/le opzioni lo permettono: da verificare in 5.8). La fusione costa memoria (una mesh nuova per combinazione) e un picco di CPU al caricamento. Un'alternativa più leggera: **cuocere offline in Blender** le combinazioni da folla, per cui il merge a runtime non serve.

### Mutable (Customizable Object)
- In **UE 5.8 è Production-Ready** (annuncio Epic di ottobre 2026; nella 5.5 era Beta e nella 5.6 aveva crash in compilazione). Fa tutto quello che serve (pezzi, morph, texture e maschere unite in un'unica mesh e un'unica texture per istanza, streaming), con un grafo di nodi molto ricco.
- **Contro per noi:** il grafo si costruisce nell'editor (difficile da generare da script), la **compilazione degli oggetti è pesante** (RAM, con 16 GB è un rischio), ci sono da imparare un sistema nuovo e un formato dati suo. Il guadagno vero arriva con molte parti intercambiabili (armature a 7 posti visibili, vestiti a strati).
- **Raccomandazione:** non ora. Da rivalutare quando faremo "armatura indossata visibile" (lavoro aperto), che è esattamente il caso d'uso di Mutable.

### Raccomandazione per 40 corpi in scena
| Distanza | Cosa si usa | Costo |
|---|---|---|
| 0-12 m (max ~8 NPC) | Corpo + testa con morph dal vivo, vestiti e capelli in Leader Pose, LOD0 ~15k triangoli | medio |
| 12-35 m | Mesh **unica** (cotta o unita a runtime), LOD1 ~5k triangoli, **niente morph**, animazione a frequenza ridotta | basso |
| > 35 m | LOD2 ~1,5k triangoli, ombre spente, tick dell'animazione molto ridotto | minimo |

Il passaggio tra "vicino con morph" e "lontano cotto" si fa per LOD (morph disattivati da LOD1 in su) senza cambiare componente, se la mesh è unica corpo+testa. Questa è la soluzione più semplice e la consiglio: **corpo e testa nella stessa mesh** per la folla, testa separata solo per i personaggi principali.

---

## 5. Asset gratuiti a supporto

*Solo gratuiti, licenza da controllare uno per uno; niente account a nostro nome.*

- **Vestiti medievali:**
  - Asset pack MakeHuman della comunità: camicie, tuniche, pantaloni, stivali, mantelli semplici (CC0 o CC-BY). Pochi, ma **si adattano ai corpi da soli**.
  - **Quaternius** (CC0): "Medieval Village", "Modular Characters"/"Universal Base Characters" con vestiti separabili. Lo stile è low-poly cartoon, quindi da usare solo come forma provvisoria.
  - **Fab gratuiti** (abbiamo già 26 asset, vedi `Docs/ASSET_FAB.md`): cercare "medieval peasant", "tunic", "cloak" con prezzo 0 €. Licenza Fab standard: ok in UE.
  - Fatti da noi in Blender con *Cloth* + `mhclo`: tunica, grembiule, cappuccio, mantello sono forme semplici. Le texture di tessuto (lino, lana, cuoio) vengono da **Poly Haven** e **ambientCG** (CC0).
- **Capelli a cards:** MPFB/MakeHuman (CC0, semplici); generatore di hair cards in Blender con *Hair Curves → mesh* (gratis, si fa da script); texture di ciocche CC0 su ambientCG/OpenGameArt (da controllare). Niente grooms a ciocche (troppo per la 1660 Ti).
- **Pelle:**
  - Pelli MakeHuman (CC0/CC-BY, 1-2K).
  - **Texture di dettaglio dei pori**: tiling CC0 da ambientCG/Poly Haven ("skin" non sempre c'è; in alternativa si genera una normal di micro-pori da rumore in Blender).
  - Le scansioni 3D gratuite di **Three D Scans** (volti e busti, licenza libera per uso commerciale secondo il sito, da ricontrollare) possono servire come **riferimento** di proporzioni e per cuocere l'albedo sulla nostra UV. Lavoro avanzato, rimandabile.
  - I Megascans gratis su Fab (vedi `DA_FARE_ALLA_RIPARTENZA.md`) non hanno volti, ma hanno tessuti e cuoio.
- **Occhi:** occhi MakeHuman (CC0, iride in vari colori). Per il realismo: shader in UE con cornea rifrattiva finta (parallasse dell'iride) e strato umido. Si scrive da noi, niente asset.
- **Animazioni Mixamo:** gratis, ma **serve un account Adobe** che deve aprire Brendon (noi non facciamo login). Licenza: uso in giochi consentito, ma non si possono ridistribuire i file grezzi. Il FBX va caricato con lo scheletro "Mixamo" di MPFB, oppure si scaricano le animazioni sul personaggio standard e si fa il retarget in UE con l'IK Retargeter (catene Mixamo → Game engine). Alternative senza account: **Quaternius Universal Animation Library** (CC0), le animazioni del manichino UE5 (*Game Animation Sample*, gratis, solo in UE) e i dati motion capture **CMU** (gratuiti; MPFB ha lo scheletro CMU MB fatto apposta).

---

## Pipeline consigliata

| # | Passo | Chi / quando | Tempo stimato |
|---|---|---|---|
| 1 | Installare l'estensione MPFB2 in Blender su D: (scaricata da extensions.blender.org, gratis). Più gli asset "System assets" e 2-3 pack di pelli CC0. **Serve l'ok di Brendon** per lo scarico. | Claude, PC libero | 30 min |
| 2 | Leggere gli script di esempio di MPFB e scrivere `Tools/Blender/mpfb_batch.py` (umano medio, scheletro Game engine, proxy, export FBX). Prova con 1 personaggio. | Claude | 2-3 h |
| 3 | Script `mpfb_morph_testa.py`: 2 mesh base (uomo, donna) con ~48 shape key nominate come in §3 e i vestiti base trasferiti. FBX. | Claude, **di notte senza sorveglianza** | 3-4 h di scrittura + 20 min di esecuzione |
| 4 | Import in UE con morph (script Python `gola_npc_import.py` nel commandlet, come `gola_nemici_import.py`), scheletro condiviso, LOD1/LOD2 con morph esclusi (`gola_lod.py`). | Claude, di notte | 2 h + esecuzione |
| 5 | IK Retargeter: Cittadino/Quaternius → nuovo scheletro; retarget di Idle, Walk, Run, Attack e Sit in blocco. | Claude (asset da script Python dell'editor) | 2-3 h |
| 6 | C++: `GolaVoltoDaSeme` + seme salvato nell'NPC + regole di coerenza (mestiere, quartiere, famiglia), materiale dinamico per pelle, capelli e vestiti. Prova di collaudo "facce diverse" (numero di firme dei pesi distinte su 40 cittadini). | Claude | 3-4 h + compilazione |
| 7 | Varianti cotte per la folla lontana (12-20 teste e combinazioni corpo-vestiti), sistema a distanza (tabella §4). | Claude, batch di notte | 3 h |
| 8 | Foto di prova di 40 cittadini (con `-foto`), Brendon le guarda e dà la review: "troppo simili", "troppo deformi", proporzioni. | Brendon | 15 min |
| 9 | (Più avanti, estetica) Pelle realistica in `M_GolaSkin` (pori, SSS, roughness), occhi, capelli a cards migliori. | Dopo il gameplay, come da priorità | 1-2 giorni |
| 10 | (Con la GPU nuova) MetaHuman per 5-10 personaggi principali. Mutable per le armature visibili. | Futuro | — |

**Si può fare di notte senza sorveglianza:** i passi 3, 4 e 7 (Blender `-b` e commandlet UE), più compilazione e collaudo con `giro_claude.ps1`. Vanno fatti in sequenza, mai Blender e UE insieme, per la RAM.
**Totale stimato:** 2-3 giorni di lavoro di Claude per avere la folla con facce componibili (passi 1-8), senza contare l'estetica della pelle.

---

## Rischi

- **API di MPFB che cambia tra versioni:** gli esempi online sono di versioni diverse. Mitigazione: fissare la versione installata e leggere il codice sorgente (`services/humanservice.py`, `targetservice.py`).
- **Licenze miste negli asset pack** (CC-BY o peggio): rischio di dimenticare un credito. Mitigazione: `CREDITI_ASSET.txt` compilato dallo script stesso, che legge i metadati dei pacchetti.
- **Look "MakeHuman" riconoscibile** (faccia liscia e generica) finché la pelle non è curata. Mitigazione: l'asimmetria, l'età, le guance scavate e le texture di dettaglio fanno molto. L'estetica vera è comunque rimandata per scelta di Brendon.
- **Facce mostruose** da combinazioni estreme. Mitigazione: distribuzione a campana, limiti per morph, regole di coerenza e collaudo con foto.
- **Morph + Leader Pose + Merge in UE 5.8**: comportamento da verificare (propagazione dei morph ai follower, morph conservati nella fusione). Mitigazione: mesh unica corpo+testa per la folla (evita entrambi i problemi), prova minima prima di costruire.
- **RAM a 16 GB:** Blender in batch con molti personaggi, import FBX grandi e compilazione C++ non vanno fatti insieme. Mitigazione: un processo alla volta, salvataggio e pulizia a ogni personaggio nello script.
- **Prestazioni con 40 NPC:** skinning, ombre e draw call. Mitigazione: tabella a distanze, ombre solo ai vicini, *Update Rate Optimizations*, mesh uniche per la folla.
- **Retarget delle animazioni attuali** (fatte per scheletri diversi): piedi che scivolano e mani storte. Mitigazione: IK Retargeter con catene ben definite. Nel caso peggiore si rifanno Idle e Walk partendo dalle librerie CC0 (Quaternius UAL).
- **MetaHuman:** rete e login necessari, errori dei server Epic e peso. Per questo è escluso dal piano attuale.

---

## Fonti
- MakeHuman, licenze e FAQ: https://static.makehumancommunity.org/about/license.html — https://static.makehumancommunity.org/oldsite/faq/what_changed_regarding_the_license_in_2020.html — https://static.makehumancommunity.org/assets/assetpacks/faq.html
- MPFB: https://extensions.blender.org/add-ons/mpfb/ — https://github.com/makehumancommunity/mpfb2 — https://static.makehumancommunity.org/mpfb/docs/randomization/batch.html — https://static.makehumancommunity.org/mpfb/releases/release_2016.html — https://www.cgchannel.com/2025/03/check-out-open-source-blender-character-generation-plugin-mpfb-2
- MetaHuman: https://www.metahuman.com/en-US/license — https://dev.epicgames.com/documentation/en-us/metahuman/creating-a-character — https://dev.epicgames.com/documentation/metahuman/platform-support-and-lod-specifications-for-metahumans — https://dev.epicgames.com/documentation/metahuman/create-metahuman-crowds-in-unreal-engine — https://www.cgchannel.com/2025/06/you-can-now-sell-metahumans-or-use-them-in-unity-or-godot/ — https://forums.unrealengine.com/t/metahuman-skin-cache-retains-lod0-entries-for-every-npc-regardless-of-camera-distance/2728166 — https://forums.unrealengine.com/t/metahuman-creator-in-editor-plugin-autorig-texture-download-fail-with-a-300s-http-timeout-server-error-from-non-us-regions-5-6-5-7-5-8-regression-from-5-5/2740392
- Mutable: https://www.unrealengine.com/news/mutable-sample-for-runtime-character-customization-now-updated-for-ue-5-8 — https://dev.epicgames.com/documentation/unreal-engine/mutable-faq-in-unreal-engine
