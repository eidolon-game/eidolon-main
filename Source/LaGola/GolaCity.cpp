// ============================================================================
//  SOGLIA, LA CITTÀ GRANDE (5 nov 2026)
//  - Pianta fissa (seme 1717): uguale per tutti. ~280 x 280 m attorno alla piazza originale, che resta com'era.
//  - Strade a griglia (una ogni 24 m), quartieri, mura con 4 porte. Case di riempimento con ISTANZE (HISM): centinaia di case = poche chiamate.
//  - Edifici speciali (castello, caserma, scuola, negozi, bassifondi, piaceri...) con porta, insegna e lanterna: ci si entra.
//  - Folla: ~700 abitanti simulati (500 comuni + 200 con routine precise). Solo i 40 più vicini hanno un corpo; gli altri sono un punto sulla mappa.
//  - Si possono colpire e uccidere: un testimone chiama la Vigilanza (AddCrime), le guardie ti attaccano.
// ============================================================================
#include "GolaGameMode.h"
#include "GolaMemoria.h"
#include "GolaAnimInstance.h"
#include "GolaCharacter.h"
#include "GolaAudio.h"
#include "GolaFoe.h"
#include "GolaFamiliar.h"
#include "EngineUtils.h"
#include "Camera/PlayerCameraManager.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/SkeletalMeshActor.h"
#include "Animation/AnimSequence.h"
#include "Animation/Skeleton.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/PackageName.h"
UStaticMesh* GolaEnvMesh(const FString& Nome);   // GolaAssetReali.cpp: modello fotografico Poly Haven se c'è, altrimenti il vecchio kit

void GolaGroundRig(ASkeletalMeshActor* SA, float GroundZ);

namespace {
	constexpr float CS = 2400.f;          // passo della griglia (24 m): strada sulle linee, isolato in mezzo
	constexpr int32 NN = 12;              // nodi per lato (11 isolati)
	[[maybe_unused]] FVector NodeW(int32 i, int32 j) { return FVector((i - 5.5f) * CS, (j - 5.5f) * CS, 0.f); }
	[[maybe_unused]] FVector CellW(int32 i, int32 j) { return NodeW(i, j) + FVector(CS * 0.5f, CS * 0.5f, 0.f); }
	[[maybe_unused]] bool InCore(const FVector& C) { return C.X > -3400.f && C.X < 3400.f && C.Y > -3000.f && C.Y < 4000.f; }   // piazza originale + Gola: non si tocca

	struct FLand { const TCHAR* Kind; const TCHAR* Label; int32 Ci, Cj; FVector Size; FLinearColor Wall; };
	// edifici speciali: quartiere per quartiere (celle 0..10; la piazza è il centro 4..6)
	static const FLand GLand[] = {
		// CASTELLO E CORTE (nord-ovest)
		{ TEXT("castello"), TEXT("Castello del Re"), 1, 9, FVector(14, 12, 6), FLinearColor(0.55f, 0.53f, 0.5f) },
		{ TEXT("giardini"), TEXT("Giardini della Regina"), 2, 9, FVector(8, 8, 1), FLinearColor(0.3f, 0.45f, 0.25f) },
		{ TEXT("tribunale"), TEXT("Palazzo di Giustizia"), 3, 8, FVector(8, 6, 3.4f), FLinearColor(0.6f, 0.58f, 0.55f) },
		{ TEXT("banca"), TEXT("Banco dei Cambiavalute"), 4, 8, FVector(6, 5, 3), FLinearColor(0.55f, 0.5f, 0.42f) },
		// MILIZIA (ovest)
		{ TEXT("caserma"), TEXT("Caserma della Vigilanza"), 0, 6, FVector(9, 6, 3.2f), FLinearColor(0.4f, 0.38f, 0.36f) },
		{ TEXT("addestramento"), TEXT("Campo d'addestramento delle guardie"), 1, 6, FVector(10, 9, 0.3f), FLinearColor(0.45f, 0.4f, 0.3f) },
		{ TEXT("mercenari"), TEXT("Sala dei Mercenari — assolda un compagno"), 1, 5, FVector(7, 6, 3), FLinearColor(0.35f, 0.25f, 0.18f) },
		{ TEXT("arena"), TEXT("Arena — combattimenti e scommesse"), 0, 4, FVector(12, 12, 2.2f), FLinearColor(0.5f, 0.42f, 0.32f) },
		// SAPERE (sud-ovest)
		{ TEXT("scuola"), TEXT("Scuola dei Discensori — istruttori delle abilità"), 1, 2, FVector(10, 7, 3.4f), FLinearColor(0.45f, 0.42f, 0.38f) },
		{ TEXT("biblioteca"), TEXT("Biblioteca Arcana — libri di magia"), 2, 2, FVector(7, 6, 3.8f), FLinearColor(0.35f, 0.32f, 0.45f) },
		{ TEXT("guaritore"), TEXT("Casa del Guaritore"), 2, 3, FVector(5, 5, 2.6f), FLinearColor(0.7f, 0.68f, 0.6f) },
		{ TEXT("cimitero"), TEXT("Cimitero e cappella"), 3, 1, FVector(10, 8, 0.4f), FLinearColor(0.3f, 0.3f, 0.3f) },
		// MERCATO (est): i negozi di Skyrim e Dark Cloud
		{ TEXT("emporio"), TEXT("Emporio — generi vari"), 8, 6, FVector(6, 5, 2.8f), FLinearColor(0.5f, 0.38f, 0.25f) },
		{ TEXT("armaiolo"), TEXT("Armaiolo — armature"), 9, 6, FVector(6, 5, 2.8f), FLinearColor(0.32f, 0.3f, 0.3f) },
		{ TEXT("frecciaio"), TEXT("Frecciaio — archi e frecce"), 10, 6, FVector(5, 4, 2.6f), FLinearColor(0.42f, 0.32f, 0.2f) },
		{ TEXT("gioielliere"), TEXT("Gioielliere — anelli, amuleti, gemme"), 8, 5, FVector(5, 4, 2.6f), FLinearColor(0.5f, 0.45f, 0.55f) },
		{ TEXT("sarto"), TEXT("Sartoria — abiti"), 9, 5, FVector(5, 4, 2.6f), FLinearColor(0.55f, 0.35f, 0.4f) },
		{ TEXT("alchimista"), TEXT("Alchimista — pozioni"), 10, 5, FVector(5, 4, 2.6f), FLinearColor(0.3f, 0.45f, 0.35f) },
		{ TEXT("accessori"), TEXT("L'Occhio di Vetro — pietre e sigilli per le armi"), 8, 4, FVector(5, 4, 2.6f), FLinearColor(0.38f, 0.3f, 0.45f) },
		{ TEXT("bazar"), TEXT("Bazar — acqua, pane, polveri"), 9, 4, FVector(5, 4, 2.4f), FLinearColor(0.55f, 0.45f, 0.3f) },
		{ TEXT("alimentari"), TEXT("Mercato alimentare"), 10, 4, FVector(9, 7, 1.2f), FLinearColor(0.5f, 0.4f, 0.28f) },
		{ TEXT("baba"), TEXT("Baba — animali esotici e famigli"), 9, 3, FVector(7, 6, 3.0f), FLinearColor(0.35f, 0.5f, 0.35f) },
		{ TEXT("pegni"), TEXT("Banco dei Pegni"), 8, 3, FVector(4, 4, 2.4f), FLinearColor(0.4f, 0.35f, 0.3f) },
		{ TEXT("stalla_grande"), TEXT("Scuderia e carri"), 10, 3, FVector(8, 6, 2.4f), FLinearColor(0.35f, 0.22f, 0.12f) },
		// ARTIGIANI (nord-est)
		{ TEXT("fabbri"), TEXT("Via dei Fabbri — forge"), 8, 8, FVector(8, 5, 2.8f), FLinearColor(0.3f, 0.28f, 0.28f) },
		{ TEXT("panetteria"), TEXT("Forno"), 7, 8, FVector(5, 4, 2.4f), FLinearColor(0.6f, 0.5f, 0.35f) },
		{ TEXT("macelleria"), TEXT("Macelleria"), 9, 8, FVector(5, 4, 2.4f), FLinearColor(0.5f, 0.3f, 0.28f) },
		{ TEXT("birrificio"), TEXT("Birrificio"), 9, 9, FVector(7, 6, 3.2f), FLinearColor(0.42f, 0.3f, 0.18f) },
		{ TEXT("mulino"), TEXT("Mulino"), 10, 9, FVector(5, 5, 4.5f), FLinearColor(0.5f, 0.42f, 0.32f) },
		{ TEXT("conceria"), TEXT("Conceria"), 10, 8, FVector(6, 5, 2.4f), FLinearColor(0.4f, 0.32f, 0.22f) },
		{ TEXT("teatro"), TEXT("Teatro dei Bardi"), 7, 9, FVector(9, 8, 3.6f), FLinearColor(0.55f, 0.35f, 0.3f) },
		// BASSIFONDI (sud-est)
		{ TEXT("covo"), TEXT("Covo dei Ladri — ricettatore"), 9, 1, FVector(6, 5, 2.2f), FLinearColor(0.2f, 0.18f, 0.16f) },
		{ TEXT("mercatonero"), TEXT("Mercato Nero"), 10, 1, FVector(8, 6, 1.6f), FLinearColor(0.22f, 0.15f, 0.25f) },
		{ TEXT("fumeria"), TEXT("Fumeria"), 9, 2, FVector(5, 4, 2.2f), FLinearColor(0.25f, 0.22f, 0.2f) },
		{ TEXT("bisca"), TEXT("Bisca — dadi e carte"), 10, 2, FVector(6, 5, 2.4f), FLinearColor(0.3f, 0.2f, 0.15f) },
		// AREA DEI PIACERI (sud)
		{ TEXT("bagni"), TEXT("Bagni pubblici"), 6, 1, FVector(9, 7, 2.8f), FLinearColor(0.6f, 0.58f, 0.55f) },
		{ TEXT("ballo"), TEXT("Sala da ballo della Lanterna Rossa"), 7, 1, FVector(7, 6, 3.2f), FLinearColor(0.55f, 0.2f, 0.22f) },
		{ TEXT("piacere"), TEXT("La Casa del Peccato"), 7, 2, FVector(7, 6, 3.4f), FLinearColor(0.5f, 0.18f, 0.3f) },
		// POPOLO (sud): la casa del protagonista è vicino alla piazza
		{ TEXT("canne"), TEXT("Bottega delle Canne — canne da pesca"), 1, 1, FVector(4, 4, 2.4f), FLinearColor(0.4f, 0.32f, 0.2f) },
		{ TEXT("pesca"), TEXT("Stagno del Sale — si pesca solo con la canna"), 0, 1, FVector(26, 22, 0.2f), FLinearColor(0.15f, 0.25f, 0.3f) },
		{ TEXT("taverna"), TEXT("Taverna del Mulo Zoppo — alcol e piatti della Gola"), 5, 2, FVector(8, 6, 3.0f), FLinearColor(0.38f, 0.26f, 0.15f) },
		{ TEXT("casa_mia"), TEXT("Casa tua"), 3, 3, FVector(6, 5, 2.8f), FLinearColor(0.45f, 0.38f, 0.3f) },
		{ TEXT("orfanotrofio"), TEXT("Ospizio della Gola"), 4, 1, FVector(8, 6, 3), FLinearColor(0.5f, 0.48f, 0.42f) },
		{ TEXT("municipio"), TEXT("Municipio — bandi e permessi"), 6, 8, FVector(8, 6, 3.4f), FLinearColor(0.55f, 0.52f, 0.46f) },
	};
	// mestieri della folla (tutti adulti). Luoghi della routine: 0 casa, 1 lavoro, 2 locanda, 3 tempio, 4 mercato, 5 piazza, 6 bassifondi, 7 piaceri, 8 arena
	struct FRole { const TCHAR* Nome; int32 Count; const TCHAR* Work; float Day0, Day1; bool bNight; };
	static const FRole GPrecise[] = {
		{ TEXT("Re"), 1, TEXT("castello"), 8.f, 20.f, false }, { TEXT("Regina"), 1, TEXT("castello"), 8.5f, 21.f, false }, { TEXT("Principe"), 1, TEXT("castello"), 10.f, 23.f, false },
		{ TEXT("Principessa"), 1, TEXT("giardini"), 9.f, 19.f, false }, { TEXT("Ciambellano"), 1, TEXT("castello"), 6.5f, 22.f, false }, { TEXT("Capitano della Vigilanza"), 1, TEXT("caserma"), 6.f, 20.f, false },
		{ TEXT("Guardia reale"), 14, TEXT("castello"), 6.f, 18.f, false }, { TEXT("Guardia reale (notte)"), 6, TEXT("castello"), 18.f, 6.f, true },
		{ TEXT("Guardia cittadina"), 22, TEXT("caserma"), 7.f, 19.f, false }, { TEXT("Guardia di ronda (notte)"), 10, TEXT("caserma"), 19.f, 7.f, true }, { TEXT("Recluta"), 16, TEXT("addestramento"), 6.f, 17.f, false }, { TEXT("Soldato di leva"), 14, TEXT("addestramento"), 6.f, 17.f, false }, { TEXT("Allievo Discensore"), 10, TEXT("addestramento"), 6.f, 17.f, false }, { TEXT("Arciere della Gendarmeria"), 8, TEXT("tiro_arco"), 6.f, 17.f, false },
		{ TEXT("Fabbro"), 7, TEXT("fabbri"), 6.f, 18.f, false }, { TEXT("Mercenario"), 15, TEXT("mercenari"), 10.f, 22.f, false }, { TEXT("Gladiatore"), 5, TEXT("arena"), 12.f, 22.f, false },
		{ TEXT("Mercante"), 20, TEXT("emporio"), 8.f, 18.f, false }, { TEXT("Fornaio"), 4, TEXT("panetteria"), 4.f, 12.f, false }, { TEXT("Macellaio"), 3, TEXT("macelleria"), 6.f, 15.f, false },
		{ TEXT("Birraio"), 3, TEXT("birrificio"), 7.f, 17.f, false }, { TEXT("Mugnaio"), 2, TEXT("mulino"), 5.f, 15.f, false }, { TEXT("Sarta"), 3, TEXT("sarto"), 8.f, 18.f, false },
		{ TEXT("Gioielliere"), 2, TEXT("gioielliere"), 9.f, 18.f, false }, { TEXT("Alchimista"), 3, TEXT("alchimista"), 9.f, 19.f, false }, { TEXT("Bibliotecario"), 2, TEXT("biblioteca"), 8.f, 20.f, false },
		{ TEXT("Maestro della Scuola"), 5, TEXT("scuola"), 7.f, 17.f, false }, { TEXT("Allievo discensore"), 12, TEXT("scuola"), 7.f, 15.f, false }, { TEXT("Lume del Concilio (sacerdote)"), 5, TEXT("temple"), 5.f, 20.f, false }, { TEXT("Accolito dei Ceri"), 6, TEXT("temple"), 5.5f, 19.5f, false }, { TEXT("Banditore"), 2, TEXT("municipio"), 8.f, 18.f, false }, { TEXT("Boia"), 1, TEXT("tribunale"), 9.f, 15.f, false },
		{ TEXT("Guaritrice"), 3, TEXT("guaritore"), 7.f, 19.f, false }, { TEXT("Oste"), 3, TEXT("inn"), 11.f, 2.f, true }, { TEXT("Taverniere"), 2, TEXT("taverna"), 12.f, 3.f, true }, { TEXT("Cuoco della taverna"), 3, TEXT("taverna"), 10.f, 23.f, false }, { TEXT("Cameriera"), 4, TEXT("taverna"), 11.f, 23.f, false }, { TEXT("Pescatore"), 6, TEXT("pesca"), 4.5f, 13.f, false }, { TEXT("Banchiere"), 2, TEXT("banca"), 9.f, 17.f, false },
		{ TEXT("Giudice"), 2, TEXT("tribunale"), 9.f, 16.f, false }, { TEXT("Bardo"), 4, TEXT("teatro"), 16.f, 1.f, true }, { TEXT("Ballerina"), 4, TEXT("ballo"), 18.f, 3.f, true },
		{ TEXT("Cortigiana"), 4, TEXT("piacere"), 19.f, 4.f, true }, { TEXT("Ladro"), 8, TEXT("covo"), 20.f, 5.f, true }, { TEXT("Ricettatore"), 2, TEXT("covo"), 14.f, 3.f, true },
		{ TEXT("Mercante del mercato nero"), 3, TEXT("mercatonero"), 21.f, 5.f, true }, { TEXT("Biscazziere"), 2, TEXT("bisca"), 18.f, 4.f, true }, { TEXT("Becchino"), 2, TEXT("cimitero"), 6.f, 16.f, false },
		{ TEXT("Stalliere"), 2, TEXT("stalla_grande"), 5.f, 17.f, false },
	};
	static const FRole GGeneric[] = {
		{ TEXT("Popolano"), 100, TEXT("alimentari"), 8.f, 17.f, false }, { TEXT("Contadino"), 60, TEXT("campo"), 5.f, 17.5f, false }, { TEXT("Contadina"), 25, TEXT("orto"), 6.f, 14.f, false }, { TEXT("Pastore"), 8, TEXT("campo"), 6.f, 18.f, false },
		{ TEXT("Artigiano"), 32, TEXT("bottega"), 7.f, 19.f, false }, { TEXT("Discensore"), 24, TEXT("mercenari"), 9.f, 20.f, false }, { TEXT("Facchino"), 40, TEXT("alimentari"), 6.f, 16.f, false }, { TEXT("Lavandaia"), 30, TEXT("Lavatoio pubblico"), 7.f, 15.f, false },
		{ TEXT("Operaio"), 45, TEXT("conceria"), 6.f, 17.f, false }, { TEXT("Venditore ambulante"), 40, TEXT("bazar"), 8.f, 19.f, false }, { TEXT("Pellegrino"), 30, TEXT("temple"), 9.f, 18.f, false },
		{ TEXT("Mendicante"), 25, TEXT("pegni"), 7.f, 21.f, false }, { TEXT("Tossico"), 20, TEXT("fumeria"), 14.f, 5.f, true }, { TEXT("Criminale"), 25, TEXT("covo"), 16.f, 4.f, true },
		{ TEXT("Garzone"), 30, TEXT("fabbri"), 6.f, 16.f, false },
	};
	static const TCHAR* GNomiM[] = { TEXT("Aldric"), TEXT("Bertel"), TEXT("Corvo"), TEXT("Dario"), TEXT("Egon"), TEXT("Falco"), TEXT("Gorran"), TEXT("Ilvo"), TEXT("Jorek"), TEXT("Lodo"), TEXT("Marek"), TEXT("Nando"), TEXT("Orsino"), TEXT("Pietro"), TEXT("Rurik"), TEXT("Sandro"), TEXT("Tobia"), TEXT("Ulmo"), TEXT("Varo"), TEXT("Zeno") };
	static const TCHAR* GNomiF[] = { TEXT("Ada"), TEXT("Brina"), TEXT("Celia"), TEXT("Dalia"), TEXT("Elsa"), TEXT("Fiora"), TEXT("Greta"), TEXT("Ilda"), TEXT("Jenna"), TEXT("Lina"), TEXT("Mira"), TEXT("Nives"), TEXT("Olga"), TEXT("Petra"), TEXT("Rada"), TEXT("Selva"), TEXT("Tilde"), TEXT("Una"), TEXT("Vera"), TEXT("Zelda") };
	static const TCHAR* GCognomi[] = { TEXT("di Soglia"), TEXT("Pietranera"), TEXT("del Guado"), TEXT("Salbruno"), TEXT("Mezzacorda"), TEXT("Ferrovecchio"), TEXT("dell'Argano"), TEXT("Cenere"), TEXT("Lunafonda"), TEXT("Sette Pozzi") };
	bool IsFemaleRole(const FString& R) { return R == TEXT("Regina") || R == TEXT("Principessa") || R == TEXT("Sarta") || R == TEXT("Guaritrice") || R == TEXT("Ballerina") || R == TEXT("Cortigiana") || R == TEXT("Lavandaia") || R == TEXT("Cameriera") || R == TEXT("Contadina"); }
	FString HourStr(float H) { H = FMath::Fmod(H + 24.f, 24.f); const int32 Hh = (int32)H, Mm = FMath::RoundToInt((H - Hh) * 60.f) % 60; return FString::Printf(TEXT("%02d:%02d"), Hh, Mm); }
}

// BABA: animali esotici da comprare come famigli. Ogni specie usa uno dei comportamenti dei famigli (esploratore, luce e cura, combattente) con il suo nome e il suo prezzo.
struct FBabaSp { const TCHAR* Nome; uint8 Kind; int32 Prezzo; const TCHAR* Desc; FLinearColor Col; };
static const FBabaSp GBaba[] = {
	{ TEXT("Gufo delle nevi"), 0, 220, TEXT("Vede al buio e ti indica le casse. Esploratore."), FLinearColor(0.9f, 0.9f, 0.95f) },
	{ TEXT("Pappagallo dei Mari Pensili"), 0, 260, TEXT("Ripete quello che sente: ti avvisa dei mimic. Esploratore."), FLinearColor(0.2f, 0.75f, 0.3f) },
	{ TEXT("Falena lunare"), 1, 240, TEXT("Una luce che non si spegne e cura piano. Luce e cura."), FLinearColor(0.7f, 0.8f, 1.f) },
	{ TEXT("Medusa d'aria"), 1, 320, TEXT("Galleggia, brilla, ti rimargina le ferite. Luce e cura."), FLinearColor(0.85f, 0.5f, 0.9f) },
	{ TEXT("Volpe a due code"), 2, 380, TEXT("Morde chi ti morde. Combattente."), FLinearColor(0.95f, 0.5f, 0.15f) },
	{ TEXT("Furetto delle caldere"), 2, 300, TEXT("Piccolo, cattivo, resistente al fuoco. Combattente."), FLinearColor(0.6f, 0.4f, 0.25f) },
	{ TEXT("Serpente piumato"), 2, 520, TEXT("Avvelena e si prende un colpo per te. Combattente."), FLinearColor(0.2f, 0.7f, 0.7f) },
	{ TEXT("Draghetto di brace"), 2, 1200, TEXT("Rarissimo. Sputa scintille, ti protegge dal primo colpo imparabile. Combattente."), FLinearColor(0.9f, 0.25f, 0.1f) },
};
int32 AGolaGameMode::BabaCount() { return UE_ARRAY_COUNT(GBaba); }
FString AGolaGameMode::BabaLabel(int32 i) { if (i < 0 || i >= BabaCount()) return FString(); return FString::Printf(TEXT("%s — %d monete"), GBaba[i].Nome, GBaba[i].Prezzo); }
FLinearColor AGolaGameMode::BabaColor(int32 i) { return (i >= 0 && i < BabaCount()) ? GBaba[i].Col : FLinearColor::White; }
void AGolaGameMode::BabaBuy(int32 i, AGolaCharacter* P) {
	if (!P || i < 0 || i >= BabaCount()) return; const FBabaSp& S = GBaba[i];
	if (P->Monete < S.Prezzo) { Msg(FString::Printf(TEXT("Baba: «%s costa %d monete. Tu ne hai %d. Torna con le tasche piene, tesoro.» — %s"), S.Nome, S.Prezzo, P->Monete, S.Desc)); return; }
	P->Monete -= S.Prezzo; P->SetFamiliar(S.Kind); if (P->Familiar) P->Familiar->Name = S.Nome;
	Msg(FString::Printf(TEXT("Baba: «%s è tuo. Trattalo bene, o torna da me.» (−%d monete) — %s"), S.Nome, S.Prezzo, S.Desc));
}
// RATTI DEL SALE: combattimenti nella fossa della bisca. Ogni giorno 4 ratti nuovi con forza, velocità e rabbia; le quote dipendono da quanto sono forti.
// Scommetti su uno (20 / 100 / 500 monete), il campione del giorno affronta gli altri tre a eliminazione.
struct FRatto { FString Nome; float For, Vel, Rab; float Quota; };
static void RattiDelGiorno(int32 Day, FRatto Out[4]) {
	static const TCHAR* N[] = { TEXT("Grumo"), TEXT("Sale Nero"), TEXT("Zanna Storta"), TEXT("Vescovo"), TEXT("Mezza Coda"), TEXT("Brace"), TEXT("Topo Re"), TEXT("Pustola"), TEXT("Lord Fogna"), TEXT("Sorcio Santo"), TEXT("Crosta"), TEXT("Baffo d'Argento") };
	FRandomStream R(Day * 7919 + 3); float Tot = 0.f; float Pow[4];
	for (int32 i = 0; i < 4; i++) { Out[i].Nome = N[(Day * 5 + i * 7 + R.RandRange(0, 11)) % 12]; for (int32 k = 0; k < i; k++) if (Out[k].Nome == Out[i].Nome) Out[i].Nome += TEXT(" II");
		Out[i].For = R.FRandRange(3.f, 10.f); Out[i].Vel = R.FRandRange(3.f, 10.f); Out[i].Rab = R.FRandRange(1.f, 10.f); Pow[i] = Out[i].For * 1.2f + Out[i].Vel + Out[i].Rab * 0.6f; Tot += Pow[i]; }
	for (int32 i = 0; i < 4; i++) Out[i].Quota = FMath::Clamp(FMath::RoundToFloat((Tot / Pow[i]) * 0.9f * 10.f) / 10.f, 1.3f, 9.f);   // la casa tiene il 10%
}
FString AGolaGameMode::RattoLabel(int32 i) const { FRatto Rt[4]; RattiDelGiorno(World.Day, Rt); if (i < 0 || i > 3) return FString();
	return FString::Printf(TEXT("Scommetti su %s (forza %.0f, velocità %.0f, rabbia %.0f) — quota %.1f"), *Rt[i].Nome, Rt[i].For, Rt[i].Vel, Rt[i].Rab, Rt[i].Quota); }
void AGolaGameMode::RattiScommessa(int32 i, int32 Puntata, AGolaCharacter* P) {
	if (!P || i < 0 || i > 3) return; if (RattiGiornoFatto == World.Day * 100 + (int32)(World.Hour)) { Msg(TEXT("Biscazziere: «Un combattimento all'ora, il sale va ripulito. Torna più tardi.»")); return; }
	if (P->Monete < Puntata) { Msg(FString::Printf(TEXT("Biscazziere: «Niente monete, niente ratti. Ne servono %d.»"), Puntata)); return; }
	FRatto Rt[4]; RattiDelGiorno(World.Day, Rt); P->Monete -= Puntata; RattiGiornoFatto = World.Day * 100 + (int32)(World.Hour);
	FRandomStream R(FMath::Rand());
	auto Fight = [&](int32 A, int32 B, FString& Log) { float HA = 10.f, HB = 10.f; int32 Rnd = 0;
		while (HA > 0.f && HB > 0.f && Rnd < 12) { Rnd++; const bool bAFirst = Rt[A].Vel + R.FRandRange(0.f, 4.f) > Rt[B].Vel + R.FRandRange(0.f, 4.f);
			const int32 X = bAFirst ? A : B, Y = bAFirst ? B : A; float& HY = bAFirst ? HB : HA; const float Dm = Rt[X].For * R.FRandRange(0.3f, 0.7f) + (R.FRand() < Rt[X].Rab / 25.f ? 4.f : 0.f); HY -= Dm; }
		const int32 W = HA > HB ? A : B; Log += FString::Printf(TEXT("%s batte %s. "), *Rt[W].Nome, *Rt[W == A ? B : A].Nome); return W; };
	FString Cron; const int32 S1 = Fight(0, 1, Cron); const int32 S2 = Fight(2, 3, Cron); const int32 Win = Fight(S1, S2, Cron);
	if (Win == i) { const int32 Got = FMath::RoundToInt(Puntata * Rt[i].Quota); P->Monete += Got; Msg(FString::Printf(TEXT("Fossa dei ratti del sale: %sVINCE %s! Incassi %d monete."), *Cron, *Rt[Win].Nome, Got)); GolaSfx2D(this, TEXT("Livello"), 0.8f); }
	else Msg(FString::Printf(TEXT("Fossa dei ratti del sale: %sVince %s. Hai perso %d monete."), *Cron, *Rt[Win].Nome, Puntata));
}
// SCUDERIE: tutte le azioni del menu fatto di oggetti (si sceglie un box, poi si nutre/addestra/ferra/vende)
void AGolaGameMode::ScuderiaGiorno() {
	for (FGolaCavalcatura& C : Stalla) FGolaScuderia::Giorno(C, true);
	for (int32 i = Puledri.Num() - 1; i >= 0; i--) if (--Puledri[i].Giorni <= 0) { if (Stalla.Num() < StallaBox) { Stalla.Add(Puledri[i].Figlio); Msg(FString::Printf(TEXT("Stalliere: «È nato! %s sta già in piedi.»"), *Puledri[i].Figlio.Nome)); } Puledri.RemoveAt(i); }
}
void AGolaGameMode::ScuderiaAzione(const FString& A, AGolaCharacter* P) {
	if (!P) return; FString Cmd = A, Arg; A.Split(TEXT(":"), &Cmd, &Arg); const int32 N = FCString::Atoi(*Arg);
	FGolaCavalcatura* Sel = Stalla.IsValidIndex(StallaSel) ? &Stalla[StallaSel] : nullptr;
	auto Paga = [&](int32 Pr) { if (P->Monete < Pr) { Msg(FString::Printf(TEXT("Stalliere: «Servono %d monete, ne hai %d.»"), Pr, P->Monete)); return false; } P->Monete -= Pr; return true; };
	auto Usa = [&](const FGolaCavalcatura& C) { P->MountKind = FGolaScuderia::Razze()[C.Razza].Modello; P->MountsOwned |= (1 << P->MountKind); P->SetupMountRig(); };
	if (Cmd == TEXT("compra")) { const auto& Rz = FGolaScuderia::Razze(); if (!Rz.IsValidIndex(N)) return; if (Stalla.Num() >= StallaBox) { Msg(TEXT("Stalliere: «I box sono pieni. Vendi qualcuno o compra un box in più.»")); return; }
		if (!Paga(Rz[N].Prezzo)) return; FRandomStream R(FMath::Rand()); Stalla.Add(FGolaScuderia::Nasce(N, R)); StallaSel = Stalla.Num() - 1; Usa(Stalla.Last());
		Msg(TEXT("Stalliere: «È tuo. Fischia (tasto 1) e arriva.» — ") + FGolaScuderia::Scheda(Stalla.Last())); return; }
	if (Cmd == TEXT("box")) { if (!Stalla.IsValidIndex(N)) { Msg(TEXT("Box vuoto.")); return; } StallaSel = N; Usa(Stalla[N]); Msg(TEXT("Scelto: ") + FGolaScuderia::Scheda(Stalla[N])); return; }
	if (!Sel) { Msg(TEXT("Stalliere: «Prima scegli un animale dai box.»")); return; }
	if (Cmd == TEXT("nutri")) { if (!Paga(FGolaScuderia::PrezzoCibo(N))) return; if (!FGolaScuderia::Nutri(*Sel, N)) { P->Monete += FGolaScuderia::PrezzoCibo(N); Msg(FString::Printf(TEXT("%s annusa e si gira dall'altra parte."), *Sel->Nome)); return; }
		Msg(FString::Printf(TEXT("%s mangia contento. Fame %.0f, legame %.0f."), *Sel->Nome, Sel->Fame, Sel->Legame)); return; }
	if (Cmd == TEXT("addestra")) { const int32 Pr = FGolaScuderia::PrezzoAddestra(*Sel, N); if (Sel->AddestraGiorni > 0) { Msg(TEXT("Stalliere: «Sta già lavorando. Torna tra qualche giorno.»")); return; } if (!Paga(Pr)) return; FGolaScuderia::Addestra(*Sel, N);
		Msg(FString::Printf(TEXT("Stalliere: «Due giorni e ti riporto un altro animale.» (−%d monete)"), Pr)); return; }
	if (Cmd == TEXT("ferri")) { if (Sel->Ferri >= 3) { Msg(TEXT("Maniscalco: «Ferri migliori di questi non ne fa nessuno.»")); return; } const int32 Pr = 60 * (Sel->Ferri + 1); if (!Paga(Pr)) return; Sel->Ferri++; Msg(FString::Printf(TEXT("Maniscalco: «Ferri di grado %d. Ora corre sui sassi come sull'erba.» (−%d)"), Sel->Ferri, Pr)); return; }
	if (Cmd == TEXT("bardatura")) { if (Sel->Bardatura >= 3) { Msg(TEXT("Sellaio: «Ha già tutto: sella, borse e corazza.»")); return; } static const TCHAR* Bn[] = { TEXT(""), TEXT("una sella"), TEXT("le borse (più oggetti)"), TEXT("la corazza (meno danni)") };
		const int32 Pr = 80 * (Sel->Bardatura + 1); if (!Paga(Pr)) return; Sel->Bardatura++; Msg(FString::Printf(TEXT("Sellaio: «Ecco %s.» (−%d)"), Bn[Sel->Bardatura], Pr)); return; }
	if (Cmd == TEXT("alleva")) { int32 Mate = -1; for (int32 i = 0; i < Stalla.Num(); i++) if (i != StallaSel && FGolaScuderia::PuoAllevare(*Sel, Stalla[i])) { Mate = i; break; }
		if (Mate < 0) { Msg(TEXT("Allevatore: «Serve un altro adulto della stessa famiglia, e tutti e due grandi abbastanza.»")); return; } if (!Paga(100)) return;
		FRandomStream R(FMath::Rand()); FGolaPuledro Pu; Pu.Figlio = FGolaScuderia::Figlio(*Sel, Stalla[Mate], R); Puledri.Add(Pu); Msg(FString::Printf(TEXT("Allevatore: «%s e %s... tra tre giorni avrai un puledro.» (−100)"), *Sel->Nome, *Stalla[Mate].Nome)); return; }
	if (Cmd == TEXT("corsa")) { if (CorsaGiorno == World.Day) { Msg(TEXT("La corsa di oggi si è già fatta. Domani ce n'è un'altra.")); return; } if (!Paga(50)) return; CorsaGiorno = World.Day;
		FRandomStream R(FMath::Rand()); FString Cron; const int32 Pos = FGolaScuderia::Corsa(*Sel, R, Cron); if (Pos == 1) { P->Monete += 150; Sel->Vittorie++; Sel->Legame = FMath::Min(100.f, Sel->Legame + 5.f); Cron += TEXT(" Incassi 150 monete."); }
		Sel->Fame = FMath::Min(100.f, Sel->Fame + 15.f); Msg(TEXT("Corsa: ") + Cron); return; }
	if (Cmd == TEXT("vendi")) { const int32 Pr = FGolaScuderia::PrezzoVendita(*Sel); P->Monete += Pr; Msg(FString::Printf(TEXT("Stalliere: «%s va in buone mani.» (+%d monete)"), *Sel->Nome, Pr)); Stalla.RemoveAt(StallaSel); StallaSel = -1; return; }
	if (Cmd == TEXT("allarga")) { if (!Paga(400)) return; StallaBox++; Msg(FString::Printf(TEXT("Stalliere: «Un box in più. Ora ne hai %d.»"), StallaBox)); return; }
}
// LADRI: borseggio alla Assassin's Creed (inseguilo: prenderlo = karma +, ucciderlo = karma −) e agguati nei vicoli dei bassifondi
void AGolaGameMode::ThiefTick(float Dt, AGolaCharacter* P) {
	const FVector PL = P->GetActorLocation();
	// 1) borseggio: un ladro o un criminale ti sfiora nella folla e scappa con una parte delle monete
	// RITMO DEGLI SCIPPI: ogni 5 minuti in città 1 possibilità su 3 di vedere scippare qualcuno; ogni 4 scippi visti, tocca a te
	// normalmente gli scippi (visti o subiti) succedono solo nei bassifondi; dopo la rivolta ovunque
	const bool bZonaScippi = CityChaos >= 2 || (PL.X > 6000.f && PL.Y < -6000.f);
	if (bZonaScippi) PickT -= Dt;
	if (bZonaScippi && PickT <= 0.f) { PickT = 300.f;
		if (FMath::FRand() < 1.f / 3.f) { ScippiVisti++;
			if (ScippiVisti % 4 == 0) bScippoMio = true;   // il prossimo sei tu (appena un ladro ti passa vicino)
			else { static const TCHAR* Sc[] = { TEXT("Un ragazzino strappa la borsa a una donna davanti al forno e sparisce in un vicolo."), TEXT("«Al ladro!» Un vecchio corre dietro a qualcuno, inciampa, resta a terra a imprecare."),
				TEXT("Due figure spintonano un mercante e gli sfilano la cintura con le monete. La gente si allontana guardando altrove."), TEXT("Una ragazza urla: le hanno tagliato la borsa con un coltello. Il ladro è già lontano.") };
				Msg(Sc[FMath::RandRange(0, 3)]); for (FGolaCrowdAgent& O : Crowd) if (!O.bDead && FVector::DistSquared2D(O.Pos, PL) < 2500.f * 2500.f && FMath::FRand() < 0.3f) O.FleeT = 6.f; } } }
	if (ThiefAgent < 0 && bScippoMio && bZonaScippi && World.Wanted == 0 && P->Monete >= 20) {
		for (const FGolaCrowdBody& B : CrowdPool) { if (B.Agent < 0) continue; FGolaCrowdAgent& A = Crowd[B.Agent];
			if (A.bDead || !(A.Role == TEXT("Ladro") || A.Role == TEXT("Criminale") || A.Role == TEXT("Bandito")) || FVector::DistSquared2D(A.Pos, PL) > 1200.f * 1200.f) continue;
			A.Pos = PL + (A.Pos - PL).GetSafeNormal2D() * 90.f;   // ti viene addosso, ti sfiora e scappa
			bScippoMio = false; ThiefAgent = B.Agent; ThiefLoot = FMath::Max(5, FMath::RoundToInt(P->Monete * FMath::FRandRange(0.05f, 0.15f))); P->Monete -= ThiefLoot; ThiefT = 60.f; Flags.Add(TEXT("borseggio_subito"));   /* (21 nov) fa partire la storia del ladro gentile */ A.FleeT = 60.f;
			GolaSfx2D(this, TEXT("Cassa"), 0.7f, 1.4f); Msg(FString::Printf(TEXT("Ti hanno borseggiato! %s scappa con %d monete: inseguilo e prendilo (E), oppure fermalo con la forza."), *A.Name, ThiefLoot)); break; }
	}
	if (ThiefAgent >= 0) { ThiefT -= Dt; FGolaCrowdAgent& T = Crowd[ThiefAgent]; T.FleeT = FMath::Max(T.FleeT, 2.f);
		const float D = FVector::Dist2D(T.Pos, PL);
		if (ThiefT <= 0.f || D > 5500.f) { Msg(FString::Printf(TEXT("%s è sparito nei vicoli con le tue %d monete."), *T.Name, ThiefLoot)); T.FleeT = 0.f; ThiefAgent = -1; ThiefLoot = 0; } }
	// 2) agguati nei vicoli dei bassifondi (sud-est): tagliagole che vogliono la tua borsa
	const bool bSlum = (PL.X > 6000.f && PL.Y < -6000.f) || CityChaos >= 2; AmbushT -= Dt;   // dopo la rivolta i banditi tendono agguati ovunque
	Ambushers.RemoveAll([](const TWeakObjectPtr<AGolaFoe>& F) { return !F.IsValid() || F->bDead; });
	if (bSlum && AmbushT <= 0.f && Ambushers.Num() == 0) { AmbushT = 30.f;
		if (FMath::FRand() < ((World.Hour > 20.f || World.Hour < 5.f) ? 0.45f : 0.2f)) { AmbushT = 180.f; AmbushSteals = 0; const int32 N = FMath::RandRange(2, 3);
			for (int32 i = 0; i < N; i++) { FGolaMobDef G; G.Name = TEXT("Tagliagole"); G.Fam = EGolaFam::Errante; G.HP = 55; G.Speed = 400; G.Scale = 1.f; G.Tint = FLinearColor(0.22f, 0.2f, 0.18f); G.XP = 15;
				G.Attacks = { FGolaAttackDef{} }; G.Attacks[0].Damage = 9; G.Attacks[0].Range = 140; G.Attacks[0].Windup = 0.45f; G.Attacks[0].Cooldown = 1.1f;
				const FVector At = PL + FRotator(0, i * (360.f / N) + FMath::FRandRange(-20.f, 20.f), 0).Vector() * 650.f + FVector(0, 0, 60);
				AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At)); if (!F) continue; F->Init(G, 3, false); F->bHostile = true; F->FinishSpawning(FTransform(At)); FloorActors.Add(F); Ambushers.Add(F); }
			Msg(TEXT("Tagliagole: «Bel vicolo per perdersi, eh? La borsa, Discensore. O la pelle.»")); } }
	// chi ti colpisce durante l'agguato ti strappa un po' d'oro (al massimo 3 volte)
	if (LastPlayerHP >= 0.f && P->HP < LastPlayerHP && Ambushers.Num() > 0 && AmbushSteals < 3 && P->Monete > 0) {
		for (const TWeakObjectPtr<AGolaFoe>& F : Ambushers) if (F.IsValid() && FVector::Dist2D(F->GetActorLocation(), PL) < 260.f) { const int32 L = FMath::Max(1, FMath::RoundToInt(P->Monete * 0.08f)); P->Monete -= L; AmbushSteals++; Msg(FString::Printf(TEXT("Un tagliagole ti strappa %d monete dalla cintura!"), L)); break; } }
	LastPlayerHP = P->HP;
}
bool AGolaGameMode::TryCatchThief(int32 Body, AGolaCharacter* P) {
	if (!CrowdPool.IsValidIndex(Body) || CrowdPool[Body].Agent != ThiefAgent || ThiefAgent < 0) return false; FGolaCrowdAgent& T = Crowd[ThiefAgent];
	P->Monete += ThiefLoot; AddOnore(3.f, TEXT("hai catturato un ladro e l'hai consegnato alla Vigilanza"));
	Msg(FString::Printf(TEXT("Hai preso %s per il colletto: ti ridà le tue %d monete e finisce in cella. (karma +)"), *T.Name, ThiefLoot));
	T.bInside = true; T.FleeT = 0.f; T.Home = CityPlace(TEXT("caserma")); T.Sched.Empty(); T.Sched.Add({ 0.f, TEXT("casa") }); ThiefAgent = -1; ThiefLoot = 0; return true;
}
// IN SELLA: i tratti della cavalcatura scelta contano davvero
void AGolaGameMode::MountTick(float Dt, AGolaCharacter* P) {
	if (!P || !P->bMounted || !Stalla.IsValidIndex(StallaSel)) return; FGolaCavalcatura& C = Stalla[StallaSel];
	MountFearCd = FMath::Max(0.f, MountFearCd - Dt); MountBiteCd = FMath::Max(0.f, MountBiteCd - Dt);
	C.Legame = FMath::Min(100.f, C.Legame + Dt * 0.01f);   // cavalcare insieme lega
	// paura: vicino a un padrone della Gola, chi è pauroso o poco coraggioso ti disarciona
	if (ActiveBoss && !ActiveBoss->bDead && MountFearCd <= 0.f && FVector::Dist2D(ActiveBoss->GetActorLocation(), P->GetActorLocation()) < 1500.f) {
		MountFearCd = 20.f; const float Chance = ((C.Tratti & GolaTratto::Pauroso) ? 0.6f : 0.f) + FMath::Max(0.f, 50.f - C.Coraggio) / 100.f - C.Legame / 300.f;
		if (FMath::FRand() < Chance) { P->ToggleMount(); Msg(FString::Printf(TEXT("%s si impenna terrorizzato e ti butta a terra!"), *C.Nome)); return; } }
	// mordace: morde i nemici vicini
	if ((C.Tratti & GolaTratto::Mordace) && MountBiteCd <= 0.f) for (TActorIterator<AGolaFoe> It(GetWorld()); It; ++It) {
		if (It->bDead || !It->bHostile || It->bGuard || FVector::Dist2D(It->GetActorLocation(), P->GetActorLocation()) > 260.f) continue;
		It->Hurt(6.f + C.Coraggio * 0.08f, P); MountBiteCd = 2.f; GolaSfx(this, TEXT("Colpo_Carne"), It->GetActorLocation(), 0.7f, 0.8f); break; }
}
// LA SETTA: ogni tanto, più avanti sulla tua strada, due figure incappucciate parlottano. Se ti avvicini troppo scappano e spariscono nei vicoli.
void AGolaGameMode::CultTick(float Dt, AGolaCharacter* P) {
	Cult.RemoveAll([](const FGolaCultist& C) { return !C.A.IsValid(); });
	auto Play = [](FGolaCultist& C, const TCHAR* Act) { ASkeletalMeshActor* SA = Cast<ASkeletalMeshActor>(C.A.Get()); if (!SA || C.Anim == Act) return;
		if (UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/Cittadino_3/A_Cittadino_3_%s.A_Cittadino_3_%s"), Act, Act))) { SA->GetSkeletalMeshComponent()->PlayAnimation(S, true); C.Anim = Act; } };
	const FVector PL = P->GetActorLocation();
	if (Cult.Num() == 0) {
		CultT -= Dt; if (CultT > 0.f || World.Wanted > 0) return; CultT = FMath::FRandRange(300.f, 720.f);   // ogni 5-12 minuti, di più dopo il tramonto
		if (World.Hour > 6.f && World.Hour < 18.f && FMath::FRand() < 0.5f) return;
		const FVector Fw = FRotator(0, P->GetControlRotation().Yaw + FMath::FRandRange(-35.f, 35.f), 0).Vector();
		FVector At = PL + Fw * FMath::FRandRange(2200.f, 3200.f);
		const float Line = FMath::RoundToFloat(At.X / 2400.f - 0.5f) * 2400.f + 1200.f; At.X = (FMath::Abs(At.X - Line) < 600.f) ? Line : At.X;   // sulla strada, non dentro una casa
		At.Z = 0.f;
		USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/LaGola/Creatures/Cittadino_3/SK_Cittadino_3.SK_Cittadino_3")); if (!SK) return;
		for (int32 k = 0; k < 2; k++) {
			const FVector L = At + FVector(k ? 70.f : -70.f, 0, 0);
			ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(L, FRotator(0, k ? 180.f : 0.f, 0)); if (!SA) continue;   // si guardano in faccia
			USkeletalMeshComponent* C = SA->GetSkeletalMeshComponent(); C->SetSkeletalMesh(SK); C->SetAnimationMode(EAnimationMode::AnimationSingleNode); C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			GolaGroundRig(SA, 0.f); TintByName(C, BaseMat, 4711 + k, FLinearColor(0.08f, 0.04f, 0.05f));   // tonache nere, quasi rosso scuro
			FloorActors.Add(SA); FGolaCultist Cu; Cu.A = SA; Cult.Add(Cu); Play(Cult.Last(), TEXT("Talk"));
			Interactables.Add({SA, TEXT("setta"), TEXT("Due figure incappucciate parlano a bassa voce")}); }
		CultLife = 90.f; bCultFleeing = false; return;
	}
	CultLife -= Dt;
	const FVector Mid = Cult[0].A.IsValid() ? Cult[0].A->GetActorLocation() : PL;
	if (!bCultFleeing && (FVector::Dist2D(Mid, PL) < 1000.f || CultLife <= 0.f)) {   // ti hanno visto (o hanno finito di parlare): via!
		bCultFleeing = true; const FVector Away = (Mid - PL).GetSafeNormal2D();
		for (int32 k = 0; k < Cult.Num(); k++) { Cult[k].Flee = Away.RotateAngleAxis(k ? 35.f : -35.f, FVector::UpVector); Play(Cult[k], TEXT("Run")); }
		if (CultLife > 0.f) { Flags.Add(TEXT("setta_vista")); Msg(TEXT("Le due figure si zittiscono di colpo, ti guardano e scappano nei vicoli.")); }
		CultLife = 6.f;
	}
	if (bCultFleeing) {
		for (FGolaCultist& C : Cult) if (AActor* A = C.A.Get()) { A->SetActorLocation(A->GetActorLocation() + C.Flee * 520.f * Dt); A->SetActorRotation(FRotator(0, C.Flee.Rotation().Yaw - 90.f, 0)); }
		if (CultLife <= 0.f) { for (FGolaCultist& C : Cult) if (AActor* A = C.A.Get()) { for (int32 i = Interactables.Num() - 1; i >= 0; i--) if (Interactables[i].Actor == A) Interactables.RemoveAt(i); A->Destroy(); } Cult.Empty(); }
	}
}
// CAOS: dopo il massacro della Casa del Velluto, al passo successivo nella Gola i bassifondi insorgono
void AGolaGameMode::ChaosStep() { if (CityChaos == 1) { CityChaos = 2; Flags.Add(TEXT("re_ucciso")); Flags.Add(TEXT("regina_prigioniera")); PrincipeFloor = DeepestFloor + 2; } }   // il principe scappa nella Gola e ti aspetta due piani più giù
void AGolaGameMode::PrincipeSpawn(int32 F) {
	if (CityChaos < 2 || Flags.Contains(TEXT("principe_morto")) || F != PrincipeFloor) return;
	FGolaMobDef G; G.Name = TEXT("Principe Calen"); G.Fam = EGolaFam::Errante; G.HP = 900; G.Speed = 430; G.Scale = 1.05f; G.Tint = FLinearColor(0.85f, 0.75f, 0.35f); G.XP = 300; G.Tier = 4;
	G.Attacks = { FGolaAttackDef{} }; G.Attacks[0].Damage = 22; G.Attacks[0].Range = 180; G.Attacks[0].Windup = 0.55f; G.Attacks[0].Cooldown = 1.1f;
	FGolaAttackDef Imp; Imp.Kind = EGolaAtk::Imparabile; Imp.Damage = 40; Imp.Range = 240; Imp.Windup = 1.1f; Imp.Cooldown = 5.f; G.Attacks.Add(Imp);
	FGolaAttackDef Car; Car.Kind = EGolaAtk::Carica; Car.Damage = 30; Car.Range = 900; Car.Windup = 0.8f; Car.Cooldown = 7.f; G.Attacks.Add(Car);
	const FVector At = TileToWorld(StairsDown, 160.f) + FVector(300, 0, 0); AGolaFoe* Fo = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At)); if (!Fo) return;
	Fo->Init(G, F, true); Fo->bHostile = true; Fo->FinishSpawning(FTransform(At)); FloorActors.Add(Fo);
	FTimerHandle Tp; GetWorldTimerManager().SetTimer(Tp, [this]() { Msg(TEXT("Principe Calen: «Tu. È colpa tua. Mio padre appeso alle porte, mia madre in catene, la città in fiamme... tutto per la tua rabbia. La spada di mio padre ti giudicherà.»")); }, 1.5f, false);
}
void AGolaGameMode::PrincipeMorto(AGolaCharacter* P) {
	Flags.Add(TEXT("principe_morto")); if (!P) return; P->Monete += 2500; P->Armi.Add(FGolaGear::Nuova(TEXT("Spada Reale di Ardovan")));
	Msg(TEXT("Il principe cade in ginocchio, la corona di sale gli rotola via. Raccogli la Spada Reale di Ardovan e la borsa del tesoro reale: 2500 monete."));
}
FVector AGolaGameMode::CityPlace(const FString& Kind) const {
	if (Kind == TEXT("addestramento")) return FVector(0, 1800, 0);
	if (Kind == TEXT("tiro_arco")) return FVector(1900, 2600, 0);   // la linea di tiro, davanti ai bersagli   // le reclute si allenano nel recinto tondo della piazza vecchia (campo della Gendarmeria)
	if (const FVector* P = CityDoors.Find(Kind)) return *P;
	{ FVector Bp; if (BorgoPlace(Kind, Bp)) return Bp; }
	if (Kind == TEXT("inn")) return FVector(1200, -1150, 0); if (Kind == TEXT("temple")) return FVector(0, -2200, 0);
	return FVector(0, -400, 0);
}

void AGolaGameMode::BuildCityDistricts(TFunctionRef<void(FVector, FVector, const TCHAR*, const TCHAR*, FLinearColor)> House) {
	CityDoors.Empty(); CityHomes.Empty();
	FRandomStream R(1717);
	auto Env = [](const TCHAR* N) { return GolaEnvMesh(N); };
	// terreno, mura rotonde e porte: le fa il borgo, attorno alla Gola (GolaBorgo.cpp)
	// edifici speciali
	TSet<FIntPoint> Used;
	for (const FLand& L : GLand) {
		const FVector C = BorgoLuogo(L.Kind); Used.Add(FIntPoint(L.Ci, L.Cj));   // ogni edificio al suo anello attorno alla Gola
		const FString K = L.Kind;
		if (K == TEXT("castello")) {   // castello: mastio + 4 torri + cinta
			House(C, L.Size, L.Kind, L.Label, L.Wall);
			UStaticMesh* Torre = Env(TEXT("Soglia_Torre"));
			for (int32 t = 0; t < 4; t++) { const FVector T = C + FVector((t & 1) ? 1050.f : -1050.f, (t & 2) ? 1050.f : -1050.f, 0.f); if (Torre) Prop(Torre, T, FVector(1.8f), FLinearColor(1, 1, 1, 0)); else Prop(CylMesh, T + FVector(0, 0, 600), FVector(3.5f, 3.5f, 12.f), L.Wall); }
			for (int32 s = 0; s < 4; s++) { if (s == 1) continue; const FVector Off = s == 0 ? FVector(0, 1050, 0) : s == 2 ? FVector(1050, 0, 0) : FVector(-1050, 0, 0); Prop(CubeMesh, C + Off + FVector(0, 0, 250), s == 0 ? FVector(21, 1.2f, 5) : FVector(1.2f, 21, 5), L.Wall); }
		} else if (K == TEXT("addestramento") || K == TEXT("arena") || K == TEXT("giardini") || K == TEXT("cimitero") || K == TEXT("alimentari") || K == TEXT("mercatonero") || K == TEXT("pesca")) {   // spazi aperti
			if (K != TEXT("pesca")) Prop(CubeMesh, C + FVector(0, 0, -45), FVector(L.Size.X, L.Size.Y, 0.15f), L.Wall);   /* lo stagno non ha la lastra: è la conca del terreno (GolaStagno.cpp) */
			if (K == TEXT("addestramento")) for (int32 d = 0; d < 6; d++) { Prop(CylMesh, C + FVector(-300 + (d % 3) * 300, d < 3 ? -200 : 200, 90), FVector(0.4f, 0.4f, 1.8f), FLinearColor(0.5f, 0.38f, 0.22f)); }   // manichini
			if (K == TEXT("addestramento")) for (int32 b = 0; b < 3; b++) Prop(CylMesh, C + FVector(-300 + b * 300, 380, 130), FVector(1.2f, 1.2f, 0.08f), FLinearColor(0.75f, 0.2f, 0.15f))->SetActorRotation(FRotator(90, 0, 0));   // bersagli
			if (K == TEXT("arena")) for (int32 i = 0; i < 16; i++) { const float a = i / 16.f * 2 * PI; Prop(CubeMesh, C + FVector(FMath::Cos(a) * 560, FMath::Sin(a) * 560, 110), FVector(2.4f, 0.6f, 2.2f), L.Wall)->SetActorRotation(FRotator(0, FMath::RadiansToDegrees(a) + 90, 0)); }
			if (K == TEXT("cimitero")) for (int32 i = 0; i < 24; i++) Prop(CubeMesh, C + FVector(-400 + (i % 6) * 160, -300 + (i / 6) * 200, 40), FVector(0.5f, 0.15f, 0.8f), FLinearColor(0.4f, 0.4f, 0.42f));
						if (K == TEXT("pesca")) { extern void GolaCasaOccupa(const FVector&, float, float, float); GolaCasaOccupa(C, 0.f, 3600.f, 3200.f); }   /* (22 nov) acqua, riva e pontile li fa GolaStagno.cpp dopo il terreno; qui solo l'impronta, perché le case non ci finiscano dentro */
			if (K == TEXT("alimentari") || K == TEXT("mercatonero")) if (UStaticMesh* B = Env(TEXT("Soglia_Bancarella"))) for (int32 i = 0; i < 6; i++) Prop(B, C + FVector(-350 + (i % 3) * 350, i < 3 ? -200 : 200, 0), FVector(1), FLinearColor(1, 1, 1, 0));
			AActor* Mark = Prop(CubeMesh, C + FVector(K == TEXT("pesca") ? 190.f : 0.f, -L.Size.Y * 50 - 20, 60), FVector(0.6f, 0.2f, 1.2f), FLinearColor(0.3f, 0.22f, 0.12f), false);
			Interactables.Add({Mark, FString(TEXT("luogo:")) + K, FString(L.Label)});
		} else House(C, L.Size, L.Kind, L.Label, L.Wall);
		CityDoors.Add(K, C + FVector(0, -L.Size.Y * 50 - 120, 0));
	}
	// il borgo: piazze, servizi, isolati con un'idea ciascuno, verde, edicole, campagna fuori dalle mura (GolaBorgo.cpp)
	BuildBorgo(Used, House);
	UE_LOG(LogTemp, Log, TEXT("[Gola] città: %d edifici speciali, %d abitazioni"), (int32)UE_ARRAY_COUNT(GLand), CityHomes.Num());
}

void AGolaGameMode::BuildCrowd() {
	Crowd.Empty(); CrowdPool.Empty(); ThiefAgent = -1; ThiefLoot = 0; Ambushers.Empty(); LastPlayerHP = -1.f;
	if (CityHomes.Num() == 0) return;
	FRandomStream R(4242);
	auto Make = [&](const FRole& Ro, bool bPrecise) {
		for (int32 n = 0; n < Ro.Count; n++) {
			FGolaCrowdAgent A; A.Role = Ro.Nome; A.bPrecise = bPrecise; A.bFemale = IsFemaleRole(A.Role) || (!bPrecise && R.FRand() < 0.5f) || (bPrecise && A.Role != TEXT("Re") && A.Role != TEXT("Principe") && R.FRand() < 0.35f);
			A.Name = FString::Printf(TEXT("%s %s"), A.bFemale ? GNomiF[R.RandRange(0, 19)] : GNomiM[R.RandRange(0, 19)], GCognomi[R.RandRange(0, 9)]);
			if (A.Role == TEXT("Re")) A.Name = TEXT("Re Ardovan III"); else if (A.Role == TEXT("Regina")) A.Name = TEXT("Regina Ysmera"); else if (A.Role == TEXT("Principe")) A.Name = TEXT("Principe Calen"); else if (A.Role == TEXT("Principessa")) A.Name = TEXT("Principessa Aelis");
			const bool bCourt = FString(Ro.Work) == TEXT("castello") || FString(Ro.Work) == TEXT("giardini");
			// dove lavora: chi ha un mestiere sparso (campi, orti, botteghe) ha il SUO campo, il SUO orto, la SUA bottega
			FString WorkK = Ro.Work; if (WorkK == TEXT("campo") || WorkK == TEXT("orto") || WorkK == TEXT("bottega")) WorkK = FString::Printf(TEXT("%s:%d"), Ro.Work, R.RandRange(0, 9999));
			const bool bFarm = WorkK.StartsWith(TEXT("campo")) || WorkK.StartsWith(TEXT("orto"));
			A.Home = bCourt ? CityPlace(TEXT("castello")) : (bFarm && FarmHomes.Num() && R.FRand() < 0.7f) ? FarmHomes[R.RandRange(0, FarmHomes.Num() - 1)] : CityHomes[R.RandRange(0, CityHomes.Num() - 1)];
			A.Work = CityPlace(WorkK); A.Look = (uint8)R.RandRange(0, 5);
			A.Seed0 = A.Seed = (uint32)R.RandRange(1, 0x7fffffff); A.Speed = R.FRandRange(92.f, 132.f);   // c'è chi cammina svelto e chi trascina i piedi
			A.bDevoto = R.FRand() < (A.Role.Contains(TEXT("Concilio")) || A.Role.Contains(TEXT("Ceri")) ? 1.f : 0.3f);
			// INDOLE quando lo colpisci: scappa, reagisce a pugni, oppure (avventurieri) combatte col suo mestiere
			{ const FString& Rr = A.Role; const bool bAvv = Rr == TEXT("Mercenario") || Rr == TEXT("Gladiatore") || Rr == TEXT("Discensore") || Rr == TEXT("Allievo discensore") || Rr == TEXT("Maestro della Scuola");
			  const bool bTosto = Rr == TEXT("Fabbro") || Rr == TEXT("Macellaio") || Rr == TEXT("Facchino") || Rr == TEXT("Operaio") || Rr == TEXT("Garzone") || Rr == TEXT("Criminale") || Rr == TEXT("Contadino") || Rr == TEXT("Taverniere") || Rr == TEXT("Birraio") || Rr == TEXT("Mugnaio") || Rr == TEXT("Ladro") || Rr == TEXT("Pastore") || Rr == TEXT("Bandito") || Rr == TEXT("Boia");
			  const bool bMite = Rr.Contains(TEXT("Concilio")) || Rr.Contains(TEXT("Ceri")) || Rr == TEXT("Re") || Rr == TEXT("Regina") || Rr == TEXT("Principessa") || Rr == TEXT("Mendicante") || Rr == TEXT("Pellegrino") || Rr == TEXT("Bibliotecario");
			  if (bAvv) { A.Indole = (uint8)(2 + n % 3); A.Role += A.Indole == 2 ? TEXT(" — spada") : A.Indole == 3 ? (A.bFemale ? TEXT(" — maga") : TEXT(" — mago")) : TEXT(" — arco"); }
			  else if (!bMite && !A.Role.Contains(TEXT("Guardia"))) A.Indole = R.FRand() < (bTosto ? 0.55f : 0.18f) ? 1 : 0; }
			// ROUTINE: ognuno la sua. Sveglia, magari le Lodi, una commissione, il lavoro, la pausa (a casa, in taverna o sul posto), il Vespro o la bevuta, il letto.
			float T0 = Ro.Day0, T1 = Ro.Day1; const bool bGuardie = A.Role.Contains(TEXT("Guardia")) && !Ro.bNight;
			if (bGuardie) { const int32 Tu = n % 3; T0 = 6.f + Tu * 8.f; T1 = T0 + 8.f; A.Role += Tu == 0 ? TEXT(" (turno del mattino)") : Tu == 1 ? TEXT(" (turno del pomeriggio)") : TEXT(" (turno di notte)"); }
			else if (Ro.Count >= 4 && !Ro.bNight && !bCourt && !bFarm) { const float Len = FMath::Fmod(Ro.Day1 - Ro.Day0 + 24.f, 24.f); if (n % 2) { T0 = Ro.Day0 + Len * 0.5f; T1 = T0 + Len * 0.6f; } else { T1 = Ro.Day0 + Len * 0.6f; } }
			const float J = bPrecise ? R.FRandRange(-0.4f, 0.4f) : R.FRandRange(-0.6f, 0.6f); const float D0 = T0 + J, D1 = T1 + R.FRandRange(-0.5f, 0.5f);
			const float Viaggio = bFarm ? R.FRandRange(0.5f, 0.8f) : R.FRandRange(0.15f, 0.45f);   // i contadini escono dalle porte prima dell'alba
			static const TCHAR* Fun[] = { TEXT("inn"), TEXT("alimentari"), TEXT("teatro"), TEXT("bagni"), TEXT("arena"), TEXT("bisca"), TEXT("ballo"), TEXT("taverna"), TEXT("pesca"), TEXT("piazza:0"), TEXT("piazza:1"), TEXT("piazza:4") };
			const bool bBevitore = R.FRand() < 0.3f; const FString Svago = bBevitore ? FString(R.FRand() < 0.5f ? TEXT("taverna") : TEXT("inn")) : FString(Fun[R.RandRange(0, UE_ARRAY_COUNT(Fun) - 1)]);
			if (Ro.bNight || bGuardie || bCourt) {
				A.Sched.Add({ D0 - Viaggio, TEXT("strada") }); A.Sched.Add({ D0, WorkK }); A.Sched.Add({ D1, bCourt ? WorkK : Svago }); A.Sched.Add({ D1 + R.FRandRange(0.5f, 1.5f), TEXT("casa") }); A.bNoFesta = true;
			} else {
				if (A.bDevoto && D0 > 7.2f) { A.Sched.Add({ 5.8f + R.FRandRange(0.f, 0.3f), TEXT("temple") }); A.Sched.Add({ 6.7f, TEXT("casa") }); }   // le Lodi, poi colazione a casa
				if (D0 > 7.5f && R.FRand() < 0.35f) { A.Sched.Add({ D0 - Viaggio - R.FRandRange(0.4f, 0.8f), R.FRand() < 0.5f ? FString(TEXT("panetteria")) : FString(TEXT("Forno comune")) }); }   // il pane del mattino
				A.Sched.Add({ D0 - Viaggio, TEXT("strada") }); A.Sched.Add({ D0, WorkK });
				const float Mid = (D0 + D1) * 0.5f + R.FRandRange(-0.4f, 0.4f); const float Pr = R.FRand();
				if (Pr < 0.75f) { const FString Pausa = bFarm ? WorkK : Pr < 0.35f ? FString(TEXT("casa")) : Pr < 0.55f ? FString(TEXT("taverna")) : FString(TEXT("alimentari")); if (Pausa != WorkK) { A.Sched.Add({ Mid, Pausa }); A.Sched.Add({ Mid + R.FRandRange(0.7f, 1.2f), WorkK }); } }
				if (R.FRand() < 0.25f) A.Sched.Add({ D1, R.FRand() < 0.5f ? FString(TEXT("alimentari")) : FString(TEXT("Lavatoio pubblico")) });   // una commissione tornando a casa
				float Sera = D1 + R.FRandRange(0.3f, 0.8f);
				if (A.bDevoto && D1 < 19.f) { A.Sched.Add({ 18.8f + R.FRandRange(0.f, 0.3f), TEXT("temple") }); Sera = 19.8f; }   // Vespro
				if (bBevitore || R.FRand() < 0.4f) { A.Sched.Add({ Sera, Svago }); A.Sched.Add({ Sera + R.FRandRange(1.f, 3.5f), TEXT("casa") }); } else A.Sched.Add({ Sera, TEXT("casa") });
			}
			for (auto& S : A.Sched) S.Key = FMath::Fmod(S.Key + 48.f, 24.f);
			A.Sched.Sort([](const TPair<float, FString>& X, const TPair<float, FString>& Y) { return X.Key < Y.Key; });
			// GIORNO DELLA FIAMMA (ogni 7 giorni): niente lavoro, messa alle 10, la piazza, il pranzo lungo, la sera fuori
			{ const float Sv = R.FRandRange(-0.5f, 0.8f); A.Festa.Add({ 0.f, TEXT("casa") });
			  if (A.bDevoto || R.FRand() < 0.55f) { A.Festa.Add({ 9.5f + Sv * 0.3f, TEXT("temple") }); A.Festa.Add({ 11.2f + Sv * 0.3f, FString::Printf(TEXT("piazza:%d"), R.RandRange(0, 5)) }); }
			  else A.Festa.Add({ 10.5f + Sv, FString::Printf(TEXT("piazza:%d"), R.RandRange(0, 5)) });
			  A.Festa.Add({ 13.f + Sv * 0.5f, TEXT("casa") }); A.Festa.Add({ 16.f + Sv, R.FRand() < 0.5f ? FString(TEXT("piazza:0")) : Svago }); A.Festa.Add({ 20.5f + Sv, TEXT("casa") }); }
			if (bPrecise && Flags.Contains(TEXT("morto_") + A.Name)) A.bDead = true;   // chi hai ucciso resta morto
			A.Pos = A.Home; A.HP = A.Role.Contains(TEXT("Guardia")) || A.Role == TEXT("Mercenario") || A.Role == TEXT("Gladiatore") || A.Role == TEXT("Capitano della Vigilanza") ? 120.f : 40.f;
			Crowd.Add(A);
		}
	};
	for (const FRole& Ro : GPrecise) Make(Ro, true);
	// QUANTA GENTE: come un borgo medievale murato, circa 150 abitanti per ettaro sulla superficie abitabile (dentro le mura, esclusa la voragine).
	// I personaggi con un ruolo preciso restano quelli; le comparse crescono in proporzione all'area.
	{ int32 NPrec = 0, NGen = 0; for (const FRole& Ro : GPrecise) NPrec += Ro.Count; for (const FRole& Ro : GGeneric) NGen += Ro.Count;
	  const float Ettari = PI * (SogliaMura * SogliaMura - GolaRaggio * GolaRaggio) / 1.0e8f; const int32 Obiettivo = FMath::RoundToInt(Ettari * 150.f);
	  const float Scala = FMath::Max(1.f, (Obiettivo - NPrec) / (float)FMath::Max(1, NGen));
	  for (const FRole& Ro : GGeneric) { FRole Rs = Ro; Rs.Count = FMath::RoundToInt(Ro.Count * Scala); Make(Rs, false); }
	  UE_LOG(LogTemp, Log, TEXT("[Gola] abitanti: %.1f ettari -> obiettivo %d (comparse x%.2f)"), Ettari, Obiettivo, Scala); }
	// le case private: ci abitano i notabili, che prendono il cognome della famiglia
	{ int32 k = 0; static const TCHAR* Ricchi[] = { TEXT("Banchiere"), TEXT("Giudice"), TEXT("Gioielliere"), TEXT("Mercante"), TEXT("Alchimista"), TEXT("Ciambellano"), TEXT("Maestro della Scuola"), TEXT("Capitano della Vigilanza") };
	  for (const auto& Ph : PrivateHomes) { int32 Got = 0; for (FGolaCrowdAgent& A : Crowd) { if (Got >= 3) break; bool bR = false; for (const TCHAR* Rc : Ricchi) if (A.Role.StartsWith(Rc)) bR = true; if (!bR || A.Home == Ph.Key || A.Name.EndsWith(TEXT("*"))) continue;
	      bool bTaken = false; for (const auto& Q : PrivateHomes) if (A.Home == Q.Key) bTaken = true; if (bTaken) continue;
	      A.Home = Ph.Key; FString First, Rest; A.Name.Split(TEXT(" "), &First, &Rest); if (!A.bPrecise || !Flags.Contains(TEXT("morto_") + A.Name)) A.Name = First + TEXT(" ") + Ph.Value; Got++; } k++; } }
	if (CityChaos >= 2) {   // RIVOLTA: il re è morto, la regina è nel covo del Re dei Banditi, metà delle guardie sono cadute, le strade sono piene di banditi
		static const FRole Banditi = { TEXT("Bandito"), 90, TEXT("covo"), 0.f, 23.f, false }; Make(Banditi, false);
		static const FRole ReBanditi = { TEXT("Re dei Banditi"), 1, TEXT("covo"), 0.f, 23.f, false }; Make(ReBanditi, true);
		int32 G = 0; for (FGolaCrowdAgent& A : Crowd) {
			if (A.Role == TEXT("Re")) A.bDead = true;
			if (A.Role == TEXT("Principe")) A.bDead = true;   // non è morto: è scappato nella Gola
			if (A.Role == TEXT("Regina")) { A.Home = CityPlace(TEXT("covo")); A.Sched.Empty(); A.Sched.Add({ 0.f, TEXT("casa") }); }   // prigioniera nel covo
			if (A.Role.Contains(TEXT("Guardia")) && (G++ % 2 == 0)) A.bDead = true;
			if (A.Role == TEXT("Bandito")) { A.Sched.Empty(); A.Sched.Add({ 0.f, TEXT("strada") }); A.Home = CityHomes.Num() ? CityHomes[FMath::RandRange(0, CityHomes.Num() - 1)] : A.Home; }
		} }
	// sagome lontane (impostori): un'unica istanza per tutte
	{ AActor* H = GetWorld()->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator); if (H) { USceneComponent* Root = NewObject<USceneComponent>(H, TEXT("Root")); H->SetRootComponent(Root); Root->RegisterComponent();
		UHierarchicalInstancedStaticMeshComponent* I = NewObject<UHierarchicalInstancedStaticMeshComponent>(H); I->SetupAttachment(Root); I->SetStaticMesh(CylMesh); I->SetCollisionEnabled(ECollisionEnabled::NoCollision); I->SetCastShadow(false); I->RegisterComponent();
		if (BaseMat) { UMaterialInstanceDynamic* D = UMaterialInstanceDynamic::Create(BaseMat, H); D->SetVectorParameterValue("Color", FLinearColor(0.25f, 0.22f, 0.2f)); I->SetMaterial(0, D); }
		CrowdImpostors = I; FloorActors.Add(H); } }
	// corpi animati riciclati (livelli 0 e 1), assegnati a chi si vede di più
	const int32 CorpiUsati = FMath::Min(CrowdPoolN, GolaMemoriaRidotta() ? 24 : 52);   /* (13 nov) 52: col raggio adattivo servono un po piu corpi perche le piazze non sembrino vuote ai bordi */   // (12 nov) 70 corpi animati erano troppi: folla fitta e pochi fotogrammi
	static IConsoleVariable* MzCvUm = IConsoleManager::Get().RegisterConsoleVariable(TEXT("gola.FollaUmani"), 1, TEXT("1 = folla di personaggi MakeHuman (pelle e occhi veri), 0 = vecchi cittadini"), ECVF_Default);
	TArray<FString> MzCorpiUmani;
	if (MzCvUm->GetInt() != 0 && FPackageName::DoesPackageExist(TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_CivWalk")))
	{
		// Se un lotto e' incompleto, continuare con i corpi installati senza interrompere la creazione della folla.
		for (const TCHAR* MzTipoUmano : { TEXT("Umano_01_UomoAdulto"), TEXT("Umano_02_DonnaAdulta"), TEXT("Umano_03_UomoAnziano"),
			TEXT("Umano_04_DonnaAnziana"), TEXT("Umano_05_Ragazzo"), TEXT("Umano_06_Ragazza") })
		{
			if (FPackageName::DoesPackageExist(FString::Printf(TEXT("/Game/LaGola/NPC/Umani/SK_%s"), MzTipoUmano)))
				MzCorpiUmani.Add(FString(MzTipoUmano));
		}
	}
	for (int32 k = 0; k < CorpiUsati; k++) {
		/* (21 nov) Brendon: "tutti grigi, senza occhi, senza pupille". I vecchi Cittadino_1..6 erano modelli fatti a mano (pelle grigia, facce vuote).
		   Ora la folla usa i personaggi MakeHuman (pelle vera, occhi, abiti medievali: Tools/Blender/npc_genera.bat) con le animazioni Mixamo riadattate
		   (gola_civ_mixamo_imp.py + gola_civ_mixamo_rt.py -> /Game/LaGola/NPC/Umani/Anim2). gola.FollaUmani 0 = vecchi cittadini. */
		const bool bUmano = !MzCorpiUmani.IsEmpty();
		const FString As = bUmano ? MzCorpiUmani[k % MzCorpiUmani.Num()] : FString::Printf(TEXT("Cittadino_%d"), 1 + k % 6);
		USkeletalMesh* SK = bUmano ? LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/NPC/Umani/SK_%s.SK_%s"), *As, *As)) : LoadObject<USkeletalMesh>(nullptr, *FString::Printf(TEXT("/Game/LaGola/Creatures/%s/SK_%s.SK_%s"), *As, *As, *As)); if (!SK) break;
		if (bUmano) if (USkeleton* MzSk = SK->GetSkeleton()) { static TSet<TWeakObjectPtr<USkeleton>> MzFatti; if (!MzFatti.Contains(MzSk)) { MzFatti.Add(MzSk);
			/* le animazioni riadattate da Mixamo portano le traslazioni delle ossa di un altro corpo (col MetaHuman il bacino finiva decine di metri sotto terra):
			   lo scheletro prende le lunghezze delle ossa dal modello e dalle animazioni solo le rotazioni */
			for (int32 Bi = 0; Bi < MzSk->GetReferenceSkeleton().GetNum(); Bi++) MzSk->SetBoneTranslationRetargetingMode(Bi, EBoneTranslationRetargetingMode::Skeleton); } }
		ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(FVector(0, 0, -5000), FRotator::ZeroRotator); if (!SA) continue;
		USkeletalMeshComponent* SMC = SA->GetSkeletalMeshComponent(); SMC->SetSkeletalMesh(SK); if (bUmano) { SMC->SetAnimationMode(EAnimationMode::AnimationBlueprint); SMC->SetAnimInstanceClass(UGolaAnimInstance::StaticClass()); } else SMC->SetAnimationMode(EAnimationMode::AnimationSingleNode);   /* MakeHuman: animazioni che si fondono e bacino fermo */ SMC->SetCollisionEnabled(ECollisionEnabled::NoCollision); SMC->SetCanEverAffectNavigation(false);
		SMC->VisibilityBasedAnimTickOption = EVisibilityBasedAnimTickOption::OnlyTickPoseWhenRendered;   // fuori schermo niente calcolo delle ossa
		SA->SetActorHiddenInGame(true); GolaGroundRig(SA, 0.f); FloorActors.Add(SA);
		{ // pelle, capelli, vestiti con le trame vere (prima i corpi della folla restavano col materiale grezzo dell'import: omini grigi)
		  static const FLinearColor Panni[] = { FLinearColor(0.35f, 0.22f, 0.12f), FLinearColor(0.18f, 0.25f, 0.33f), FLinearColor(0.4f, 0.12f, 0.1f), FLinearColor(0.25f, 0.3f, 0.16f), FLinearColor(0.45f, 0.38f, 0.26f), FLinearColor(0.28f, 0.2f, 0.3f), FLinearColor(0.15f, 0.15f, 0.17f) };
		  if (!bUmano) TintByName(SMC, BaseMat, 9173u + k * 131u, Panni[k % UE_ARRAY_COUNT(Panni)]); }   /* i MakeHuman tengono i loro materiali veri */
		FGolaCrowdBody B; B.A = SA; B.Asset = As; CrowdPool.Add(B);
		Interactables.Add({SA, FString::Printf(TEXT("folla:%d"), k), TEXT("Parla")});
	}
	UE_LOG(LogTemp, Log, TEXT("[Gola] folla: %d abitanti (%d con routine precise), %d corpi"), Crowd.Num(), Crowd.FilterByPredicate([](const FGolaCrowdAgent& A) { return A.bPrecise; }).Num(), CrowdPool.Num());
}

FString AGolaGameMode::CrowdWhere(const FGolaCrowdAgent& A, float H, float* NextH, FString* NextPlace) const {
	// ogni giorno un po' diverso: chi si sveglia tardi, chi esce prima (fino a ±25 minuti, sempre gli stessi per quel giorno)
	if (!A.bPrecise) H = FMath::Fmod(H + 24.f + ((int32)(((A.Seed0 ^ ((uint32)World.Day * 2654435761u)) >> 9) % 51) - 25) / 60.f, 24.f);
	const TArray<TPair<float, FString>>& Sc = (World.Day % 7 == 0 && !A.bNoFesta && A.Festa.Num()) ? A.Festa : A.Sched;
	FString Cur = Sc.Num() ? Sc.Last().Value : FString(TEXT("casa")); int32 NextI = 0;
	for (int32 i = 0; i < Sc.Num(); i++) { if (Sc[i].Key <= H) { Cur = Sc[i].Value; NextI = i + 1; } }
	if (NextH && NextPlace && Sc.Num()) { const auto& N = Sc[NextI % Sc.Num()]; *NextH = N.Key; *NextPlace = N.Value; }
	// GIORNO DI MERCATO (ogni 7 giorni, a metà settimana): chi a metà mattina sarebbe a casa o per strada va a fare la spesa in Piazza del Mercato
	if (World.Day % 7 == 3 && !A.bNoFesta && H >= 8.5f + (A.Seed0 % 7) * 0.2f && H < 10.5f + (A.Seed0 % 5) * 0.3f && A.Seed0 % 3 != 0 && (Cur == TEXT("casa") || Cur == TEXT("strada") || Cur == TEXT("alimentari"))) Cur = TEXT("piazza:2");
	return Cur;
}

void AGolaGameMode::CrowdTick(float Dt, AGolaCharacter* P) {
	if (Crowd.Num() == 0 || !P) return; const float Dt0 = Dt;
	CrowdMid = 4500.f; CrowdFar = 4500.f;   // (12 nov) i corpi solo entro 45 m; oltre la gente sfuma nella nebbia (prima 80 m di corpi e sagome fino a 150 m)
	const float H = World.Hour; const FVector PL = P->GetActorLocation();
	// 1) simulazione leggera di tutti: dove dovrebbe essere ognuno, e un passo lungo le strade (prima in X lungo la via, poi in Y)
	// chi è lontano (senza corpo e oltre la media distanza) si aggiorna a turno: un ottavo per fotogramma, con il tempo moltiplicato.
	// Così 1600 abitanti costano come 270: chi ti sta attorno si muove fluido, gli altri "a scatti" che nessuno vede
	CrowdFrame = (CrowdFrame + 1) & 7; const float DtLento = Dt * 8.f; const float NearR2 = CrowdMid * CrowdMid;
	for (int32 ai = 0; ai < Crowd.Num(); ai++) { FGolaCrowdAgent& A = Crowd[ai];
		if (A.bDead) continue;
		const bool bVicino = A.Body >= 0 || A.FleeT > 0.f || FVector::DistSquared2D(A.Pos, PL) < NearR2;
		if (!bVicino && (ai & 7) != CrowdFrame) continue;
		const float Da = bVicino ? Dt0 : DtLento;
		if (A.FleeT > 0.f) A.FleeT -= Da;
		const FString Pl = CrowdWhere(A, H);
		FVector Goal = Pl == TEXT("casa") ? A.Home : Pl == TEXT("strada") ? A.Home + FVector(0, -400, 0) : CityPlace(Pl);
		if (A.FleeT > 0.f) Goal = A.Pos + (A.Pos - PL).GetSafeNormal2D() * 1500.f;
		if (Goal != A.Goal) { A.Goal = Goal; A.Seed = A.Seed * 1103515245u + 12345u; A.Jit = FVector((A.Seed % 300) - 150.f, ((A.Seed >> 8) % 300) - 150.f, 0.f); }
		// fermo dove deve stare: ogni tanto si sposta di qualche passo (chiacchiera, guarda la merce, cambia banco), mai di corsa
		if (A.FleeT <= 0.f && !A.bMoving && Pl != TEXT("casa")) { A.WanderT -= Da; if (A.WanderT <= 0.f) { A.Seed = A.Seed * 1103515245u + 12345u; A.WanderT = 12.f + (A.Seed >> 4) % 40; A.Jit = FVector(FMath::Clamp(A.Jit.X + (float)((A.Seed >> 8) % 240) - 120.f, -260.f, 260.f), FMath::Clamp(A.Jit.Y + (float)((A.Seed >> 16) % 240) - 120.f, -260.f, 260.f), 0.f); } }
		const FVector G = A.Goal + A.Jit; const float Sp = (A.FleeT > 0.f ? 380.f : FVector::DistSquared2D(A.Pos, G) < 400.f * 400.f ? A.Speed * 0.55f : A.Speed) * Da;
		{ // si cammina dritti verso la meta, ma la Gola non si attraversa: se la strada passa sopra la voragine si gira attorno all'orlo
		  FVector Via = G; const FVector Gc = GolaVoragine; const float Rv = GolaRaggio + 900.f;
		  const FVector Seg = G - A.Pos; const float L2 = Seg.SizeSquared2D();
		  if (L2 > 1.f) { const float Tt = FMath::Clamp(FVector::DotProduct(Gc - A.Pos, Seg) / L2, 0.f, 1.f); const FVector Pc = A.Pos + Seg * Tt;
			if (FVector::DistSquared2D(Pc, Gc) < Rv * Rv) { const FVector D0 = (A.Pos - Gc).GetSafeNormal2D(); const float Cr = D0.X * (G - Gc).Y - D0.Y * (G - Gc).X;
				Via = Gc + D0.RotateAngleAxis(Cr >= 0.f ? 30.f : -30.f, FVector::UpVector) * (Rv + 300.f); } }
		  const FVector St = (Via - A.Pos); const float Ls = St.Size2D(); if (Ls > 5.f) A.Pos += St / Ls * FMath::Min(Sp, Ls); }
		A.bMoving = FVector::Dist2D(A.Pos, G) > 10.f;
		A.bInside = !A.bMoving && A.FleeT <= 0.f && (Pl == TEXT("casa") || Pl == TEXT("castello") || Pl == TEXT("caserma") || Pl == TEXT("covo") || Pl == TEXT("piacere"));   // dentro un edificio: invisibile
	}
	// 2) Assegnazione dei corpi. La copertura va verificata dalla camera di questo giro.
	CrowdAssignT -= Dt; bool bAssegnato = false;
	if (CrowdAssignT <= 0.f) {
		CrowdAssignT = 0.25f; bAssegnato = true;
		FVector CamL = PL; FRotator CamR = P->GetControlRotation();
		if (APlayerCameraManager* Cm = UGameplayStatics::GetPlayerCameraManager(this, 0)) { CamL = Cm->GetCameraLocation(); CamR = Cm->GetCameraRotation(); }
		const FVector Fw = CamR.Vector().GetSafeNormal2D();
		TSet<int32> Want; int32 Imp = 0; TArray<int32> Far;
		// chi ha già un corpo e resta in vista lo tiene (isteresi): i corpi non saltano da un abitante all'altro a ogni giro
		// i più vicini hanno SEMPRE il corpo (un ladro che ti sfiora deve esserci); gli ultimi 12 posti vanno a chi l'aveva già, così ai margini niente lampeggi
		// (13 nov, Brendon: "gli npc compaiono e scompaiono") Prima i 28 più vicini prendevano il corpo a ogni giro: nelle piazze affollate
		// il 28° e il 29° si scambiavano di continuo e la gente lampeggiava a 15-25 m. Ora: RAGGIO ADATTIVO (dove c'è folla si accorcia, così
		// dentro ci stanno solo quelli che hanno un corpo), chi ha il corpo LO TIENE, e un nuovo arrivato lo prende solo se è molto più vicino del più lontano.
		// (20 nov) Brendon: "gli omini spariscono, ricompaiono". L'osservatore li ha contati: decine al minuto, anche a 8-12 m, con salti di 20-37 m
		// (un corpo passato a un altro abitante davanti alla camera). Regola degli open world: CHI SI VEDE NON CAMBIA MAI.
		// - un corpo si toglie solo se l'abitante non e inquadrato (alle spalle o di lato) o se coperto oltre 50 m;
		// - un corpo nuovo si da solo a chi non e inquadrato o e coperto: non si "accende" nessuno davanti agli occhi;
		// - i corpi si preparano anche per chi ti sta alle spalle: girandoti la gente c'e gia.
		auto InVista = [&](const FVector& Pp) { const FVector D = Pp - CamL; const float L = D.Size2D(); return L < 250.f || FVector::DotProduct(D / FMath::Max(L, 1.f), Fw) > 0.2f; };
		int32 MzRaggi = 24;
		FCollisionQueryParams MzQuery;
		MzQuery.AddIgnoredActor(P);
		// Niente riuso al limite dei 50 m finche' il corpo e' in vista.
		// Verifiche a rotazione, almeno 18 dei 24 raggi restano per i nuovi ingressi.
		const int32 MzTurno = FMath::FloorToInt(GetWorld()->GetTimeSeconds() * 4.f);
		auto MzSchermato = [&](const FVector& MzFine, const FCollisionQueryParams& MzFiltro) {
			--MzRaggi;
			FHitResult MzHit;
			return GetWorld()->LineTraceSingleByChannel(MzHit, CamL, MzFine, ECC_Visibility, MzFiltro)
				&& !MzHit.bStartPenetrating && MzHit.Distance > 30.f && MzHit.Distance + 120.f < FVector::Dist(CamL, MzFine);
		};
		const float RLasc2 = (CrowdFar + 500.f) * (CrowdFar + 500.f);
		// La simulazione ha gia' mosso A.Pos, il corpo e' ancora nella posizione precedente.
		// Riservare i caduti e trattenere i vivi anche durante il passaggio del limite.
		TSet<int32> MzRiservati, MzCorpiInVista;
		for (int32 MzOrd = 0; MzOrd < CrowdPool.Num(); ++MzOrd) {
			const int32 MzIndice = (MzOrd + MzTurno) % CrowdPool.Num();
			const FGolaCrowdBody& MzSlot = CrowdPool[MzIndice];
			const AActor* MzAttore = MzSlot.A.Get();
			if (!MzAttore) {
				if (MzSlot.Agent < 0) MzRiservati.Add(MzIndice);
				continue;
			}
			if (MzAttore->IsHidden()) continue;
			const FVector MzPosCorpo = MzAttore->GetActorLocation();
			if (!InVista(MzPosCorpo)) continue;
			if (FVector::DistSquared2D(MzPosCorpo, CamL) >= RLasc2 && MzRaggi >= 21) {
				const USkeletalMeshComponent* MzPelle = MzAttore->FindComponentByClass<USkeletalMeshComponent>();
				if (MzPelle && GetWorld()->GetTimeSeconds() - MzPelle->GetLastRenderTimeOnScreen() > 0.55f) {
					FCollisionQueryParams MzUscita(MzQuery);
					MzUscita.AddIgnoredActor(MzAttore);
					const FVector MzCentro = MzPelle->Bounds.Origin;
					const FVector MzAlto(0, 0, MzPelle->Bounds.BoxExtent.Z);
					if (MzSchermato(MzCentro, MzUscita) && MzSchermato(MzCentro + MzAlto, MzUscita)
						&& MzSchermato(MzCentro - MzAlto, MzUscita)) continue;
				}
			}
			if (MzSlot.Agent < 0) MzRiservati.Add(MzIndice);
			else MzCorpiInVista.Add(MzSlot.Agent);
		}
		const int32 MzPosti = CrowdPool.Num() - MzRiservati.Num();
		for (const FGolaCrowdBody& B : CrowdPool) if (B.Agent >= 0) { const FGolaCrowdAgent& A = Crowd[B.Agent]; if (A.bDead) continue;
			const float D2 = FVector::DistSquared2D(A.Pos, CamL); const bool bVisto = MzCorpiInVista.Contains(B.Agent) || (InVista(A.Pos) && D2 < RLasc2);
			if (bVisto || (!A.bInside && D2 < RLasc2)) Want.Add(B.Agent); }   // chi e entrato in casa resta finche non ti giri
		if (Crowd.IsValidIndex(ThiefAgent) && !Crowd[ThiefAgent].bDead && Want.Num() < MzPosti) Want.Add(ThiefAgent);   /* il ladro ha sempre il suo corpo: deve poterti venire incontro anche davanti agli occhi */
		TArray<TPair<float, int32>> Cand;
		// Partenza fissa: spostare il cursore dentro l'indice saltava abitanti.
		const int32 MzInizio = CrowdRayCursor;

		for (int32 n = 0; n < Crowd.Num(); ++n) {
			const int32 i = (MzInizio + n) % Crowd.Num();
			const FGolaCrowdAgent& A = Crowd[i];
			if (A.bDead || A.bInside || A.Body >= 0) continue;
			const float D2 = FVector::DistSquared2D(A.Pos, CamL);
			if (D2 > CrowdFar * CrowdFar) continue;
			if (InVista(A.Pos)) {
				if (D2 <= 2500.f * 2500.f || MzRaggi < 3) continue;
				CrowdRayCursor = (i + 1) % Crowd.Num();
				// Stessa quota dei piedi usata da GolaGroundRig, anche sulle rampe.
				extern float GolaTerrenoAltezza(float X, float Y);
				const FVector MzBase(A.Pos.X, A.Pos.Y, GolaTerrenoAltezza(A.Pos.X, A.Pos.Y));
				auto MzCoperto = [&](float MzQuota) {
					return MzSchermato(MzBase + FVector(0, 0, MzQuota), MzQuery);
				};
				// Una finestra puo' lasciare visibile il busto anche se copre testa e piedi.
				if (!MzCoperto(185.f) || !MzCoperto(20.f) || !MzCoperto(110.f)) continue;
			}
			Cand.Add({ D2, i });
		}
		Cand.Sort([](const TPair<float, int32>& X, const TPair<float, int32>& Y) { return X.Key < Y.Key; });
		for (const auto& C : Cand) {
			if (Want.Num() < MzPosti) { Want.Add(C.Value); continue; }
			int32 Lontano = -1; float Ld = -1.f;   // pool pieno: si libera il corpo piu lontano tra quelli NON inquadrati, se e molto piu lontano
			for (int32 Wi : Want) { const FGolaCrowdAgent& Aw = Crowd[Wi]; if (MzCorpiInVista.Contains(Wi) || InVista(Aw.Pos)) continue; const float Dw = FVector::DistSquared2D(Aw.Pos, CamL); if (Dw > Ld) { Ld = Dw; Lontano = Wi; } }
			if (Lontano >= 0 && C.Key < Ld * 0.5f) { Want.Remove(Lontano); Want.Add(C.Value); } else break; }
		(void)Imp;   // (12 nov) niente più sagome a cilindro: lampeggiavano
		for (FGolaCrowdBody& B : CrowdPool) if (B.Agent >= 0 && !Want.Contains(B.Agent)) { Crowd[B.Agent].Body = -1; B.Agent = -1; if (B.Spada.IsValid()) { B.Spada->Destroy(); B.Spada = nullptr; } if (AActor* X = B.A.Get()) X->SetActorHiddenInGame(true); }
		for (int32 Ai : Want) {
			if (Crowd[Ai].Body >= 0) continue;
			for (int32 b = 0; b < CrowdPool.Num(); ++b) {
				if (CrowdPool[b].Agent >= 0 || MzRiservati.Contains(b)) continue;
				AActor* X = CrowdPool[b].A.Get();
				if (!X) continue;
				CrowdPool[b].Agent = Ai;
				Crowd[Ai].Body = b;
				// Al riuso non ereditare i 90 gradi di inclinazione del caduto.
				X->SetActorRotation(FRotator(0.f, X->GetActorRotation().Yaw, 0.f));
				X->SetActorLocation(FVector(Crowd[Ai].Pos.X, Crowd[Ai].Pos.Y, X->GetActorLocation().Z));
				X->SetActorHiddenInGame(false);
				break;
			}
		}
		// livello 1: oltre 30 m l'animazione si aggiorna meno spesso (come l'Animation Budget Allocator / URO)
		for (FGolaCrowdBody& B : CrowdPool) if (B.Agent >= 0) if (ASkeletalMeshActor* SA = Cast<ASkeletalMeshActor>(B.A.Get())) {
			const float Dd2 = FVector::DistSquared2D(Crowd[B.Agent].Pos, PL); const bool bLod1 = Dd2 > 2000.f * 2000.f; USkeletalMeshComponent* K = SA->GetSkeletalMeshComponent();
				K->SetComponentTickInterval(bLod1 ? 0.1f : 0.f); const bool bOmbra = Dd2 < 1800.f * 1800.f; if (K->CastShadow != bOmbra) K->SetCastShadow(bOmbra); }   // ombre solo per chi è vicino
		// livello 2: sagome lontane (una sola chiamata di disegno per tutte)
		// le sagome si spostano, non si rifanno da capo: svuotare e riempire l'istanza ogni 0,25 s la faceva sparire per un fotogramma (il lampeggio)
		if (UHierarchicalInstancedStaticMeshComponent* I = CrowdImpostors.Get()) {
			TArray<FTransform> Tr; Tr.Reserve(250); for (int32 Ai : Far) Tr.Add(FTransform(FRotator::ZeroRotator, Crowd[Ai].Pos + FVector(0, 0, 85), FVector(0.45f, 0.45f, 1.7f)));
			const FTransform Via(FRotator::ZeroRotator, FVector(0, 0, -100000.f), FVector(0.01f));   // le sagome che avanzano finiscono sotto terra, invisibili
			while (I->GetInstanceCount() < 250) I->AddInstance(Via);
			while (Tr.Num() < I->GetInstanceCount()) Tr.Add(Via);
			I->BatchUpdateInstancesTransforms(0, Tr, true, true, false); }
	}
	// 2b) le guardie in mezzo alla folla: se sei ricercato e ti vedono, diventano guardie vere (ti attaccano se hai fatto violenza, altrimenti ti arrestano)
	CityViolenceT = FMath::Max(0.f, CityViolenceT - Dt); GuardWakeT -= Dt;
	if (World.Wanted >= 2 && GuardWakeT <= 0.f) { GuardWakeT = 1.f; int32 Armed = 0; for (const FGolaCrowdAgent& A : Crowd) if (A.bArmed) Armed++;
		for (int32 i = 0; i < Crowd.Num() && Armed < 8; i++) { FGolaCrowdAgent& A = Crowd[i];
			if (A.bDead || A.bArmed || A.Body < 0 || !(A.Role.Contains(TEXT("Guardia")) || A.Role == TEXT("Capitano della Vigilanza") || A.Role == TEXT("Recluta"))) continue;
			if (FVector::DistSquared2D(A.Pos, PL) > 3000.f * 3000.f) continue;
			FGolaMobDef G; G.Name = A.Role + TEXT(" ") + A.Name; G.Fam = EGolaFam::Bestia; G.HP = A.HP; G.Speed = 420; G.Scale = 1.f; G.Tint = FLinearColor(0.35f, 0.35f, 0.42f); G.XP = 20;
			G.Attacks = { FGolaAttackDef{} }; G.Attacks[0].Damage = 12; G.Attacks[0].Range = 150; G.Attacks[0].Windup = 0.5f; G.Attacks[0].Cooldown = 1.2f;
			const FTransform T(A.Pos + FVector(0, 0, 120)); AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), T); if (!F) continue;
			F->Init(G, 3, false); F->bGuard = true; F->bHostile = CityViolenceT > 0.f; F->FinishSpawning(T); FloorActors.Add(F); Guards.Add(F);
			A.bArmed = true; A.bInside = true; if (CrowdPool.IsValidIndex(A.Body)) { if (AActor* X = CrowdPool[A.Body].A.Get()) X->SetActorHiddenInGame(true); CrowdPool[A.Body].Agent = -1; } A.Body = -1; Armed++;
			if (Armed == 1) Msg(CityViolenceT > 0.f ? TEXT("Guardie! Ti hanno visto colpire la gente: estraggono le armi.") : TEXT("Una guardia ti riconosce e ti viene incontro."));
		} }
	if (World.Wanted == 0) for (FGolaCrowdAgent& A : Crowd) if (A.bArmed && !A.bDead) { A.bArmed = false; A.bInside = false; }   // pace fatta: tornano a fare la ronda
	ThiefTick(Dt, P); RissaTick(Dt, P);
	// 3) i corpi seguono il loro abitante; i colpi del giocatore li feriscono
	for (int32 b = 0; b < CrowdPool.Num(); b++) {
		FGolaCrowdBody& B = CrowdPool[b]; ASkeletalMeshActor* SA = Cast<ASkeletalMeshActor>(B.A.Get()); if (!SA || B.Agent < 0) continue; FGolaCrowdAgent& A = Crowd[B.Agent];
		const FVector Old = SA->GetActorLocation(); const FVector To = A.Pos - Old;
		SA->SetActorLocation(FVector(A.Pos.X, A.Pos.Y, Old.Z > -1000.f ? Old.Z : 0.f)); { extern float GolaTerrenoAltezza(float X, float Y); GolaGroundRig(SA, GolaTerrenoAltezza(A.Pos.X, A.Pos.Y)); }   /* (14 nov) la folla cammina sul terreno a conca */
		if (To.SizeSquared2D() > 1.f) SA->SetActorRotation(FMath::RInterpTo(SA->GetActorRotation(), FRotator(0.f, To.Rotation().Yaw - 90.f, 0.f), Dt, 8.f));
		else if (!A.bMoving && ((b + CrowdFrame) & 3) == 0) {   // fermo (controllato un fotogramma su quattro): se c'è qualcuno accanto si girano l'uno verso l'altro, come chi chiacchiera
			for (int32 o = 0; o < CrowdPool.Num(); o++) { if (o == b || CrowdPool[o].Agent < 0) continue; const FVector Dd = Crowd[CrowdPool[o].Agent].Pos - A.Pos;
				if (Dd.SizeSquared2D() < 230.f * 230.f && Dd.SizeSquared2D() > 1.f) { SA->SetActorRotation(FMath::RInterpTo(SA->GetActorRotation(), FRotator(0.f, Dd.Rotation().Yaw - 90.f, 0.f), Dt, 3.f)); break; } } }
		// le reclute nel campo della Gendarmeria si scontrano a coppie: colpi di spada a vuoto, uno contro l'altro
		const bool bDuello = !A.bMoving && A.FleeT <= 0.f && (A.Role == TEXT("Recluta") || A.Role == TEXT("Allievo Discensore") || A.Role == TEXT("Soldato di leva")) && FVector::DistSquared2D(A.Pos, FVector(0, 1800, 0)) < 750.f * 750.f;
		const bool bTiro = !A.bMoving && A.FleeT <= 0.f && A.Role == TEXT("Arciere della Gendarmeria") && FVector::DistSquared2D(A.Pos, FVector(1900, 2600, 0)) < 900.f * 900.f;
		if (bTiro) SA->SetActorRotation(FRotator(0.f, 0.f, 0.f));   // guardano i bersagli, a nord (il modello guarda +Y)
		if (bDuello && bAssegnato) { int32 Best = -1; float Bd = 1e12f; for (int32 o = 0; o < CrowdPool.Num(); o++) { if (o == b || CrowdPool[o].Agent < 0) continue; const float D2 = FVector::DistSquared2D(Crowd[CrowdPool[o].Agent].Pos, A.Pos); if (D2 < Bd) { Bd = D2; Best = o; } }
			if (Best >= 0) { const FVector Dd = Crowd[CrowdPool[Best].Agent].Pos - A.Pos; if (Dd.SizeSquared2D() > 1.f) SA->SetActorRotation(FRotator(0.f, Dd.Rotation().Yaw - 90.f, 0.f)); } }
		// la spada di legno in mano finché si allena; via appena smette
		if (bDuello && !B.Spada.IsValid()) { USkeletalMeshComponent* K = SA->GetSkeletalMeshComponent(); FName Osso = NAME_None;
			for (const TCHAR* Nm : { TEXT("hand_r"), TEXT("Hand_R"), TEXT("hand.R"), TEXT("RightHand"), TEXT("mixamorig:RightHand"), TEXT("Hand.R") }) if (K && K->GetBoneIndex(FName(Nm)) != INDEX_NONE) { Osso = FName(Nm); break; }
			if (Osso != NAME_None) if (AActor* Sw = Prop(CubeMesh, SA->GetActorLocation(), FVector(0.06f, 0.06f, 0.85f), FLinearColor(0.55f, 0.4f, 0.22f), false)) {
				Sw->AttachToComponent(K, FAttachmentTransformRules(EAttachmentRule::SnapToTarget, EAttachmentRule::SnapToTarget, EAttachmentRule::KeepWorld, false), Osso);
				Sw->SetActorScale3D(FVector(0.06f, 0.06f, 0.85f));   // misura vera nel mondo (85 cm): prima prendeva la scala dell'osso e diventava grande mezzo schermo
				Sw->SetActorLocation(K->GetSocketLocation(Osso) + K->GetSocketRotation(Osso).RotateVector(FVector(0, 0, 38.f))); B.Spada = Sw; } }
		else if (!bDuello && B.Spada.IsValid()) { B.Spada->Destroy(); B.Spada = nullptr; }
		const TCHAR* Act = A.FleeT > 0.f ? TEXT("Run") : A.bMoving ? TEXT("Walk") : bDuello ? ((b + (int32)(GetWorld()->GetTimeSeconds() / 2.5f)) % 2 ? TEXT("Attack") : TEXT("Attack2")) : bTiro ? TEXT("Attack2") : TEXT("Idle");
		static TSet<FString> MzAnimMancanti; const bool bMzUm = B.Asset.StartsWith(TEXT("Umano_"));
		const FString MzAct = !bMzUm ? FString(Act) : FCString::Strcmp(Act, TEXT("Idle")) == 0 ? FString::Printf(TEXT("CivIdle%s"), (b % 4) == 0 ? TEXT("") : *FString::FromInt(1 + b % 4)) : FCString::Strcmp(Act, TEXT("Walk")) == 0 ? FString(TEXT("CivWalk")) : FCString::Strcmp(Act, TEXT("Run")) == 0 ? FString(TEXT("CivRun")) : FString(Act);
		const FString MzAk = bMzUm ? FString::Printf(TEXT("/Game/LaGola/NPC/Umani/Anim2/A_Umano_%s"), *MzAct) : FString::Printf(TEXT("/Game/LaGola/Creatures/%s/A_%s_%s"), *B.Asset, *B.Asset, Act);   /* (20 nov) animazione mancante: si cercava a ogni fotogramma (caricamento sincrono = scatto) */
		if (B.Anim != Act && MzAnimMancanti.Contains(MzAk)) B.Anim = Act;
		if (B.Anim != Act) { if (!FPackageName::DoesPackageExist(MzAk)) MzAnimMancanti.Add(MzAk); }
		if (B.Anim != Act && !MzAnimMancanti.Contains(MzAk)) if (UAnimSequence* S = LoadObject<UAnimSequence>(nullptr, *(MzAk + TEXT(".") + FPackageName::GetShortName(MzAk)))) {
#if WITH_EDITOR
			S->WaitOnExistingCompression(true); if (!S->IsCompressedDataValid()) continue;   // animazione ancora in compressione (gioco lanciato dall'editor): crash come per i mostri
#endif
			S->AddToRoot();   // mai liberata dal garbage collector mentre la folla la usa
			if (bMzUm) GolaAnimGioca(SA->GetSkeletalMeshComponent(), S, true, 0.25f, true); else SA->GetSkeletalMeshComponent()->PlayAnimation(S, true); B.Anim = Act; }
		if (bAssegnato) for (FInteractable& I : Interactables) if (I.Actor == SA) { I.Label = B.Agent == ThiefAgent ? FString::Printf(TEXT("AFFERRA IL LADRO — %s"), *A.Name) : FString::Printf(TEXT("Parla — %s (%s)"), *A.Name, *A.Role); break; }   // le etichette 4 volte al secondo, non a ogni fotogramma
		// colpito: il giocatore sta attaccando e l'abitante è davanti a lui, vicino
		if (P->bAttacking && A.HitCd <= 0.f) { const FVector D = A.Pos - PL; if (D.Size2D() < 230.f && FVector::DotProduct(D.GetSafeNormal2D(), P->GetActorForwardVector()) > 0.4f) CrowdHurt(B.Agent, 22.f, P); }
		A.HitCd = FMath::Max(0.f, A.HitCd - Dt);
	}
}

void AGolaGameMode::CrowdHurt(int32 Ai, float Dmg, AGolaCharacter* P) {
	if (!Crowd.IsValidIndex(Ai)) return; FGolaCrowdAgent& A = Crowd[Ai]; if (A.bDead) return;
	A.HP -= Dmg; A.HitCd = 0.45f; A.FleeT = A.Indole == 0 ? 12.f : 0.f; CityViolenceT = 120.f;   // per due minuti le guardie che ti vedono attaccano
	if (A.HP > 0.f && A.Indole >= 1 && !A.bArmed && Ai != ThiefAgent) {   // non scappa: reagisce. E gli avventurieri vicini gli danno man forte
		RissaSpawn(Ai, P); int32 Join = 0;
		for (int32 o = 0; o < Crowd.Num() && Join < 2; o++) { FGolaCrowdAgent& O = Crowd[o]; if (o == Ai || O.bDead || O.bArmed || O.bInside || O.Indole < 2) continue; if (FVector::DistSquared2D(O.Pos, A.Pos) < 1400.f * 1400.f) { RissaSpawn(o, P); Join++; } } }
	GolaSfx(this, TEXT("Colpo_Carne"), A.Pos + FVector(0, 0, 100), 0.8f);
	// i vicini scappano; un testimone chiama la Vigilanza
	bool bWit = false; for (FGolaCrowdAgent& O : Crowd) if (!O.bDead && &O != &A && FVector::DistSquared2D(O.Pos, A.Pos) < 1500.f * 1500.f) { if (O.Indole < 2 && !O.bArmed) O.FleeT = 10.f; bWit = true; }
	const bool bGuard = A.Role.Contains(TEXT("Guardia")) || A.Role == TEXT("Capitano della Vigilanza");
	if (Ai == ThiefAgent) {   // il ladro: colpirlo non è un crimine; ucciderlo ti riprende l'oro ma ti macchia il karma (meglio catturarlo)
		CityViolenceT = 0.f; if (A.HP > 0.f) return;
		A.bDead = true; if (CrowdPool.IsValidIndex(A.Body)) { if (AActor* X = CrowdPool[A.Body].A.Get()) X->SetActorRotation(FRotator(0, X->GetActorRotation().Yaw, 90)); CrowdPool[A.Body].Agent = -1; } A.Body = -1;
		P->Monete += ThiefLoot; AddOnore(-3.f, TEXT("hai ucciso un ladro invece di catturarlo")); if (bWit) AddCrime(TEXT("eccesso di difesa"), 1, true, A.Pos);
		Msg(FString::Printf(TEXT("Hai ucciso %s. Ti riprendi le tue %d monete. La gente ti guarda storto. (karma −)"), *A.Name, ThiefLoot)); ThiefAgent = -1; ThiefLoot = 0; return; }
	if (A.HP <= 0.f) {
		A.bDead = true; if (A.Body >= 0 && CrowdPool.IsValidIndex(A.Body)) { if (AActor* X = CrowdPool[A.Body].A.Get()) { X->SetActorRotation(FRotator(0, X->GetActorRotation().Yaw, 90)); } CrowdPool[A.Body].Agent = -1; A.Body = -1; }   // resta a terra finché il corpo non viene riciclato
		Msg(FString::Printf(TEXT("%s (%s) è morto."), *A.Name, *A.Role));
		AddCrime(bGuard ? TEXT("omicidio di una guardia") : TEXT("omicidio"), bGuard ? 4 : 3, bWit, A.Pos);
		if (A.bPrecise) Flags.Add(TEXT("morto_") + A.Name);
	} else AddCrime(TEXT("aggressione"), 1, bWit, A.Pos);
	if (World.Wanted < 2 && (bWit || bGuard)) World.Wanted = 2;   // chi colpisce la gente in strada si ritrova le guardie addosso
}

FString AGolaGameMode::CrowdTalk(int32 Body) const {
	if (!CrowdPool.IsValidIndex(Body) || CrowdPool[Body].Agent < 0) return FString(); const FGolaCrowdAgent& A = Crowd[CrowdPool[Body].Agent];
	float NH = 0.f; FString NP; const FString Cur = CrowdWhere(A, World.Hour, &NH, &NP);
	auto Nice = [](const FString& K) -> FString { if (K == TEXT("casa")) return TEXT("a casa"); if (K == TEXT("strada")) return TEXT("per strada"); if (K == TEXT("inn")) return TEXT("alla Locanda del Gradino"); if (K == TEXT("temple")) return TEXT("in chiesa");
		for (const FLand& L : GLand) if (K == L.Kind) { FString S = L.Label; int32 D = -1; if (S.FindChar(TEXT('—'), D)) S = S.Left(D).TrimEnd(); return TEXT("da ") + S; } return K; };
	if (World.Wanted >= 2) return FString::Printf(TEXT("%s (%s): «Stammi lontano! Guardie!»"), *A.Name, *A.Role);
	if (Rep.FindRef(TEXT("peccato_morti")) > 0 && ((A.Seed + (uint32)World.Day) % 6u) == 0u) {   // della Casa del Peccato non si parla: solo a mezza voce
		static const TCHAR* Mv[] = {
			TEXT("Della Casa del Peccato? ...Non se ne parla. Ci vanno da soli, nessuno li costringe. È questo che fa paura."),
			TEXT("Mio cugino ci è andato una sera. È tornato felice. La sera dopo ci è tornato, e basta."),
			TEXT("Lo so che si muore, lì. Lo sanno tutti. Ci vado lo stesso, stanotte. Non riesco a non andarci."),
			TEXT("La Vigilanza? Non è un crimine morire contenti, dicono. Abbassa la voce."),
			TEXT("Mio marito dice che passa dalla bottega. Lo so dove va. Gli ho preparato il vestito buono."),
			TEXT("Hanno occhi che ti chiamano per nome anche se non gliel'hai mai detto. Io ci passo lontano. Per ora.") };
		return FString::Printf(TEXT("%s (%s), a bassa voce: «%s»"), *A.Name, *A.Role, Mv[(A.Seed / 7u) % UE_ARRAY_COUNT(Mv)]); }
	// l'esercito: tutti finiscono al fronte, nella Guerra dei Mille Anni
	if (A.Role == TEXT("Recluta") || A.Role == TEXT("Soldato di leva") || A.Role == TEXT("Arciere della Gendarmeria") || A.Role.Contains(TEXT("Guardia")) || A.Role == TEXT("Capitano della Vigilanza")) {
		static const TCHAR* Fr[] = {
			TEXT("Ci addestrano tre stagioni, poi ci spediscono al fronte. Tutti. La Guerra dei Mille Anni non finisce mai, ha sempre fame di gente."),
			TEXT("Mio nonno è partito per il fronte. Mio padre pure. La Guerra dei Mille Anni se li è presi tutti e due. Adesso tocca a me."),
			TEXT("Nessuno sa più contro chi combattiamo, al fronte. Si sa solo che si parte, e che di quelli che tornano se ne contano sulle dita."),
			TEXT("Dicono che la Guerra dei Mille Anni sia cominciata quando hanno scavato la Gola. Io dico solo che domani parte un'altra colonna."),
			TEXT("Qui la Gendarmeria fa di noi soldati. Poi il Concilio ci manda al fronte, e Soglia si dimentica come ti chiamavi.") };
		return FString::Printf(TEXT("%s, %s: «%s»"), *A.Name, *A.Role, Fr[(A.Seed0 >> 3) % UE_ARRAY_COUNT(Fr)]); }
	return A.bPrecise
		? FString::Printf(TEXT("%s, %s: «A quest'ora sto %s. Alle %s vado %s. Ogni giorno così, puoi regolarci l'orologio.»"), *A.Name, *A.Role, *Nice(Cur), *HourStr(NH), *Nice(NP))
		: FString::Printf(TEXT("%s, %s: «Più tardi vado %s. Che vuoi?»"), *A.Name, *A.Role, *Nice(NP));
}

// ---------------------------------------------------------------- ESECUZIONI IN PIAZZA (solo col karma negativo)
// Ogni tanto, in piazza: un palo, il boia, un banditore che legge la condanna. Il condannato viene arso vivo: niente di esplicito,
// si vedono il fuoco, il fumo, la folla che guarda, e si sentono le parole del banditore. Poi resta la cenere per un po'.
void AGolaGameMode::EsecuzioneTick(float Dt, AGolaCharacter* P) {
	if (!P || CurrentFloor != 0 || InInterior()) return;
	if (EsecT < 0.f) {   // in corso
		EsecFase += Dt; const FVector C = EsecPos;
		static const TCHAR* Accuse[] = {
			TEXT("per rapina sulla strada del mulino"), TEXT("per l'omicidio di un mercante di sale"), TEXT("per aver mancato di rispetto a Sua Maestà il Re"),
			TEXT("per aver bestemmiato il Concilio davanti alla chiesa"), TEXT("per aver rubato un pane e due candele"), TEXT("per aver nascosto un disertore della Vigilanza"),
			TEXT("per debiti non pagati alla Banca di Soglia"), TEXT("per aver venduto cenere bianca ai figli dei Discensori"), TEXT("per aver sputato sullo stendardo reale"),
			TEXT("per stregoneria: parlava con le voci della Gola"), TEXT("per aver tenuto in casa un libro proibito dal Concilio"), TEXT("per l'omicidio della propria moglie"),
			TEXT("per aver riso durante la messa del Concilio"), TEXT("per furto di bestiame alla Scuderia") };
		static const TCHAR* Nomi[] = { TEXT("Garro di Fondovalle"), TEXT("Ilde la Rossa"), TEXT("Bertoldo il Calzolaio"), TEXT("Senna di Porta Est"), TEXT("Arvo figlio di Arvo"), TEXT("Marta delle Concerie"), TEXT("Il vecchio Tobia"), TEXT("Lisandro il Barcaiolo") };
		const int32 Ac = EsecSeme % UE_ARRAY_COUNT(Accuse), Nm = (EsecSeme / 7) % UE_ARRAY_COUNT(Nomi);
		const bool bVicino = FVector::DistSquared2D(P->GetActorLocation(), C) < 4500.f * 4500.f; const FString Pz = PiazzeNomi.IsValidIndex(EsecPiazza) ? PiazzeNomi[EsecPiazza] : FString(TEXT("piazza"));
		auto Una = [&](int32 Passo, float T, const FString& Line) { if (EsecPasso == Passo && EsecFase >= T) { EsecPasso++; if (bVicino) Msg(Line); } };   // da lontano senti solo la campana
		if (EsecPasso == 0) { EsecPasso++; Msg(bVicino ? TEXT("Una campana suona a morto. La gente si raduna attorno a un palo. Il boia aspetta, col cappuccio nero; accanto, un Lume del Concilio con la torcia della Fiamma.") : FString::Printf(TEXT("Da lontano, la campana a morto: in %s stanno per bruciare qualcuno."), *Pz)); }
		Una(1, 5.f, FString::Printf(TEXT("Il banditore srotola la pergamena: «Cittadini di Soglia! %s, %s, è condannato al rogo, secondo la legge del Re e la volontà del Concilio.»"), Nomi[Nm], Accuse[Ac]));
		Una(2, 10.f, TEXT("Il Lume del Concilio alza la torcia: «Fiamma che vegli, prendi ciò che è sporco e rendilo cenere pulita.» La folla risponde: «Che arda e sia perdonato.»"));
		Una(3, 13.f, TEXT("Il Lume passa la torcia accesa al boia. «Che serva da esempio.»"));
		if (EsecPasso == 4 && EsecFase >= 16.f) { EsecPasso++; SpawnVFX(TEXT("Colonna_Fuoco"), C + FVector(0, 0, 40), FRotator::ZeroRotator, 0.6f, 1.6f, 14.f); GolaSfx(this, TEXT("Esplosione"), C, 0.5f, 0.6f);
			if (AActor* V = EsecVittima.Get()) V->SetActorHiddenInGame(true); if (bVicino) Msg(TEXT("Le fiamme salgono. La folla resta in silenzio. Qualcuno si copre gli occhi, qualcuno no.")); }
		Una(5, 30.f, TEXT("Del palo resta un moncone nero. La folla si disperde senza parlare."));
		if (EsecFase >= 34.f) { for (const TWeakObjectPtr<AActor>& W : EsecAttori) if (AActor* A = W.Get()) if (A != EsecPalo.Get()) A->Destroy(); EsecAttori.Empty(); EsecT = FMath::FRandRange(420.f, 900.f); EsecPasso = 0; }   // il palo bruciato resta
		return; }
	if (World.Onore >= 0.f) return;   // solo col karma negativo la città si incattivisce così
	EsecT -= Dt; if (EsecT > 0.f) return;
	// prepara la scena in piazza
	EsecSeme = FMath::Rand(); EsecFase = 0.f; EsecPasso = 0; EsecT = -1.f; EsecPiazza = PiazzePos.Num() ? FMath::RandRange(0, PiazzePos.Num() - 1) : 0; EsecPos = PiazzePos.IsValidIndex(EsecPiazza) ? PiazzePos[EsecPiazza] + FVector(0, 300, 0) : FVector(0, 900, 0);   // ogni volta in una piazza diversa
	if (AActor* Old = EsecPalo.Get()) Old->Destroy();
	auto Add = [&](AActor* A) { if (A) { EsecAttori.Add(A); FloorActors.Add(A); } return A; };
	EsecPalo = Add(Prop(CylMesh, EsecPos + FVector(0, 0, 160), FVector(0.25f, 0.25f, 3.2f), FLinearColor(0.25f, 0.18f, 0.1f)));
	Add(Prop(CylMesh, EsecPos + FVector(0, 0, 20), FVector(1.6f, 1.6f, 0.4f), FLinearColor(0.35f, 0.25f, 0.12f)));   // fascine
	USkeletalMesh* SK = LoadObject<USkeletalMesh>(nullptr, TEXT("/Game/LaGola/Creatures/Cittadino_3/SK_Cittadino_3.SK_Cittadino_3"));
	auto Figura = [&](const FVector& L, float Yaw, FLinearColor Col, uint32 Seme) -> AActor* {
		if (SK) if (ASkeletalMeshActor* SA = GetWorld()->SpawnActor<ASkeletalMeshActor>(L, FRotator(0, Yaw, 0))) { SA->GetSkeletalMeshComponent()->SetSkeletalMesh(SK); SA->GetSkeletalMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); GolaGroundRig(SA, 0.f); TintByName(SA->GetSkeletalMeshComponent(), BaseMat, Seme, Col); return Add(SA); }
		return Add(Prop(CylMesh, L + FVector(0, 0, 90), FVector(0.4f, 0.4f, 1.8f), Col, false)); };
	EsecVittima = Figura(EsecPos + FVector(0, 40, 0), 180.f, FLinearColor(0.7f, 0.68f, 0.62f), 5150);   // il condannato, legato al palo
	Figura(EsecPos + FVector(180, -60, 0), 200.f, FLinearColor(0.05f, 0.05f, 0.05f), 5151);              // il boia
	Figura(EsecPos + FVector(-220, -120, 0), 160.f, FLinearColor(0.45f, 0.1f, 0.12f), 5152);             // il banditore
	Figura(EsecPos + FVector(120, -220, 0), 190.f, FLinearColor(0.85f, 0.82f, 0.74f), 5153);             // il Lume del Concilio, in bianco
	for (int32 k = 0; k < 18; k++) { const float A = PI * (0.6f + 0.8f * k / 17.f); Figura(EsecPos + FVector(FMath::Cos(A) * 700.f, FMath::Sin(A) * 700.f - 200.f, 0), FMath::RadiansToDegrees(A) + 180.f, FLinearColor::MakeFromHSV8((uint8)(k * 37), 60, 110), 5200 + k); }   // la folla
}

// ---------------------------------------------------------------- RISSE: chi non scappa ti risponde
// Popolani e contadini: pugni, a mani nude. In taverna chi ha il boccale in mano te lo tira addosso, poi viene sotto.
// Avventurieri: col loro mestiere. Spada (colpo e fendente pesante), magia (dardo da lontano, onda se gli stai addosso),
// arco (frecce da lontano, pugnale se ti avvicini). Se ti allontani molto o smetti, si calmano e tornano alla loro vita.
void AGolaGameMode::RissaSpawn(int32 Ai, AGolaCharacter* P) {
	if (!Crowd.IsValidIndex(Ai) || !P) return; FGolaCrowdAgent& A = Crowd[Ai]; if (A.bDead || A.bArmed) return;
	const FString Dove = CrowdWhere(A, World.Hour); const bool bTaverna = (InInterior() && (InteriorKind == TEXT("taverna") || InteriorKind == TEXT("inn"))) || Dove == TEXT("taverna") || Dove == TEXT("inn");
	FGolaMobDef G; G.Fam = EGolaFam::Bestia; G.HP = FMath::Max(10.f, A.HP); G.Scale = 1.f; G.XP = 6; G.Speed = 330.f; G.Tint = FLinearColor(0.45f, 0.4f, 0.35f);
	auto Atk = [](EGolaAtk K, float Dmg, float Rng, float Wu, float Cd) { FGolaAttackDef D; D.Kind = K; D.Damage = Dmg; D.Range = Rng; D.Windup = Wu; D.Cooldown = Cd; return D; };
	FString Line; bool bCalice = false;
	switch (A.Indole) {
	case 2: G.Name = TEXT("Avventuriero di spada"); G.HP = 110.f; G.Speed = 380.f; G.XP = 25; G.Attacks = { Atk(EGolaAtk::Normale, 11, 170, 0.45f, 1.0f), Atk(EGolaAtk::Pesante, 18, 180, 0.9f, 1.6f) }; Line = TEXT("estrae la spada"); break;
	case 3: G.Name = TEXT("Mago avventuriero"); G.HP = 70.f; G.Speed = 320.f; G.XP = 25; G.Attacks = { Atk(EGolaAtk::Proiettile, 14, 900, 0.9f, 2.2f), Atk(EGolaAtk::Onda, 12, 300, 0.8f, 3.f) }; Line = TEXT("alza le mani: l'aria si accende"); break;
	case 4: G.Name = TEXT("Arciere avventuriero"); G.HP = 80.f; G.Speed = 360.f; G.XP = 25; G.Attacks = { Atk(EGolaAtk::Proiettile, 9, 1100, 0.7f, 1.6f), Atk(EGolaAtk::Normale, 8, 130, 0.35f, 0.8f) }; Line = TEXT("incocca una freccia (se ti avvicini, tira fuori il pugnale)"); break;
	default:
		if (bTaverna) { G.Name = TEXT("Avventore ubriaco"); G.Attacks = { Atk(EGolaAtk::Proiettile, 6, 650, 0.5f, 3.f), Atk(EGolaAtk::Normale, 5, 120, 0.45f, 1.1f) }; bCalice = true; Line = TEXT("ti tira il boccale addosso"); }
		else { G.Name = TEXT("Popolano infuriato"); G.Attacks = { Atk(EGolaAtk::Normale, 5, 120, 0.45f, 1.1f) }; Line = TEXT("alza i pugni"); }
		break; }
	const FTransform T(A.Pos + FVector(0, 0, 120)); AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), T, nullptr, nullptr, ESpawnActorCollisionHandlingMethod::AdjustIfPossibleButAlwaysSpawn); if (!F) return;   // in mezzo alla folla: si sposta un po' ma nasce sempre
	F->Init(G, 1, false); F->bHostile = true; F->FinishSpawning(T); FloorActors.Add(F);
	A.bArmed = true; A.bInside = true; if (CrowdPool.IsValidIndex(A.Body)) { if (AActor* X = CrowdPool[A.Body].A.Get()) X->SetActorHiddenInGame(true); CrowdPool[A.Body].Agent = -1; } A.Body = -1;
	FGolaRissa Rs; Rs.F = F; Rs.Ai = Ai; Rs.bCalice = bCalice; Risse.Add(Rs);
	Msg(FString::Printf(TEXT("%s (%s) non scappa: %s."), *A.Name, *A.Role, *Line));
}
void AGolaGameMode::RissaTick(float Dt, AGolaCharacter* P) {
	for (int32 i = Risse.Num() - 1; i >= 0; i--) { FGolaRissa& Rs = Risse[i]; Rs.T += Dt; AGolaFoe* F = Rs.F.Get();
		if (!Crowd.IsValidIndex(Rs.Ai)) { Risse.RemoveAt(i); continue; } FGolaCrowdAgent& A = Crowd[Rs.Ai];
		if (!F || F->bDead) {   // l'hai ammazzato
			A.bDead = true; A.bArmed = false; Msg(FString::Printf(TEXT("%s (%s) è morto."), *A.Name, *A.Role)); AddCrime(TEXT("omicidio"), 3, true, A.Pos); if (A.bPrecise) Flags.Add(TEXT("morto_") + A.Name); if (World.Wanted < 2) World.Wanted = 2; Risse.RemoveAt(i); continue; }
		if (Rs.bCalice && Rs.T > 2.5f && F->Def.Attacks.Num() > 1) { F->Def.Attacks.RemoveAt(0); Rs.bCalice = false; }   // il boccale l'ha tirato: adesso pugni
		const float D = P ? FVector::Dist2D(F->GetActorLocation(), P->GetActorLocation()) : 1e9f;
		if (D > 3500.f || Rs.T > 90.f || CurrentFloor != 0) {   // si calma: torna a essere un abitante, ammaccato
			A.Pos = F->GetActorLocation(); A.Pos.Z = 0.f; A.HP = FMath::Max(10.f, F->HP); A.bArmed = false; A.bInside = false; A.FleeT = 0.f; F->Destroy(); Risse.RemoveAt(i); } }
}
