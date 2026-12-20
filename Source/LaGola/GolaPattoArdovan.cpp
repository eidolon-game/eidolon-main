// Il patto di Ardovan. I tre indizi seguono il ciclo del piano che li ospita.
// Il basamento e la parete conservano le proprie collisioni e interazioni.
#include "GolaGameMode.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"

extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);

namespace GArdovan
{
    enum EIndizio : int32 { Sovrano, Incisione, Corona, Numero };

    struct FIngombro
    {
        const TCHAR* Nome;
        FVector Basso;
        FVector Alto;
    };

    static const FIngombro Modelli[] = {
        {TEXT("ArdovanRe"), {-74.76,-104.84,0.}, {100.24,91.55,353.83}},
        {TEXT("ArdovanRilievo"), {0.,-65.,-41.}, {12.85,65.,41.}},
        {TEXT("ArdovanCorona"), {-21.17,-25.13,0.}, {21.09,22.45,24.35}}
    };
    static_assert(UE_ARRAY_COUNT(Modelli) == Numero);

    static AActor* Esponi(AGolaGameMode* GM, EIndizio Id, const FVector& Punto, float Yaw)
    {
        if (!IsValid(GM) || !GM->GetWorld() || Punto.ContainsNaN() || !FMath::IsFinite(Yaw)) return nullptr;
        const FIngombro& Dati = Modelli[Id];
        UStaticMesh* Forma = GolaNuovoModello(TEXT("Oggetti"), Dati.Nome);
        if (!IsValid(Forma) || Forma->GetStaticMaterials().IsEmpty()) return nullptr;
        const FBox Limiti = Forma->GetBoundingBox();
        if (!Limiti.IsValid || !Limiti.Min.Equals(Dati.Basso, 1.) || !Limiti.Max.Equals(Dati.Alto, 1.))
        {
            UE_LOG(LogTemp, Warning,TEXT("[ARDOVAN] %s fuori quota min=%s max=%s"),
                   Dati.Nome, *Limiti.Min.ToString(), *Limiti.Max.ToString());
            return nullptr;
        }
        for (const FStaticMaterial& Slot : Forma->GetStaticMaterials())
            if (!Slot.MaterialInterface) return nullptr;

        const FName Marchio(Dati.Nome);
        const FRotator Direzione(0., Yaw, 0.);
        for (AActor* Gia : GM->FloorActors)
        {
            if (!IsValid(Gia) || !Gia->ActorHasTag(Marchio) ||
                !Gia->GetActorLocation().Equals(Punto, .5) ||
                !Gia->GetActorRotation().Equals(Direzione, .05)) continue;
            const auto* Presentato = Cast<AStaticMeshActor>(Gia);
            if (Presentato && Presentato->GetStaticMeshComponent()->GetStaticMesh() == Forma)
                return Gia;
        }

        auto* Oggetto = GM->GetWorld()->SpawnActor<AStaticMeshActor>(Punto, Direzione);
        if (!IsValid(Oggetto)) return nullptr;
        auto* Corpo = Oggetto->GetStaticMeshComponent();
        Corpo->SetMobility(EComponentMobility::Movable);
        Corpo->SetCanEverAffectNavigation(false);
        Corpo->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Corpo->SetGenerateOverlapEvents(false);
        Corpo->bNeverDistanceCull = true;
        Corpo->SetCastShadow(Id == Sovrano);
        if (!Corpo->SetStaticMesh(Forma))
        {
            Oggetto->Destroy();
            return nullptr;
        }
        // La piazza fornisce già la quota del piedistallo, i due reperti
        // hanno una posa assoluta riferita rispettivamente a parete e suolo.
        Oggetto->Tags.Add(TEXT("GolaNoTerreno"));
        Oggetto->Tags.Add(Marchio);
        GM->FloorActors.Add(Oggetto);
        UE_LOG(LogTemp, Display, TEXT("[ARDOVAN] %s punto=%s yaw=%.2f quote=OK"),
               Dati.Nome, *Punto.ToString(), Yaw);
        return Oggetto;
    }
}

AActor* GolaStatuaArdovan(AGolaGameMode* GM, const FVector& Piedi)
{
    return GArdovan::Esponi(GM, GArdovan::Sovrano, Piedi, 0.f);
}

AActor* GolaIncisionePatto(AGolaGameMode* GM, const FVector& Centro, float Yaw)
{
    return GArdovan::Esponi(GM, GArdovan::Incisione, Centro, Yaw);
}

AActor* GolaCoronaPatto(AGolaGameMode* GM, const FVector& Suolo)
{
    return GArdovan::Esponi(GM, GArdovan::Corona, Suolo, 0.f);
}
