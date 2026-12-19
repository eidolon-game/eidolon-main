// Arredo Cenere. Le mesh statiche conservano i propri materiali, senza luci
// aggiuntive, collisioni o influenza sulla navigazione.
#include "GolaGameMode.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"

UStaticMesh* GolaNuovoModello(const TCHAR* Gruppo, const TCHAR* Nome);

void GolaArredoBioma(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, int32 F)
{
	if (!W || F < 1 || F > 100 || F == 69 || Centri.Num() < 30) return;
	const int32 B = (F - 1) / 10;
	if (B != 0 && B < 6) return;
	const AGolaGameMode* GM = W->GetAuthGameMode<AGolaGameMode>();
	if (!GM || GM->Tile <= 0.f) return;

	// Un posto per incrocio di quattro caselle libere. Escludi scale e corridoi
	// stretti. Il raggio lascia almeno 60 cm per lato lungo gli assi di passaggio.
	const float Mezzo = GM->Tile * 0.5f;
	const float RaggioMax = Mezzo - 60.f;
	TArray<FVector> Posti;
	Posti.Reserve(Centri.Num());
	if (RaggioMax > 0.f) for (const FVector& Centro : Centri)
	{
		const FIntPoint Cella(FMath::RoundToInt(Centro.X / GM->Tile) + GM->MapN / 2,
			FMath::RoundToInt(Centro.Y / GM->Tile) + GM->MapN / 2);
		auto Vicino = [Cella](FIntPoint Scala)
		{
			return Scala.X >= Cella.X - 1 && Scala.X <= Cella.X + 2
				&& Scala.Y >= Cella.Y - 1 && Scala.Y <= Cella.Y + 2;
		};
		if (Vicino(GM->StairsUp) || Vicino(GM->StairsDown)) continue;
		if (GM->Walk(Cella + FIntPoint(1, 0)) && GM->Walk(Cella + FIntPoint(0, 1))
			&& GM->Walk(Cella + FIntPoint(1, 1)))
			Posti.Add(Centro + FVector(Mezzo, Mezzo, 0.f));
	}

	const int32 Limite = B == 0 ? FMath::Min(800, Centri.Num() / 2) : FMath::Min(260, Centri.Num() / 5);
	const int32 Richieste = FMath::Min(Limite, Posti.Num());
	if (!Richieste)
	{
		UE_LOG(LogTemp, Log, TEXT("[ARREDO] piano=%d bioma=%d richieste=0 istanze=0 mancanti=0 posti=0"), F, B + 1);
		return;
	}

	// NaturaLuci/natura.py: rose di salgemma, spine e specchi, erba di cenere,
	// polipi e villi, spine e denti. I lumi sono elementi decorativi del bioma.
	// KitBiomi/moduli.py: il modulo 06 è una colonna. Sale_nero è un gruppo di tre stele.
	struct FLottoArredo
	{
		UStaticMesh* Modello = nullptr;
		FVector Piede = FVector::ZeroVector;
		float Scala = 0.f;
		TArray<FTransform> Pose;
	};
	FLottoArredo Flora, Accento, Colonna;
	auto Prepara = [RaggioMax, F](FLottoArredo& Lotto, const TCHAR* Gruppo, const TCHAR* Nome, float Dimensione)
	{
		Lotto.Modello = GolaNuovoModello(Gruppo, Nome);
		if (IsValid(Lotto.Modello))
		{
			const FBox Box = Lotto.Modello->GetBoundingBox();
			const float Raggio = static_cast<float>(Box.GetExtent().Size2D());
			if (Box.IsValid && Raggio > 0.f && Box.GetSize().Z > 0.)
			{
				Lotto.Piede = FVector(Box.GetCenter().X, Box.GetCenter().Y, Box.Min.Z);
				Lotto.Scala = FMath::Min(RaggioMax / Raggio, Dimensione / static_cast<float>(Box.GetSize().GetMax()));
				return;
			}
		}
		UE_LOG(LogTemp, Warning, TEXT("[ARREDO] piano=%d modello assente o non valido: %s/%s"), F, Gruppo, Nome);
	};
	Prepara(Flora, TEXT("Natura"), *FString::Printf(TEXT("N%02d_flora_A"), B + 1), B == 0 ? 85.f : 110.f);
	if (B == 0) Prepara(Accento, TEXT("Oggetti"), TEXT("Sale_nero"), 135.f);
	else Prepara(Accento, TEXT("Natura"), *FString::Printf(TEXT("N%02d_luce_A"), B + 1), 145.f);
	if (B == 0 || B == 7) Prepara(Colonna, TEXT("Kit"), *FString::Printf(TEXT("B%02d_06_A"), B + 1), 190.f);

	FRandomStream R(F * 9001 + 7);
	for (int32 i = 0; i < Richieste; ++i)
	{
		// Estrazione senza ripetizioni. Anche una mesh assente consuma gli stessi sorteggi.
		Posti.Swap(i, R.RandRange(i, Posti.Num() - 1));
		FVector P = Posti[i];
		const float Scelta = R.FRand();
		const bool bColonna = (B == 0 || B == 7) && Scelta < 0.10f;
		FLottoArredo& Lotto = bColonna ? Colonna : (Scelta > 0.8f ? Accento : Flora);
		const FRotator Rot(0.f, R.FRandRange(0.f, 360.f), 0.f);
		const float Sc = Lotto.Scala * R.FRandRange(0.72f, 1.f);
		if (Sc <= 0.f) continue;
		// Nel Tempo Rotto le clessidre restano sospese. Le altre basi entrano appena nel suolo.
		P.Z = GolaRilievoQuota(static_cast<float>(P.X), static_cast<float>(P.Y)) + ((B == 7 && &Lotto == &Accento) ? 70.f : -3.f);
		Lotto.Pose.Emplace(Rot, P - Rot.RotateVector(Lotto.Piede * Sc), FVector(Sc));
	}

	const bool bHaPose = !Flora.Pose.IsEmpty() || !Accento.Pose.IsEmpty() || !Colonna.Pose.IsEmpty();
	AActor* Host = bHaPose ? W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator) : nullptr;
	int32 Istanze = 0;
	if (Host)
	{
		USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("Arredo"));
		Host->SetRootComponent(Rt);
		Rt->RegisterComponent();
		FA.Add(Host);
		for (FLottoArredo* Lotto : { &Flora, &Accento, &Colonna })
		{
			if (Lotto->Pose.IsEmpty()) continue;
			auto* Componente = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host);
			Componente->SetStaticMesh(Lotto->Modello);
			Componente->SetupAttachment(Rt);
			Componente->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Componente->SetCanEverAffectNavigation(false);
			Componente->SetCastShadow(Lotto == &Colonna);
			Componente->SetCullDistances(5000, 7000);
			Componente->RegisterComponent();
			if (!Componente->IsRegistered() || !Componente->GetStaticMesh()) continue;
			Componente->AddInstances(Lotto->Pose, false, true, false);
			Istanze += Componente->GetInstanceCount();
		}
	}
	UE_LOG(LogTemp, Log, TEXT("[ARREDO] piano=%d bioma=%d richieste=%d istanze=%d mancanti=%d posti=%d"),
		F, B + 1, Richieste, Istanze, Richieste - Istanze, Posti.Num());
}
