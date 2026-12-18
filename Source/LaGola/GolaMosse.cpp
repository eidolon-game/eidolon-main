// MOSSE UNICHE DEI PADRONI (27 nov) — Docs/COMBATTIMENTO_NUOVO.md. Brendon: "devono poter fare danni con pattern unici: cariche in avanti,
// di lato, nemici che ti si buttano addosso, ti graffiano, ti lanciano cose, usano armi o elementi ambientali; alcuni fanno danni ad area".
// "Per ora concentrati su un mezzo padrone e un padrone: piano 5 e 10" -> ANNIS FACCIA BLU e GASHADOKURO.
// Ogni mossa: SEGNALE (posa, rune a terra dove colpirà, suono), COLPO (forma propria: cono, cerchio, linea, anello, proiettili),
// RECUPERO (il padrone resta scoperto: è il momento di punirlo). Le clip si chiedono per RUOLO con ripiego (il modello si cambia senza toccare nulla).
// Modulo a parte, senza campi negli header: lo stato vive in una mappa per mostro; i campi privati arrivano per riferimento da AGolaFoe::Tick.
#include "CoreMinimal.h"
#include "GolaFoe.h"
#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "GolaProjectile.h"
#include "GolaAudio.h"
#include "Kismet/GameplayStatics.h"
#include "EngineUtils.h"
#include "AIController.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMeshActor.h"
#include "Materials/MaterialInstanceDynamic.h"

UMaterialInterface* GolaVfxAdditivo(const FString& NomeMat);   /* GolaVfx.cpp */
namespace {
enum class EGmu : uint8 { Graffi, Balzo, CaricaLato, CaricaAvanti, Dita, Salva, Spazzata, Martello, PioggiaOssa, Ruggito, Frusta, Radici, Gabbia, Soffio, Giravolta, Pozze, Tuffo, CaricaTripla, AnelliMulti, Risucchio, Sguardo, Eco };
struct FGmuDef { EGmu Tipo; float Carica, Mul, DMin, DMax, Peso; const TCHAR* Nome; };
struct FGmuStato {
	int32 Mossa = -1; int32 Fase = 0; float T = 0.f, Cd = 3.f; int32 Ultima = -1, Passo = 0;
	FVector Dir = FVector::ForwardVector, Bersaglio = FVector::ZeroVector, Partenza = FVector::ZeroVector; float Dist = 0.f;
	TArray<FVector> Punti; bool bColpito = false;
};
TMap<TWeakObjectPtr<AGolaFoe>, FGmuStato> GmuMappa;
struct FGmuPozza { FVector P; float Fine = 0.f, Tic = 0.f; float Raggio = 170.f; };   /* pozze di veleno che restano a terra */
TMap<TWeakObjectPtr<AGolaFoe>, TArray<FGmuPozza>> GmuPozze;
int32 GmuUsate = 0;

const FGmuDef GmuAnnis[] = {
	{ EGmu::Graffi,     0.45f, 0.45f,   0.f,  380.f, 3.f, TEXT("Artigli") },
	{ EGmu::Balzo,      0.60f, 1.10f, 380.f, 1300.f, 2.f, TEXT("Balzo dal buio") },
	{ EGmu::CaricaLato, 0.35f, 0.95f, 300.f, 1100.f, 2.f, TEXT("Scarto e affondo") },
	{ EGmu::Dita,       0.95f, 0.90f, 250.f, 1250.f, 2.f, TEXT("Mille Dita") },
	{ EGmu::Salva,      0.50f, 0.60f, 600.f, 2200.f, 2.f, TEXT("Fuochi fatui") },
};
const FGmuDef GmuGasha[] = {
	{ EGmu::Spazzata,     0.90f, 1.00f,   0.f,  600.f, 3.f, TEXT("Schiaffo d'ossa") },
	{ EGmu::Martello,     1.10f, 1.50f,   0.f,  800.f, 3.f, TEXT("Pugno della fossa") },
	{ EGmu::CaricaAvanti, 1.00f, 1.30f, 650.f, 2200.f, 2.f, TEXT("Carica delle ossa") },
	{ EGmu::PioggiaOssa,  1.30f, 0.80f,   0.f, 3000.f, 2.f, TEXT("Pioggia di ossa") },
	{ EGmu::Ruggito,      0.80f, 0.60f,   0.f,  520.f, 2.f, TEXT("Urlo della fame") },
};

const FGmuDef GmuLeshy[] = {   /* piano 15, mezzo padrone: il bosco che combatte */
	{ EGmu::Frusta,   0.70f, 0.90f,   0.f,  950.f, 3.f, TEXT("Frustata di rami") },
	{ EGmu::Radici,   0.80f, 1.00f, 300.f, 1800.f, 3.f, TEXT("Radici dal basso") },
	{ EGmu::Gabbia,   1.00f, 1.30f,   0.f, 1400.f, 2.f, TEXT("Il bosco si chiude") },
	{ EGmu::Spazzata, 0.80f, 0.90f,   0.f,  500.f, 2.f, TEXT("Braccio di quercia") },
	{ EGmu::Salva,    0.55f, 0.55f, 600.f, 2200.f, 2.f, TEXT("Spine volanti") },
};
const FGmuDef GmuChimera[] = {   /* piano 20, padrone: tre teste, tre modi di uccidere */
	{ EGmu::Soffio,       0.85f, 0.35f, 200.f,  800.f, 3.f, TEXT("Soffio del leone") },
	{ EGmu::Giravolta,    0.60f, 1.00f,   0.f,  420.f, 3.f, TEXT("Coda di serpe") },
	{ EGmu::Pozze,        0.70f, 0.30f, 300.f, 1600.f, 2.f, TEXT("Veleno della serpe") },
	{ EGmu::CaricaAvanti, 0.90f, 1.30f, 600.f, 2200.f, 2.f, TEXT("Carica della capra") },
	{ EGmu::Balzo,        0.65f, 1.10f, 400.f, 1300.f, 2.f, TEXT("Balzo della belva") },
	{ EGmu::Graffi,       0.45f, 0.50f,   0.f,  400.f, 2.f, TEXT("Artigli del leone") },
};

const FGmuDef GmuBukavac[] = {   /* piano 25, mezzo padrone: la bestia urlante della palude */
	{ EGmu::Tuffo,        0.60f, 1.20f, 300.f, 2000.f, 3.f, TEXT("Tuffo nel fango") },
	{ EGmu::CaricaTripla, 0.70f, 1.00f, 500.f, 2200.f, 2.f, TEXT("Corna basse") },
	{ EGmu::Ruggito,      0.90f, 0.70f,   0.f,  600.f, 2.f, TEXT("Urlo che spacca l'aria") },
	{ EGmu::Graffi,       0.40f, 0.50f,   0.f,  380.f, 2.f, TEXT("Zampate") },
	{ EGmu::Balzo,        0.60f, 1.00f, 400.f, 1300.f, 2.f, TEXT("Salto dalla palude") },
};
const FGmuDef GmuNuckelavee[] = {   /* piano 30, padrone: il cavaliere scorticato */
	{ EGmu::CaricaTripla, 0.80f, 1.20f, 500.f, 2400.f, 3.f, TEXT("Galoppo infinito") },
	{ EGmu::Spazzata,     0.70f, 1.00f,   0.f,  560.f, 3.f, TEXT("Falciata") },
	{ EGmu::Pozze,        0.80f, 0.35f, 300.f, 1600.f, 2.f, TEXT("Sangue nero") },
	{ EGmu::Martello,     1.00f, 1.40f,   0.f,  750.f, 2.f, TEXT("Zoccoli sul cranio") },
	{ EGmu::Frusta,       0.65f, 0.90f,   0.f,  950.f, 2.f, TEXT("Braccia lunghe") },
};

const FGmuDef GmuGhiaccio[] = {   /* piano 35 */
	{ EGmu::AnelliMulti,  0.90f, 0.70f,   0.f,  900.f, 3.f, TEXT("Battito gelato") },
	{ EGmu::PioggiaOssa,  1.10f, 0.80f,   0.f, 3000.f, 2.f, TEXT("Stalattiti") },
	{ EGmu::Dita,         0.85f, 0.80f, 250.f, 1250.f, 2.f, TEXT("Lame di brina") },
	{ EGmu::Spazzata,     0.70f, 0.90f,   0.f,  520.f, 2.f, TEXT("Abbraccio freddo") },
	{ EGmu::Salva,        0.50f, 0.55f, 600.f, 2200.f, 2.f, TEXT("Schegge di ghiaccio") },
};
const FGmuDef GmuSurtr[] = {   /* piano 40 */
	{ EGmu::Balzo,        0.90f, 1.40f, 300.f, 1600.f, 3.f, TEXT("Cade verso l alto") },
	{ EGmu::Soffio,       0.80f, 0.40f, 200.f,  850.f, 3.f, TEXT("Spada di fiamma") },
	{ EGmu::PioggiaOssa,  1.20f, 0.90f,   0.f, 3000.f, 2.f, TEXT("Pioggia di braci") },
	{ EGmu::CaricaAvanti, 0.90f, 1.30f, 600.f, 2200.f, 2.f, TEXT("Carica rovente") },
	{ EGmu::Martello,     1.00f, 1.50f,   0.f,  800.f, 2.f, TEXT("Spada nella terra") },
	{ EGmu::Radici,       0.80f, 0.90f, 300.f, 1800.f, 2.f, TEXT("Crepa di lava") },
};
const FGmuDef GmuKraken[] = {   /* piano 45 */
	{ EGmu::Risucchio,    0.80f, 1.20f, 300.f, 1500.f, 3.f, TEXT("Risucchio") },
	{ EGmu::Radici,       0.70f, 0.90f, 300.f, 1800.f, 3.f, TEXT("Tentacoli dal suolo") },
	{ EGmu::Frusta,       0.60f, 0.90f,   0.f, 1000.f, 2.f, TEXT("Tentacolo a frusta") },
	{ EGmu::Pozze,        0.70f, 0.30f, 300.f, 1600.f, 2.f, TEXT("Nube di inchiostro") },
	{ EGmu::Giravolta,    0.60f, 0.90f,   0.f,  450.f, 2.f, TEXT("Vortice di braccia") },
};
const FGmuDef GmuHafgufa[] = {   /* piano 50 */
	{ EGmu::Risucchio,    1.00f, 1.50f, 300.f, 2000.f, 3.f, TEXT("La bocca-golfo") },
	{ EGmu::AnelliMulti,  1.00f, 0.80f,   0.f, 1200.f, 3.f, TEXT("Ondate") },
	{ EGmu::Tuffo,        0.70f, 1.30f, 300.f, 2200.f, 2.f, TEXT("L isola si muove") },
	{ EGmu::Martello,     1.10f, 1.60f,   0.f,  900.f, 2.f, TEXT("Pinna che schiaccia") },
	{ EGmu::PioggiaOssa,  1.20f, 0.80f,   0.f, 3000.f, 2.f, TEXT("Spruzzi di scogli") },
};
const FGmuDef GmuPastore[] = {   /* piano 55 */
	{ EGmu::Sguardo,      1.00f, 0.60f, 200.f, 1500.f, 3.f, TEXT("Sguardo di pietra") },
	{ EGmu::Graffi,       0.45f, 0.50f,   0.f,  400.f, 2.f, TEXT("Bastone che conta") },
	{ EGmu::Salva,        0.50f, 0.65f, 600.f, 2200.f, 2.f, TEXT("Pecore di pietra lanciate") },
	{ EGmu::Martello,     1.00f, 1.40f,   0.f,  750.f, 2.f, TEXT("Bastone sul suolo") },
	{ EGmu::CaricaLato,   0.40f, 0.90f, 300.f, 1100.f, 2.f, TEXT("Il gregge carica") },
};
const FGmuDef GmuMadre[] = {   /* piano 60 */
	{ EGmu::PioggiaOssa,  1.10f, 1.00f,   0.f, 3000.f, 3.f, TEXT("La parete partorisce") },
	{ EGmu::Martello,     1.10f, 1.60f,   0.f,  850.f, 3.f, TEXT("Pugno-frana") },
	{ EGmu::Gabbia,       1.00f, 1.30f,   0.f, 1400.f, 2.f, TEXT("Abbraccio di cava") },
	{ EGmu::AnelliMulti,  0.90f, 0.80f,   0.f, 1100.f, 2.f, TEXT("Scossa") },
	{ EGmu::CaricaAvanti, 1.00f, 1.40f, 600.f, 2200.f, 2.f, TEXT("Rotola la montagna") },
};
const FGmuDef GmuCamazotz[] = {   /* piano 65 */
	{ EGmu::Balzo,        0.55f, 1.10f, 400.f, 1500.f, 3.f, TEXT("Picchiata") },
	{ EGmu::CaricaLato,   0.30f, 0.90f, 300.f, 1100.f, 3.f, TEXT("Volo radente") },
	{ EGmu::Graffi,       0.40f, 0.55f,   0.f,  400.f, 2.f, TEXT("Morso che succhia") },
	{ EGmu::Eco,          0.30f, 0.80f,   0.f, 2500.f, 2.f, TEXT("Le torce si spengono") },
	{ EGmu::Ruggito,      0.80f, 0.70f,   0.f,  600.f, 2.f, TEXT("Strillo") },
};
const FGmuDef GmuBakunawa[] = {   /* piano 70 */
	{ EGmu::Tuffo,        0.70f, 1.30f, 300.f, 2200.f, 3.f, TEXT("Si inabissa e risale") },
	{ EGmu::Soffio,       0.90f, 0.40f, 200.f,  900.f, 3.f, TEXT("Fascio di luna") },
	{ EGmu::Giravolta,    0.65f, 1.00f,   0.f,  480.f, 2.f, TEXT("Spire") },
	{ EGmu::CaricaTripla, 0.80f, 1.10f, 500.f, 2400.f, 2.f, TEXT("Serpente di marea") },
	{ EGmu::Risucchio,    0.90f, 1.30f, 300.f, 1600.f, 2.f, TEXT("Mangiare la luna") },
};
const FGmuDef GmuCronomante[] = {   /* piano 75 */
	{ EGmu::Eco,          0.30f, 0.90f,   0.f, 3000.f, 3.f, TEXT("Ieri ti colpisce") },
	{ EGmu::Salva,        0.50f, 0.60f, 500.f, 2200.f, 2.f, TEXT("Lancette") },
	{ EGmu::CaricaLato,   0.30f, 0.90f, 300.f, 1100.f, 2.f, TEXT("Salto nel tempo") },
	{ EGmu::AnelliMulti,  0.80f, 0.70f,   0.f, 1000.f, 2.f, TEXT("Rintocchi") },
	{ EGmu::Dita,         0.90f, 0.85f, 250.f, 1250.f, 2.f, TEXT("Ore spezzate") },
};
const FGmuDef GmuOuroboros[] = {   /* piano 80 */
	{ EGmu::CaricaTripla, 0.75f, 1.20f, 500.f, 2400.f, 3.f, TEXT("Il cerchio si chiude") },
	{ EGmu::Gabbia,       1.00f, 1.30f,   0.f, 1400.f, 3.f, TEXT("Anello di spire") },
	{ EGmu::PioggiaOssa,  1.10f, 0.85f,   0.f, 3000.f, 2.f, TEXT("Cenere che ricade") },
	{ EGmu::Giravolta,    0.60f, 1.00f,   0.f,  480.f, 2.f, TEXT("Coda in bocca") },
	{ EGmu::Soffio,       0.80f, 0.40f, 200.f,  850.f, 2.f, TEXT("Fiato di brace") },
};
const FGmuDef GmuLingua[] = {   /* piano 85 */
	{ EGmu::Risucchio,    0.70f, 1.30f, 300.f, 1600.f, 3.f, TEXT("Assaggio") },
	{ EGmu::Frusta,       0.55f, 1.00f,   0.f, 1100.f, 3.f, TEXT("Lingua a frusta") },
	{ EGmu::Pozze,        0.70f, 0.35f, 300.f, 1600.f, 2.f, TEXT("Saliva acida") },
	{ EGmu::Graffi,       0.40f, 0.55f,   0.f,  420.f, 2.f, TEXT("Denti") },
	{ EGmu::Eco,          0.30f, 0.80f,   0.f, 2500.f, 2.f, TEXT("Parole sbagliate") },
};
const FGmuDef GmuFalag[] = {   /* piano 90 */
	{ EGmu::Risucchio,    1.00f, 1.60f, 300.f, 2200.f, 3.f, TEXT("Deglutizione") },
	{ EGmu::AnelliMulti,  1.00f, 0.85f,   0.f, 1200.f, 3.f, TEXT("Onde del ventre") },
	{ EGmu::Tuffo,        0.70f, 1.30f, 300.f, 2200.f, 2.f, TEXT("Le fauci sotto i piedi") },
	{ EGmu::CaricaAvanti, 1.00f, 1.40f, 600.f, 2400.f, 2.f, TEXT("Inghiottire il ponte") },
	{ EGmu::Pozze,        0.70f, 0.35f, 300.f, 1600.f, 2.f, TEXT("Succhi") },
};
const FGmuDef GmuPrimaGola[] = {   /* piano 95: l eco di tutti i padroni */
	{ EGmu::Dita,         0.80f, 0.90f, 250.f, 1300.f, 2.f, TEXT("Mille Dita") },
	{ EGmu::PioggiaOssa,  1.10f, 0.90f,   0.f, 3000.f, 2.f, TEXT("Pioggia di ossa") },
	{ EGmu::Gabbia,       1.00f, 1.30f,   0.f, 1400.f, 2.f, TEXT("Il bosco si chiude") },
	{ EGmu::Soffio,       0.80f, 0.45f, 200.f,  900.f, 2.f, TEXT("Soffio del leone") },
	{ EGmu::Risucchio,    0.90f, 1.50f, 300.f, 2000.f, 2.f, TEXT("Tutte le bocche") },
	{ EGmu::CaricaTripla, 0.70f, 1.30f, 500.f, 2400.f, 2.f, TEXT("Galoppo infinito") },
	{ EGmu::Eco,          0.30f, 0.90f,   0.f, 3000.f, 2.f, TEXT("Ieri ti colpisce") },
};
const FGmuDef GmuErebo[] = {   /* piano 100 */
	{ EGmu::Eco,          0.30f, 1.00f,   0.f, 3000.f, 3.f, TEXT("Notte senza stelle") },
	{ EGmu::Dita,         0.80f, 1.00f, 250.f, 1400.f, 3.f, TEXT("Tentacoli d ombra") },
	{ EGmu::Gabbia,       0.90f, 1.40f,   0.f, 1500.f, 2.f, TEXT("L abbraccio del buio") },
	{ EGmu::AnelliMulti,  0.90f, 0.90f,   0.f, 1300.f, 2.f, TEXT("Onde di vuoto") },
	{ EGmu::Balzo,        0.70f, 1.40f, 400.f, 1600.f, 2.f, TEXT("Cade la notte") },
	{ EGmu::Risucchio,    0.90f, 1.50f, 300.f, 2000.f, 2.f, TEXT("Il vuoto chiama") },
};

/* (27 nov) MOSTRI NORMALI: stesse mosse dei padroni, più rare, segnali un po' più lunghi, scelte da famiglia e taglia */
const FGmuDef GmuMobBestia[] = {
	{ EGmu::Graffi,       0.50f, 0.45f,   0.f,  340.f, 3.f, TEXT("Morsi e zampate") },
	{ EGmu::Balzo,        0.70f, 0.90f, 380.f, 1000.f, 3.f, TEXT("Balzo") },
	{ EGmu::CaricaLato,   0.45f, 0.80f, 300.f,  900.f, 2.f, TEXT("Scarto") },
};
const FGmuDef GmuMobBestiaGrossa[] = {
	{ EGmu::CaricaAvanti, 1.00f, 1.10f, 600.f, 1800.f, 3.f, TEXT("Carica") },
	{ EGmu::Spazzata,     0.90f, 0.90f,   0.f,  480.f, 3.f, TEXT("Zampata larga") },
	{ EGmu::Martello,     1.10f, 1.20f,   0.f,  650.f, 2.f, TEXT("Schianto") },
};
const FGmuDef GmuMobNonMorto[] = {
	{ EGmu::Graffi,       0.60f, 0.45f,   0.f,  330.f, 3.f, TEXT("Raffica di colpi") },
	{ EGmu::Spazzata,     0.90f, 0.85f,   0.f,  420.f, 2.f, TEXT("Fendente largo") },
	{ EGmu::CaricaLato,   0.50f, 0.75f, 300.f,  900.f, 1.f, TEXT("Affondo") },
};
const FGmuDef GmuMobGrosso[] = {   /* golem, orchi, giganti */
	{ EGmu::Martello,     1.20f, 1.30f,   0.f,  650.f, 3.f, TEXT("Pugno a terra") },
	{ EGmu::Spazzata,     1.00f, 1.00f,   0.f,  520.f, 3.f, TEXT("Spazzata") },
	{ EGmu::CaricaAvanti, 1.10f, 1.10f, 600.f, 1800.f, 2.f, TEXT("Carica") },
	{ EGmu::Ruggito,      0.90f, 0.50f,   0.f,  450.f, 1.f, TEXT("Urlo") },
};
const FGmuDef GmuMobSpirito[] = {
	{ EGmu::CaricaLato,   0.40f, 0.75f, 300.f,  900.f, 3.f, TEXT("Scivola e colpisce") },
	{ EGmu::Salva,        0.60f, 0.50f, 500.f, 1800.f, 3.f, TEXT("Fuochi fatui") },
	{ EGmu::Dita,         1.00f, 0.60f, 250.f, 1000.f, 1.f, TEXT("Mani dal buio") },
};
const FGmuDef GmuMobDemone[] = {
	{ EGmu::CaricaLato,   0.40f, 0.85f, 300.f, 1000.f, 3.f, TEXT("Scatto infernale") },
	{ EGmu::Graffi,       0.45f, 0.50f,   0.f,  360.f, 3.f, TEXT("Artigli") },
	{ EGmu::Pozze,        0.80f, 0.25f, 300.f, 1400.f, 1.f, TEXT("Zolfo") },
};
const FGmuDef GmuMobDrago[] = {
	{ EGmu::Soffio,       0.90f, 0.30f, 200.f,  750.f, 3.f, TEXT("Soffio") },
	{ EGmu::Balzo,        0.80f, 0.90f, 400.f, 1200.f, 2.f, TEXT("Balzo alato") },
	{ EGmu::Giravolta,    0.70f, 0.80f,   0.f,  420.f, 2.f, TEXT("Colpo di coda") },
};
const FGmuDef GmuMobTiratore[] = {   /* chi attacca soprattutto a distanza */
	{ EGmu::Salva,        0.60f, 0.55f, 500.f, 2200.f, 3.f, TEXT("Raffica") },
	{ EGmu::CaricaLato,   0.40f, 0.60f, 200.f,  700.f, 2.f, TEXT("Scarto indietro") },
};

void GmuElenco(const AGolaFoe* F, const FGmuDef*& L, int32& N) {
	const FString Nm = F->BossName.IsEmpty() ? F->Def.Name : F->BossName; L = nullptr; N = 0;
	if (Nm.Contains(TEXT("Annis"))) { L = GmuAnnis; N = UE_ARRAY_COUNT(GmuAnnis); }
	else if (Nm.Contains(TEXT("Gashadokuro")) || Nm.Contains(TEXT("Ossa Cave"))) { L = GmuGasha; N = UE_ARRAY_COUNT(GmuGasha); }
	else if (Nm.Contains(TEXT("Leshy"))) { L = GmuLeshy; N = UE_ARRAY_COUNT(GmuLeshy); }
	else if (Nm.Contains(TEXT("Chimera"))) { L = GmuChimera; N = UE_ARRAY_COUNT(GmuChimera); }
	else if (Nm.Contains(TEXT("Bukavac"))) { L = GmuBukavac; N = UE_ARRAY_COUNT(GmuBukavac); }
	else if (Nm.Contains(TEXT("Nuckelavee"))) { L = GmuNuckelavee; N = UE_ARRAY_COUNT(GmuNuckelavee); }
	else if (Nm.Contains(TEXT("Cuore di Ghiaccio"))) { L = GmuGhiaccio; N = UE_ARRAY_COUNT(GmuGhiaccio); }
	else if (Nm.Contains(TEXT("Surtr"))) { L = GmuSurtr; N = UE_ARRAY_COUNT(GmuSurtr); }
	else if (Nm.Contains(TEXT("Kraken"))) { L = GmuKraken; N = UE_ARRAY_COUNT(GmuKraken); }
	else if (Nm.Contains(TEXT("Hafgufa"))) { L = GmuHafgufa; N = UE_ARRAY_COUNT(GmuHafgufa); }
	else if (Nm.Contains(TEXT("Pastore"))) { L = GmuPastore; N = UE_ARRAY_COUNT(GmuPastore); }
	else if (Nm.Contains(TEXT("Madre di Pietra")) || Nm.Contains(TEXT("Mille Figli"))) { L = GmuMadre; N = UE_ARRAY_COUNT(GmuMadre); }
	else if (Nm.Contains(TEXT("Camazotz"))) { L = GmuCamazotz; N = UE_ARRAY_COUNT(GmuCamazotz); }
	else if (Nm.Contains(TEXT("Bakunawa"))) { L = GmuBakunawa; N = UE_ARRAY_COUNT(GmuBakunawa); }
	else if (Nm.Contains(TEXT("Cronomante"))) { L = GmuCronomante; N = UE_ARRAY_COUNT(GmuCronomante); }
	else if (Nm.Contains(TEXT("Ouroboros"))) { L = GmuOuroboros; N = UE_ARRAY_COUNT(GmuOuroboros); }
	else if (Nm.Contains(TEXT("La Lingua"))) { L = GmuLingua; N = UE_ARRAY_COUNT(GmuLingua); }
	else if (Nm.Contains(TEXT("Falag"))) { L = GmuFalag; N = UE_ARRAY_COUNT(GmuFalag); }
	else if (Nm.Contains(TEXT("Prima Gola"))) { L = GmuPrimaGola; N = UE_ARRAY_COUNT(GmuPrimaGola); }
	else if (Nm.Contains(TEXT("Erebo")) || Nm.Contains(TEXT("Nyx"))) { L = GmuErebo; N = UE_ARRAY_COUNT(GmuErebo); }
	if (L || F->bBoss || F->bMini) return;
	// mostri normali: per famiglia e taglia (i piccoli e i tiratori hanno mosse da piccoli)
	bool bTira = F->Def.Attacks.Num() > 0 && F->Def.Attacks[0].Kind == EGolaAtk::Proiettile; const bool bGrosso = F->Def.Scale >= 1.6f;
	if (bTira) { L = GmuMobTiratore; N = UE_ARRAY_COUNT(GmuMobTiratore); return; }
	switch (F->Def.Fam) {
	case EGolaFam::Bestia:   if (bGrosso) { L = GmuMobBestiaGrossa; N = UE_ARRAY_COUNT(GmuMobBestiaGrossa); } else { L = GmuMobBestia; N = UE_ARRAY_COUNT(GmuMobBestia); } break;
	case EGolaFam::NonMorto: if (bGrosso) { L = GmuMobGrosso; N = UE_ARRAY_COUNT(GmuMobGrosso); } else { L = GmuMobNonMorto; N = UE_ARRAY_COUNT(GmuMobNonMorto); } break;
	case EGolaFam::Spirito:  L = GmuMobSpirito; N = UE_ARRAY_COUNT(GmuMobSpirito); break;
	case EGolaFam::Demone:   if (bGrosso) { L = GmuMobGrosso; N = UE_ARRAY_COUNT(GmuMobGrosso); } else { L = GmuMobDemone; N = UE_ARRAY_COUNT(GmuMobDemone); } break;
	case EGolaFam::Drago:    L = GmuMobDrago; N = UE_ARRAY_COUNT(GmuMobDrago); break;
	default:                 if (bGrosso) { L = GmuMobGrosso; N = UE_ARRAY_COUNT(GmuMobGrosso); } else { L = GmuMobNonMorto; N = UE_ARRAY_COUNT(GmuMobNonMorto); } break;
	}
}
float GmuTerra(const AGolaCharacter* P) { return P->GetActorLocation().Z - P->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 4.f; }
void GmuAnim(AGolaFoe* F, std::initializer_list<const TCHAR*> Clip, float Lock, float StrikeIn = -1.f) {   // la prima clip che il modello ha
	F->AnimLock = 0.f; for (const TCHAR* C : Clip) { const bool bMzLoop = FCString::Strcmp(C, TEXT("Run")) == 0 || FCString::Strcmp(C, TEXT("Walk")) == 0; F->PlayAnim(C, bMzLoop, Lock, StrikeIn); if (bMzLoop && F->CurAnim == C) F->AnimLock = Lock; if (F->CurAnim == C) return; } }
void GmuRuna(AGolaGameMode* GM, const FVector& L, float Raggio, float Vita) {   /* (29 nov) anello rosso tenue alla Monster Hunter: il cerchio runico aveva linee lunghe che, sovrapposte, coprivano il pavimento di righe; un cilindro col materiale degli effetti restava invisibile */
	if (!GM) return; AActor* A = GM->SpawnVFX(TEXT("Anello_Cura"), L + FVector(0, 0, 5.f), FRotator::ZeroRotator, Raggio / 100.f, Raggio / 100.f * 1.03f, Vita, 0.f); if (!A) return;
	if (UStaticMeshComponent* Cm = A->FindComponentByClass<UStaticMeshComponent>()) for (int32 i = 0; i < Cm->GetNumMaterials(); i++) if (UMaterialInstanceDynamic* Mi = Cast<UMaterialInstanceDynamic>(Cm->GetMaterial(i))) { Mi->SetVectorParameterValue(TEXT("Colore"), FLinearColor(1.f, 0.05f, 0.02f)); Mi->SetScalarParameterValue(TEXT("Forza"), 0.5f); } }
void GmuLinea(AGolaGameMode* GM, const FVector& A, const FVector& B, float Vita) {   // rune in fila: dove passerà la carica / le dita
	const float Lg = FVector::Dist2D(A, B); const int32 N = FMath::Clamp(FMath::CeilToInt(Lg / 150.f), 1, 16);
	for (int32 i = 1; i <= N; i++) GmuRuna(GM, FMath::Lerp(A, B, (float)i / N), 70.f, Vita); }
float GmuDanno(const AGolaFoe* F) { return F->Def.Attacks.Num() ? F->Def.Attacks[0].Damage : 20.f; }
bool GmuColpisci(AGolaFoe* F, AGolaCharacter* P, EGolaAtk K, float Mul, const FVector& Da, const FVector& Spinta) {
	FGolaAttackDef A; if (F->Def.Attacks.Num()) A = F->Def.Attacks[0]; A.Kind = K; A.Damage = GmuDanno(F) * Mul;
	const bool bHit = P->ReceiveHit(F, A, Da); if (bHit && !Spinta.IsNearlyZero()) P->LaunchCharacter(Spinta, true, true);
	if (bHit) P->Kick(FMath::Clamp(6.f + Mul * 6.f, 6.f, 18.f), 0.25f); return bHit; }
void GmuGuarda(AGolaFoe* F, const FVector& L, float Dt, float Vel = 10.f) {
	FVector D = L - F->GetActorLocation(); D.Z = 0.f; if (D.IsNearlyZero()) return;
	F->SetActorRotation(Dt <= 0.f ? FRotator(0, D.Rotation().Yaw, 0) : FMath::RInterpTo(F->GetActorRotation(), FRotator(0, D.Rotation().Yaw, 0), Dt, Vel)); }
bool GmuSposta(AGolaFoe* F, const FVector& Delta) { FHitResult H; F->AddActorWorldOffset(FVector(Delta.X, Delta.Y, 0.f), true, &H); return H.bBlockingHit && !Cast<AGolaCharacter>(H.GetActor()); }
}
int32 GolaMosseUsate() { return GmuUsate; }
void GolaMossePulisci() { GmuMappa.Reset(); GmuPozze.Reset(); }

// chiamata da AGolaFoe::Tick (dopo AvoidHazards). true = il mostro sta facendo una mossa: il resto del Tick salta.
extern bool GolaArenaCinematica();
bool GolaMossaTick(AGolaFoe* F, AGolaCharacter* P, float Dt, float& Windup, int32& CurAtk, float& AtkTimer, float StaggerT, float FreezeT) {
	if (!F || !P || F->CustomTimeDilation < 0.05f || ((F->bBoss || F->bMini) && GolaArenaCinematica()) || F->bDead || F->bPhantom || F->bGuard || !F->bHostile || F->bSeduce || F->bArresa) return false;
	const bool bMob = !(F->bBoss || F->bMini);   /* (27 nov) anche i mostri normali: mosse più rare e segnali più lunghi */
	const FGmuDef* L; int32 N; GmuElenco(F, L, N); if (!L || N == 0) return false;
	AGolaGameMode* GM = Cast<AGolaGameMode>(UGameplayStatics::GetGameMode(F)); if (!GM) return false;
	if (!GmuMappa.Contains(F)) { FGmuStato MzNuovo; MzNuovo.Cd = bMob ? FMath::FRandRange(2.f, 8.f) : 2.f; GmuMappa.Add(F, MzNuovo); }   /* i mostri di un branco non partono tutti insieme */
	FGmuStato& S = GmuMappa.FindChecked(F);
	const float Rf = F->GetCapsuleComponent()->GetScaledCapsuleRadius();
	const FVector Fl = F->GetActorLocation(), Pl = P->GetActorLocation(); const float Dp = FVector::Dist2D(Fl, Pl);
	const float Fz = bMob ? 1.15f : (F->BossPhase >= 1 ? 0.85f : 1.f);   // seconda fase: segnali più corti
	if (TArray<FGmuPozza>* Pz = GmuPozze.Find(F)) {   // POZZE: chi ci sta dentro perde vita ogni mezzo secondo
		const float Ora = F->GetWorld()->GetTimeSeconds();
		for (FGmuPozza& Q : *Pz) { if (Ora > Q.Fine) continue; Q.Tic -= Dt; if (Q.Tic <= 0.f && FVector::Dist2D(Q.P, Pl) < Q.Raggio) { Q.Tic = 0.5f; GmuColpisci(F, P, EGolaAtk::Imparabile, 0.18f, Q.P, FVector::ZeroVector); P->AccumulaStato(0, 12.f); } }
		Pz->RemoveAll([Ora](const FGmuPozza& Q) { return Ora > Q.Fine; }); }
	// barcolla, congelato, esausto o in trasformazione: la mossa si interrompe (la punizione del giocatore vale)
	if (StaggerT > 0.f || FreezeT > 0.f || F->ExhaustT > 0.f || F->bInEvoluzione) { if (S.Mossa >= 0) { S.Mossa = -1; F->GetCharacterMovement()->SetMovementMode(MOVE_Walking); F->SetActorHiddenInGame(false); F->SetActorEnableCollision(true); } return false; }
	if (S.Mossa < 0) {
		if (!bMob && !F->BossName.IsEmpty() && F->IsHidden()) { F->SetActorHiddenInGame(false); F->SetActorEnableCollision(true); UE_LOG(LogTemp, Warning, TEXT("[MOSSA] %s era rimasto nascosto senza mosse: rimesso visibile"), *F->BossName); }   /* (29 nov) Bakunawa spariva dopo il tuffo */
		S.Cd -= Dt;
		if (!bMob) { static float MzDiagT = 0.f; MzDiagT -= Dt; if (MzDiagT <= 0.f && S.Cd <= 0.f) { MzDiagT = 3.f; UE_LOG(LogTemp, Log, TEXT("[MOSSA] %s in attesa: allerta %d carica %.2f combo %d/%d dist %.0f"), *F->BossName, (int32)(F->Aware == EGolaAware::Allerta), Windup, F->ComboQ.Num(), (int32)F->bComboActive, Dp); } }   /* (29 nov) diagnosi: perche un padrone resta fermo */
		if (S.Cd > 0.f || F->Aware != EGolaAware::Allerta || Windup > 0.f || F->ComboQ.Num() > 0 || F->bComboActive || P->HP <= 0.f) return false;
		// scelta: adatta alla distanza, mai la stessa due volte di fila
		float Tot = 0.f; TArray<float> W; for (int32 i = 0; i < N; i++) { float w = (Dp >= L[i].DMin + Rf * 0.5f && Dp <= L[i].DMax + Rf) ? L[i].Peso : 0.f; if (i == S.Ultima) w *= 0.1f; W.Add(w); Tot += w; }
		if (Tot <= 0.f) { S.Cd = 0.5f; return false; }
		float R = FMath::FRand() * Tot; int32 Sc = 0; for (int32 i = 0; i < N; i++) { R -= W[i]; if (R <= 0.f) { Sc = i; break; } }
		S = FGmuStato(); S.Mossa = Sc; S.Ultima = Sc; S.Fase = 0; S.T = L[Sc].Carica * Fz; Windup = 0.f; CurAtk = -1; GmuUsate++;
		if (AAIController* AI = Cast<AAIController>(F->GetController())) AI->StopMovement();
		UE_LOG(LogTemp, Warning, TEXT("[MOSSA] %s: %s (a %.0f m)"), F->BossName.IsEmpty() ? *F->Def.Name : *F->BossName, L[Sc].Nome, Dp / 100.f);
		const float Tz = GmuTerra(P); const FVector Pg(Pl.X, Pl.Y, Tz);
		switch (L[Sc].Tipo) {   // ---- SEGNALI ----
		case EGmu::Graffi: GmuAnim(F, { TEXT("Attack1"), TEXT("Attack") }, S.T + 0.2f, S.T); GolaSfx(F, TEXT("Urlo_Goblin"), Fl, 0.5f, 0.7f); break;
		case EGmu::Balzo: { S.Bersaglio = Pg + FVector(P->GetVelocity().X, P->GetVelocity().Y, 0.f) * 0.35f; S.Partenza = Fl; GmuRuna(GM, S.Bersaglio, 290.f, S.T + 0.8f);
			GmuAnim(F, { TEXT("Special"), TEXT("Attack2"), TEXT("Attack") }, S.T + 0.9f, S.T + 0.75f); GolaSfx(F, TEXT("Ruggito"), Fl, 0.8f, 1.2f); } break;
		case EGmu::CaricaLato: { const FVector Tp = (Pl - Fl).GetSafeNormal2D(); const FVector Lat = FVector(-Tp.Y, Tp.X, 0.f) * (FMath::RandBool() ? 1.f : -1.f);
			S.Bersaglio = Fl + Lat * 480.f; S.Partenza = Fl; S.Passo = 0; GmuAnim(F, { TEXT("Run"), TEXT("Walk") }, 2.f); } break;
		case EGmu::CaricaTripla: case EGmu::CaricaAvanti: { S.Dir = (Pl - Fl).GetSafeNormal2D(); S.Dist = FMath::Clamp(Dp + 500.f, 900.f, 2200.f); S.Partenza = Fl;
			GmuLinea(GM, FVector(Fl.X, Fl.Y, Tz), FVector(Fl.X, Fl.Y, Tz) + S.Dir * S.Dist, S.T + 0.9f); GmuAnim(F, { TEXT("Special"), TEXT("Attack2") }, S.T, S.T); GolaSfx(F, TEXT("Ruggito"), Fl, 1.f, 0.6f); } break;
		case EGmu::Dita: { const FVector Tp = (Pl - Fl).GetSafeNormal2D(); const int32 Nd = F->BossPhase >= 1 ? 7 : 5; const float Ap = F->BossPhase >= 1 ? 80.f : 60.f;
			for (int32 i = 0; i < Nd; i++) { const FVector Dd = FRotator(0, -Ap * 0.5f + Ap * i / (Nd - 1), 0).RotateVector(Tp); const FVector A0(Fl.X, Fl.Y, Tz); S.Punti.Add(A0); S.Punti.Add(A0 + Dd * 1250.f); GmuLinea(GM, A0, A0 + Dd * 1250.f, S.T); }
			GmuAnim(F, { TEXT("Special"), TEXT("Attack3"), TEXT("Attack2") }, S.T + 0.6f, S.T); GolaSfx2D(F, TEXT("Boss"), 0.6f, 1.3f); } break;
		case EGmu::Salva: GmuAnim(F, { TEXT("Attack3"), TEXT("Attack2"), TEXT("Attack") }, S.T + 0.6f, S.T); break;
		case EGmu::Spazzata: GmuAnim(F, { TEXT("Attack1"), TEXT("Attack") }, S.T + 0.5f, S.T); GolaSfx(F, TEXT("Ruggito"), Fl, 0.7f, 0.9f); break;
		case EGmu::Martello: { const FVector Tp = (Pl - Fl).GetSafeNormal2D(); const float Dm = FMath::Clamp(Dp, Rf + 150.f, Rf + 420.f);
			S.Bersaglio = FVector(Fl.X, Fl.Y, Tz) + Tp * Dm; GmuRuna(GM, S.Bersaglio, 330.f, S.T); GmuAnim(F, { TEXT("Attack2"), TEXT("Special"), TEXT("Attack") }, S.T + 0.8f, S.T); } break;
		case EGmu::PioggiaOssa: { S.Punti.Add(Pg); const int32 Nc = F->BossPhase >= 1 ? 8 : 6; for (int32 i = 1; i < Nc; i++) S.Punti.Add(Pg + FRotator(0, i * 360.f / (Nc - 1) + FMath::FRandRange(-20.f, 20.f), 0).Vector() * FMath::FRandRange(260.f, 620.f));
			for (const FVector& Q : S.Punti) GmuRuna(GM, Q, 175.f, S.T); GmuAnim(F, { TEXT("Special"), TEXT("Attack2") }, S.T + 0.4f); GolaSfx(F, TEXT("Ruggito"), Fl, 1.1f, 0.5f); GM->Msg(TEXT("Il soffitto trema.")); } break;
		case EGmu::Ruggito: GmuAnim(F, { TEXT("Special"), TEXT("Attack2") }, S.T + 0.6f); GmuRuna(GM, FVector(Fl.X, Fl.Y, Tz), 120.f + Rf, S.T); break;
		case EGmu::Frusta: { S.Dir = (Pl - Fl).GetSafeNormal2D(); const FVector A0(Fl.X, Fl.Y, Tz); S.Punti.Add(A0); S.Punti.Add(A0 + S.Dir * (Rf + 900.f)); GmuLinea(GM, A0, A0 + S.Dir * (Rf + 900.f), S.T);
			GmuAnim(F, { TEXT("Attack1"), TEXT("Attack") }, S.T + 0.5f, S.T); GolaSfx(F, TEXT("Ruggito"), Fl, 0.6f, 1.3f); } break;
		case EGmu::Radici: { S.Dir = (Pl - Fl).GetSafeNormal2D(); S.Partenza = FVector(Fl.X, Fl.Y, Tz); S.Dist = FMath::Clamp(Dp + 400.f, 900.f, 2000.f); GmuLinea(GM, S.Partenza, S.Partenza + S.Dir * S.Dist, S.T + 0.9f);
			GmuAnim(F, { TEXT("Special"), TEXT("Attack2") }, S.T + 0.9f, S.T); } break;
		case EGmu::Gabbia: { S.Bersaglio = Pg; const float Rg = 420.f; const float Varco = FMath::FRandRange(0.f, 360.f);   // anello di rovi con un solo varco, poi il centro esplode
			for (int32 i = 0; i < 16; i++) { const float A = i * 22.5f; if (FMath::Abs(FMath::FindDeltaAngleDegrees(A, Varco)) < 25.f) continue; const FVector Q = Pg + FRotator(0, A, 0).Vector() * Rg; S.Punti.Add(Q); GmuRuna(GM, Q, 95.f, S.T + 1.2f); }
			GmuRuna(GM, Pg, 330.f, S.T + 1.2f); S.Dir = FRotator(0, Varco, 0).Vector(); GmuAnim(F, { TEXT("Special"), TEXT("Attack2") }, S.T + 1.0f); GolaSfx2D(F, TEXT("Boss"), 0.6f, 0.8f); GM->Msg(TEXT("I rovi ti chiudono: trova il varco.")); } break;
		case EGmu::Soffio: { S.Dir = (Pl - Fl).GetSafeNormal2D(); S.Passo = FMath::RandBool() ? 1 : -1; GmuAnim(F, { TEXT("Roar"), TEXT("Special"), TEXT("Attack2") }, S.T + 1.6f); GolaSfx(F, TEXT("Ruggito"), Fl, 1.f, 0.8f);
			for (int32 k = -2; k <= 2; k++) GmuRuna(GM, FVector(Fl.X, Fl.Y, Tz) + FRotator(0, k * 22.f, 0).RotateVector(S.Dir) * (Rf + 420.f), 90.f, S.T); } break;
		case EGmu::AnelliMulti: GmuAnim(F, { TEXT("Special"), TEXT("Attack2") }, S.T + 2.4f); GmuRuna(GM, FVector(Fl.X, Fl.Y, Tz), Rf + 120.f, S.T); GolaSfx(F, TEXT("Ruggito"), Fl, 0.9f, 0.7f); break;
		case EGmu::Risucchio: GmuAnim(F, { TEXT("Roar"), TEXT("Special"), TEXT("Attack2") }, S.T + 1.9f); GmuRuna(GM, FVector(Fl.X, Fl.Y, Tz), Rf + 300.f, S.T + 1.8f); GolaSfx(F, TEXT("Ruggito"), Fl, 1.1f, 0.5f); GM->Msg(TEXT("Ti trascina verso di sé: corri via!")); break;
		case EGmu::Sguardo: GmuAnim(F, { TEXT("Special"), TEXT("Roar"), TEXT("Attack2") }, S.T + 0.4f); GolaSfx2D(F, TEXT("Boss"), 0.7f, 1.4f); GM->Msg(TEXT("I suoi occhi si accendono: nasconditi dietro qualcosa o voltati!")); break;
		case EGmu::Eco: S.Passo = 0; S.Dist = 0.f; GmuAnim(F, { TEXT("Special"), TEXT("Attack3"), TEXT("Attack2") }, 2.2f); GolaSfx2D(F, TEXT("Boss"), 0.5f, 1.6f); break;
		case EGmu::Tuffo: GmuAnim(F, { TEXT("Attack2"), TEXT("Special"), TEXT("Attack") }, S.T + 0.2f, S.T); GolaSfx(F, TEXT("Ruggito"), Fl, 0.9f, 0.9f); break;
		case EGmu::Giravolta: GmuAnim(F, { TEXT("Attack3"), TEXT("Attack2"), TEXT("Attack") }, S.T + 0.5f, S.T); GmuRuna(GM, FVector(Fl.X, Fl.Y, Tz), Rf + 360.f, S.T); break;
		case EGmu::Pozze: { const int32 Nq = F->BossPhase >= 1 ? 6 : 4; S.Punti.Add(Pg + FVector(P->GetVelocity().X, P->GetVelocity().Y, 0.f) * 0.5f);
			for (int32 i = 1; i < Nq; i++) S.Punti.Add(Pg + FRotator(0, FMath::FRandRange(0.f, 360.f), 0).Vector() * FMath::FRandRange(250.f, 550.f));
			for (const FVector& Q : S.Punti) GmuRuna(GM, Q, 170.f, S.T); GmuAnim(F, { TEXT("Attack2"), TEXT("Special") }, S.T + 0.5f, S.T); } break;
		}
		return true;
	}
	// ---- MOSSA IN CORSO ----
	const FGmuDef& D = L[S.Mossa]; S.T -= Dt;
	if (AAIController* AI = Cast<AAIController>(F->GetController())) AI->StopMovement();
	auto Fine = [&](float Recupero) { S.Fase = 2; S.T = Recupero; };
	auto Chiudi = [&]() { S.Mossa = -1; S.Cd = (bMob ? FMath::FRandRange(2.8f, 5.0f) * 2.2f : FMath::FRandRange(1.8f, 3.4f)) * Fz;   /* (29 nov) padroni piu incalzanti: una mossa ogni 2-3,5 s (prima 3-5) */  AtkTimer = FMath::Max(AtkTimer, 0.8f); F->GetCharacterMovement()->SetMovementMode(MOVE_Walking); F->AnimLock = 0.f; F->SetActorHiddenInGame(false); F->SetActorEnableCollision(true); };
	if (S.Fase == 2) { if (S.T <= 0.f) Chiudi(); return true; }   // RECUPERO: fermo e scoperto
	const float Tz = GmuTerra(P);
	switch (D.Tipo) {
	case EGmu::Graffi:   // 3-4 graffi rapidi, ognuno con un passo avanti
		if (S.Fase == 0) { GmuGuarda(F, Pl, Dt, 14.f); if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; S.Passo = 0; } break; }
		if (S.T <= 0.f) { const int32 Ng = F->BossPhase >= 1 ? 4 : 3; if (S.Passo >= Ng) { Fine(0.75f); break; }
			GmuGuarda(F, Pl, 0.f); GmuAnim(F, { S.Passo % 2 ? TEXT("Attack3") : TEXT("Attack"), TEXT("Attack") }, 0.3f, 0.12f); GmuSposta(F, (Pl - Fl).GetSafeNormal2D() * 75.f);
			const FVector Tp = (Pl - F->GetActorLocation()).GetSafeNormal2D();
			if (FVector::Dist2D(F->GetActorLocation(), Pl) <= Rf + 230.f && FVector::DotProduct(F->GetActorForwardVector(), Tp) > 0.35f) GmuColpisci(F, P, EGolaAtk::Normale, D.Mul, F->GetActorLocation(), Tp * 180.f);
			GolaSfx(F, TEXT("Colpo_Carne"), Fl, 0.35f, 1.4f); S.Passo++; S.T = 0.27f; }
		break;
	case EGmu::Balzo:   // si butta addosso: arco in aria, atterra sul segno, onda d'urto ad area
		if (S.Fase == 0) { GmuGuarda(F, S.Bersaglio, Dt, 12.f); if (S.T <= 0.f) { S.Fase = 1; S.T = 0.75f; S.Partenza = F->GetActorLocation(); F->GetCharacterMovement()->SetMovementMode(MOVE_Flying); F->GetCharacterMovement()->Velocity = FVector::ZeroVector; } break; }
		{ const float U = FMath::Clamp(1.f - S.T / 0.75f, 0.f, 1.f); const FVector Xy = FMath::Lerp(S.Partenza, FVector(S.Bersaglio.X, S.Bersaglio.Y, S.Partenza.Z), U);
		  F->SetActorLocation(Xy + FVector(0, 0, 4.f * 380.f * U * (1.f - U)), false);
		  if (S.T <= 0.f) { F->GetCharacterMovement()->SetMovementMode(MOVE_Walking); const FVector Lg = F->GetActorLocation();
			GM->SpawnVFX(TEXT("Onda_Urto"), FVector(Lg.X, Lg.Y, Tz), FRotator::ZeroRotator, 0.4f, 3.2f, 0.45f); GolaSfx(F, TEXT("Esplosione"), Lg, 0.9f, 0.8f); P->Kick(12.f, 0.35f);
			if (FVector::Dist2D(Lg, Pl) <= 300.f + Rf * 0.5f) GmuColpisci(F, P, EGolaAtk::Onda, D.Mul, Lg, (Pl - Lg).GetSafeNormal2D() * 650.f + FVector(0, 0, 320.f));
			Fine(1.0f); } }
		break;
	case EGmu::CaricaLato:   // scarta di lato in un lampo, poi taglia la strada passando dove sei
		if (S.Fase == 0) { if (S.Passo == 0) { const FVector To = S.Bersaglio - F->GetActorLocation(); const float Mp = FMath::Min(To.Size2D(), 2200.f * Dt);
				if (Mp < 5.f || GmuSposta(F, To.GetSafeNormal2D() * Mp) || S.T < -0.25f) { S.Passo = 1; S.T = 0.3f * Fz; S.Dir = (Pl - F->GetActorLocation()).GetSafeNormal2D(); S.Dist = FVector::Dist2D(F->GetActorLocation(), Pl) + 350.f;
					const FVector A0(F->GetActorLocation().X, F->GetActorLocation().Y, Tz); GmuLinea(GM, A0, A0 + S.Dir * S.Dist, 0.55f); GmuAnim(F, { TEXT("Attack2"), TEXT("Attack") }, 0.9f, 0.3f); } }
			else { GmuGuarda(F, F->GetActorLocation() + S.Dir, 0.f); if (S.T <= 0.f) { S.Fase = 1; S.Partenza = F->GetActorLocation(); S.bColpito = false; } } break; }
		{ const float Mp = 2300.f * Dt; const bool bMuro = GmuSposta(F, S.Dir * Mp);
		  if (!S.bColpito && FVector::Dist2D(F->GetActorLocation(), Pl) <= Rf + 95.f) { S.bColpito = true; const FVector Lat(-S.Dir.Y, S.Dir.X, 0.f); const float Sg = FVector::DotProduct(Pl - F->GetActorLocation(), Lat) >= 0.f ? 1.f : -1.f;
			GmuColpisci(F, P, EGolaAtk::Carica, D.Mul, F->GetActorLocation(), Lat * Sg * 700.f + FVector(0, 0, 200.f)); }
		  if (bMuro || FVector::Dist2D(F->GetActorLocation(), S.Partenza) >= S.Dist) Fine(0.8f); }
		break;
	case EGmu::CaricaTripla: case EGmu::CaricaAvanti:   // carica lunga in linea retta; contro un muro si schianta e resta stordito
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.Partenza = F->GetActorLocation(); S.bColpito = false; GmuAnim(F, { TEXT("Run") }, 5.f); } break; }
		{ const float Mp = 1950.f * Dt; const bool bMuro = GmuSposta(F, S.Dir * Mp);
		  if (!S.bColpito && FVector::Dist2D(F->GetActorLocation(), Pl) <= Rf + 110.f) { S.bColpito = true; GmuColpisci(F, P, EGolaAtk::Carica, D.Mul, F->GetActorLocation(), S.Dir * 950.f + FVector(0, 0, 280.f)); }
		  static float GmuPassoT = 0.f; if ((GmuPassoT -= Dt) <= 0.f) { GmuPassoT = 0.22f; GolaSfx(F, TEXT("Passo"), F->GetActorLocation(), 0.8f, 0.6f); P->Kick(3.f, 0.15f); }
		  if (bMuro) { GM->SpawnVFX(TEXT("Onda_Urto"), FVector(F->GetActorLocation().X, F->GetActorLocation().Y, Tz), FRotator::ZeroRotator, 0.4f, 2.2f, 0.4f); GolaSfx(F, TEXT("Esplosione"), F->GetActorLocation(), 1.f, 0.6f); P->Kick(10.f, 0.4f);
			GmuAnim(F, { TEXT("Hit"), TEXT("Hurt") }, 1.8f); GM->Msg(TEXT("Si è schiantato contro la roccia: colpiscilo ORA.")); Fine(2.2f); }
		  else if (FVector::Dist2D(F->GetActorLocation(), S.Partenza) >= S.Dist) {
			if (D.Tipo == EGmu::CaricaTripla && S.Passo < 2) {   // TRIPLA: si gira e riparte, ogni volta con meno preavviso
				S.Passo++; S.Fase = 0; S.T = (0.55f - 0.12f * S.Passo) * Fz; S.Dir = (Pl - F->GetActorLocation()).GetSafeNormal2D(); S.Dist = FMath::Clamp(FVector::Dist2D(F->GetActorLocation(), Pl) + 500.f, 900.f, 2200.f);
				const FVector A0(F->GetActorLocation().X, F->GetActorLocation().Y, Tz); GmuLinea(GM, A0, A0 + S.Dir * S.Dist, S.T + 0.8f); GmuGuarda(F, Pl, 0.f); GolaSfx(F, TEXT("Ruggito"), F->GetActorLocation(), 0.7f, 1.1f); }
			else { GmuAnim(F, { TEXT("Attack"), TEXT("Idle") }, 0.5f); Fine(D.Tipo == EGmu::CaricaTripla ? 1.6f : 1.1f); } } }
		break;
	case EGmu::Dita:   // le dita escono dalla terra lungo le linee segnate
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; } break; }
		{ bool bPreso = false; for (int32 i = 0; i + 1 < S.Punti.Num(); i += 2) { const FVector A0 = S.Punti[i], B0 = S.Punti[i + 1];
			for (int32 k = 1; k <= 4; k++) GM->SpawnVFX(TEXT("Mano_Gola"), FMath::Lerp(A0, B0, k / 4.f), FRotator(0, FMath::FRandRange(0.f, 360.f), 0), 0.25f, 0.6f, 0.6f);
			const FVector Q = FMath::ClosestPointOnSegment(FVector(Pl.X, Pl.Y, A0.Z), A0, B0); if (!bPreso && FVector::Dist2D(Q, Pl) < 85.f) bPreso = true; }
		  if (bPreso) GmuColpisci(F, P, EGolaAtk::Imparabile, D.Mul, Fl, FVector(0, 0, 450.f)); GolaSfx(F, TEXT("Fuoco_Freddo"), Pl, 0.8f, 0.7f); P->Kick(6.f, 0.3f); Fine(0.9f); }
		break;
	case EGmu::Salva:   // tre (cinque) fuochi fatui a ventaglio
		if (S.Fase == 0) { GmuGuarda(F, Pl, Dt, 12.f); if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; S.Passo = 0; } break; }
		if (S.T <= 0.f) { const int32 Ns = F->BossPhase >= 1 ? 5 : 3; if (S.Passo >= Ns) { Fine(0.6f); break; }
			FGolaAttackDef A; if (F->Def.Attacks.Num()) A = F->Def.Attacks[0]; A.Kind = EGolaAtk::Proiettile; A.Damage = GmuDanno(F) * D.Mul; GM->SpawnProjectile(F, A);
			const float Ang = (S.Passo - (Ns - 1) * 0.5f) * 14.f;
			for (TActorIterator<AGolaProjectile> It(F->GetWorld()); It; ++It) if (It->Owner_ == F && It->GetGameTimeSinceCreation() < 0.02f) It->Vel = FRotator(0, Ang, 0).RotateVector(It->Vel);
			S.Passo++; S.T = 0.16f; }
		break;
	case EGmu::Spazzata:   // un braccio enorme spazza un arco largo: si schiva rotolando o arretrando
		if (S.Fase == 0) { GmuGuarda(F, Pl, Dt, 6.f); if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; } break; }
		{ GM->SpawnVFX(TEXT("Fendente"), Fl + FVector(0, 0, 40.f), FRotator(0, F->GetActorRotation().Yaw + 90.f, 0), 1.6f + Rf / 120.f, 2.6f + Rf / 120.f, 0.35f);
		  const FVector Tp = (Pl - Fl).GetSafeNormal2D(); if (Dp <= Rf + 470.f && FVector::DotProduct(F->GetActorForwardVector(), Tp) > FMath::Cos(FMath::DegreesToRadians(85.f))) {
			const FVector Lat = FVector::CrossProduct(FVector::UpVector, F->GetActorForwardVector()); GmuColpisci(F, P, EGolaAtk::Pesante, D.Mul, Fl, Lat * 800.f + FVector(0, 0, 220.f)); }
		  GolaSfx(F, TEXT("Colpo_Metallo"), Fl, 0.8f, 0.6f); P->Kick(7.f, 0.25f); Fine(0.9f); }
		break;
	case EGmu::Martello:   // pugno a terra sul segno: danno ad area, poi il braccio resta piantato (punizione)
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; } break; }
		{ GM->SpawnVFX(TEXT("Onda_Urto"), S.Bersaglio, FRotator::ZeroRotator, 0.5f, 3.6f, 0.5f); GM->SpawnVFX(TEXT("Meteora"), S.Bersaglio + FVector(0, 0, 20.f), FRotator::ZeroRotator, 0.6f, 1.0f, 0.4f);
		  GolaSfx(F, TEXT("Esplosione"), S.Bersaglio, 1.1f, 0.7f); P->Kick(16.f, 0.45f);
		  if (FVector::Dist2D(S.Bersaglio, Pl) <= 340.f) GmuColpisci(F, P, EGolaAtk::Onda, D.Mul, S.Bersaglio, (Pl - S.Bersaglio).GetSafeNormal2D() * 500.f + FVector(0, 0, 600.f));
		  Fine(1.4f); }
		break;
	case EGmu::PioggiaOssa:   // l'ambiente: ossa e massi cadono dal soffitto sulle rune
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; } break; }
		{ bool bPreso = false; for (const FVector& Q : S.Punti) { GM->SpawnVFX(TEXT("Meteora"), Q + FVector(0, 0, 30.f), FRotator(0, FMath::FRandRange(0.f, 360.f), 0), 0.5f, 0.9f, 0.6f); if (FVector::Dist2D(Q, Pl) < 180.f) bPreso = true; }
		  if (bPreso) GmuColpisci(F, P, EGolaAtk::Imparabile, D.Mul, Pl + FVector(0, 0, 300.f), FVector::ZeroVector);
		  GolaSfx(F, TEXT("Esplosione"), Pl, 0.9f, 1.1f); P->Kick(9.f, 0.4f); Fine(0.6f); }
		break;
	case EGmu::Frusta:   // un ramo lunghissimo frusta la linea segnata: si schiva di lato
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; } break; }
		{ const FVector A0 = S.Punti[0], B0 = S.Punti[1]; for (int32 k = 1; k <= 5; k++) GM->SpawnVFX(TEXT("Fendente"), FMath::Lerp(A0, B0, k / 5.f) + FVector(0, 0, 50.f), FRotator(0, S.Dir.Rotation().Yaw + 90.f, 0), 0.6f, 1.0f, 0.25f);
		  const FVector Q = FMath::ClosestPointOnSegment(FVector(Pl.X, Pl.Y, A0.Z), A0, B0); if (FVector::Dist2D(Q, Pl) < 95.f) GmuColpisci(F, P, EGolaAtk::Pesante, D.Mul, Fl, FVector(-S.Dir.Y, S.Dir.X, 0.f) * 650.f + FVector(0, 0, 200.f));
		  GolaSfx(F, TEXT("Colpo_Carne"), Pl, 0.7f, 0.6f); P->Kick(6.f, 0.2f); Fine(0.8f); }
		break;
	case EGmu::Radici:   // le radici corrono a terra lungo la linea, un'onda che avanza: salta di lato o rotola al momento giusto
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; S.Dist = FMath::Max(S.Dist, 900.f); S.Passo = 0; S.bColpito = false; } break; }
		{   /* T scende sotto zero: -T = secondi dall inizio; fronte dell onda a 1300 cm/s */
		  const float Fr = FMath::Min(1300.f * (-S.T), S.Dist); const int32 Ns = FMath::FloorToInt(Fr / 160.f);
		  while (S.Passo < Ns) { S.Passo++; GM->SpawnVFX(TEXT("Mano_Gola"), S.Partenza + S.Dir * (S.Passo * 160.f), FRotator(0, FMath::FRandRange(0.f, 360.f), 0), 0.25f, 0.55f, 0.55f); }
		  const FVector Fp = S.Partenza + S.Dir * Fr; if (!S.bColpito && FVector::Dist2D(Fp, Pl) < 120.f) { S.bColpito = true; GmuColpisci(F, P, EGolaAtk::Onda, D.Mul, Fp, FVector(0, 0, 650.f)); }
		  if (Fr >= S.Dist) Fine(0.9f); }
		break;
	case EGmu::Gabbia:   // 1) l'anello di rovi esplode (chi è sull'anello prende danno) 2) 0,7 s dopo esplode il centro: esci dal varco
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 0.7f; S.bColpito = false;
				for (const FVector& Q : S.Punti) GM->SpawnVFX(TEXT("Mano_Gola"), Q, FRotator(0, FMath::FRandRange(0.f, 360.f), 0), 0.35f, 0.7f, 1.0f);
				bool bSu = false; for (const FVector& Q : S.Punti) if (FVector::Dist2D(Q, Pl) < 110.f) bSu = true; if (bSu) GmuColpisci(F, P, EGolaAtk::Imparabile, D.Mul * 0.6f, Pl, FVector(0, 0, 300.f)); } break; }
		if (S.T <= 0.f) { GM->SpawnVFX(TEXT("Onda_Urto"), S.Bersaglio, FRotator::ZeroRotator, 0.5f, 3.4f, 0.5f); for (int32 k = 0; k < 6; k++) GM->SpawnVFX(TEXT("Mano_Gola"), S.Bersaglio + FRotator(0, k * 60.f, 0).Vector() * 160.f, FRotator::ZeroRotator, 0.4f, 0.8f, 0.8f);
			GolaSfx(F, TEXT("Esplosione"), S.Bersaglio, 1.f, 0.7f); P->Kick(12.f, 0.4f);
			if (FVector::Dist2D(S.Bersaglio, Pl) < 360.f) GmuColpisci(F, P, EGolaAtk::Imparabile, D.Mul, S.Bersaglio, FVector(0, 0, 700.f));
			Fine(1.2f); }
		break;
	case EGmu::Soffio:   // fiamme a ventaglio che spazzano da un lato all'altro per 1,4 s: mettiti dietro di lui
		if (S.Fase == 0) { GmuGuarda(F, Pl, Dt, 8.f); if (S.T <= 0.f) { S.Fase = 1; S.T = 1.4f; S.Dir = F->GetActorForwardVector().GetSafeNormal2D(); } break; }
		{ const float U = 1.f - FMath::Clamp(S.T / 1.4f, 0.f, 1.f); const float Ang = FMath::Lerp(-55.f, 55.f, U) * S.Passo; const FVector Dd = FRotator(0, Ang, 0).RotateVector(S.Dir);
		  F->SetActorRotation(FRotator(0, Dd.Rotation().Yaw, 0));
		  static float GmuFiammaT = 0.f; if ((GmuFiammaT -= Dt) <= 0.f) { GmuFiammaT = 0.07f; for (int32 k = 1; k <= 3; k++) GM->SpawnVFX(TEXT("Colonna_Fuoco"), FVector(Fl.X, Fl.Y, Tz) + Dd * (Rf + k * 220.f), FRotator::ZeroRotator, 0.25f + k * 0.08f, 0.45f + k * 0.1f, 0.35f); }
		  const FVector Tp = (Pl - Fl).GetSafeNormal2D(); S.Dist -= Dt;
		  if (Dp < Rf + 780.f && FVector::DotProduct(Tp, Dd) > FMath::Cos(FMath::DegreesToRadians(17.f)) && S.Dist <= 0.f) { S.Dist = 0.25f; if (GmuColpisci(F, P, EGolaAtk::Onda, D.Mul, Fl, Tp * 250.f)) P->AccumulaStato(1, 20.f); }
		  if (S.T <= 0.f) Fine(1.0f); }
		break;
	case EGmu::AnelliMulti:   // tre anelli uno dopo l'altro, a ritmo: rotola nell'istante in cui ti raggiungono
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; S.Passo = 0; S.Dist = 0.f; S.bColpito = false; } break; }
		{ const float El = -S.T; const int32 Na = F->BossPhase >= 1 ? 4 : 3; const float Gap = 0.75f * Fz;
		  if (S.Passo < Na && El >= S.Passo * Gap) { GM->SpawnVFX(TEXT("Onda_Urto"), FVector(Fl.X, Fl.Y, Tz), FRotator::ZeroRotator, 0.5f, (Rf + 950.f) / 100.f, 0.6f); GolaSfx(F, TEXT("Esplosione"), Fl, 0.7f, 0.6f + 0.15f * S.Passo); P->Kick(5.f, 0.2f); S.Passo++; S.bColpito = false; }
		  const float Ea = El - (S.Passo - 1) * Gap; const float Rr = Rf + 950.f * FMath::Clamp(Ea / 0.6f, 0.f, 1.f);
		  if (S.Passo > 0 && !S.bColpito && Ea <= 0.6f && FMath::Abs(Dp - Rr) < 75.f) { S.bColpito = true; GmuColpisci(F, P, EGolaAtk::Onda, D.Mul, Fl, (Pl - Fl).GetSafeNormal2D() * 500.f + FVector(0, 0, 220.f)); }
		  if (S.Passo >= Na && Ea > 0.6f) Fine(0.9f); }
		break;
	case EGmu::Risucchio:   // 1,8 s di risucchio verso la bocca (si resiste correndo via), poi il morso chiude tutto attorno
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 1.8f; } break; }
		{ const FVector Vv = (Fl - Pl).GetSafeNormal2D(); if (Dp > Rf + 60.f) P->AddActorWorldOffset(Vv * 330.f * Dt, true);
		  static float GmuVento = 0.f; if ((GmuVento -= Dt) <= 0.f) { GmuVento = 0.2f; GM->SpawnVFX(TEXT("Onda_Urto"), FVector(Fl.X, Fl.Y, Tz), FRotator::ZeroRotator, (Rf + 900.f) / 100.f, 0.3f, 0.4f); }
		  if (S.T <= 0.f) { GmuAnim(F, { TEXT("Attack2"), TEXT("Attack") }, 0.6f); GM->SpawnVFX(TEXT("Onda_Urto"), FVector(Fl.X, Fl.Y, Tz), FRotator::ZeroRotator, 0.4f, (Rf + 330.f) / 100.f, 0.4f); GolaSfx(F, TEXT("Colpo_Carne"), Fl, 1.2f, 0.5f); P->Kick(14.f, 0.4f);
			if (Dp < Rf + 330.f) GmuColpisci(F, P, EGolaAtk::Imparabile, D.Mul, Fl, (Pl - Fl).GetSafeNormal2D() * 900.f + FVector(0, 0, 400.f));
			Fine(1.2f); } }
		break;
	case EGmu::Sguardo:   // cono di pietrificazione: ti salvi se qualcosa ti copre o se gli dai le spalle
		if (S.Fase == 0) { GmuGuarda(F, Pl, Dt, 6.f); if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; } break; }
		{ const FVector Tp = (Pl - Fl).GetSafeNormal2D(); FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(F); Q.AddIgnoredActor(P);
		  const bool bCoperto = F->GetWorld()->LineTraceSingleByChannel(H, Fl + FVector(0, 0, 80.f), Pl + FVector(0, 0, 40.f), ECC_WorldStatic, Q);
		  const bool bSpalle = FVector::DotProduct(P->GetActorForwardVector().GetSafeNormal2D(), -Tp) < -0.3f;
		  GM->SpawnVFX(TEXT("Fendente"), Fl + FVector(0, 0, 80.f), FRotator(0, F->GetActorRotation().Yaw + 90.f, 0), 2.0f, 4.0f, 0.4f);
		  if (Dp < 1500.f && FVector::DotProduct(F->GetActorForwardVector(), Tp) > 0.5f && !bCoperto && !bSpalle) { if (GmuColpisci(F, P, EGolaAtk::Imparabile, D.Mul, Fl, FVector::ZeroVector)) { P->AccumulaStato(2, 80.f); GM->Msg(TEXT("Le gambe diventano pietra...")); } }
		  else GM->Msg(TEXT("Lo sguardo ti manca.")); Fine(1.1f); }
		break;
	case EGmu::Eco:   // segna dove sei stato (5 punti in 1,5 s), poi i punti esplodono uno dopo l'altro: ieri ti colpisce
		if (S.Fase == 0) { S.Dist -= Dt; if (S.Dist <= 0.f && S.Punti.Num() < 5) { S.Dist = 0.3f; const FVector Q(Pl.X, Pl.Y, Tz); S.Punti.Add(Q); GmuRuna(GM, Q, 160.f, 2.6f); }
			if (S.Punti.Num() >= 5) { S.Fase = 1; S.T = 0.4f; S.Passo = 0; } break; }
		if (S.T <= 0.f) { if (S.Passo >= S.Punti.Num()) { Fine(0.8f); break; }
			const FVector Q = S.Punti[S.Passo++]; GM->SpawnVFX(TEXT("Colonna_Fuoco_Freddo"), Q, FRotator::ZeroRotator, 0.5f, 0.9f, 0.5f); GolaSfx(F, TEXT("Fuoco_Freddo"), Q, 0.7f, 1.2f);
			if (FVector::Dist2D(Q, Pl) < 170.f) GmuColpisci(F, P, EGolaAtk::Imparabile, D.Mul * 0.6f, Q, FVector(0, 0, 400.f)); S.T = 0.18f; }
		break;
	case EGmu::Tuffo:   // sparisce sotto terra, la scia di polvere corre verso di te, riemerge sotto i tuoi piedi con un'esplosione
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 1.3f; S.Passo = 0; F->SetActorHiddenInGame(true); F->SetActorEnableCollision(false); F->GetCharacterMovement()->StopMovementImmediately(); F->GetCharacterMovement()->SetMovementMode(MOVE_Flying);   /* (30 nov) senza collisione e con la gravita sprofondava sotto il pavimento (Bakunawa spariva) */
				GM->SpawnVFX(TEXT("Onda_Urto"), FVector(Fl.X, Fl.Y, Tz), FRotator::ZeroRotator, 0.4f, 2.4f, 0.4f); GolaSfx(F, TEXT("Esplosione"), Fl, 0.7f, 1.3f); } break; }
		if (S.Passo == 0) {   // corre sotto terra verso di te (lascia una scia), 0,45 s prima di uscire segna il punto
			const FVector To = Pl - F->GetActorLocation(); const float Mp = FMath::Min(To.Size2D(), 1500.f * Dt); F->AddActorWorldOffset(FVector(To.GetSafeNormal2D() * Mp), false);
			static float GmuScia = 0.f; if ((GmuScia -= Dt) <= 0.f) { GmuScia = 0.12f; GM->SpawnVFX(TEXT("Onda_Urto"), FVector(F->GetActorLocation().X, F->GetActorLocation().Y, Tz), FRotator::ZeroRotator, 0.2f, 0.7f, 0.4f); }
			if (S.T <= 0.45f) { S.Passo = 1; S.Bersaglio = FVector(F->GetActorLocation().X, F->GetActorLocation().Y, Tz); GmuRuna(GM, S.Bersaglio, 300.f, 0.5f); GolaSfx(F, TEXT("Passo"), S.Bersaglio, 1.f, 0.5f); } break; }
		if (S.T <= 0.f) { F->SetActorLocation(FVector(F->GetActorLocation().X, F->GetActorLocation().Y, S.Bersaglio.Z + F->GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 5.f)); F->GetCharacterMovement()->SetMovementMode(MOVE_Walking); F->SetActorHiddenInGame(false); F->SetActorEnableCollision(true); GmuAnim(F, { TEXT("Attack2"), TEXT("Attack") }, 0.6f);   /* riemerge sul pavimento */
			GM->SpawnVFX(TEXT("Onda_Urto"), S.Bersaglio, FRotator::ZeroRotator, 0.5f, 3.4f, 0.5f); GM->SpawnVFX(TEXT("Meteora"), S.Bersaglio, FRotator::ZeroRotator, 0.6f, 1.1f, 0.5f); GolaSfx(F, TEXT("Esplosione"), S.Bersaglio, 1.1f, 0.8f); P->Kick(13.f, 0.4f);
			if (FVector::Dist2D(S.Bersaglio, Pl) < 320.f) GmuColpisci(F, P, EGolaAtk::Onda, D.Mul, S.Bersaglio, (Pl - S.Bersaglio).GetSafeNormal2D() * 400.f + FVector(0, 0, 750.f));
			Fine(1.1f); }
		break;
	case EGmu::Giravolta:   // la coda gira tutto attorno: 360 gradi, si schiva solo rotolando o stando lontani
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; } break; }
		{ GM->SpawnVFX(TEXT("Lame_Orbitanti"), Fl, FRotator::ZeroRotator, 1.0f + Rf / 150.f, 1.8f + Rf / 150.f, 0.4f, 900.f, F); GolaSfx(F, TEXT("Colpo_Metallo"), Fl, 0.8f, 0.7f);
		  if (Dp < Rf + 380.f) GmuColpisci(F, P, EGolaAtk::Pesante, D.Mul, Fl, (Pl - Fl).GetSafeNormal2D() * 850.f + FVector(0, 0, 250.f)); Fine(0.8f); }
		break;
	case EGmu::Pozze:   // sputa veleno: le pozze restano a terra 6 s e fanno male finché ci stai dentro
		if (S.Fase == 0) { GmuGuarda(F, Pl, Dt, 10.f); if (S.T <= 0.f) { S.Fase = 1; S.T = 0.f; } break; }
		{ TArray<FGmuPozza>& Pz = GmuPozze.FindOrAdd(F); const float Ora = F->GetWorld()->GetTimeSeconds();
		  for (const FVector& Q : S.Punti) { FGmuPozza Nq; Nq.P = Q; Nq.Fine = Ora + 6.f; Pz.Add(Nq); GmuRuna(GM, Q, 170.f, 6.f); GM->SpawnVFX(TEXT("Sfera"), Q + FVector(0, 0, 10.f), FRotator::ZeroRotator, 0.6f, 1.4f, 0.5f); }
		  GolaSfx(F, TEXT("Fuoco_Freddo"), Fl, 0.8f, 0.6f); Fine(0.6f); }
		break;
	case EGmu::Ruggito:   // anello che si allarga dal padrone: si salta dentro rotolando al momento giusto
		if (S.Fase == 0) { if (S.T <= 0.f) { S.Fase = 1; S.T = 0.45f; S.bColpito = false; GM->SpawnVFX(TEXT("Onda_Urto"), FVector(Fl.X, Fl.Y, Tz), FRotator::ZeroRotator, 0.5f, (Rf + 650.f) / 100.f, 0.45f); GolaSfx(F, TEXT("Ruggito"), Fl, 1.2f, 0.5f); P->Kick(8.f, 0.5f); } break; }
		{ const float Rr = FMath::Lerp(Rf, Rf + 650.f, 1.f - FMath::Clamp(S.T / 0.45f, 0.f, 1.f));
		  if (!S.bColpito && FMath::Abs(Dp - Rr) < 70.f) { S.bColpito = true; GmuColpisci(F, P, EGolaAtk::Onda, D.Mul, Fl, (Pl - Fl).GetSafeNormal2D() * 900.f + FVector(0, 0, 250.f)); }
		  if (S.T <= 0.f) Fine(0.7f); }
		break;
	default: Fine(0.5f); break;   /* tipo senza codice: non restare mai bloccato */
	}
	return true;
}
