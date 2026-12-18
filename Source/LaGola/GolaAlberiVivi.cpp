// ALBERI VIVI (15 nov) — Brendon: "alberi di sale, alberi elettrici, alberi di vuoto (ti attaccano se sei sacro), alberi di luce (ti attaccano se sei vuoto)".
// Ogni strato ha i suoi alberi che reagiscono all'elemento (progetto in Docs\SCHEDE_BIOMI.md). Si riconoscono da lontano: frutti luminosi e luce del loro colore.
// Di norma sono scenografia; se PORTI l'elemento che li irrita (Patto, Tradimento o l'elemento dominante dell'arma in mano) e ti avvicini entro 9 m,
// avvisano (la luce cresce e vibra per 1,2 s) e poi colpiscono col loro elemento; ricaricano in 4 s. Ci si può girare attorno o calmarli cambiando arma.
// Se porti il LORO elemento, una volta per albero ti fanno un dono (vita). Mai più di 5 alberi vivi per piano.
// Uso: GolaAlberiViviPiano(World, FloorActors, Centri, F) quando il piano è costruito; GolaAlberiViviTick(World, Dt) a ogni fotogramma.
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/PointLight.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Kismet/GameplayStatics.h"
#include "GolaCharacter.h"
#include "GolaGear.h"
#include "GolaTypes.h"

UStaticMesh* GolaMeshPH(const FString& Id);   // GolaAssetReali.cpp
float GolaRilievoQuota(float X, float Y);      // GolaPavimento.cpp
void GolaVfx_MagiaImpatto(UWorld* Mondo, const FVector& Pos, int32 Elemento, float Raggio);   // GolaVfx.cpp
void GolaVfx_MagiaLancio(UWorld* Mondo, const FVector& Pos, const FVector& Dir, int32 Elemento, bool bForte);

namespace {
struct FGavSpecie { const TCHAR* Nome; int32 Elem; uint32 Irrita; const TCHAR* Tronco; float Alt; const TCHAR* Avviso; const TCHAR* Colpo; };
// elementi: 0 Fuoco, 1 Gelo, 2 Tuono, 3 Vento, 4 Sacro, 5 Vuoto, 6 Acqua, 7 Erba
const FGavSpecie GavSpecie[10] = {
	{ TEXT("albero di sale"),     3, 1u << 6,               TEXT("quiver_tree_02"), 620.f, TEXT("L'albero di sale scricchiola: l'acqua che porti lo scioglie."),        TEXT("Schegge di sale ti tagliano.") },
	{ TEXT("albero di luce"),     4, 1u << 5,               TEXT("quiver_tree_01"),    760.f, TEXT("L'albero di luce si accende: sente il Vuoto che porti."),            TEXT("Un raggio bianco ti brucia gli occhi.") },
	{ TEXT("albero d'acqua"),     6, 1u << 0,               TEXT("quiver_tree_02"), 700.f, TEXT("La linfa dell'albero d'acqua ribolle: odia il tuo fuoco."),          TEXT("Un getto d'acqua ti spinge indietro.") },
	{ TEXT("albero di ghiaccio"), 1, 1u << 0,               TEXT("quiver_tree_01"),    680.f, TEXT("I rami di ghiaccio tintinnano: il tuo fuoco li spaventa."),         TEXT("Spuntoni di ghiaccio dal terreno.") },
	{ TEXT("corallo vivo"),       6, 1u << 2,               TEXT("quiver_tree_02"), 560.f, TEXT("Il corallo vivo si chiude: sente il tuono che porti."),             TEXT("Spore urticanti nell'aria.") },
	{ TEXT("albero elettrico"),   2, (1u << 6) | (1u << 3), TEXT("quiver_tree_01"),    800.f, TEXT("Archi tra le punte dell'albero elettrico: non sopporta il tuo elemento."), TEXT("Una scarica a catena ti attraversa.") },
	{ TEXT("albero di vuoto"),    5, 1u << 4,               TEXT("quiver_tree_01"),    820.f, TEXT("L'albero di vuoto beve la luce: sente il Sacro che porti."),         TEXT("Radici d'ombra ti afferrano e ti succhiano la vita.") },
	{ TEXT("albero di brace"),    0, (1u << 1) | (1u << 6), TEXT("quiver_tree_02"), 640.f, TEXT("La corteccia dell'albero di brace si spacca: il tuo gelo lo irrita."), TEXT("Lapilli ti piovono addosso.") },
	{ TEXT("albero di vene"),     7, 1u << 0,               TEXT("quiver_tree_01"),    700.f, TEXT("Le vene dell'albero pulsano più forte: odiano il fuoco."),           TEXT("Le vene ti frustano.") },
	{ TEXT("albero di vuoto"),    5, 1u << 4,               TEXT("quiver_tree_01"),    820.f, TEXT("L'albero di vuoto beve la luce: sente il Sacro che porti."),         TEXT("Radici d'ombra ti afferrano e ti succhiano la vita.") },
};
struct FGavAlbero { TWeakObjectPtr<AActor> Tronco; TWeakObjectPtr<UPointLightComponent> Luce; FVector Pos; int32 Specie = 0; float AvvisoT = -1.f, Cd = 0.f, Fase = 0.f; bool bDono = false; TWeakObjectPtr<UInstancedStaticMeshComponent> Archi; float ArcoT = 0.f, ArcoVita = 0.f; };   /* Archi: le scariche tra le punte degli alberi elettrici */
TArray<FGavAlbero> GavAlberi; int32 GavPiano = -1;
FLinearColor GavColore(int32 E)
{
	static const FLinearColor C[8] = { FLinearColor(1.f, 0.45f, 0.12f), FLinearColor(0.55f, 0.85f, 1.f), FLinearColor(0.55f, 0.75f, 1.f), FLinearColor(0.7f, 1.f, 0.8f),
		FLinearColor(1.f, 0.95f, 0.75f), FLinearColor(0.55f, 0.2f, 0.9f), FLinearColor(0.2f, 0.6f, 1.f), FLinearColor(0.45f, 1.f, 0.35f) };
	return C[FMath::Clamp(E, 0, 7)];
}
}

// l'elemento che il giocatore "porta" adesso: Patto/Tradimento attivi, altrimenti l'elemento dominante dell'arma in mano (-1 = nessuno)
int32 GolaElementoPortato(AGolaCharacter* P)
{
	if (!P) return -1;
	if (P->ModoAtt == 11 || P->ModoAtt == 12) return P->ElemPatto();   /* MPatto, MTradimento (GolaModi.cpp) */
	if (const FGolaArma* A = P->ArmaInMano()) { int32 Best = -1; float Bv = 0.f; for (int32 e = 0; e < GOLA_NELEM; e++) if (A->V.Elem[e] > Bv) { Bv = A->V.Elem[e]; Best = e; } return Best; }
	return -1;
}

void GolaAlberiViviPiano(UWorld* W, TArray<AActor*>& FloorActors, const TArray<FVector>& Centri, int32 F)
{
	GavAlberi.Reset(); GavPiano = F;
	if (!W || F <= 0 || F == 69 || Centri.Num() < 40) return;
	const int32 B = FMath::Clamp((F - 1) / 10, 0, 9); const FGavSpecie& S = GavSpecie[B];
	UStaticMesh* Tm = GolaMeshPH(S.Tronco); if (!Tm) Tm = GolaMeshPH(TEXT("quiver_tree_01"));   /* (15 nov) dead_tree_trunk è un tronco CADUTO, sdraiato: non serve per un albero in piedi */ if (!Tm) return;
	UStaticMesh* Sfera = LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Sphere.Sphere"));
	UMaterialInterface* Bagliore = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/VFX/M_VFX_Additivo.M_VFX_Additivo"));
	FRandomStream R(F * 7717 + 3); const int32 N = 3 + (F % 3);
	TArray<FVector> Presi;
	{ extern void GolaSezioniGruppi(TCHAR, float, TArray<FVector2D>&, TArray<float>&); TArray<FVector2D> MzG; TArray<float> MzR; GolaSezioniGruppi(TEXT('*'), 400.f, MzG, MzR);   /* (22 nov) piani a sezioni: gli alberi di sale stanno dove li ha disegnati la pianta */
	  for (int32 k = 0; k < MzG.Num() && k < 10; k++) Presi.Add(FVector(MzG[k].X, MzG[k].Y, 0.f)); }
	const bool bMzPianta = Presi.Num() > 0;
	for (int32 t = 0; t < 400 && Presi.Num() < N && !bMzPianta; t++) {
		const FVector C = Centri[R.RandRange(0, Centri.Num() - 1)]; bool bOk = true;
		for (const FVector& Q : Presi) if (FVector::Dist2D(Q, C) < 3500.f) { bOk = false; break; }
		if (bOk) Presi.Add(C);
	}
	const FLinearColor Col = GavColore(S.Elem);
	for (int32 i = 0; i < Presi.Num(); i++) {
		// in Sole Nero metà sono alberi di LUCE (attaccano chi porta il Vuoto)
		const int32 Sp = (B == 6 && (i % 2)) ? 1 : B; const FGavSpecie& Ss = GavSpecie[Sp]; const FLinearColor Cc = GavColore(Ss.Elem);
		const FVector P0(Presi[i].X, Presi[i].Y, GolaRilievoQuota(Presi[i].X, Presi[i].Y));
		AStaticMeshActor* A = W->SpawnActor<AStaticMeshActor>(P0, FRotator(0.f, R.FRandRange(0.f, 360.f), 0.f)); if (!A) continue;
		UStaticMeshComponent* Mc = A->GetStaticMeshComponent(); Mc->SetMobility(EComponentMobility::Movable); Mc->SetStaticMesh(Tm);
		const FBox Bb = Tm->GetBoundingBox(); const float Sc = Ss.Alt / FMath::Max(1.f, (float)Bb.GetSize().Z);
		A->SetActorScale3D(FVector(Sc)); A->AddActorWorldOffset(FVector(0, 0, -Bb.Min.Z * Sc - 10.f));
		Mc->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); FloorActors.Add(A);
		if (B == 0) { extern UMaterialInterface* GcmPBR(UObject*, const TCHAR*, float, FLinearColor); static UMaterialInterface* MzSaleAlb = nullptr; if (!MzSaleAlb) { MzSaleAlb = GcmPBR(GetTransientPackage(), TEXT("white_rough_plaster"), 140.f, FLinearColor(1.05f, 1.05f, 1.07f)); if (MzSaleAlb) MzSaleAlb->AddToRoot(); }
		  if (MzSaleAlb) for (int32 Ms = 0; Ms < Mc->GetNumMaterials(); Ms++) Mc->SetMaterial(Ms, MzSaleAlb); }   /* (22 nov) nelle Cripte gli alberi sono di SALE: scultura bianca cristallina, non una palma verde */
		// i FRUTTI luminosi del suo elemento attorno alla chioma
		if (Sfera && Bagliore) {   /* (15 nov) i frutti in un gruppo di istanze sul tronco: prima 9 attori per albero */
			UInstancedStaticMeshComponent* Fi = NewObject<UInstancedStaticMeshComponent>(A); Fi->SetStaticMesh(Sfera); Fi->SetupAttachment(A->GetRootComponent()); Fi->SetMobility(EComponentMobility::Movable);
			Fi->SetCollisionEnabled(ECollisionEnabled::NoCollision); Fi->SetCastShadow(false); Fi->SetCanEverAffectNavigation(false); Fi->RegisterComponent();
			UMaterialInstanceDynamic* Md = UMaterialInstanceDynamic::Create(Bagliore, A); Md->SetVectorParameterValue(TEXT("Colore"), Cc); Md->SetScalarParameterValue(TEXT("Forza"), 1.6f); Fi->SetMaterial(0, Md);
			TArray<FTransform> MzFr; for (int32 k = 0; k < 9; k++) { const FVector Fp = P0 + FVector(R.FRandRange(-160.f, 160.f), R.FRandRange(-160.f, 160.f), Ss.Alt * R.FRandRange(0.6f, 0.92f)); MzFr.Add(FTransform(FRotator::ZeroRotator, Fp, FVector(R.FRandRange(0.1f, 0.18f)))); }
			Fi->AddInstances(MzFr, false, true);
		}
		APointLight* L = W->SpawnActor<APointLight>(P0 + FVector(0, 0, Ss.Alt * 0.7f), FRotator::ZeroRotator);
		if (L) { L->PointLightComponent->SetLightColor(Cc); L->PointLightComponent->SetIntensity(5000.f); L->PointLightComponent->SetAttenuationRadius(1100.f); L->PointLightComponent->SetCastShadows(false); FloorActors.Add(L); }
		FGavAlbero G; G.Tronco = A; G.Luce = L ? L->PointLightComponent : nullptr; G.Pos = P0; G.Specie = Sp; G.Fase = R.FRandRange(0.f, 6.f); GavAlberi.Add(G);
		if (Ss.Elem == 2 && Sfera && Bagliore) {   /* (15 nov) ALBERI ELETTRICI: archi tra le punte (8 segmenti a zig-zag, accesi per un attimo ogni pochi secondi) */
			UInstancedStaticMeshComponent* Ai = NewObject<UInstancedStaticMeshComponent>(A); Ai->SetStaticMesh(LoadObject<UStaticMesh>(nullptr, TEXT("/Engine/BasicShapes/Cylinder.Cylinder"))); Ai->SetupAttachment(A->GetRootComponent());
			Ai->SetMobility(EComponentMobility::Movable); Ai->SetCollisionEnabled(ECollisionEnabled::NoCollision); Ai->SetCastShadow(false); Ai->SetCanEverAffectNavigation(false); Ai->RegisterComponent();
			UMaterialInstanceDynamic* Ma = UMaterialInstanceDynamic::Create(Bagliore, A); Ma->SetVectorParameterValue(TEXT("Colore"), FLinearColor(0.55f, 0.85f, 1.f)); Ma->SetScalarParameterValue(TEXT("Forza"), 4.f); Ai->SetMaterial(0, Ma);
			TArray<FTransform> Zero; for (int32 k = 0; k < 8; k++) Zero.Add(FTransform(FRotator::ZeroRotator, P0, FVector(0.f))); Ai->AddInstances(Zero, false, true); Ai->SetVisibility(false);
			GavAlberi.Last().Archi = Ai; GavAlberi.Last().ArcoT = R.FRandRange(1.f, 4.f); }
	}
	UE_LOG(LogTemp, Log, TEXT("[Gola] alberi vivi del piano %d: %d (%s)"), F, GavAlberi.Num(), S.Nome);
}

void GolaAlberiViviTick(UWorld* W, float Dt)
{
	if (!W || GavAlberi.Num() == 0) return;
	AGolaCharacter* P = Cast<AGolaCharacter>(UGameplayStatics::GetPlayerPawn(W, 0)); if (!P) return;
	const float T = W->GetTimeSeconds(); const int32 Porto = GolaElementoPortato(P); const FVector Pl = P->GetActorLocation();
	for (FGavAlbero& G : GavAlberi) {
		if (!G.Tronco.IsValid()) continue;
		const FGavSpecie& S = GavSpecie[G.Specie]; UPointLightComponent* L = G.Luce.Get();
		if (UInstancedStaticMeshComponent* Ai = G.Archi.Get()) {   /* l arco elettrico tra due punte della chioma */
			if (G.ArcoVita > 0.f) { G.ArcoVita -= Dt; if (G.ArcoVita <= 0.f) Ai->SetVisibility(false); }
			G.ArcoT -= Dt; if (G.ArcoT <= 0.f) { G.ArcoT = FMath::FRandRange(1.5f, 4.f); G.ArcoVita = 0.15f;
				const FVector A0 = G.Pos + FVector(FMath::FRandRange(-180.f, 180.f), FMath::FRandRange(-180.f, 180.f), S.Alt * FMath::FRandRange(0.6f, 0.95f)), A1 = G.Pos + FVector(FMath::FRandRange(-180.f, 180.f), FMath::FRandRange(-180.f, 180.f), S.Alt * FMath::FRandRange(0.6f, 0.95f));
				TArray<FTransform> Tr; FVector Prev = A0;
				for (int32 k = 1; k <= 8; k++) { FVector Nx = FMath::Lerp(A0, A1, k / 8.f); if (k < 8) Nx += FMath::VRand() * 35.f; const FVector Ds = Nx - Prev;
					Tr.Add(FTransform(FRotationMatrix::MakeFromZ(Ds.GetSafeNormal()).Rotator(), Prev + Ds * 0.5f, FVector(0.025f, 0.025f, Ds.Size() / 100.f))); Prev = Nx; }
				Ai->BatchUpdateInstancesTransforms(0, Tr, true, true, true); Ai->SetVisibility(true); if (L) L->SetIntensity(30000.f); } }
		const float D = FVector::Dist2D(Pl, G.Pos); G.Cd = FMath::Max(0.f, G.Cd - Dt);
		const bool bIrritato = Porto >= 0 && (S.Irrita & (1u << Porto)) && D < 900.f;
		if (G.AvvisoT >= 0.f) {   // AVVISO: la luce cresce e vibra, poi il colpo
			G.AvvisoT += Dt;
			if (L) L->SetIntensity(5000.f + 40000.f * G.AvvisoT * (0.75f + 0.25f * FMath::Sin(T * 60.f)));
			if (G.AvvisoT >= 1.2f) { G.AvvisoT = -1.f; G.Cd = 4.f;
				const FVector Da = G.Pos + FVector(0, 0, S.Alt * 0.6f);
				GolaVfx_MagiaLancio(W, Da, (Pl - Da).GetSafeNormal(), S.Elem, true);
				if (D < 1000.f) {   // fuori portata (ti sei allontanato in tempo) il colpo va a vuoto
					FGolaAttackDef Atk; Atk.Damage = 10.f + 0.7f * GavPiano;   /* cresce con la profondità */
					GolaVfx_MagiaImpatto(W, Pl, S.Elem, 160.f); P->ReceiveHit(nullptr, Atk, Da); P->Say(S.Colpo); } } }
		else if (bIrritato && G.Cd <= 0.f) { G.AvvisoT = 0.f; P->Say(S.Avviso); }
		else if (L && G.ArcoVita <= 0.f) L->SetIntensity(5000.f * (0.8f + 0.2f * FMath::Sin(T * 1.3f + G.Fase)));   // respiro lento (non durante il lampo dell arco)
		// DONO: porti il suo stesso elemento e ti avvicini -> una volta ti cura
		if (!G.bDono && Porto == S.Elem && D < 500.f) { G.bDono = true; P->HP = FMath::Min(P->MaxHP, P->HP + P->MaxHP * 0.25f); P->Say(FString::Printf(TEXT("Il %s riconosce il tuo elemento e ti dona la sua linfa (+25%% vita)."), S.Nome)); GolaVfx_MagiaImpatto(W, Pl, S.Elem, 120.f); }
	}
}

// per le foto di prova: la posizione e l'altezza dell'albero vivo più vicino
bool GolaAlberoVivoVicino(const FVector& Da, FVector& Pos, float& Alt)
{
	float Best = 1e18f; bool bOk = false;
	for (const FGavAlbero& G : GavAlberi) if (G.Tronco.IsValid()) { const float D2 = FVector::DistSquared2D(Da, G.Pos); if (D2 < Best) { Best = D2; Pos = G.Pos; Alt = GavSpecie[G.Specie].Alt; bOk = true; } }
	return bOk;
}
