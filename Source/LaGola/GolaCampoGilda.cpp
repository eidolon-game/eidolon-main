// La tenda e i punti di raccolta condividono la vita del segnalino originario.
// Un solo attore resta responsabile di collisioni, interazione e rimozione.
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"

extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);

namespace GCampoGilda
{
    enum EForma : int32 { Tenda, Erbe, Minerale, Ossa, Numero };

    struct FVolume
    {
        const TCHAR* Nome;
        FVector Minimo;
        FVector Massimo;
    };

    static const FVolume Modelli[] = {
        {TEXT("CampoGilda"), {-147.65,-109.25,-13.08}, {147.65,108.42,219.50}},
        {TEXT("CampoErbe"), {-21.37,-25.5,-5.4}, {23.32,19.65,54.9}},
        {TEXT("CampoVena"), {-33.47,-32.25,-11.1}, {34.61,30.19,54.91}},
        {TEXT("CampoOssa"), {-28.77,-25.29,-6.1}, {28.74,21.84,34.85}}
    };
    static_assert(UE_ARRAY_COUNT(Modelli) == Numero);

    static bool Applica(AActor* Radice, EForma Id)
    {
        if (!IsValid(Radice) || !Radice->GetWorld() || Radice->IsHidden()) return false;
        UStaticMeshComponent* Base = Cast<UStaticMeshComponent>(Radice->GetRootComponent());
        if (!IsValid(Base) || !Base->IsRegistered() || !Base->GetStaticMesh()) return false;
        const FVector Scala = Base->GetComponentScale();
        const FVector Prevista = Id == Tenda ? FVector(3.,2.2,2.2)
            : Id == Minerale ? FVector(.8,.8,.6) : FVector(.6,.6,.4);
        if (Scala.ContainsNaN() || !Scala.Equals(Prevista,.001)) return false;

        const FVolume& Dati = Modelli[Id];
        const FName Marchio(Dati.Nome);
        if (!Base->IsVisible())
        {
            for (const USceneComponent* Parte : Base->GetAttachChildren())
                if (IsValid(Parte) && Parte->IsRegistered() && Parte->ComponentHasTag(Marchio))
                    return true;
            return false;
        }

        UStaticMesh* Forma = GolaNuovoModello(TEXT("Oggetti"),Dati.Nome);
        if (!IsValid(Forma) || Forma->GetStaticMaterials().IsEmpty()) return false;
        const FBox Limiti = Forma->GetBoundingBox();
        if (!Limiti.IsValid || !Limiti.Min.Equals(Dati.Minimo, .4) ||
            !Limiti.Max.Equals(Dati.Massimo, .4))
        {
            UE_LOG(LogTemp, Warning,TEXT("[CAMPO] %s fuori quota min=%s max=%s"),
                Dati.Nome,*Limiti.Min.ToString(),*Limiti.Max.ToString());
            return false;
        }
        for (const FStaticMaterial& Slot : Forma->GetStaticMaterials())
            if (!Slot.MaterialInterface) return false;

        // Le punte dei picchetti e le rocce penetrano nel suolo. Usare Min.Z
        // come origine farebbe galleggiare la tela e gli oggetti raccolti.
        const double Quota = Id == Tenda ? 110. : 30.;
        const FVector Appoggio(0.,0.,-Quota);
        UStaticMeshComponent* Vista = NewObject<UStaticMeshComponent>(Radice);
        Vista->SetMobility(EComponentMobility::Movable);
        Vista->BodyInstance.bAutoWeld = false;
        Vista->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Vista->SetCanEverAffectNavigation(false);
        Vista->SetGenerateOverlapEvents(false);
        Vista->SetupAttachment(Base);
        Vista->SetAbsolute(false,false,true);
        Vista->SetRelativeScale3D(FVector(1.));
        Vista->SetRelativeRotation(FRotator::ZeroRotator);
        Vista->SetRelativeLocation(Appoggio / Scala);
        Vista->bNeverDistanceCull = true;
        Vista->SetCastShadow(Id == Tenda);
        Vista->ComponentTags.Add(Marchio);
        if (!Vista->SetStaticMesh(Forma))
        {
            Vista->DestroyComponent();
            return false;
        }
        Vista->RegisterComponent();
        if (!Vista->IsRegistered() || Vista->GetAttachParent() != Base ||
            !Vista->GetComponentScale().Equals(FVector(1.),.001) ||
            !Vista->GetComponentLocation().Equals(Radice->GetActorLocation()+Appoggio,.1))
        {
            Vista->DestroyComponent();
            return false;
        }
        // Nascondere solo la primitiva. La raccolta nasconderà l'intero attore.
        Base->SetVisibility(false,false);
        UE_LOG(LogTemp,Log,TEXT("[CAMPO] %s radice=%s suolo=%s yaw=%.1f"),
            Dati.Nome,*Radice->GetName(),*Vista->GetComponentLocation().ToString(),
            Vista->GetComponentRotation().Yaw);
        return true;
    }
}

bool GolaTendaGilda(AActor* Radice, float Yaw)
{
    // Fronte locale -Y. Il costruttore del piano ha già orientato la radice
    // con la sua collisione. Il figlio eredita esattamente quella rotazione.
    if (!IsValid(Radice) || !FMath::IsFinite(Yaw) ||
        !Radice->GetActorRotation().Equals(FRotator(0.,Yaw,0.),.1)) return false;
    return GCampoGilda::Applica(Radice,GCampoGilda::Tenda);
}

bool GolaRisorsaCenere(AActor* Radice, const TCHAR* Tipo)
{
    if (!Tipo || !*Tipo) return false;
    if (FCString::Strcmp(Tipo,TEXT("erbe")) == 0) return GCampoGilda::Applica(Radice,GCampoGilda::Erbe);
    if (FCString::Strcmp(Tipo,TEXT("minerale")) == 0) return GCampoGilda::Applica(Radice,GCampoGilda::Minerale);
    if (FCString::Strcmp(Tipo,TEXT("ossa")) == 0) return GCampoGilda::Applica(Radice,GCampoGilda::Ossa);
    return false;
}
