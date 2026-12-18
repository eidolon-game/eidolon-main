// ============================================================================
//  LE FOGNE DI SOGLIA — area esplorabile FISSA (disegnata a mano qui sotto: uguale per tutti, non procedurale)
//  - Tre tombini in città (piazza, mercato, bassifondi) portano ai tre pozzi d'uscita.
//  - Ratti del sale ovunque; nella Sala del Nido il Re dei Ratti.
//  - Di notte i ratti escono dai tombini in città.
//  - Prime missioni: 1) Caccia ai ratti del sale (12)  2) Il Re dei Ratti  (date dal sergente della Vigilanza al tombino della piazza)
// ============================================================================
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "GolaAudio.h"
#include "Engine/World.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Kismet/GameplayStatics.h"
#include "GameFramework/PlayerController.h"

namespace {
	// # muro  . passerella  ~ canale (acqua bassa)  1/2/3 pozzi d'uscita (piazza / mercato / bassifondi)  r ratti  N nido (Re dei Ratti)  t torcia  c cassa  g grata
	static const TCHAR* GFogne[] = {
		TEXT("#############################"),
		TEXT("#1..t....#.......r.....#....#"),
		TEXT("#.###.##.#.#####.####..#.c..#"),
		TEXT("#.#~~~~#...#~~~#....#..#....#"),
		TEXT("#.#~r~~#.r.#~~~####.#..##.###"),
		TEXT("#...~~...###~~~~~~#.#...t...#"),
		TEXT("###.~~.###r..~~~~~#.####.##.#"),
		TEXT("#.t.~~.....#.~~~~~#....#..#2#"),
		TEXT("#.####.#####.###.####.##..#.#"),
		TEXT("#....#.r...#...g.....r....#.#"),
		TEXT("####.#####.###.####.#######.#"),
		TEXT("#c...~~~~~.....~~~~.....t...#"),
		TEXT("#.##.~~r~~.###.~~~~.###.##..#"),
		TEXT("#.##.~~~~~.#NNNNN~~.#3#.#r..#"),
		TEXT("#..t.......#NNNNN...#.#.....#"),
		TEXT("#############################"),
	};
	constexpr float FT = 320.f;   // lato di una casella
	const FVector GO(80000.f, 0.f, -3000.f);   // le fogne stanno lontane e sotto la città
	FVector FW(int32 x, int32 y, float z = 0.f) { return GO + FVector((x - 14) * FT, (y - 8) * FT, z); }
	// tombini in città e loro pozzo
	const FVector GTombini[3] = { FVector(600.f, -1500.f, 0.f), FVector(7200.f, 1200.f, 0.f), FVector(9600.f, -8400.f, 0.f) };
}

FVector AGolaGameMode::TombinoCitta(int32 i) const { return GTombini[FMath::Clamp(i, 0, 2)]; }

void AGolaGameMode::BuildTombini() {
	static const TCHAR* Nm[] = { TEXT("Tombino della piazza"), TEXT("Tombino del mercato"), TEXT("Tombino dei bassifondi") };
	for (int32 i = 0; i < 3; i++) { AActor* T = Prop(CylMesh, GTombini[i] + FVector(0, 0, 2), FVector(1.3f, 1.3f, 0.06f), FLinearColor(0.15f, 0.15f, 0.16f), false);
		Interactables.Add({T, FString::Printf(TEXT("fogne:%d"), i + 1), FString::Printf(TEXT("%s — scendi nelle fogne"), Nm[i])}); }
	// il sergente della Vigilanza con le prime missioni, accanto al tombino della piazza
	AActor* S = Prop(CubeMesh, GTombini[0] + FVector(-220, 0, 90), FVector(0.5f, 0.5f, 1.8f), FLinearColor(0.3f, 0.3f, 0.38f), true);
	Interactables.Add({S, TEXT("fogne_quest"), TEXT("Parla — Sergente Ruvo (lavoro nelle fogne)")});
}

void AGolaGameMode::EnterSewers(int32 Pozzo) {
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(this, 0)); if (!P) return;
	if (InInterior()) ExitInterior();
	InteriorKind = TEXT("fogne"); InteriorReturn = TombinoCitta(Pozzo - 1) + FVector(0, -180, 100);
	auto Add = [&](AActor* A) { if (A) InteriorActors.Add(A); return A; };
	const FLinearColor Stone(0.22f, 0.21f, 0.19f), Wet(0.16f, 0.17f, 0.16f), Water(0.12f, 0.2f, 0.16f);
	FVector Start = FW(1, 1, 100);
	const int32 H = UE_ARRAY_COUNT(GFogne);
	for (int32 y = 0; y < H; y++) { const FString Row = GFogne[y];
		for (int32 x = 0; x < Row.Len(); x++) { const TCHAR C = Row[x];
			if (C == '#') { Add(Prop(CubeMesh, FW(x, y, 200), FVector(FT / 100.f, FT / 100.f, 4.f), Stone)); continue; }
			const bool bWater = C == '~' || (C == 'r' && y < H && (x > 0 && Row[x - 1] == '~'));
			Add(Prop(CubeMesh, FW(x, y, bWater ? -60.f : -10.f), FVector(FT / 100.f, FT / 100.f, 0.2f), bWater ? Water : Wet));
			Add(Prop(CubeMesh, FW(x, y, 420.f), FVector(FT / 100.f, FT / 100.f, 0.2f), Stone));   // volta
			if (C >= '1' && C <= '3') { const int32 Pz = C - '0'; AActor* L = Add(Prop(CylMesh, FW(x, y, 200), FVector(0.25f, 0.25f, 4.f), FLinearColor(0.35f, 0.25f, 0.15f), false));
				Interactables.Add({L, FString::Printf(TEXT("fogne_esci:%d"), Pz), TEXT("Risali la scala")}); if (Pz == Pozzo) Start = FW(x + 1, y, 100); }
			if (C == 't') { APointLight* Lt = GetWorld()->SpawnActor<APointLight>(FW(x, y, 300), FRotator::ZeroRotator); if (Lt) { Lt->PointLightComponent->SetIntensity(3500); Lt->PointLightComponent->SetLightColor(FLinearColor(1.f, 0.6f, 0.3f)); Lt->PointLightComponent->SetAttenuationRadius(1400); InteriorActors.Add(Lt); } }
			if (C == 'c') { AActor* Ch = Add(Prop(CubeMesh, FW(x, y, 40), FVector(0.9f, 0.6f, 0.7f), FLinearColor(0.4f, 0.28f, 0.14f))); Interactables.Add({Ch, FString::Printf(TEXT("fogne_cassa:%d_%d"), x, y), TEXT("Cassa marcia")}); }
			if (C == 'g') { AActor* G = Add(Prop(CubeMesh, FW(x, y, 5), FVector(1.5f, 1.5f, 0.05f), FLinearColor(0.3f, 0.3f, 0.3f), false)); Interactables.Add({G, TEXT("fogne_grata"), TEXT("Grata incrostata — qualcosa luccica sotto")}); }
			if (C == 'r') for (int32 k = 0; k < 2; k++) SpawnSaltRat(FW(x, y, 80) + FVector(FMath::FRandRange(-80.f, 80.f), FMath::FRandRange(-80.f, 80.f), 0), false);
		} }
	// il nido: luce rossa, molti ratti, e il Re se la missione è attiva (o se non l'hai ancora ucciso)
	{ const FVector Nest = FW(14, 13, 100); APointLight* Lt = GetWorld()->SpawnActor<APointLight>(Nest + FVector(0, 0, 250), FRotator::ZeroRotator); if (Lt) { Lt->PointLightComponent->SetIntensity(5000); Lt->PointLightComponent->SetLightColor(FLinearColor(0.9f, 0.2f, 0.15f)); InteriorActors.Add(Lt); }
	  for (int32 k = 0; k < 5; k++) SpawnSaltRat(Nest + FVector(FMath::FRandRange(-500.f, 500.f), FMath::FRandRange(-200.f, 200.f), 0), false);
	  if (!Flags.Contains(TEXT("re_ratti_morto"))) SpawnSaltRat(Nest, true); }
	// luce generale bassa (un filo di luce dalle grate)
	{ APointLight* Amb = GetWorld()->SpawnActor<APointLight>(GO + FVector(0, 0, 380), FRotator::ZeroRotator); if (Amb) { Amb->PointLightComponent->SetIntensity(1200); Amb->PointLightComponent->SetAttenuationRadius(9000); Amb->PointLightComponent->SetLightColor(FLinearColor(0.5f, 0.6f, 0.55f)); InteriorActors.Add(Amb); } }
	P->SetActorLocation(Start); ShowArea(TEXT("LE FOGNE DI SOGLIA"), SewerQuest == 1 ? FString::Printf(TEXT("ratti del sale: %d / %d"), SewerRats, SewerRatsNeed) : TEXT("acqua nera, sale, e qualcosa che squittisce"));
	GolaSfx2D(this, TEXT("Porta"), 0.8f, 0.6f);
}

void AGolaGameMode::SpawnSaltRat(const FVector& At, bool bKing) {
	FGolaMobDef G; G.Name = bKing ? TEXT("Re dei Ratti") : TEXT("Ratto del sale"); G.Fam = EGolaFam::Bestia; G.HP = bKing ? 420 : 16; G.Speed = bKing ? 380 : 540; G.Scale = bKing ? 1.4f : 0.42f;
	G.Tint = bKing ? FLinearColor(0.75f, 0.72f, 0.68f) : FLinearColor(0.82f, 0.8f, 0.76f); G.XP = bKing ? 120 : 4; G.Tier = bKing ? 3 : 1;
	G.Attacks = { FGolaAttackDef{} }; G.Attacks[0].Damage = bKing ? 16 : 4; G.Attacks[0].Range = bKing ? 220 : 110; G.Attacks[0].Windup = bKing ? 0.7f : 0.35f; G.Attacks[0].Cooldown = bKing ? 1.4f : 0.9f;
	if (bKing) { FGolaAttackDef Sq; Sq.Kind = EGolaAtk::Onda; Sq.Damage = 22; Sq.Range = 420; Sq.Windup = 1.1f; Sq.Cooldown = 5.f; G.Attacks.Add(Sq); }
	AGolaFoe* F = GetWorld()->SpawnActorDeferred<AGolaFoe>(AGolaFoe::StaticClass(), FTransform(At)); if (!F) return;
	F->Init(G, bKing ? 4 : 1, bKing); F->bHostile = true;
	F->FinishSpawning(FTransform(At)); FloorActors.Add(F); if (InInterior()) InteriorActors.Add(F);
}

void AGolaGameMode::SewerFoeDied(AGolaFoe* F) {
	if (!F) return; const FString N = F->BossName.IsEmpty() ? F->Def.Name : F->BossName;
	if (N == TEXT("Ratto del sale")) { SewerRats++; if (SewerQuest == 1) { if (SewerRats >= SewerRatsNeed) { SewerQuest = 2; Msg(TEXT("Caccia ai ratti del sale: fatto! Torna dal sergente Ruvo al tombino della piazza.")); } else if (SewerRats % 3 == 0) Msg(FString::Printf(TEXT("Ratti del sale: %d / %d"), SewerRats, SewerRatsNeed)); } }
	if (N == TEXT("Re dei Ratti")) { Flags.Add(TEXT("re_ratti_morto")); if (SewerQuest == 3) { SewerQuest = 4; Msg(TEXT("Il Re dei Ratti è morto. Porta la sua corona di sale al sergente Ruvo.")); } }
}

void AGolaGameMode::SewerQuestTalk(AGolaCharacter* P) {
	if (!P) return;
	switch (SewerQuest) {
	case 0: SewerQuest = 1; SewerRats = 0; Msg(TEXT("Sergente Ruvo: «Discensore? Bene. Le fogne sono piene di ratti del sale: mangiano le provviste e di notte salgono in strada. Ammazzane 12 e ti pago. I tombini sono qui, al mercato e nei bassifondi.»")); break;
	case 1: Msg(FString::Printf(TEXT("Sergente Ruvo: «%d su %d. Non ti pago per guardarli.»"), SewerRats, SewerRatsNeed)); break;
	case 2: SewerQuest = 3; P->Monete += 80; AddOnore(2.f, TEXT("hai ripulito le fogne dai ratti")); Msg(TEXT("Sergente Ruvo: «Ottanta monete, come d'accordo. Ma c'è un problema: i ratti tornano. Qualcuno dice che laggiù, nella sala del nido, c'è un ratto grande come un cane. Il Re. Trovalo.» (+80 monete)")); break;
	case 3: Msg(TEXT("Sergente Ruvo: «Il Re dei Ratti è nella sala del nido, a sud. Segui la luce rossa.»")); break;
	case 4: SewerQuest = 5; P->Monete += 300; AddOnore(4.f, TEXT("hai ucciso il Re dei Ratti")); Msg(TEXT("Sergente Ruvo: «La corona di sale... per gli dei. Trecento monete, e la Vigilanza si ricorderà di te.» (+300 monete)")); break;
	default: Msg(TEXT("Sergente Ruvo: «Le fogne sono tranquille, grazie a te. Per ora.»")); break;
	}
}

// di notte i ratti escono dai tombini vicini a te (in città, all'aperto)
void AGolaGameMode::SewerNightTick(float Dt, AGolaCharacter* P) {
	if (!P || CurrentFloor != 0 || InInterior()) return; const bool bNight = World.Hour > 21.f || World.Hour < 5.f; if (!bNight && CityChaos < 2) return;   // nel caos i ratti escono anche di giorno
	RatNightT -= Dt; if (RatNightT > 0.f) return; RatNightT = CityChaos >= 2 ? FMath::FRandRange(30.f, 60.f) : FMath::FRandRange(60.f, 120.f);
	for (int32 i = 0; i < 3; i++) if (FVector::Dist2D(GTombini[i], P->GetActorLocation()) < 4000.f) {
		const int32 N = CityChaos >= 2 ? FMath::RandRange(5, 8) : FMath::RandRange(3, 5); for (int32 k = 0; k < N; k++) SpawnSaltRat(GTombini[i] + FVector(FMath::FRandRange(-150.f, 150.f), FMath::FRandRange(-150.f, 150.f), 60.f), false);
		Msg(TEXT("Uno squittio dal tombino: i ratti del sale salgono in strada.")); break; }
}
