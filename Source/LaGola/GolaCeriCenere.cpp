// I ceri della cappella condividono una sola sezione di geometria.
// Nessun attore per candela, nessun aggiornamento dal thread di gioco.
#include "GolaGameMode.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "Misc/PackageName.h"
#include "ProceduralMeshComponent.h"

namespace GolaCeri
{
    static UMaterialInterface* Materiale(AActor* Host, UMaterialInterface* Base, bool& bAnimata)
    {
        const TCHAR* Pacchetto = TEXT("/Game/LaGola/Materiali/M_GolaFiammella");
        if (FPackageName::DoesPackageExist(Pacchetto))
        {
            UMaterialInterface* M = LoadObject<UMaterialInterface>(nullptr,
                TEXT("/Game/LaGola/Materiali/M_GolaFiammella.M_GolaFiammella"), nullptr, LOAD_NoWarn | LOAD_Quiet);
            if (M) { bAnimata = true; return M; }
        }
        // Anche prima della preparazione del materiale animato, la fiamma
        // conserva una tinta calda dove il motore offre il parametro Color.
        UMaterialInterface* Fisso = LoadObject<UMaterialInterface>(nullptr,
            TEXT("/Engine/EngineMaterials/EmissiveMeshMaterial.EmissiveMeshMaterial"), nullptr, LOAD_NoWarn | LOAD_Quiet);
        FLinearColor Tinta;
        if (!Fisso || !Fisso->GetVectorParameterValue(FHashedMaterialParameterInfo(FName(TEXT("Color"))), Tinta))
            Fisso = Base;
        if (!Fisso) return nullptr;
        UMaterialInstanceDynamic* M = UMaterialInstanceDynamic::Create(Fisso, Host);
        if (M) M->SetVectorParameterValue(TEXT("Color"), FLinearColor(3.1f, 1.24f, .16f));
        return M;
    }
}

void GolaCeriCenere(AGolaGameMode* GM, const TArray<FVector>& Stoppini)
{
    if (!GM || !GM->GetWorld() || Stoppini.IsEmpty()) return;
    AActor* Host = GM->GetWorld()->SpawnActor<AActor>();
    if (!Host) return;
    bool bAnimata = false;
    UMaterialInterface* Mat = GolaCeri::Materiale(Host, GM->BaseMat, bAnimata);
    if (!Mat)
    {
        Host->Destroy();
        UE_LOG(LogTemp, Warning, TEXT("[CERI] Nessun materiale disponibile"));
        return;
    }
    UProceduralMeshComponent* Segni = NewObject<UProceduralMeshComponent>(Host, TEXT("FiammelleCenere"));
    Host->SetRootComponent(Segni);
    Host->Tags.Add(TEXT("GolaNoTerreno"));
    Segni->SetCanEverAffectNavigation(false);
    Segni->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Segni->SetGenerateOverlapEvents(false);
    Segni->SetCastShadow(false);
    Segni->SetReceivesDecals(false);
    Segni->SetRenderCustomDepth(true);
    Segni->SetCustomDepthStencilValue(1);
    Segni->SetBoundsScale(1.08f);

    TArray<FVector> Punti, Normali;
    TArray<FVector2D> UV;
    TArray<int32> Indici;
    constexpr int32 Lati = 7;
    // La base avvolge gli ultimi 6 mm dello stoppino. Il vertice in cima
    // è unico, senza corona aperta, e si inclina nella stessa direzione.
    constexpr double Quote[] = {0., .18, .42, .69, .86};
    constexpr double Raggi[] = {.29, 1.18, 1.04, .63, .28};
    constexpr int32 Anelli = static_cast<int32>(UE_ARRAY_COUNT(Quote));
    const int32 Vertici = Stoppini.Num()*(Lati*Anelli+2);
    Punti.Reserve(Vertici);
    Normali.Reserve(Vertici);
    UV.Reserve(Vertici);
    Indici.Reserve(Stoppini.Num()*6*Anelli*Lati);
    for (int32 N = 0; N < Stoppini.Num(); ++N)
    {
        const uint32 Identita = (static_cast<uint32>(N)+1u)*2654435761u;
        const double Fase = static_cast<double>(Identita & 65535u) / 65536.;
        const double Altezza = 5.2 + 1.14*Fase;
        const FVector Asse(FMath::Cos(6.28318530718*Fase), FMath::Sin(6.28318530718*Fase), 0.);
        const FVector Piede = Stoppini[N] - FVector(0.,0.,.6);
        const int32 Inizio = Punti.Num();
        for (int32 A = 0; A < Anelli; ++A)
        {
            const double T = Quote[A];
            const FVector Centro = Piede + Asse*(T*T*.54) + FVector(0.,0.,T*Altezza);
            for (int32 J = 0; J < Lati; ++J)
            {
                const double Phi = 6.28318530718*(static_cast<double>(J)/Lati+Fase);
                const FVector Radiale(FMath::Cos(Phi), FMath::Sin(Phi), 0.);
                Punti.Add(Centro + Radiale*Raggi[A]);
                Normali.Add((Radiale + FVector(0.,0.,T-.23)).GetSafeNormal());
                UV.Emplace(T,Fase);
            }
        }
        const int32 Fondo = Punti.Add(Piede);
        Normali.Add(-FVector::UpVector);
        UV.Emplace(0.,Fase);
        const int32 Apice = Punti.Add(Piede + Asse*.54 + FVector(0.,0.,Altezza));
        Normali.Add(FVector::UpVector);
        UV.Emplace(1.,Fase);
        for (int32 J = 0; J < Lati; ++J)
        {
            int32 A = Inizio + J;
            int32 B = Inizio + (J+1)%Lati;
            Indici.Append({Fondo,A,B});
            for (int32 K = 1; K < Anelli; ++K)
            {
                Indici.Append({A,A+Lati,B, B,A+Lati,B+Lati});
                A += Lati;
                B += Lati;
            }
            Indici.Append({Apice,B,A});
        }
    }
    Segni->SetMaterial(0, Mat);
    Segni->CreateMeshSection_LinearColor(0, Punti, Indici, Normali, UV, {}, {}, false);
    Segni->RegisterComponent();
    GM->FloorActors.Add(Host);
    UE_LOG(LogTemp, Display, TEXT("[CERI] stoppini=%d triangoli=%d materiale=%s"),
           Stoppini.Num(), Indici.Num()/3, bAnimata ? TEXT("vivo") : TEXT("fermo"));
}
