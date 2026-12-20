// CUBI → MASSI (14 nov): nei piani restavano blocchi-cubo texturizzati (ostacoli, sassi, "scogli" del vecchio codice) — un cubo color marmo
// in mezzo al Mare, scatole bianche nelle Cripte. Qui ogni cubo visibile di media taglia (0,8–7 m, non una lastra o un muro lungo) diventa
// un masso fotogrammetrico Lava Tube della stessa misura; il cubo resta, invisibile, per la collisione (il gioco non cambia).
// Uso: void GolaRocceAiCubi(UWorld*, TArray<AActor*>& FloorActors, UStaticMesh* Cubo);
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Components/StaticMeshComponent.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "GolaGameMode.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

// I detriti da prendere e lanciare mantengono il proprio corpo fisico.
// La pietra segue anche la rotazione della radice, senza saldarsi al corpo.
static void GolaPietraMobileCripte14(UStaticMeshComponent* Corpo, UStaticMesh* Pietra)
{
	if (!IsValid(Pietra)) return;
	const FBox Forma = Pietra->GetBoundingBox();
	const FBox Ingombro = Corpo->GetStaticMesh()->GetBoundingBox();
	if (!Forma.IsValid || !Ingombro.IsValid || Forma.GetSize().GetMin() <= 0.01 || Ingombro.GetSize().GetMin() <= 0.01) return;

	// Coordinate locali della radice. La scala casuale del detrito si eredita una volta.
	const FVector Scala = Ingombro.GetSize() / Forma.GetSize();
	UStaticMeshComponent* Vista = NewObject<UStaticMeshComponent>(Corpo->GetOwner());
	Vista->SetMobility(EComponentMobility::Movable);
	Vista->BodyInstance.bAutoWeld = false;
	Vista->SetCanEverAffectNavigation(false);
	Vista->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Vista->SetGenerateOverlapEvents(false);
	Vista->SetupAttachment(Corpo);
	Vista->SetRelativeScale3D(Scala);
	Vista->SetRelativeLocation(Ingombro.GetCenter() - Forma.GetCenter() * Scala);
	Vista->SetCullDistance(6000.f);
	if (!Vista->SetStaticMesh(Pietra)) return;
	Vista->RegisterComponent();
	if (Vista->IsRegistered() && Vista->GetAttachParent() == Corpo)
		Corpo->SetVisibility(false, false);
}

// Solo su richiesta, una volta alla costruzione. Include i bracieri del kit
// istanziato che un raycast per collisione non intercetterebbe.
static void GolaDiagnosiArrediCripte09(UWorld* MzMondo, const TArray<AActor*>& MzAttori)
{
	const AGolaGameMode* MzGM = MzMondo->GetAuthGameMode<AGolaGameMode>();
	if (!MzGM) return;
	const FVector MzIngresso = MzGM->TileToWorld(MzGM->StairsUp);
	int32 MzTotale = 0;
	for (AActor* MzAttore : MzAttori)
	{
		if (!IsValid(MzAttore) || MzAttore->IsHidden()) continue;
		TInlineComponentArray<UStaticMeshComponent*> MzParti;
		MzAttore->GetComponents(MzParti);
		for (UStaticMeshComponent* MzParte : MzParti)
		{
			if (!IsValid(MzParte) || !MzParte->IsVisible()) continue;
			const UStaticMesh* MzMesh = MzParte->GetStaticMesh();
			if (!IsValid(MzMesh)) continue;
			const FBox MzLocale = MzMesh->GetBoundingBox();
			if (!MzLocale.IsValid) continue;
			UInstancedStaticMeshComponent* MzGruppo = Cast<UInstancedStaticMeshComponent>(MzParte);
			const int32 MzN = MzGruppo ? MzGruppo->GetInstanceCount() : 1;
			for (int32 MzI = 0; MzI < MzN; ++MzI)
			{
				FTransform MzPosa = MzParte->GetComponentTransform();
				if (MzGruppo && !MzGruppo->GetInstanceTransform(MzI, MzPosa, true)) continue;
				const FBox MzBox = MzLocale.TransformBy(MzPosa);
				const FVector MzCentro = MzBox.GetCenter();
				if (FVector::DistSquared2D(MzCentro, MzIngresso) > 2000. * 2000. ||
					MzBox.Max.Z < 55. || MzBox.Min.Z > 380. || MzBox.GetSize().Z > 400.) continue;
				++MzTotale;
				if (MzTotale <= 60)
					UE_LOG(LogTemp, Log, TEXT("[CRIPTE09] arredo=%s istanza=%d min=%s max=%s"),
						*MzMesh->GetName(), MzGruppo ? MzI : INDEX_NONE, *MzBox.Min.ToString(), *MzBox.Max.ToString());
			}
		}
	}
	UE_LOG(LogTemp, Log, TEXT("[CRIPTE09] ingresso=%s candidati=%d limite=60"), *MzIngresso.ToString(), MzTotale);
}

void GolaRocceAiCubi(UWorld* W, TArray<AActor*>& FloorActors, UStaticMesh* Cubo, const TSet<AActor*>& Escludi, int32 Piano)
{
	if (!W || !Cubo) return;
	static TArray<UStaticMesh*> Massi;
	if (Massi.Num() == 0) for (const TCHAR* N : { TEXT("SM_Rockfall01A"), TEXT("SM_Rockfall01C"), TEXT("SM_Rockfall02A"), TEXT("SM_Rockfall03A"), TEXT("SM_Rockfall04A"), TEXT("SM_Rockfall05A") })
		if (UStaticMesh* M = LoadObject<UStaticMesh>(nullptr, *FString::Printf(TEXT("/Game/BillemotdonggulLavaTubePack/Mesh/%s.%s"), N, N), nullptr, LOAD_NoWarn | LOAD_Quiet)) { M->AddToRoot(); Massi.Add(M); }
	extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);
	UStaticMesh* Crosta = Piano >= 1 && Piano <= 10 ? GolaNuovoModello(TEXT("Natura"), TEXT("N01_flora_A")) : nullptr;
	UStaticMesh* Sale = Crosta ? GolaNuovoModello(TEXT("Oggetti"), TEXT("Sale_nero")) : nullptr;
	if (Piano == 1 && FParse::Param(FCommandLine::Get(), TEXT("diagcripte09")))
		GolaDiagnosiArrediCripte09(W, FloorActors);
	if (!Crosta && !Massi.Num()) return;
	const AGolaGameMode* MzCripte = Piano >= 1 && Piano <= 10 ? W->GetAuthGameMode<AGolaGameMode>() : nullptr;
	int32 MzDetrito = 0;
	TArray<AActor*> Nuovi; int32 Fatti = 0;
	for (AActor* A : FloorActors) {
		AStaticMeshActor* Sa = Cast<AStaticMeshActor>(A); if (!Sa || Sa->IsHidden() || Escludi.Contains(A)) continue;   /* niente forzieri, altari, porte: si interagisce con loro */ UStaticMeshComponent* C = Sa->GetStaticMeshComponent();
		if (!C || !C->IsVisible() || !C->GetStaticMesh()) continue;
		if (MzCripte && (C->GetStaticMesh() == Cubo || C->GetStaticMesh() == MzCripte->SphereMesh)
			&& Sa->ActorHasTag(TEXT("prop")) && C->GetCollisionObjectType() == ECC_PhysicsBody)
		{
			if (Piano == 1 && FParse::Param(FCommandLine::Get(), TEXT("diagcripte09")))
				UE_LOG(LogTemp, Log, TEXT("[CRIPTE14] origine id=%u forma=%s centro=%s cm=%.2f"),
					Sa->GetUniqueID(), *C->GetStaticMesh()->GetName(), *Sa->GetActorLocation().ToString(),
					double(Sa->GetActorScale3D().X) * 100.);
			// Solo i detriti generati da BuildFloorGeometry. Riusa i modelli già disponibili.
			GolaPietraMobileCripte14(C, Massi.Num() ? Massi[MzDetrito++ % Massi.Num()] : Crosta);
			continue;
		}
		if (C->GetStaticMesh() != Cubo) continue;
		const FVector S = Sa->GetActorScale3D() * 100.f; const float Mx = S.GetMax(), Mn = S.GetMin();
		if (Mx < 80.f || Mx > 700.f || Mn < 40.f) continue;            // lastre, travi sottili e muri lunghi restano come sono
		if (Mx > Mn * 4.5f) continue;                                   // pali e assi
		const int32 H = FMath::Abs((int32)(Sa->GetActorLocation().X * 0.37f + Sa->GetActorLocation().Y * 0.11f)) ;
		const bool bLastra = Sale && FMath::Max(S.X, S.Y) > 1.8 * FMath::Min(S.X, S.Y);
		UStaticMesh* M = Crosta ? (bLastra ? Sale : Crosta) : Massi[H % Massi.Num()]; const FBox B = M->GetBoundingBox(); const FVector E = B.GetExtent() * 2.f;
		const bool bGira = Crosta && S.Y > S.X;
		const FVector Sc((bGira ? S.Y : S.X) / FMath::Max(1.f, (float)E.X) * 1.15f, (bGira ? S.X : S.Y) / FMath::Max(1.f, (float)E.Y) * 1.15f, S.Z / FMath::Max(1.f, (float)E.Z) * 1.1f);
		const FRotator Rot = Sa->GetActorRotation() + FRotator(0.f, (Crosta ? (bGira ? 1 : 0) + (H % 2) * 2 : H % 4) * 90.f, 0.f);
		// il masso centrato sul cubo, appoggiato alla sua base
		const FVector Base = Sa->GetActorLocation() - FVector(0, 0, S.Z * 0.5f);
		const FVector Off = Rot.RotateVector(FVector(B.GetCenter().X * Sc.X, B.GetCenter().Y * Sc.Y, B.Min.Z * Sc.Z));
		if (AStaticMeshActor* R = W->SpawnActor<AStaticMeshActor>(Base - Off, Rot)) {
			R->SetMobility(EComponentMobility::Movable); R->GetStaticMeshComponent()->SetStaticMesh(M); R->SetActorScale3D(Sc);
			R->GetStaticMeshComponent()->SetCollisionEnabled(ECollisionEnabled::NoCollision); R->GetStaticMeshComponent()->SetCullDistance(16000.f);
			Nuovi.Add(R); C->SetVisibility(false); Fatti++; }
	}
	FloorActors.Append(Nuovi);
	UE_LOG(LogTemp, Log, TEXT("[Gola] cubi diventati massi: %d"), Fatti);
}
