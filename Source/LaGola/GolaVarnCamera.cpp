// La sala oltre la caduta di Varn. La luce e il piano portante restano
// quelli del finale. Le scelte, i tempi e gli obiettivi appartengono al GM.
#include "GolaGameMode.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"
#include "Math/RotationMatrix.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"

extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);
void GolaVarnBattito(AGolaGameMode* GM);

namespace GVarnCamera
{
    enum EForma : int32 { Catino, Arteria, Afflusso, Cuore, Tizzone, Numero };
    struct FForma
    {
        const TCHAR* Nome;
        FVector Basso;
        FVector Alto;
    };

    // Le origini degli interattivi e l'asse lungo del canale devono restare
    // invariati dopo l'importazione. Estremi locali in centimetri.
    static const FForma Forme[] =
    {
        {TEXT("VarnCatino"), {-2040.,-2041.6,-160.}, {2040.7,2041.,2020.}},
        {TEXT("VarnArteria"), {-42.2,-320.8,-137.7}, {702.8,321.7,668.9}},
        {TEXT("VarnAfflusso"), {-.3,-41.9,-3.5}, {1000.3,43.9,14.4}},
        {TEXT("VarnCuore"), {-176.8,-138.6,-164.2}, {162.,108.5,241.8}},
        {TEXT("VarnTizzone"), {-145.4,-146.6,-161.}, {149.9,147.,147.8}}
    };
    static_assert(UE_ARRAY_COUNT(Forme) == Numero);

    struct FRitmo
    {
        TWeakObjectPtr<AGolaGameMode> Partita;
        TWeakObjectPtr<AStaticMeshActor> Nucleo;
        TWeakObjectPtr<UStaticMeshComponent> Cenere;
        float Fine = -1.f;
        bool Fermo = false;
    };
    static TArray<FRitmo> Ritmi;

    static bool Valida(UStaticMesh* Mesh, const FForma& Forma)
    {
        if (!IsValid(Mesh) || Mesh->GetStaticMaterials().IsEmpty()) return false;
        const FBox Limiti = Mesh->GetBoundingBox();
        if (!Limiti.IsValid || !Limiti.Min.Equals(Forma.Basso, 2.) || !Limiti.Max.Equals(Forma.Alto, 2.))
            return false;
        for (const FStaticMaterial& Parte : Mesh->GetStaticMaterials())
            if (!Parte.MaterialInterface) return false;
        return true;
    }

    static bool Modello(UStaticMeshComponent* Pezzo, UStaticMesh* Mesh)
    {
        if (!Pezzo) return false;
        Pezzo->SetMobility(EComponentMobility::Movable);
        Pezzo->SetCanEverAffectNavigation(false);
        Pezzo->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Pezzo->SetGenerateOverlapEvents(false);
        Pezzo->bNeverDistanceCull = true;
        Pezzo->SetCastShadow(false);
        return Pezzo->SetStaticMesh(Mesh);
    }

    static UStaticMeshComponent* Ornamento(AStaticMeshActor* Padre, UStaticMesh* Mesh, const FTransform& Posa)
    {
        auto* Pezzo = NewObject<UStaticMeshComponent>(Padre);
        if (!Modello(Pezzo, Mesh)) return nullptr;
        Pezzo->SetupAttachment(Padre->GetRootComponent());
        Pezzo->SetRelativeTransform(Posa);
        Pezzo->RegisterComponent();
        return Pezzo->IsRegistered() ? Pezzo : nullptr;
    }

    static bool Barriera(AActor* Padre, UPrimitiveComponent* Blocco, const FVector& Punto,
                         const FRotator& Rotazione, bool SoloCamera)
    {
        Blocco->SetupAttachment(Padre->GetRootComponent());
        Blocco->SetRelativeLocationAndRotation(Punto, Rotazione);
        Blocco->SetCanEverAffectNavigation(false);
        Blocco->SetGenerateOverlapEvents(false);
        Blocco->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
        Blocco->SetCollisionObjectType(ECC_WorldDynamic);
        Blocco->SetCollisionResponseToAllChannels(ECR_Ignore);
        Blocco->SetCollisionResponseToChannel(ECC_Camera, ECR_Block);
        if (!SoloCamera)
        {
            Blocco->SetCollisionResponseToChannel(ECC_Pawn, ECR_Block);
            Blocco->SetCollisionResponseToChannel(ECC_Visibility, ECR_Block);
        }
        Blocco->SetHiddenInGame(true);
        Blocco->RegisterComponent();
        return Blocco->IsRegistered();
    }

    static bool Pilastro(AActor* Padre, FVector Centro, float Raggio, float Meta)
    {
        auto* Blocco = NewObject<UCapsuleComponent>(Padre);
        if (!Blocco) return false;
        Blocco->InitCapsuleSize(Raggio, Meta);
        return Barriera(Padre, Blocco, Centro, FRotator::ZeroRotator, false);
    }

    static bool RiparoVena(AActor* Padre, const FVector& A, const FVector& B, float Raggio)
    {
        auto* Blocco = NewObject<UCapsuleComponent>(Padre);
        if (!Blocco) return false;
        Blocco->InitCapsuleSize(Raggio, Raggio+static_cast<float>((B-A).Size()*.5));
        return Barriera(Padre, Blocco, (A+B)*.5, FRotationMatrix::MakeFromZ(B-A).Rotator(), true);
    }

    static bool Recinto(AActor* Sala)
    {
        // Il bordo è continuo anche a metà fra i raggi. Resta entro il disco
        // portante (raggio 20 m) e oltre il punto più lontano delle tre vene.
        for (int32 I=0; I<24; ++I)
        {
            const FRotator Direzione(0.,15.*I,0.);
            auto* Muro = NewObject<UBoxComponent>(Sala);
            if (!Muro) return false;
            Muro->InitBoxExtent(FVector(78.,252.,725.));
            if (!Barriera(Sala, Muro, Direzione.RotateVector({1825.,0.,660.}), Direzione, false)) return false;
        }
        // L'ingombro del cuore è fisso anche quando il nucleo batte.
        return Pilastro(Sala, {0.,900.,198.}, 195.f, 342.f) &&
               Pilastro(Sala, {-383.,1512.,288.}, 116.f, 399.f) &&
               Pilastro(Sala, {383.,1512.,288.}, 116.f, 399.f);
    }
}

bool GolaVarnCamera(AGolaGameMode* GM, FVector Base, bool bDeciso)
{
    using namespace GVarnCamera;
    if (!IsValid(GM) || !GM->GetWorld() || GM->FinFase != 4 ||
        FParse::Param(FCommandLine::Get(),TEXT("nocameravarn"))) return false;
    Ritmi.RemoveAll([](const FRitmo& R){ return !R.Partita.IsValid() || !R.Nucleo.IsValid(); });
    if (Ritmi.ContainsByPredicate([GM](const FRitmo& R){ return R.Partita.Get() == GM; })) return true;

    UStaticMesh* Modelli[Numero]{};
    for (int32 I=0; I<Numero; ++I)
    {
        Modelli[I] = GolaNuovoModello(TEXT("Oggetti"), Forme[I].Nome);
        if (!Valida(Modelli[I], Forme[I]))
        {
            UE_LOG(LogTemp, Warning, TEXT("[CUORE] Ripiego, controllare %s, origine e materiali"),Forme[I].Nome);
            return false;
        }
    }
    TArray<AStaticMeshActor*, TInlineAllocator<5>> Creati;
    FActorSpawnParameters Come;
    Come.Owner = GM;
    Come.ObjectFlags |= RF_Transient;
    Come.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    auto Pezzo = [&](EForma Tipo, FVector Punto, FRotator Angolo) -> AStaticMeshActor*
    {
        AStaticMeshActor* Nuovo = GM->GetWorld()->SpawnActor<AStaticMeshActor>(Base+Punto, Angolo, Come);
        if (!Nuovo) return nullptr;
        Creati.Add(Nuovo);
        if (!Modello(Nuovo->GetStaticMeshComponent(),Modelli[Tipo])) return nullptr;
        Nuovo->Tags.Add(FName(Forme[Tipo].Nome));
        return Nuovo;
    };
    auto Ripiego = [&]()
    {
        for (AStaticMeshActor* Parte : Creati) if (IsValid(Parte))
        {
            Parte->SetActorEnableCollision(false);
            Parte->SetActorHiddenInGame(true);
            Parte->Destroy();
        }
        UE_LOG(LogTemp, Warning, TEXT("[CUORE] Ripiego integrale, nessun obiettivo aggiunto"));
        return false;
    };

    const FVector Centro(0.,900.,200.);
    AStaticMeshActor* Sala = Pezzo(Catino, FVector::ZeroVector, FRotator::ZeroRotator);
    if (!Sala || !Recinto(Sala)) return Ripiego();
    AStaticMeshActor* Nucleo = Pezzo(Cuore, Centro, FRotator::ZeroRotator);
    if (!Nucleo) return Ripiego();
    auto* Cenere = Ornamento(Sala, Modelli[Tizzone], FTransform(Centro));
    if (!Cenere) return Ripiego();
    Cenere->SetVisibility(false);

    // Si parte da zero, oppure dal progresso già assegnato dalla storia.
    // Una sola apertura iniziale lascia le due vene davanti al personaggio.
    const int32 Quante = bDeciso ? 0 : FMath::Clamp(3-GM->FinSquarci,0,3);
    AStaticMeshActor* Vene[3]{};
    for (int32 I=0; I<Quante; ++I)
    {
        const double A = .5 + I*(2.*UE_DOUBLE_PI/3.);
        const FVector Punto(FMath::Cos(A)*1300.,FMath::Sin(A)*1300.,120.);
        const FRotator Rotazione(0.,FMath::RadiansToDegrees(A),0.);
        AStaticMeshActor* Vaso = Pezzo(Arteria,Punto,Rotazione);
        if (!Vaso || !Pilastro(Vaso, {0.,0.,-12.}, 37.f, 152.f) ||
            !RiparoVena(Vaso,{0.,-9.,-56.},{38.,-88.,55.},42.f) ||
            !RiparoVena(Vaso,{38.,-88.,55.},{204.,-158.,208.},48.f) ||
            !RiparoVena(Vaso,{204.,-158.,208.},{519.,-80.,542.},41.f) ||
            !RiparoVena(Vaso,{146.,-154.,154.},{383.,155.,329.},27.f)) return Ripiego();
        const FVector Asse = Rotazione.UnrotateVector(FVector(-Punto.X,900.-Punto.Y,0.));
        const FTransform Traccia(Asse.Rotation(), FVector(0.,0.,-120.),FVector(Asse.Size()/1000.,1.,1.));
        if (!Ornamento(Vaso, Modelli[Afflusso],Traccia)) return Ripiego();
        Vene[I] = Vaso;
    }

    // Nessun riferimento entra nel salvataggio, nella lista interna o nel
    // bersaglio dell'interazione finché tutti i componenti non sono pronti.
    for (AStaticMeshActor* Parte : Creati) GM->InteriorActors.Add(Parte);
    for (int32 I=0; I<Quante; ++I)
        GM->Interactables.Add({Vene[I], TEXT("fin_squarcia"), TEXT("Squarcia la vena del gigante")});
    GM->Interactables.Add({Nucleo, TEXT("fin_fuoco"), TEXT("Cuore di Varn")});
    FRitmo& Ritmo = Ritmi.AddDefaulted_GetRef();
    Ritmo.Partita = GM;
    Ritmo.Nucleo = Nucleo;
    Ritmo.Cenere = Cenere;
    Ritmo.Fine = bDeciso ? 3.f : -1.f;
    GolaVarnBattito(GM);
    UE_LOG(LogTemp, Display, TEXT("[CUORE] camera=1 vene=%d deciso=%d attori=%d"),Quante,bDeciso?1:0,Creati.Num());
    return true;
}

void GolaVarnBattito(AGolaGameMode* GM)
{
    using namespace GVarnCamera;
    if (!GM || GM->FinFase != 4) return;
    FRitmo* Stato = Ritmi.FindByPredicate([GM](const FRitmo& R){ return R.Partita.Get()==GM; });
    if (!Stato || Stato->Fermo || !Stato->Nucleo.IsValid() || !Stato->Cenere.IsValid()) return;
    AStaticMeshActor* Nucleo = Stato->Nucleo.Get();
    const float T = FMath::Max(0.f, GM->FinT);
    if (Stato->Fine >= 0.f || GM->FinPasso >= 1)
    {
        // Il caricamento dopo la scelta ripristina subito il risultato.
        // Un nuovo tentativo di comparsa di Abel può azzerare FinT.
        const bool Bruciato = GM->Flags.Contains(TEXT("fin_brucia"));
        const float Fine = FMath::Max(Stato->Fine, T);
        const float Sparisce = FMath::SmoothStep(.04f, Bruciato ? 1.24f : 1.83f, Fine);
        Nucleo->SetActorHiddenInGame(Sparisce >= 1.f);
        const float S = 1.f-Sparisce*.98f;
        Nucleo->SetActorScale3D(FVector(S,S,Bruciato ? S : S*S));
        if (Bruciato)
        {
            Stato->Cenere->SetVisibility(true);
            Stato->Cenere->SetRelativeScale3D(FVector(.12f+.88f*FMath::SmoothStep(0.f,.85f,Fine)));
        }
        if (Stato->Fine < 0.f)
            UE_LOG(LogTemp, Display, TEXT("[CUORE] esito=%s"), Bruciato ? TEXT("brace") : TEXT("vuoto"));
        Stato->Fine = Fine;
        Stato->Fermo = Sparisce >= 1.f;
        return;
    }
    // Sistole rapida e secondo colpo più piccolo. Il ritmo rallenta mano a
    // mano che si aprono i tre canali. Non cambiano collisore o interazione.
    const float Aperte = static_cast<float>(FMath::Clamp(GM->FinSquarci,0,3));
    const float Fase = FMath::Frac(T/(.92f+.18f*Aperte));
    const float Colpo = FMath::Exp(-FMath::Square((Fase-.146f)/.059f)) +
                        .52f*FMath::Exp(-FMath::Square((Fase-.342f)/.063f));
    const float E = (Colpo-.14f)*(1.f-.21f*Aperte);
    Nucleo->SetActorScale3D(FVector(1.-.068*E,1.-.044*E,1.+.037*E));
}
