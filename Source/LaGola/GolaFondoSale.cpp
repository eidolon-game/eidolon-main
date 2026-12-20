// Il Fondo sotto Soglia. L'arredo è un unico gruppo visivo, senza collisioni.
// Il pavimento portante, le pareti e la culla restano al sistema del finale.
#include "GolaGameMode.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Materials/MaterialInterface.h"

extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);
namespace GolaEpilogo { bool Canto(const AGolaGameMode* GM); }

namespace GolaSaleDelFondo
{
    static const FName TagSala(TEXT("GolaFondoSale"));
    static const FName TagRadice(TEXT("GolaFondoRadice"));
    enum EForma : int32 { Sale, Volta, Campana, Memorie, Arco, Totale };
    struct FForma
    {
        const TCHAR* Nome;
        FVector Basso;
        FVector Alto;
    };

    // Le origini degli indizi sono condivise con la stanza, tranne l'arco.
    // Un importatore che ricentra ogni forma porterebbe la campana sul duello.
    static const FForma Forme[Totale] = {
        {TEXT("FondoSale"), {-2882.,-2882.,.60}, {2882.,2882.,2.70}},
        {TEXT("FondoVolta"), {-2857.90,-2857.90,-4.20}, {2857.90,2857.90,2700.}},
        {TEXT("FondoCampana"), {774.76,1142.85,615.30}, {1355.22,1646.80,1980.21}},
        {TEXT("FondoMemorie"), {-136.52,484.18,2.64}, {120.40,701.48,6.94}},
        {TEXT("FondoArco"), {-88.04,-19.15,.89}, {88.08,24.59,7.89}}
    };

    static UStaticMesh* Verifica(const FForma& Forma)
    {
        UStaticMesh* M = GolaNuovoModello(TEXT("Oggetti"), Forma.Nome);
        if (!IsValid(M) || M->GetStaticMaterials().IsEmpty()) return nullptr;
        for (const FStaticMaterial& Parte : M->GetStaticMaterials())
            if (!Parte.MaterialInterface) return nullptr;
        const FBox Limiti = M->GetBoundingBox();
        if (Limiti.IsValid && Limiti.Min.Equals(Forma.Basso, .6) && Limiti.Max.Equals(Forma.Alto, .6))
            return M;
        UE_LOG(LogTemp, Warning, TEXT("[FONDO_SALE] origine errata %s min=%s max=%s"),
            Forma.Nome, *Limiti.Min.ToCompactString(), *Limiti.Max.ToCompactString());
        return nullptr;
    }

    struct FLume
    {
        FVector Punto;
        float Raggio;
        float Potenza;
        FLinearColor Tinta;
    };
    static const FLume Luci[] = {
        {{0.,50.,1000.}, 4900.f, 12600.f, {.67f,.805f,1.f}},
        {{-415.,-322.,525.}, 1740.f, 6300.f, {1.f,.745f,.52f}},
        {{137.,507.,238.}, 660.f, 1090.f, {1.f,.487f,.175f}},
        {{447.,835.,523.}, 1140.f, 5200.f, {.55f,.726f,1.f}},
        {{1023.,1270.,512.}, 1210.f, 5100.f, {1.f,.49f,.179f}}
    };

    static bool Accendi(AStaticMeshActor* Pavimento, bool bCanto)
    {
        const float Vigore = bCanto ? 3400.f / 9000.f : 1.f;
        for (const FLume& Dato : Luci)
        {
            UPointLightComponent* Luce = NewObject<UPointLightComponent>(Pavimento);
            if (!Luce) return false;
            Luce->SetMobility(EComponentMobility::Movable);
            Luce->SetupAttachment(Pavimento->GetRootComponent());
            Luce->SetRelativeLocation(Dato.Punto);
            Luce->SetCastShadows(false);
            Luce->SetAttenuationRadius(Dato.Raggio);
            Luce->SetLightColor(Dato.Tinta);
            Luce->SetIntensity(Dato.Potenza * Vigore);
            Luce->RegisterComponent();
            if (!Luce->IsRegistered()) return false;
        }
        return true;
    }
}

bool GolaFondoSale(AGolaGameMode* GM, const FVector& Centro)
{
    using namespace GolaSaleDelFondo;
    if (!IsValid(GM) || GM->CurrentFloor != 101 || GM->InteriorKind != TEXT("finale_fondo") ||
        Centro.ContainsNaN() || !IsValid(GM->GetWorld())) return false;
    for (AActor* Gia : GM->InteriorActors)
        if (IsValid(Gia) && Gia->ActorHasTag(TagRadice) && Gia->GetActorLocation().Equals(Centro, .1))
            return true;

    // Mira può essere già morta o assente per le scelte compiute. Non usare
    // il suo vecchio riferimento in città né la quota del bacino per l'arco.
    AActor* Mira = GM->FinMiraA.Get();
    const bool bArco = IsValid(Mira) && !Mira->IsActorBeingDestroyed() &&
        Mira->GetWorld() == GM->GetWorld() && GM->InteriorActors.Contains(Mira) &&
        !GM->Flags.Contains(TEXT("mira_morta"));
    const int32 Quanti = bArco ? Totale : Arco;
    UStaticMesh* Parti[Totale] = {};
    for (int32 N = 0; N < Quanti; ++N)
    {
        Parti[N] = Verifica(Forme[N]);
        if (!Parti[N])
        {
            UE_LOG(LogTemp, Log, TEXT("[FONDO_SALE] riserva=1 incompleto=%s"), Forme[N].Nome);
            return false;
        }
    }

    AStaticMeshActor* Creati[Totale] = {};
    auto Annulla = [&Creati]()
    {
        for (AStaticMeshActor* A : Creati)
            if (IsValid(A)) A->Destroy();
        UE_LOG(LogTemp, Warning, TEXT("[FONDO_SALE] riserva=1 gruppo annullato"));
        return false;
    };

    FActorSpawnParameters Parametri;
    Parametri.Owner = GM;
    Parametri.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
    for (int32 N = 0; N < Quanti; ++N)
    {
        FVector Pos = Centro;
        FRotator Rot = FRotator::ZeroRotator;
        if (N == Arco)
        {
            if (!IsValid(Mira)) return Annulla();
            const FVector Piedi = Mira->GetActorLocation();
            Pos = FVector(Piedi.X + 85., Piedi.Y + 13., Centro.Z + .8);
            Rot.Yaw = 62.;
            if (Pos.ContainsNaN() || FVector::DistSquared2D(Pos, Centro) > 2650. * 2650.)
                return Annulla();
        }
        AStaticMeshActor* A = GM->GetWorld()->SpawnActor<AStaticMeshActor>(Pos, Rot, Parametri);
        Creati[N] = A;
        if (!IsValid(A)) return Annulla();
        UStaticMeshComponent* C = A->GetStaticMeshComponent();
        if (!IsValid(C)) return Annulla();
        C->SetMobility(EComponentMobility::Movable);
        C->SetCanEverAffectNavigation(false);
        C->SetGenerateOverlapEvents(false);
        C->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        C->SetCastShadow(false);
        C->SetCullDistance(0.f);
        C->bNeverDistanceCull = true;
        if (!C->SetStaticMesh(Parti[N]) || !C->IsRegistered()) return Annulla();
        A->Tags.Add(TagSala);
        A->Tags.Add(FName(Forme[N].Nome));
    }
    const bool bCanto = GolaEpilogo::Canto(GM);
    if (!Accendi(Creati[Sale], bCanto)) return Annulla();
    Creati[Sale]->Tags.Add(TagRadice);
    for (int32 N = 0; N < Quanti; ++N) GM->InteriorActors.Add(Creati[N]);

    UE_LOG(LogTemp, Display, TEXT("[FONDO_SALE] riserva=0 parti=%d/%d arco=%d canto=%d luci=%d collisori=0"),
        Quanti, Quanti, bArco ? 1 : 0, bCanto ? 1 : 0, int32(UE_ARRAY_COUNT(Luci)));
    return true;
}
