// Elia Mezzacorda. La Gilda espone la lanterna spenta. Nella tana
// del Mangialune rimangono il manico rotto e la placca di rango S.
#include "GolaGameMode.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"

extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);

namespace GEliaIndizi
{
    enum EIndizio : int32 { Lanterna, Resti, Luna, Numero };
    struct FFormaElia
    {
        const TCHAR* Nome;
        FVector Basso;
        FVector Alto;
    };
    static const FFormaElia Forme[] = {
        {TEXT("EliaLanterna"), {-50.3,-20.75,-42.1}, {20.74,20.74,44.65}},
        {TEXT("EliaResti"), {5.03,-47.53,-.30}, {61.55,-13.50,15.39}},
        {TEXT("EliaLuna"), {-190.,-190.,-190.}, {190.,190.,190.}}
    };
    static_assert(UE_ARRAY_COUNT(Forme) == Numero);

    static AStaticMeshActor* Posa(AGolaGameMode* GM, EIndizio Id, const FVector& Punto)
    {
        if (!IsValid(GM) || !GM->GetWorld() || Punto.ContainsNaN()) return nullptr;
        const FFormaElia& Forma = Forme[Id];
        UStaticMesh* M = GolaNuovoModello(TEXT("Oggetti"), Forma.Nome);
        if (!IsValid(M) || M->GetStaticMaterials().IsEmpty()) return nullptr;
        const FBox Limiti = M->GetBoundingBox();
        if (!Limiti.IsValid || !Limiti.Min.Equals(Forma.Basso, 1.) || !Limiti.Max.Equals(Forma.Alto, 1.))
        {
            UE_LOG(LogTemp, Warning, TEXT("[ELIA] %s fuori quota min=%s max=%s"),
                Forma.Nome, *Limiti.Min.ToString(), *Limiti.Max.ToString());
            return nullptr;
        }
        for (const FStaticMaterial& Parte : M->GetStaticMaterials())
            if (!Parte.MaterialInterface) return nullptr;

        // Le due liste hanno cicli di vita diversi. La chiusura della Gilda
        // rimuove la lanterna anche quando non cambia il piano del giocatore.
        TArray<AActor*>& Elenco = Id == Lanterna ? GM->InteriorActors : GM->FloorActors;
        const FName Marchio(Forma.Nome);
        for (AActor* Gia : Elenco)
        {
            if (!IsValid(Gia) || !Gia->ActorHasTag(Marchio)) continue;
            auto* Esistente = Cast<AStaticMeshActor>(Gia);
            if (Esistente && Esistente->GetStaticMeshComponent()->GetStaticMesh() == M)
                return Esistente;
        }
        auto* A = GM->GetWorld()->SpawnActor<AStaticMeshActor>(Punto, FRotator::ZeroRotator);
        if (!IsValid(A)) return nullptr;
        auto* C = A->GetStaticMeshComponent();
        C->SetMobility(EComponentMobility::Movable);
        C->SetCanEverAffectNavigation(false);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetGenerateOverlapEvents(false);
        C->bNeverDistanceCull = true;
        C->SetCastShadow(false);
        if (!C->SetStaticMesh(M))
        {
            A->Destroy();
            return nullptr;
        }
        A->Tags.Add(Marchio);
        Elenco.Add(A);
        UE_LOG(LogTemp, Display, TEXT("[ELIA] %s punto=%s quote=OK"), Forma.Nome, *Punto.ToString());
        return A;
    }
}

bool GolaLanternaGilda(AGolaGameMode* GM, const FVector& Punto)
{
    return GEliaIndizi::Posa(GM, GEliaIndizi::Lanterna, Punto) != nullptr;
}

bool GolaRestiElia(AGolaGameMode* GM, const FVector& Suolo)
{
    return GEliaIndizi::Posa(GM, GEliaIndizi::Resti, Suolo) != nullptr;
}

AActor* GolaLunaBakunawa(AGolaGameMode* GM, const FVector& Cielo)
{
    return GEliaIndizi::Posa(GM, GEliaIndizi::Luna, Cielo);
}
