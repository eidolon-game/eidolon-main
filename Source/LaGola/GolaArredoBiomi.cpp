// Arredo Cenere. Le mesh statiche conservano i propri materiali, senza luci
// aggiuntive, collisioni o influenza sulla navigazione.
#include "GolaGameMode.h"
#include "Engine/World.h"
#include "Engine/StaticMesh.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "GolaCripteCenere.inl"

UStaticMesh* GolaNuovoModello(const TCHAR* Gruppo, const TCHAR* Nome);
const TArray<FVector2D>* GolaSezioniPunti(TCHAR C);
bool GolaCieloAperto(int32 F);

namespace
{
struct FGacPosto
{
	FVector Centro;
	FIntPoint Lato;
	bool bVena;
};

struct FGacCampata
{
	FVector Centro;
	bool bLarghezzaX;
	bool bArco;
};

// Le quote sono in centimetri. Le cripte non hanno il rilievo dei biomi profondi.
void GacPianta(const AGolaGameMode& GM, const TArray<FVector>& Centri, TArray<FGacPosto>& Posti, TArray<FGacCampata>& Campate)
{
	using namespace GolaCripteCenere;
	const int32 N = GM.MapN;
	const float Lato = GM.Tile;
	auto Cella = [N, Lato](double X, double Y) {
		return FIntPoint(FMath::RoundToInt(static_cast<float>(X / Lato)) + N / 2,
			FMath::RoundToInt(static_cast<float>(Y / Lato)) + N / 2);
	};
	TArray<ECella> Piano;
	Piano.Init(ECella::Roccia, N * N);
	auto Dentro = [N](int32 X, int32 Y) { return X >= 0 && X < N && Y >= 0 && Y < N; };
	for (int32 Y = 0; Y < N; ++Y) for (int32 X = 0; X < N; ++X)
	{
		const FIntPoint Casella(X, Y);
		if (GM.IsVoid(Casella)) Piano[Y * N + X] = ECella::Riservata;
		else if (GM.Walk(Casella)) Piano[Y * N + X] = ECella::Libera;
	}
	auto Riserva = [&](FIntPoint Q, int32 Raggio) {
		for (int32 Y = Q.Y - Raggio; Y <= Q.Y + Raggio; ++Y)
			for (int32 X = Q.X - Raggio; X <= Q.X + Raggio; ++X)
				if (Dentro(X, Y)) Piano[Y * N + X] = ECella::Riservata;
	};
	Riserva(GM.StairsUp, 2);
	Riserva(GM.StairsDown, 2);
	Riserva(GM.Lair, 2);
	for (TCHAR Segno : { TEXT('A'), TEXT('L'), TEXT('C'), TEXT('~'), TEXT('R'), TEXT('*') })
	{
		const TArray<FVector2D>* Segni = GolaSezioniPunti(Segno);
		if (!Segni) continue;
		for (const FVector2D& P : *Segni)
		{
			const FIntPoint Q = Cella(P.X, P.Y);
			if (Segno != TEXT('*')) Riserva(Q, (Segno == TEXT('A') || Segno == TEXT('C')) ? 1 : 0);
			else if (Dentro(Q.X, Q.Y) && Piano[Q.Y * N + Q.X] == ECella::Libera) Piano[Q.Y * N + Q.X] = ECella::Vena;
		}
	}
	auto Leggi = [&](int32 X, int32 Y) { return Dentro(X, Y) ? Piano[Y * N + X] : ECella::Riservata; };
	for (const FVector& Centro : Centri)
	{
		const FIntPoint Q = Cella(Centro.X, Centro.Y);
		const FSpalla Bordo = Spalla(Leggi, Q.X, Q.Y);
		if (Bordo.X || Bordo.Y || Bordo.bVena)
			Posti.Add(FGacPosto{Centro + FVector(Lato * 0.5f, Lato * 0.5f, 0), FIntPoint(Bordo.X, Bordo.Y), Bordo.bVena});
		for (bool bLargoX : { true, false })
		{
			const FPassaggio Varco = Passaggio(Leggi, Q.X, Q.Y, bLargoX);
			if (!Varco.bVolta) continue;
			const FVector Delta = bLargoX ? FVector(Lato * 0.5f, 0, 0) : FVector(0, Lato * 0.5f, 0);
			Campate.Add(FGacCampata{Centro + Delta, bLargoX, Varco.bArco});
		}
	}
}

void GacCopertura(UStaticMesh* Modello, TArray<FTransform>& Pose, const TArray<FGacCampata>& Campate,
	float Lato, bool bArco, bool bCielo)
{
	if (!IsValid(Modello)) return;
	const FBox Box = Modello->GetBoundingBox();
	const FVector Misura = Box.GetSize();
	if (!Box.IsValid || Misura.GetMin() <= 0.) return;
	// Un'importazione con gli assi scambiati chiuderebbe il passaggio.
	if (!FMath::IsNearlyEqual(Misura.X / Misura.Y, bArco ? 3.37 : 0.989, 0.025)
		|| !FMath::IsNearlyEqual(Misura.Z / Misura.X, bArco ? 1.0375 : 0.341, 0.025))
	{
		UE_LOG(LogTemp, Warning, TEXT("[VOLTE] dimensioni inattese %s %s"), *Modello->GetName(), *Misura.ToString());
		return;
	}
	// Gli stipiti entrano nei due muri pieni. Il gradino resta sotto il pavimento.
	// L'intradosso della volta lascia almeno 2,81 m alla camera anche sui lati.
	const float Base = bArco ? -17.f : 281.f;
	const float Cima = bArco ? 414.f : (bCielo ? 419.f : 385.f);
	const FVector Scala((bArco ? 3.40f : 2.035f) * Lato / Misura.X,
		(bArco ? 95.f : Lato) / Misura.Y, (Cima - Base) / Misura.Z);
	const FVector Piede(Box.GetCenter().X, Box.GetCenter().Y, Box.Min.Z);
	for (const FGacCampata& Posto : Campate)
	{
		if (bArco && !Posto.bArco) continue;
		const FRotator Giro(0.f, Posto.bLarghezzaX ? 0.f : 90.f, 0.f);
		const FVector P = Posto.Centro + FVector(0, 0, Base) - Giro.RotateVector(Piede * Scala);
		Pose.Emplace(Giro, P, Scala);
	}
}
}

void GolaArredoBioma(UWorld* W, TArray<AActor*>& FA, const TArray<FVector>& Centri, int32 F)
{
	if (!W || F < 1 || F > 100 || F == 69 || Centri.Num() < 30) return;
	const int32 B = (F - 1) / 10;
	if (B != 0 && B < 6) return;
	const AGolaGameMode* GM = W->GetAuthGameMode<AGolaGameMode>();
	if (!GM || GM->Tile <= 0.f || GM->MapN <= 0 || GM->Map.Num() != GM->MapN * GM->MapN) return;

	// Un posto per incrocio di quattro caselle libere. Escludi scale e corridoi
	// stretti. Il raggio lascia almeno 60 cm per lato lungo gli assi di passaggio.
	const float Mezzo = GM->Tile * 0.5f;
	const float RaggioMax = Mezzo - 60.f;
	TArray<FGacPosto> Posti;
	TArray<FGacCampata> Campate;
	Posti.Reserve(Centri.Num());
	const bool bCripte = B == 0 && FMath::IsNearlyEqual(GM->Tile, 260.f, 0.1f);
	if (bCripte) GacPianta(*GM, Centri, Posti, Campate);
	else if (RaggioMax > 0.f) for (const FVector& Centro : Centri)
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
			Posti.Add(FGacPosto{Centro + FVector(Mezzo, Mezzo, 0.f), FIntPoint(0, 0), false});
	}

	const int32 Limite = bCripte ? FMath::Min(200, Centri.Num() / 12)
		: (B == 0 ? FMath::Min(800, Centri.Num() / 2) : FMath::Min(260, Centri.Num() / 5));
	const int32 Richieste = FMath::Min(Limite, Posti.Num());
	if (!Richieste && Campate.IsEmpty())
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
		float Raggio = 0.f;
		TArray<FTransform> Pose;
	};
	FLottoArredo Flora, Accento, Colonna, Volta, Arco;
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
				Lotto.Raggio = Raggio;
				Lotto.Scala = FMath::Min(RaggioMax / Raggio, Dimensione / static_cast<float>(Box.GetSize().GetMax()));
				return;
			}
		}
		UE_LOG(LogTemp, Warning, TEXT("[ARREDO] piano=%d modello assente o non valido: %s/%s"), F, Gruppo, Nome);
	};
	Prepara(Flora, TEXT("Natura"), *FString::Printf(TEXT("N%02d_flora_A"), B + 1), B == 0 ? 85.f : 110.f);
	if (B == 0) Prepara(Accento, TEXT("Oggetti"), TEXT("Sale_nero"), 135.f);
	else Prepara(Accento, TEXT("Natura"), *FString::Printf(TEXT("N%02d_luce_A"), B + 1), 145.f);
	if ((!bCripte && B == 0) || B == 7) Prepara(Colonna, TEXT("Kit"), *FString::Printf(TEXT("B%02d_06_A"), B + 1), 190.f);
	if (!Campate.IsEmpty())
	{
		Volta.Modello = GolaNuovoModello(TEXT("Kit"), TEXT("B01_05_A"));
		Arco.Modello = GolaNuovoModello(TEXT("Kit"), TEXT("B01_07_A"));
		const bool bCielo = GolaCieloAperto(F);
		GacCopertura(Volta.Modello, Volta.Pose, Campate, GM->Tile, false, bCielo);
		GacCopertura(Arco.Modello, Arco.Pose, Campate, GM->Tile, true, bCielo);
	}

	FRandomStream R(F * 9001 + 7);
	for (int32 i = 0; i < Richieste; ++i)
	{
		// Estrazione senza ripetizioni. Anche una mesh assente consuma gli stessi sorteggi.
		Posti.Swap(i, R.RandRange(i, Posti.Num() - 1));
		const FGacPosto& Posto = Posti[i];
		FVector P = Posto.Centro;
		const float Scelta = R.FRand();
		const bool bColonna = !bCripte && (B == 0 || B == 7) && Scelta < 0.10f;
		const bool bStele = Scelta > (Posto.bVena ? 0.55f : 0.80f);
		FLottoArredo& Lotto = bColonna ? Colonna : (bStele ? Accento : Flora);
		const FRotator Rot(0.f, R.FRandRange(0.f, 360.f), 0.f);
		float ScalaMax = Lotto.Scala;
		if (bCripte && Lotto.Raggio > 0.f)
		{
			// Ai muri restano solo i cespi piccoli. Le stele e le vene di sale sono
			// tra quattro caselle, a oltre 1,30 m dai rispettivi centri di interazione.
			const bool bMuro = !bStele && !Posto.bVena;
			if (bMuro) P += FVector(Posto.Lato.X, Posto.Lato.Y, 0) * (GM->Tile - 44.f);
			ScalaMax = FMath::Min(ScalaMax, (bMuro ? 25.f : 52.f) / Lotto.Raggio);
		}
		const float Sc = ScalaMax * R.FRandRange(0.72f, 1.f);
		if (Sc <= 0.f) continue;
		// Nel Tempo Rotto le clessidre restano sospese. Le altre basi entrano appena nel suolo.
		P.Z = GolaRilievoQuota(static_cast<float>(P.X), static_cast<float>(P.Y)) + ((B == 7 && &Lotto == &Accento) ? 70.f : -3.f);
		Lotto.Pose.Emplace(Rot, P - Rot.RotateVector(Lotto.Piede * Sc), FVector(Sc));
	}

	const bool bHaPose = !Flora.Pose.IsEmpty() || !Accento.Pose.IsEmpty() || !Colonna.Pose.IsEmpty()
		|| !Volta.Pose.IsEmpty() || !Arco.Pose.IsEmpty();
	AActor* Host = bHaPose ? W->SpawnActor<AActor>(FVector::ZeroVector, FRotator::ZeroRotator) : nullptr;
	int32 Istanze = 0;
	int32 VoltePosate = 0, ArchiPosati = 0;
	if (Host)
	{
		USceneComponent* Rt = NewObject<USceneComponent>(Host, TEXT("Arredo"));
		Host->SetRootComponent(Rt);
		Rt->RegisterComponent();
		FA.Add(Host);
		for (FLottoArredo* Lotto : { &Flora, &Accento, &Colonna, &Volta, &Arco })
		{
			if (Lotto->Pose.IsEmpty()) continue;
			auto* Componente = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host);
			Componente->SetStaticMesh(Lotto->Modello);
			Componente->SetupAttachment(Rt);
			Componente->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Componente->SetCanEverAffectNavigation(false);
			Componente->SetCastShadow(Lotto == &Colonna || Lotto == &Volta || Lotto == &Arco);
			if (!bCripte) Componente->SetCullDistances(5000, 7000);
			Componente->RegisterComponent();
			if (!Componente->IsRegistered() || !Componente->GetStaticMesh()) continue;
			Componente->AddInstances(Lotto->Pose, false, true, false);
			if (Lotto == &Volta) VoltePosate = Componente->GetInstanceCount();
			else if (Lotto == &Arco) ArchiPosati = Componente->GetInstanceCount();
			else Istanze += Componente->GetInstanceCount();
		}
	}
	if (bCripte)
	{
		int32 ArchiPrevisti = 0;
		for (const FGacCampata& Tratto : Campate) if (Tratto.bArco) ++ArchiPrevisti;
		UE_LOG(LogTemp, Display, TEXT("[VOLTE] piano=%d volte=%d/%d archi=%d/%d"), F, VoltePosate, Campate.Num(), ArchiPosati, ArchiPrevisti);
	}
	UE_LOG(LogTemp, Log, TEXT("[ARREDO] piano=%d bioma=%d richieste=%d istanze=%d mancanti=%d posti=%d"),
		F, B + 1, Richieste, Istanze, Richieste - Istanze, Posti.Num());
}
