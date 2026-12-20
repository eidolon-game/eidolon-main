// I servi escono dalle vie fuori dall'inquadratura. Durante la ricostruzione
// della navigazione si ammette solo un tratto diretto con appoggi verificati.
#include "GolaGameMode.h"
#include "GolaCharacter.h"
#include "GolaFoe.h"
#include "Camera/PlayerCameraManager.h"
#include "CollisionQueryParams.h"
#include "CollisionShape.h"
#include "Components/CapsuleComponent.h"
#include "Components/PrimitiveComponent.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/Parse.h"
#include "NavigationData.h"
#include "NavigationSystem.h"
#include "NavigationSystemTypes.h"
#include "GolaVieServi.inl"

extern float GolaTerrenoAltezza(float X, float Y);
extern bool GolaStagnoDentro(float X, float Y, float Margine);

namespace GolaVieServi
{
    static bool Diagnosi()
    {
        static const bool bAttiva = FParse::Param(FCommandLine::Get(),TEXT("collaudo")) ||
            FParse::Param(FCommandLine::Get(),TEXT("osserva"));
        return bAttiva;
    }

    static bool Appoggio(UWorld* Mondo, FVector& Centro, const FCollisionQueryParams& Filtro)
    {
        const double Z = GolaTerrenoAltezza(static_cast<float>(Centro.X), static_cast<float>(Centro.Y));
        if (!FMath::IsFinite(Z)) return false;
        Centro.Z = Z;
        // La capsula del servo a scala uno è 40x90 cm. Il contatto della sfera
        // inferiore, anche su una rampa, determina l'altezza del centro.
        FHitResult Colpo;
        if (!Mondo->SweepSingleByChannel(Colpo, Centro + FVector(0.,0.,240.), Centro - FVector(0.,0.,100.),
            FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(40.f,90.f), Filtro) ||
            Colpo.bStartPenetrating || Colpo.ImpactNormal.Z < .84 ||
            FMath::Abs(Colpo.ImpactPoint.Z-Z) > 68. || !Colpo.GetComponent() ||
            Colpo.GetComponent()->GetCollisionObjectType() != ECC_WorldStatic) return false;
        Centro = Colpo.Location + FVector(0.,0.,2.);
        // Spazio per le spalle e per la partenza, senza sfiorare il pendio.
        return !Mondo->OverlapBlockingTestByChannel(Centro+FVector(0.,0.,8.), FQuat::Identity,
            ECC_Pawn, FCollisionShape::MakeCapsule(65.f,86.f), Filtro);
    }

    static bool TrattoDiretto(UWorld* Mondo, const FVector& Da, const FVector& A, const FCollisionQueryParams& Filtro)
    {
        const double D = FVector::Dist2D(Da,A);
        if (D > 2050.) return false;
        // Brevi tratti sullo stesso ripiano. Una semplice linea libera all'altezza
        // degli occhi da sola farebbe passare un candidato al di là di un salto.
        const int32 Passi = FMath::Max(1, FMath::CeilToInt32(D / 220.));
        FVector Ultimo = Da;
        for (int32 I = 1; I <= Passi; ++I)
        {
            FVector Prossimo = FMath::Lerp(Da,A,static_cast<double>(I)/Passi);
            FHitResult Suolo;
            if (!Mondo->LineTraceSingleByChannel(Suolo,Prossimo+FVector(0.,0.,50.),Prossimo-FVector(0.,0.,190.),
                ECC_Pawn,Filtro) || Suolo.bStartPenetrating || Suolo.ImpactNormal.Z < .84 ||
                !Suolo.GetComponent() || Suolo.GetComponent()->GetCollisionObjectType() != ECC_WorldStatic ||
                FMath::Abs(Suolo.ImpactPoint.Z+90.-Prossimo.Z) > 75.) return false;
            Prossimo.Z = Suolo.ImpactPoint.Z + 92.;
            if (FMath::Abs(Prossimo.Z-Ultimo.Z) > 92. ||
                Mondo->SweepTestByChannel(Ultimo,Prossimo,FQuat::Identity,ECC_Pawn,
                    FCollisionShape::MakeCapsule(40.f,66.f),Filtro)) return false;
            Ultimo = Prossimo;
        }
        return true;
    }
}

void GolaVarchiServi(AGolaGameMode* GM, AGolaCharacter* P, int32 Numero, bool bCasa, TArray<FTransform>& Uscite)
{
    using namespace GolaVieServi;
    Uscite.Reset();
    if (!IsValid(GM) || !IsValid(P) || Numero <= 0 || GM->FinFase != 2 || GM->CurrentFloor != 0 ||
        GM->InInterior() || P->HP <= 0.f) return;
    UWorld* Mondo = GM->GetWorld();
    APlayerController* PC = Mondo ? UGameplayStatics::GetPlayerController(Mondo,0) : nullptr;
    if (!PC || !PC->PlayerCameraManager) return;
    const FVector Eroe = P->GetActorLocation();
    const FVector Bersaglio = bCasa ? GM->FinIsaiaPos : Eroe;
    FVector Occhio;
    FRotator Regia;
    PC->GetPlayerViewPoint(Occhio,Regia);
    if (Occhio.ContainsNaN() || Regia.ContainsNaN() || FVector::Dist(Occhio,Eroe)>2400.) return;
    int32 Larghezza = 0, Altezza = 0;
    PC->GetViewportSize(Larghezza,Altezza);
    const double Aspetto = Larghezza > 0 && Altezza > 0 ? static_cast<double>(Larghezza)/Altezza : 16./9.;
    const double Angolo = SemiCono(PC->PlayerCameraManager->GetFOVAngle(),Aspetto);
    const FVector Asse = Regia.Vector();
    const FVector ProssimoAsse = PC->GetControlRotation().Vector();
    const Punto Origine{Bersaglio.X,Bersaglio.Y}, Pozzo{GM->GolaVoragine.X,GM->GolaVoragine.Y};
    const int32 Limite = FMath::Min(Numero,bCasa ? 10 : 4);
    const int32 Seme = (GM->FinUccisi + GM->FinServi.Num() + FMath::FloorToInt(GM->FinT*3.f)) & 255;
    FCollisionQueryParams Filtro(SCENE_QUERY_STAT(GolaVarchiServi),false,P);
    FCollisionQueryParams Passaggio = Filtro;
    for (const TWeakObjectPtr<AGolaFoe>& Altro : GM->FinServi)
        if (Altro.IsValid()) Passaggio.AddIgnoredActor(Altro.Get());
    UNavigationSystemV1* Nav = UNavigationSystemV1::GetCurrent(Mondo);
    const ANavigationData* Dati = Nav ? Nav->GetDefaultNavDataInstance(FNavigationSystem::DontCreate) : nullptr;
    FNavLocation Arrivo;
    const bool bRete = Dati && Nav->ProjectPointToNavigation(Eroe,Arrivo,FVector(160.,160.,190.),Dati);
    const bool bDiagnosi = Diagnosi();
    int32 Percorsi = 0, Diretti = 0, Verifiche = 0;
    // Limiti condivisi dall'intera ondata, anche quando il vicolo è occupato.
    for (int32 I=0; I<64 && Uscite.Num()<Limite && Verifiche<28; ++I)
    {
        const Punto Ipotesi = Proposta(Origine,Pozzo,Regia.Yaw*Radiani,I,Seme,bCasa);
        FVector V(Ipotesi.x,Ipotesi.y,Eroe.Z);
        if (!Fascia(Distanza(Ipotesi,Origine),bCasa) || Distanza(Ipotesi,Pozzo) < GM->GolaRaggio+225. ||
            FVector::Dist2D(V,Eroe)<1000. || GolaStagnoDentro(static_cast<float>(V.X),static_cast<float>(V.Y),120.f))
            continue;
        bool bVicino = false;
        for (const FTransform& Altra : Uscite)
            if (FVector::Dist2D(V,Altra.GetLocation()) < 205.) { bVicino = true; break; }
        if (bVicino) continue;
        for (const TWeakObjectPtr<AGolaFoe>& Altro : GM->FinServi)
            if (Altro.IsValid() && FVector::Dist2D(V,Altro->GetActorLocation()) < 205.) { bVicino = true; break; }
        if (bVicino) continue;
        ++Verifiche;
        if (!Appoggio(Mondo,V,Filtro)) continue;
        const FVector Delta = V-Occhio;
        const double DistanzaVista = Delta.Size();
        if (!Fuori(DistanzaVista,FVector::DotProduct(Delta,Asse),Angolo) ||
            !Fuori(DistanzaVista,FVector::DotProduct(Delta,ProssimoAsse),Angolo)) continue;

        bool bPercorribile = false;
        FNavLocation Via;
        const bool bPuntoInRete = bRete &&
            Nav->ProjectPointToNavigation(V-FVector(0.,0.,90.),Via,FVector(65.,65.,90.),Dati) &&
            FVector::Dist2D(V,Via.Location) <= 45. && FMath::Abs(Via.Location.Z+90.-V.Z) <= 55.;
        if (bPuntoInRete)
        {
            if (Percorsi >= Limite+3) break;
            ++Percorsi;
            FPathFindingQuery Percorso(static_cast<const UObject*>(GM),*Dati,Via.Location,Arrivo.Location);
            Percorso.SetAllowPartialPaths(false);
            bPercorribile = Nav->TestPathSync(Percorso);
        }
        else if (Diretti < Limite+2)
        {
            ++Diretti;
            bPercorribile = TrattoDiretto(Mondo,V,Eroe,Passaggio);
        }
        if (!bPercorribile) continue;
        Uscite.Emplace(FRotator(0.,(Eroe-V).Rotation().Yaw,0.),V);
        if (bDiagnosi)
            UE_LOG(LogTemp,Display,TEXT("[VARCHI] frame=%llu casa=%d x=%.1f y=%.1f z=%.1f distanza_cm=%.0f via=%d margine_cm=%.1f"),
                GFrameCounter,bCasa?1:0,V.X,V.Y,V.Z,FVector::Dist2D(V,Eroe),bPuntoInRete?1:0,
                DistanzaVista*std::cos(Angolo+std::asin(175./DistanzaVista)) -
                FMath::Max(FVector::DotProduct(Delta,Asse),FVector::DotProduct(Delta,ProssimoAsse)));
    }
    if (bDiagnosi)
        UE_LOG(LogTemp,Display,TEXT("[VARCHI] richiesti=%d disponibili=%d appoggi=%d percorsi=%d diretti=%d"),
            Limite,Uscite.Num(),Verifiche,Percorsi,Diretti);
}

// Chiamare dopo FinishSpawning. Lo stesso nome e il frame compaiono in OSS_VIS.
void GolaRiscontroServo(AGolaFoe* Servo, const FTransform& Varco, bool bCasa)
{
    if (!GolaVieServi::Diagnosi() || !IsValid(Servo) || !Servo->GetWorld()) return;
    const UCapsuleComponent* Capsula = Servo->GetCapsuleComponent();
    if (!Capsula) return;
    FHitResult Contatto;
    const FVector Pos = Servo->GetActorLocation();
    const FCollisionQueryParams Filtro(SCENE_QUERY_STAT(GolaRiscontroServo),false,Servo);
    const bool bTerra = Servo->GetWorld()->SweepSingleByChannel(Contatto,
        Pos+FVector(0.,0.,12.),Pos-FVector(0.,0.,55.),FQuat::Identity,ECC_Pawn,
        FCollisionShape::MakeCapsule(Capsula->GetScaledCapsuleRadius(),Capsula->GetScaledCapsuleHalfHeight()),Filtro)
        && !Contatto.bStartPenetrating && Contatto.ImpactNormal.Z >= .84 && Contatto.GetComponent() &&
        Contatto.GetComponent()->GetCollisionObjectType() == ECC_WorldStatic;
    UE_LOG(LogTemp,Display,TEXT("[SERVO] frame=%llu id=%s casa=%d x=%.1f y=%.1f z=%.1f scarto_cm=%.2f aria_cm=%.2f"),
        GFrameCounter,*Servo->GetName(),bCasa?1:0,Pos.X,Pos.Y,Pos.Z,FVector::Dist(Pos,Varco.GetLocation()),
        bTerra ? Pos.Z-Contatto.Location.Z : -999.);
}
