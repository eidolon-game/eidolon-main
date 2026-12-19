#include "GolaOrnamenti.h"
#include "GolaOrnamentiDati.h"
#include "GolaCharacter.h"
#include "GolaAppearance.h"
#include "GolaAtelier.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "ProceduralMeshComponent.h"
#if WITH_EDITOR
#include "Animation/MorphTarget.h"
#include "Rendering/SkeletalMeshModel.h"
#include "Rendering/SkeletalMeshLODModel.h"
#endif

namespace GolaOrnamenti
{
namespace
{
	// Le parti statiche sono esportate in posa di riposo con origine identica al corpo.
	// Per gli accessori, lavoriamo in cm con X in avanti, Y trasversale e Z in alto.
	constexpr bool AvantiX = false;
	FVector Assi(const FVector& V) { return AvantiX ? V : FVector(V.Y, V.X, V.Z); }

	struct FCorredo
	{
		TWeakObjectPtr<UStaticMeshComponent> Parti[4];
		TWeakObjectPtr<UProceduralMeshComponent> Cintura;
		TWeakObjectPtr<USkeletalMesh> Abito;
		TMap<FName, float> Pesi;
		int32 Stile = 0;
	};
	TMap<TWeakObjectPtr<AGolaCharacter>, FCorredo> Corredi;

	// Compensa anche la scala del nodo radice FBX. Usare la posa corrente
	// come origine sposterebbe gli oggetti quando ci si cambia in movimento.
	bool PosaOsso(const USkeletalMesh* Corpo, FName Osso, FTransform& Posa)
	{
		if (!Corpo) return false;
		const FReferenceSkeleton& Rif = Corpo->GetRefSkeleton();
		int32 Indice = Rif.FindBoneIndex(Osso);
		if (Indice == INDEX_NONE) return false;
		Posa = FTransform::Identity;
		for (; Indice != INDEX_NONE; Indice = Rif.GetParentIndex(Indice))
			Posa *= Rif.GetRefBonePose()[Indice];
		return true;
	}

	template<typename T>
	T* Componente(AGolaCharacter* C, TWeakObjectPtr<T>& Debole, FName Osso)
	{
		T* Parte = Debole.Get();
		if (!Parte)
		{
			Parte = NewObject<T>(C);
			Parte->SetCollisionEnabled(ECollisionEnabled::NoCollision);
			Parte->SetCanEverAffectNavigation(false);
			Parte->SetGenerateOverlapEvents(false);
			Parte->SetupAttachment(C->GetMesh(), Osso);
			Parte->RegisterComponent();
			Debole = Parte;
		}
		else if (Parte->GetAttachSocketName() != Osso || Parte->GetAttachParent() != C->GetMesh())
			Parte->AttachToComponent(C->GetMesh(), FAttachmentTransformRules::KeepRelativeTransform, Osso);
		return Parte;
	}

	FTransform Adatta(int32 Parte, const TMap<FName, float>& Pesi, float Lunghezza)
	{
		constexpr double Larghezze[] = { 1.8, 7.4, 3.8, 5.5 };
		FVector D = FVector::ZeroVector;
		for (const FDeltaAncora& Riga : Volto)
		{
			const float* Peso = Pesi.Find(FName(Riga.Nome));
			if (!Peso || *Peso == 0.f) continue;
			const int16* V = Riga.Delta[Parte];
			D += FVector(V[0], V[1], V[2]) * (*Peso * 0.001);
		}
		const double S = Parte == 3 ? 0.78 + 0.44 * FMath::Clamp(Lunghezza, 0.f, 1.f) : 1.;
		const double L = FMath::Clamp(1. + D.X / Larghezze[Parte], 0.75, 1.3);
		const FVector Scarto(-D.Y + (1.-S)*9.9, 0., D.Z + (1.-S)*163.);
		return FTransform(FQuat::Identity, Assi(Scarto), Assi(FVector(S, L, S)));
	}

	// Girovita in nove sezioni, con la stessa griglia radiale di vesteFibbia().
	constexpr int32 N = 72;
	constexpr int32 M = 8;
	constexpr double Vita = 101.6;
	constexpr double Centro = 4.6;
	double Angolo(int32 I) { return UE_TWO_PI * I / N; }
	FVector Raggio(int32 I) { return FVector(FMath::Cos(Angolo(I)), FMath::Sin(Angolo(I)), 0.); }

	struct FProfilo
	{
		double R[M+1][N] = {};
		double Altezza = 0.;
		double Quota(int32 J) const { return Vita + Altezza * (2.*J/M - 1.); }
		FVector Punto(int32 I, int32 J, double Spessore) const
		{
			return FVector(Centro, 0., Quota(J)) + Raggio(I) * (R[J][(I+N)%N] + Spessore);
		}

#if WITH_EDITOR
		// In -game il LOD importato è disponibile. Si sommano i delta in posa
		// di riferimento prima di intersecare la veste, senza leggere dalla GPU.
		bool Campiona(const USkeletalMesh* Veste, const TMap<FName, float>& Pesi)
		{
			const FSkeletalMeshModel* Modello = Veste->GetImportedModel();
			if (!Modello || !Modello->LODModels.Num()) return false;
			const FSkeletalMeshLODModel& LOD = Modello->LODModels[0];
			if (!LOD.NumVertices || LOD.IndexBuffer.IsEmpty()) return false;
			TArray<FVector3f> V;
			V.Reserve(LOD.NumVertices);
			for (const auto& Sezione : LOD.Sections)
				for (const auto& Vertice : Sezione.SoftVertices) V.Add(Vertice.Position);
			if (V.Num() != static_cast<int32>(LOD.NumVertices)) return false;
			for (const UMorphTarget* Tratto : Veste->GetMorphTargets())
			{
				if (!Tratto) continue;
				const float Peso = GolaAtelier::PesoMorph(Tratto->GetFName(), Pesi);
				if (FMath::IsNearlyZero(Peso)) continue;
				for (const FMorphTargetDelta& D : Tratto->GetMorphTargetDeltas(0))
					if (D.SourceIdx < LOD.NumVertices) V[D.SourceIdx] += D.PositionDelta * Peso;
			}
			FVector2D Direzioni[N];
			for (int32 I = 0; I < N; ++I) Direzioni[I] = FVector2D(Raggio(I));
			for (int32 T = 0; T+2 < LOD.IndexBuffer.Num(); T += 3)
			{
				FVector P[3];
				for (int32 Q = 0; Q < 3; ++Q)
				{
					const uint32 Id = LOD.IndexBuffer[T+Q];
					if (Id >= LOD.NumVertices) return false;
					P[Q] = Assi(FVector(V[Id]));
					P[Q].X -= Centro;
				}
				const double MinZ = FMath::Min3(P[0].Z, P[1].Z, P[2].Z);
				const double MaxZ = FMath::Max3(P[0].Z, P[1].Z, P[2].Z);
				if (MinZ > Quota(M) || MaxZ < Quota(0)) continue;
				for (int32 J = 0; J <= M; ++J)
				{
					const double H = Quota(J);
					if (H < MinZ || H >= MaxZ) continue;
					FVector2D Taglio[2];
					int32 Conto = 0;
					for (int32 Q = 0; Q < 3 && Conto < 2; ++Q)
					{
						const FVector& A = P[Q];
						const FVector& B = P[(Q+1)%3];
						if ((A.Z > H) == (B.Z > H)) continue;
						Taglio[Conto++] = FVector2D(A + (B-A)*((H-A.Z)/(B.Z-A.Z)));
					}
					if (Conto != 2 || FMath::Abs(Taglio[0].Y) >= 33.5 || FMath::Abs(Taglio[1].Y) >= 33.5) continue;
					const FVector2D Lato = Taglio[1] - Taglio[0];
					for (int32 I = 0; I < N; ++I)
					{
						const double Den = FVector2D::CrossProduct(Direzioni[I], Lato);
						if (FMath::Abs(Den) < 1.e-6) continue;
						const double U = FVector2D::CrossProduct(Taglio[0], Direzioni[I]) / Den;
						if (U < 0. || U > 1.) continue;
						const double Distanza = FVector2D::CrossProduct(Taglio[0], Lato) / Den;
						if (Distanza > R[J][I] && Distanza < 34.4) R[J][I] = Distanza;
					}
				}
			}
			for (int32 J = 0; J <= M; ++J)
			{
				int32 Validi = 0;
				for (double D : R[J]) if (D > 0.) ++Validi;
				if (Validi < N/2) return false;
				for (int32 I = 0; I < N; ++I)
					if (R[J][I] == 0.) R[J][I] = FMath::Max(R[J][(I+N-1)%N], R[J][(I+1)%N]);
			}
			return true;
		}
#endif
		// Fuori dall'editor i vertici importati possono essere assenti.
		void Stima(const TMap<FName, float>& Pesi, const FString& Torso)
		{
			const double Base = Torso == TEXT("Veste_Tonaca") ? 1.1 : (Torso == TEXT("Veste_Tunica") ? 0.6 : 0.);
			const double Massa = Pesi.FindRef(TEXT("Addome_Massa"));
			const double Scala = 1. + .17*Pesi.FindRef(TEXT("Tratto_Nano")) + .095*Pesi.FindRef(TEXT("Tratto_Orco"))
				+ .19*Pesi.FindRef(TEXT("Torso_Compatto")) + .24*Pesi.FindRef(TEXT("Vita_Larghezza"));
			for (int32 J = 0; J <= M; ++J) for (int32 I = 0; I < N; ++I)
			{
				const FVector Dir = Raggio(I);
				const double X = FMath::Max(5., (10.4+Base)*Scala + Massa*(Dir.X >= 0. ? 12. : 5.) + 2.*Pesi.FindRef(TEXT("Busto_Profondo")));
				const double Y = FMath::Max(6., (13.7+Base)*Scala + Massa*6. - (Quota(J)-Vita)*.16);
				R[J][I] = 1./FMath::Sqrt(FMath::Square(Dir.X/X)+FMath::Square(Dir.Y/Y));
			}
		}
	};

	// Tre sezioni in tutto, anche con filigrana, rivetti, fibbia e gemma.
	struct FSezione
	{
		TArray<FVector> P, Normali;
		TArray<int32> Indici;

		int32 Vertice(const FVector& V, const FVector& Normale)
		{
			Normali.Add(Assi(Normale.GetSafeNormal()));
			return P.Add(Assi(V));
		}
		void Tri(int32 A, int32 B, int32 C)
		{
			const FVector Faccia = FVector::CrossProduct(P[C]-P[A], P[B]-P[A]);
			if (FVector::DotProduct(Faccia, Normali[A]+Normali[B]+Normali[C]) < 0.) Swap(B, C);
			Indici.Append({ A, B, C });
		}
		void Raccorda(int32 A, int32 B, int32 Passo)
		{
			Tri(A, B, A+Passo);
			Tri(B, B+Passo, A+Passo);
		}
		void Fascia(const FProfilo& Profilo, int32 Da, int32 A, double Spessore)
		{
			for (int32 J = Da; J <= A; ++J)
			{
				const int32 Inizio = P.Num();
				for (int32 I = 0; I < N; ++I)
					Vertice(Profilo.Punto(I, J, Spessore), Raggio(I));
				if (J != Da) for (int32 I = 0; I < N; ++I)
					Raccorda(Inizio-N+I, Inizio-N+(I+1)%N, N);
			}
		}
		void Tubo(const TArray<FVector>& Centri, double R, bool bChiuso)
		{
			constexpr int32 Lati = 8;
			const int32 Tot = Centri.Num();
			for (int32 I = 0; I < Tot + (bChiuso ? 1 : 0); ++I)
			{
				const int32 Prec = bChiuso ? (I+Tot-1)%Tot : FMath::Max(0, I-1);
				const int32 Succ = bChiuso ? (I+1)%Tot : FMath::Min(Tot-1, I+1);
				const FVector Tangente = (Centri[Succ]-Centri[Prec]).GetSafeNormal();
				const FVector U = bChiuso ? FVector::ForwardVector : FVector::UpVector;
				const FVector V = FVector::CrossProduct(Tangente, U).GetSafeNormal();
				const FVector W = FVector::CrossProduct(V, Tangente);
				const int32 Inizio = P.Num();
				for (int32 J = 0; J < Lati; ++J)
				{
					const double Alfa = UE_TWO_PI*J/Lati;
					const FVector D = W*FMath::Cos(Alfa) + V*FMath::Sin(Alfa);
					Vertice(Centri[I%Tot]+D*R, D);
				}
				if (I > 0) for (int32 J = 0; J < Lati; ++J)
					Raccorda(Inizio-Lati+J, Inizio-Lati+(J+1)%Lati, Lati);
			}
		}
		void Pietra(const FVector& CentroPietra, double R, int32 Lati, double Profondita)
		{
			const int32 Davanti = Vertice(CentroPietra+FVector(R*Profondita,0.,0.), FVector::ForwardVector);
			const int32 Dietro = Vertice(CentroPietra-FVector(R*Profondita,0.,0.), -FVector::ForwardVector);
			const int32 Inizio = P.Num();
			for (int32 J = 0; J < Lati; ++J)
			{
				const double Alfa = UE_TWO_PI*J/Lati;
				const FVector D(0., FMath::Sin(Alfa), FMath::Cos(Alfa));
				Vertice(CentroPietra+D*R, D);
			}
			for (int32 J = 0; J < Lati; ++J)
			{
				Tri(Davanti, Inizio+J, Inizio+(J+1)%Lati);
				Tri(Dietro, Inizio+J, Inizio+(J+1)%Lati);
			}
		}
		void Applica(UProceduralMeshComponent* Cintura, int32 Id, UMaterialInterface* Materiale, int32 RGB)
		{
			Cintura->CreateMeshSection_LinearColor(Id, P, Indici, Normali, {}, {}, {}, false);
			UMaterialInstanceDynamic* D = Cast<UMaterialInstanceDynamic>(Cintura->GetMaterial(Id));
			if (!D && Materiale) D = Cintura->CreateDynamicMaterialInstance(Id, Materiale);
			if (D)
			{
				const FColor Colore((RGB >> 16)&255, (RGB >> 8)&255, RGB&255);
				D->SetVectorParameterValue(TEXT("Color"), FLinearColor::FromSRGBColor(Colore));
			}
		}
	};

	void VesteFibbia(UProceduralMeshComponent* Cintura, const USkeletalMesh* Veste, const FString& Torso,
		int32 Stile, const TMap<FName,float>& Pesi)
	{
		constexpr double Ampiezza[] = { 0., 3.1, 4.2, 6.2, 4.7, 3.4 };
		constexpr int32 Lati[] = { 0, 12, 8, 4, 6, 16 };
		constexpr int32 Cuoio[] = { 0, 0x211409, 0x15181c, 0x220e0b, 0x281a11, 0x182122 };
		constexpr int32 Bronzo[] = { 0, 0xc69959, 0x93a7ae, 0xe3ad65, 0xaf8143, 0xd3c58b };
		constexpr int32 Pietra[] = { 0, 0x167785, 0x324265, 0x901431, 0x3e7357, 0x664a83 };
		FProfilo Profilo;
		Profilo.Altezza = Ampiezza[Stile];
		bool bCampionato = false;
#if WITH_EDITOR
		bCampionato = Profilo.Campiona(Veste, Pesi);
#endif
		if (!bCampionato) Profilo.Stima(Pesi, Torso);
		FSezione Fascia, Metallo, Gemma;
		Fascia.Fascia(Profilo, 0, M, .9);
		Metallo.Fascia(Profilo, 0, 1, 1.1);
		Metallo.Fascia(Profilo, M-1, M, 1.1);
		for (int32 Segno : { -1, 1 })
		{
			TArray<FVector> Punti;
			for (int32 I = 2; I <= 17; ++I)
			{
				const double Arco = FMath::Sin(UE_PI*(I-2)/15.);
				Punti.Add(Profilo.Punto(I*Segno, 4, 1.5) + FVector(2.4, 0., -2.7-Stile)*Arco);
			}
			Metallo.Tubo(Punti, .23, false);
		}
		for (int32 I = 3; I < 70; I += 6)
			Metallo.Pietra(Profilo.Punto(I, 4, 1.1), .6, 8, 1.);
		const FVector Fibbia = Profilo.Punto(0, 4, 2.);
		TArray<FVector> Anello;
		for (int32 I = 0; I < Lati[Stile]; ++I)
		{
			const double Alfa = UE_TWO_PI*I/Lati[Stile];
			Anello.Add(Fibbia+FVector(0., 1.14*FMath::Cos(Alfa), FMath::Sin(Alfa))*(Profilo.Altezza*.9));
		}
		Metallo.Tubo(Anello, .58, true);
		Gemma.Pietra(Fibbia, Profilo.Altezza*.73, Stile%2 ? 8 : 4, .52);
		UMaterialInterface* Materiale = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/M_Gola.M_Gola"), nullptr, LOAD_NoWarn | LOAD_Quiet);
		Fascia.Applica(Cintura, 0, Materiale, Cuoio[Stile]);
		Metallo.Applica(Cintura, 1, Materiale, Bronzo[Stile]);
		Gemma.Applica(Cintura, 2, Materiale, Pietra[Stile]);
		UE_LOG(LogTemp, Verbose, TEXT("[Portatore] cintura %d su %s, sezione %s"), Stile, *Torso, bCampionato ? TEXT("LOD0") : TEXT("stimata"));
	}
}

void Visibilita(AGolaCharacter* C)
{
	if (!C || !C->GetMesh()) return;
	const FCorredo* Stato = Corredi.Find(C);
	if (!Stato) return;
	const bool bNascosto = C->GetMesh()->bHiddenInGame || !C->GetMesh()->IsVisible();
	for (const auto& Parte : Stato->Parti)
	{
		if (!Parte.IsValid()) continue;
		if (Parte->bOwnerNoSee != C->bFirstPerson) Parte->SetOwnerNoSee(C->bFirstPerson);
		if (Parte->bHiddenInGame != bNascosto) Parte->SetHiddenInGame(bNascosto);
	}
	if (Stato->Cintura.IsValid() && Stato->Cintura->bHiddenInGame != bNascosto)
		Stato->Cintura->SetHiddenInGame(bNascosto);
}

void Aggiorna(AGolaCharacter* C, bool bCoperto, const FString& Torso)
{
	if (!C || !C->GetMesh()) return;
	for (auto It = Corredi.CreateIterator(); It; ++It)
		if (!It.Key().IsValid()) It.RemoveCurrent();
	const FGolaAppearance& L = C->Look;
	if (!GolaAtelier::Attivo(L))
	{
		if (FCorredo* Vecchio = Corredi.Find(C))
		{
			for (auto& Parte : Vecchio->Parti) if (Parte.IsValid()) Parte->DestroyComponent();
			if (Vecchio->Cintura.IsValid()) Vecchio->Cintura->DestroyComponent();
			Corredi.Remove(C);
		}
		return;
	}
	FCorredo& Stato = Corredi.FindOrAdd(C);
	const USkeletalMesh* Corpo = C->GetMesh()->GetSkeletalMeshAsset();
	const TMap<FName, float> Pesi = GolaAtelier::Pesi(L);
	static const TCHAR* Nomi[] = { TEXT("Zanne"), TEXT("Orecchini"), TEXT("Diadema"), TEXT("Corna") };
	for (int32 I = 0; I < 4; ++I)
	{
		auto& RifParte = Stato.Parti[I];
		const int32 Variante = (bCoperto && I != 0) ? 0 : FMath::Clamp(GolaAtelier::Indice(L, Nomi[I]), 0, 5);
		FName Osso(TEXT("head"));
		FTransform Riposo;
		if (I == 0 && PosaOsso(Corpo, TEXT("jaw"), Riposo)) Osso = TEXT("jaw");
		if (!Variante || !PosaOsso(Corpo, Osso, Riposo))
		{
			if (RifParte.IsValid()) { RifParte->SetVisibility(false); RifParte->SetStaticMesh(nullptr); }
			continue;
		}
		const FString VarianteNome = I == 3 ? FString::Chr(TEXT('A') + Variante - 1) : FString::FromInt(Variante);
		const FString Nome = FString::Printf(TEXT("SM_PG_%s_%s"), Nomi[I], *VarianteNome);
		UStaticMesh* Mesh = RifParte.IsValid() ? RifParte->GetStaticMesh() : nullptr;
		if (!Mesh || Mesh->GetName() != Nome)
		{
			const FString Percorso = FString::Printf(TEXT("/Game/LaGola/Protagonista/%s.%s"), *Nome, *Nome);
			Mesh = LoadObject<UStaticMesh>(nullptr, *Percorso, nullptr, LOAD_NoWarn | LOAD_Quiet);
		}
		if (!Mesh)
		{
			if (RifParte.IsValid()) RifParte->SetVisibility(false);
			continue;
		}
		UStaticMeshComponent* Parte = Componente(C, RifParte, Osso);
		if (Parte->GetStaticMesh() != Mesh) Parte->SetStaticMesh(Mesh);
		Parte->SetRelativeTransform(Adatta(I, Pesi, L.CornaLung).GetRelativeTransform(Riposo));
		Parte->SetVisibility(true);
	}

	const int32 Stile = FMath::Clamp(GolaAtelier::Indice(L, TEXT("Cintura")), 0, 5);
	USkeletalMesh* Veste = C->GearMesh ? C->GearMesh->GetSkeletalMeshAsset() : nullptr;
	FTransform Bacino;
	if (Stile && Veste && PosaOsso(Corpo, TEXT("pelvis_root"), Bacino))
	{
		const bool bCambiata = !Stato.Cintura.IsValid() || Stile != Stato.Stile ||
			Stato.Abito.Get() != Veste || !Pesi.OrderIndependentCompareEqual(Stato.Pesi);
		UProceduralMeshComponent* Cintura = Componente(C, Stato.Cintura, TEXT("pelvis_root"));
		if (bCambiata)
		{
			VesteFibbia(Cintura, Veste, Torso, Stile, Pesi);
			Stato.Abito = Veste;
			Stato.Stile = Stile;
			Stato.Pesi = Pesi;
		}
		Cintura->SetRelativeTransform(FTransform::Identity.GetRelativeTransform(Bacino));
		Cintura->SetVisibility(true);
	}
	else if (Stato.Cintura.IsValid()) Stato.Cintura->SetVisibility(false);
	Visibilita(C);
}
}
