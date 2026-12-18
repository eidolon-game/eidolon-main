# Effetti di combattimento e magie (GolaVfx)

Modulo nuovo: `Source\LaGola\GolaVfx.h` / `GolaVfx.cpp`. **Non ancora agganciato al gioco e non ancora compilato**: questo documento dice dove chiamarlo.
Usa solo asset già nel progetto più effetti fatti dal codice. Pensato per la GTX 1660 Ti e, quando arriverà la GPU nuova,
si rifà solo la parte "asset" (le funzioni e i punti d'aggancio restano uguali: basta cambiare la tabella degli elementi).

## Cosa contiene

| Funzione | Cosa fa |
|---|---|
| `GolaVfx_Colpo(World, Pos, Dir, Elem, Danno, bCritico)` | sfera dell'elemento che si apre (il Vuoto implode), lampo di luce 0,12 s, 2–4 schegge, particelle dell'elemento; col critico anello di taglio + scossa + hit-stop globale |
| `GolaVfx_Parata(World, Pos, VersoAttaccante, bPerfetta)` | anello verticale verso il nemico, scintille (P_WeldSparks), lampo bianco/oro, scossa; perfetta = più grande + hit-stop |
| `GolaVfx_Morte(World, Pos, Elem, Scala, bGrande)` | onda bassa a terra + polvere (P_DustFlow_Mobile) + firma dell'elemento; padroni: brace che resta 2,5 s (P_Pit_Fire), onda grande, scossa larga |
| `GolaVfx_MagiaLancio(World, Pos, Dir, Elem, bForte)` | bagliore nella mano + lampo; magia forte: cerchio runico che gira ai piedi |
| `GolaVfx_MagiaImpatto(World, Pos, Elem, Raggio)` | forma dell'elemento (colonna, spuntoni, fulmine, onda, bocca del Vuoto, anello sacro) + nucleo + schegge + particelle |
| `GolaVfx_Aura(Actor, Elem)` → `AGolaVfxBurst*` | aura in loop ai piedi (particelle + luce che respira); spegnere con `GolaVfx_AuraSpegni` |
| `GolaVfx_Sangue(World, Pos, Dir, Quantità)` | gocce rosso scuro (M_VFX_Fendente_Sangue) che volano e cadono; custom depth 1 → a colori anche nella Soglia grigia |
| `GolaVfx_Scossa(World, Pos, Forza, Raggio)` | scossa della camera attenuata con la distanza (usa `AGolaCharacter::Kick` che esiste già) |
| `GolaVfx_HitStop(World, Dur, Dil)` | rallenta il mondo a 0,05 per 0,06 s **reali** (FTSTicker; un timer del mondo, rallentato, durerebbe 20 volte tanto). Non si sovrappone a rallentatori già in corso (parata, schivata perfetta, Attimo Eterno) |
| `GolaVfx_Lancia(World, Pos, FGolaVfxDesc)` | effetto generico descritto a mano (per padroni, trappole, ecc.) |
| `GolaVfx_Colore(Elem)` | colore dell'elemento (utile anche per l'HUD) |

`AGolaVfxBurst` è l'attore riciclato: una forma (mesh SM_VFX_* o forma base), 4 schegge (cubo base), una luce puntiforme senza ombre,
un componente di particelle. Ticca solo mentre è acceso, poi torna nel pool.

### Niagara senza toccare il Build.cs
Le particelle Niagara (TorchFire) si creano **per riflessione**: classe `/Script/Niagara.NiagaraComponent`, poi `SetAsset` e `SetAutoDestroy`
chiamati con `ProcessEvent`; il resto passa da `UFXSystemComponent` (nel modulo Engine). Quindi **non serve** aggiungere `"Niagara"` a `LaGola.Build.cs`.
TODO facoltativo: se un giorno si vogliono parametri utente Niagara tipizzati, aggiungere `"Niagara"` a `PublicDependencyModuleNames`
e usare `UNiagaraFunctionLibrary::SpawnSystemAttached` (cambia un `.cs` → ricompila tutto il modulo).

### Console
- `gola.Vfx 0` spegne tutti gli effetti GolaVfx (per misurare quanto costano).
- `gola.VfxLuci 0` spegne solo i lampi di luce.

## Budget (GTX 1660 Ti)
- Max **40 effetti vivi** (pool; se pieno si ricicla quello più vicino alla fine). Le aure non vengono mai rubate.
- Max **6 lampi di luce** insieme, sempre **senza ombre**, raggio **≤ 400**, durata 0,1–0,3 s (le aure: luce fissa debole).
- Max **4 schegge** per effetto; con "Effetti" a qualità bassa (scalability 0) metà schegge, niente particelle nelle aure e niente firma d'elemento sulle morti.
- Niente effetti oltre **50 m** dalla camera.
- Le particelle si fermano a tempo (anche le torce in loop) e si distruggono da sole; rete di sicurezza: distrutte comunque 3 s dopo.
- Le particelle Cascade scelte sono le versioni `_Mobile`/`Unlit` dove esistono (meno overdraw).
- Asset caricati una volta sola con `AddToRoot` (come il resto del progetto, contro i crash del GC).

## Aspetto per elemento

Materiali: gli stessi abbinamenti della scia dell'arma (`GolaCharacter.cpp:482`): l'Acqua usa il ghiaccio, l'Erba il verde della cura.
I materiali M_VFX_* non hanno parametri: il colore viene dal materiale scelto e dal colore della luce.

| Elemento | Colore luce | Materiale | Colpo | Lancio | Impatto | Aura |
|---|---|---|---|---|---|---|
| Fuoco | arancio (1, 0,45, 0,12) | M_VFX_Fuoco | sfera + fiammata breve P_Torch_Fire | bagliore + P_Torch_Fire | SM_VFX_Colonna_Fuoco a terra + P_Pit_Fire | NS_TorchFire_Standard ai piedi |
| Gelo | azzurro (0,5, 0,8, 1) | M_VFX_Ghiaccio | sfera + 4 schegge grosse + nebbia P_Mist_Unlit_Still2 | bagliore + nebbia | SM_VFX_Spuntoni_Ghiaccio + NS_TorchFire_Ice | NS_TorchFire_Ice |
| Tuono | blu elettrico (0,65, 0,75, 1), **luce che sfarfalla** | M_VFX_Fulmine | sfera + scintille P_WeldSparks | bagliore sfarfallante | SM_VFX_Fulmine (0,22 s) + scintille | scintille + luce sfarfallante |
| Vento | verde pallido (0,8, 1, 0,9) | M_VFX_Scia | sfera + polvere P_DustFlow_Mobile | bagliore + polvere | SM_VFX_Onda_Urto che gira (360°/s) + polvere | polvere ai piedi |
| Sacro | oro (1, 0,88, 0,55) | M_VFX_Cura | sfera + lampo caldo (niente particelle) | bagliore dorato | colonna di luce (Colonna_Fuoco col materiale Cura) + SM_VFX_Anello_Cura a terra | anello sacro che gira e pulsa + luce calda |
| Vuoto | viola cupo (0,45, 0,12, 0,7), luce debole | M_VFX_Vuoto | sfera che **implode** + vapore P_Steam_Jet_Emissive_Subtle | bagliore + vapore | SM_VFX_Bocca_Vuoto + nucleo che implode + NS_TorchFire_Magic | NS_TorchFire_Magic, luce debolissima |
| Acqua | blu (0,25, 0,55, 1) | M_VFX_Ghiaccio | sfera + spruzzo P_WaterSplash_Foam_Light_Mobile | bagliore + spruzzo | onda + P_WaterSplash_Foam | gocce P_WaterDrips_Anim |
| Erba | verde (0,45, 0,95, 0,35) | M_VFX_Cura | sfera + schegge verdi | bagliore + NS_TorchFire_Wild | SM_VFX_Anello_Cura + NS_TorchFire_Wild | NS_TorchFire_Wild |
| Fisico (-1) | bianco caldo | M_VFX_Fuoco (scintille) | sfera + schegge-scintille; col critico P_WeldSparks | – | – | – |

Da verificare a occhio alla prima prova (non ho potuto aprire gli asset): colore reale di NS_TorchFire_Magic (dovrebbe essere viola/arcano) e
NS_TorchFire_Wild (verde/selvaggio?), scala di P_Pit_Fire e P_WaterSplash_Foam, orientamento di SM_VFX_Fulmine e SM_VFX_Bocca_Vuoto.
Se qualcosa è fuori scala si corregge solo la tabella `GolaVfx_Elem` in `GolaVfx.cpp`.

## Punti d'aggancio (righe del codice al 12 nov: altri lavori in corso possono spostarle di qualche riga, cercare il testo citato)

Prima di tutto aggiungere `#include "GolaVfx.h"` in cima a: `GolaCharacter.cpp`, `GolaModi.cpp`, `GolaProjectile.cpp`, `GolaFoe.cpp`.
Solo `.cpp`: nessun `.h` esistente cambia, quindi non si ricompila tutto.

### 1. Colpo a segno, sangue e morte — `GolaCharacter.cpp:599` (in `DealDamage`, "feedback del colpo")
Sostituire la riga 599 (lo `SpawnVFX(TEXT("Sfera"), ...)`, che `GolaVfx_Colpo` rimpiazza) con:
```cpp
	{ const FVector VxDir = (F->GetActorLocation() - GetActorLocation()).GetSafeNormal2D();
	  const FVector VxPos = F->GetActorLocation() + FVector(0, 0, 40.f * F->GetActorScale3D().Z) - VxDir * F->GetSimpleCollisionRadius() * 0.6f;
	  GolaVfx_Colpo(GetWorld(), VxPos, VxDir, ElemC, Dmg * (bPerfect ? 1.5f : 1.f), bPopCrit);
	  if (F->Def.Fam != EGolaFam::Spirito && F->Def.Fam != EGolaFam::NonMorto && !F->Def.Name.Contains(TEXT("Statua")) && !F->Def.Name.Contains(TEXT("Golem")))
		GolaVfx_Sangue(GetWorld(), VxPos, VxDir, FMath::Clamp(Dmg / FMath::Max(1.f, F->MaxHP) * 3.f, 0.2f, 1.f));
	  if (F->bDead) GolaVfx_Morte(GetWorld(), F->GetActorLocation(), ElemC, F->GetActorScale3D().Z, F->bBoss || F->bMini); }
```
Note: `bPopCrit` va letto **qui**, prima della riga 604 (`Pops.Add`) che lo azzera; `ElemC` è la variabile locale dell'elemento del colpo (vale anche per la magia).
L'hit-stop per mostro (riga 603, `CustomTimeDilation`) resta: quello globale di `GolaVfx_Colpo` scatta solo sui critici.

### 2. Lancio e impatto della magia — `GolaModi.cpp:82` e `:92-93` (in `LanciaMagia`)
Dopo la riga 82 (`PlayerAnim(... "Cast" ...)`):
```cpp
	GolaVfx_MagiaLancio(GetWorld(), GetActorLocation() + GetActorForwardVector() * 50.f + FVector(0, 0, 40), GetActorForwardVector(), ElemMagia, bForte);
```
Sostituire le righe 92-93 (lo `SpawnVFX(TEXT("Sfera"), ...)`) con:
```cpp
	{ const FVector VxTo = Bers.Num() && !bForte ? Bers[0]->GetActorLocation() : GetActorLocation() + GetActorForwardVector() * 600.f;
	  GolaVfx_MagiaImpatto(GetWorld(), bForte ? GetActorLocation() : VxTo, ElemMagia, bForte ? 420.f : 160.f); }
```
(Il Cataclisma del bastone in `MossaSpeciale`, riga 114, chiama `LanciaMagia(true)` due volte: ha già gli effetti.)

### 3. Parata con la spada — `GolaCharacter.cpp:705` (in `ReceiveHit`)
All'inizio del blocco `if (TryParry(From, Atk, FromLoc, bPerfect)) {` inserire come prima istruzione:
```cpp
GolaVfx_Parata(GetWorld(), GetActorLocation() + (FromLoc - GetActorLocation()).GetSafeNormal2D() * 50.f + FVector(0, 0, 30), FromLoc - GetActorLocation(), bPerfect);
```
Con la parata perfetta segue `Riposte` che imposta già il suo rallentatore 0,25: l'hit-stop di GolaVfx non lo tocca (controlla la dilatazione prima di rimettere 1).

### 4. Blocco con lo scudo — `GolaCharacter.cpp:713` (in `ReceiveHit`, ramo Scudiero)
Dopo `Stamina -= Cost; HP -= Atk.Damage * 0.15f;`:
```cpp
GolaVfx_Parata(GetWorld(), GetActorLocation() + ToFoe * 45.f + FVector(0, 0, 20), ToFoe, Since <= PG);
```
(`ToFoe`, `Since`, `PG` esistono già lì: righe 707, 710, 711.)

### 5. Giocatore ferito — `GolaCharacter.cpp:755` (in `ReceiveHit`, `HP -= Dmg; ...`)
In fondo alla riga 755:
```cpp
if (Dmg > 0.f) GolaVfx_Sangue(GetWorld(), GetActorLocation() + FVector(0, 0, 40), GetActorLocation() - FromLoc, FMath::Clamp(Dmg / FMath::Max(1.f, MaxHP) * 4.f, 0.2f, 1.f));
```

### 6. Proiettili — `GolaProjectile.cpp:24` e `:37`
Riga 24, proiettile che sbatte sul muro: prima di `Destroy();`
```cpp
GolaVfx_Colpo(GetWorld(), H.ImpactPoint, Vel.GetSafeNormal(), -1, 4.f, false);
```
Riga 37, proiettile rimandato che colpisce il mostro: prima di `F->Hurt(...)`
```cpp
GolaVfx_Colpo(GetWorld(), GetActorLocation(), Vel.GetSafeNormal(), -1, Atk.Damage, true);
```

### 7. Morti tra mostri (liti, élite che mangiano) — `GolaFoe.cpp:525` (in `HurtBy`)
Dentro `if (HP <= 0) { bDead = true; ...` aggiungere:
```cpp
GolaVfx_Morte(GetWorld(), GetActorLocation(), -1, GetActorScale3D().Z, bBoss || bMini);
```

### 8. Aura delle modalità Patto / Tradimento — `GolaModi.cpp:163` e `:173`
Senza toccare `GolaCharacter.h` (che farebbe ricompilare tutto): una variabile di file in `GolaModi.cpp`, sotto gli `#include`:
```cpp
static TWeakObjectPtr<AGolaVfxBurst> GolaModi_AuraVfx;   // aura dell'elemento durante Patto/Tradimento
```
Riga 163, dentro le graffe dell'`if (M == MPatto || M == MTradimento) { ... }`, dopo il calcolo di `ModoVuln`:
```cpp
GolaModi_AuraVfx = GolaVfx_Aura(this, E);
```
Riga 173 (`FineModalita`), dopo `ModoAtt = -1;`:
```cpp
GolaVfx_AuraSpegni(GolaModi_AuraVfx.Get()); GolaModi_AuraVfx.Reset();
```
Tenere sempre il ritorno di `GolaVfx_Aura` in un `TWeakObjectPtr` (al cambio di piano l'attore sparisce). La stessa coppia va bene per
l'arma incantata (olio, gemme) o per i padroni nella fase 3 (`BossMetaBarra`).

### 9. Facoltativi
- Schivata perfetta (`GolaCharacter.cpp:700`): già c'è l'Onda_Urto; si può aggiungere `GolaVfx_Lancia` con un lampo bianco.
- Mossa speciale "Spaccaterra" (`GolaModi.cpp:115`): `GolaVfx_MagiaImpatto(GetWorld(), GetActorLocation(), -1, 480.f);` per polvere e onda.
- Stati sui nemici (`GolaCharacter.cpp:589-596`): sostituire gli `SpawnVFX` di brucia/congela/stordisce con `GolaVfx_MagiaImpatto(..., ElemC, 120.f)`.

## Dopo l'aggancio: prova
1. Compilare (Build.bat con `-NoUBA`): il file nuovo ha un `UCLASS` → UHT rigenera, ma nessun header esistente cambia.
2. Collaudo + foto: guardare le foto di combattimento; con `gola.Vfx 0` / `1` confrontare gli FPS (`stat unit`).
3. Se qualche particella non si vede: nel log cercare il percorso (gli asset mancanti vengono saltati in silenzio, senza crash).

## Pacchetti gratuiti da prendere più avanti su Fab (SUGGERIMENTI, serve il clic di Brendon nel launcher)
Non verificati oggi: controllare che siano ancora gratuiti prima di aggiungerli (regola: solo 0 €).
- **Infinity Blade: Effects** (Epic, gratuito da anni): centinaia di effetti Cascade fantasy (fuoco, ghiaccio, fulmini, sangue, impatti) — il più adatto. Ricerca: https://www.fab.com/search?q=Infinity%20Blade%20Effects
- **Paragon** (Epic, gratuiti; ogni eroe ha i suoi effetti di colpi e magie, es. Paragon: Gideon per le magie, Paragon: Kwang per la spada, Paragon: Sevarog per il Vuoto): https://www.fab.com/search?q=Paragon
- **Content Examples / Niagara** (progetto di esempio Epic): moduli Niagara da cui copiare scie, impatti, distorsioni: https://www.fab.com/search?q=Content%20Examples
- Ogni mese Fab regala qualche pacchetto VFX ("Limited-Time Free"): vale la pena guardare la sezione gratuita e cercare "VFX", "magic", "impact".
Con la GPU nuova si possono sostituire le particelle della tabella `GolaVfx_Elem` con questi asset senza toccare i punti d'aggancio.
