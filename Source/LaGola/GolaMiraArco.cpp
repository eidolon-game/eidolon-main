// Mira torna (finale zero). Arco di frassino a doppia curva, legature e gesso.
// Geometria propria in cm. Nessuna dipendenza da armi del giocatore o da FBX esterni.
#include "GolaFoe.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialInterface.h"
#include "ProceduralMeshComponent.h"

namespace GolaArcoGesso
{
    static const FName Mano(TEXT("hand_l"));
    static const FName Segno(TEXT("ArcoDiMira"));

    static bool Duellante(const AGolaFoe* F)
    {
        return IsValid(F) && !F->IsActorBeingDestroyed() && !F->bDead && F->bBoss &&
            F->Def.Name == TEXT("Mira") && F->BossName == TEXT("Mira, le frecce di gesso") &&
            F->bRigged && F->CreatureAsset == TEXT("Cittadino_4") &&
            F->CreatureRoot == TEXT("/Game/LaGola/Creatures");
    }

    static UProceduralMeshComponent* Trova(AGolaFoe* F)
    {
        TInlineComponentArray<UProceduralMeshComponent*> Componenti(F);
        for (UProceduralMeshComponent* C : Componenti)
            if (IsValid(C) && C->ComponentHasTag(Segno)) return C;
        return nullptr;
    }

    static bool InMano(const UProceduralMeshComponent* C, const USkeletalMeshComponent* Corpo)
    {
        return C && C->IsRegistered() && C->GetAttachParent() == Corpo && C->GetAttachSocketName() == Mano;
    }

    // Dita in riferimento alla mano, senza dipendere dal primo frame di Idle.
    static bool Nocca(const FReferenceSkeleton& Rif, int32 Polso, FName Dito, FVector& Punto)
    {
        int32 I = Rif.FindBoneIndex(Dito);
        Punto = FVector::ZeroVector;
        while (I != INDEX_NONE && I != Polso)
        {
            Punto = Rif.GetRefBonePose()[I].TransformPosition(Punto);
            I = Rif.GetParentIndex(I);
        }
        return I == Polso && !Punto.ContainsNaN();
    }

    static bool Presa(const USkeletalMesh* Modello, FTransform& Locale)
    {
        const FReferenceSkeleton& Rif = Modello->GetRefSkeleton();
        const int32 Polso = Rif.FindBoneIndex(Mano);
        FVector Indice, Medio, Anulare, Mignolo;
        if (Polso == INDEX_NONE ||
            !Nocca(Rif, Polso, TEXT("finger2-1_L"), Indice) ||
            !Nocca(Rif, Polso, TEXT("finger3-1_L"), Medio) ||
            !Nocca(Rif, Polso, TEXT("finger4-1_L"), Anulare) ||
            !Nocca(Rif, Polso, TEXT("finger5-1_L"), Mignolo)) return false;

        const FVector Centro = (Medio + Anulare) * .5;
        const double Larghezza = FVector::Dist(Indice, Mignolo);
        const double Unita = Larghezza < .15 ? .01 : 1.;
        if (Larghezza / Unita < 4. || Larghezza / Unita > 10.) return false;

        const FVector Dita = Centro.GetSafeNormal();
        const FVector Trasversale = (Indice - Mignolo).GetSafeNormal();
        const FVector Palmo = FVector::CrossProduct(Trasversale, Dita).GetSafeNormal();
        if (Palmo.IsNearlyZero()) return false;
        // Inclina la corda verso l'esterno dell'avambraccio. Il centro della
        // fasciatura resta nella presa anche durante il cambio di animazione.
        const FQuat Verso = FRotationMatrix::MakeFromZX(
            Trasversale + .16 * Palmo, FVector::CrossProduct(Palmo, Trasversale) + .43 * Palmo).ToQuat();
        Locale = FTransform(Verso, .72 * Centro + (2.2 * Unita) * Palmo, FVector(Unita));
        return !Locale.ContainsNaN();
    }

    struct FAnello
    {
        double Z, X, RaggioX, RaggioY;
    };

    struct FSuperficie
    {
        TArray<FVector> Punti, Normali;
        TArray<FVector2D> UV;
        TArray<int32> Indici;

        // Sezioni ellittiche chiuse, sempre ordinate dal basso verso l'alto.
        void Profilo(const TArray<FAnello>& Anelli)
        {
            constexpr int32 Lati = 10;
            const int32 Inizio = Punti.Num();
            for (int32 K = 0; K < Anelli.Num(); ++K)
            {
                const FAnello& A = Anelli[K];
                const FAnello& Prima = Anelli[FMath::Max(0, K-1)];
                const FAnello& Dopo = Anelli[FMath::Min(Anelli.Num()-1, K+1)];
                for (int32 J = 0; J <= Lati; ++J)
                {
                    const double U = double(J)/Lati;
                    const double Angolo = J == Lati ? 0. : 6.283185307179586 * U;
                    const double C = FMath::Cos(Angolo), S = FMath::Sin(Angolo);
                    const FVector Lungo(Dopo.X-Prima.X + C*(Dopo.RaggioX-Prima.RaggioX),
                        S*(Dopo.RaggioY-Prima.RaggioY), Dopo.Z-Prima.Z);
                    const FVector Giro(-S*A.RaggioX, C*A.RaggioY, 0.);
                    Punti.Emplace(A.X + C*A.RaggioX, S*A.RaggioY, A.Z);
                    Normali.Add(FVector::CrossProduct(Giro, Lungo).GetSafeNormal());
                    UV.Emplace(U, A.Z/20.);
                    if (K > 0 && J < Lati)
                    {
                        const int32 B = Inizio + (K-1)*(Lati+1) + J;
                        const int32 T = B + Lati+1;
                        Indici.Append({B,T,B+1, B+1,T,T+1});
                    }
                }
            }
            const int32 Alto = Inizio + (Anelli.Num()-1)*(Lati+1);
            const int32 Fondo = Punti.Emplace(Anelli[0].X, 0., Anelli[0].Z);
            const int32 Cima = Punti.Emplace(Anelli.Last().X, 0., Anelli.Last().Z);
            Normali.Add(-FVector::UpVector);
            Normali.Add(FVector::UpVector);
            UV.Emplace(.5, Anelli[0].Z/20. - .05);
            UV.Emplace(.5, Anelli.Last().Z/20. + .05);
            for (int32 J = 0; J < Lati; ++J)
                Indici.Append({Fondo,Inizio+J,Inizio+J+1, Cima,Alto+J+1,Alto+J});
        }

        void Fascia(double Z, double H, double R)
        {
            Profilo({{Z-H,0.,R*.93,R*.87}, {Z,0.,R,R*.94}, {Z+H,0.,R*.93,R*.87}});
        }
    };

    static bool Costruisci(UProceduralMeshComponent* Arco, UMaterialInterface* Base)
    {
        enum { Frassino, Cuoio, Ottone, Gesso, Numero };
        FSuperficie Parte[Numero];
        Parte[Frassino].Profilo({
            {-55.,-18.2,.49,.47}, {-53.,-18.94,.75,.73}, {-49.,-17.5,.85,.88},
            {-43.,-15.5,.92,1.05}, {-35.,-12.1,1.05,1.31}, {-26.,-6.1,1.2,1.54},
            {-19.,-2.1,1.4,1.72}, {-14.,-.55,1.64,1.84}, {-10.,0.,1.81,1.72},
            {-6.,0.,1.32,1.2}, {6.,0.,1.32,1.2}, {10.,0.,1.81,1.72},
            {14.,-.55,1.64,1.84}, {19.,-2.1,1.4,1.72}, {26.,-6.1,1.2,1.54},
            {35.,-12.1,1.05,1.31}, {43.,-15.5,.92,1.05}, {49.,-17.5,.85,.88},
            {53.,-18.94,.75,.73}, {55.,-18.2,.49,.47}});
        for (int32 K = -3; K <= 3; ++K) Parte[Cuoio].Fascia(1.7*K, .82, 1.53);
        for (double Lato : {-1., 1.})
        {
            Parte[Ottone].Fascia(Lato*6.4, .52, 1.77);
            Parte[Ottone].Fascia(Lato*9.7, .37, 1.99);
            const double Z = Lato*53.5;
            Parte[Cuoio].Profilo({{Z-.8,-18.85,.93,.91}, {Z+.8,-18.85,.93,.91}});
        }
        // Tre tacche solo sul flettente alto. Corda incassata nelle due legature.
        for (int32 K = 0; K < 3; ++K)
        {
            const double Z = 11. + K*1.12;
            const double X = -.1375*(Z-10.);
            Parte[Gesso].Profilo({{Z-.29,X,1.94,1.97}, {Z+.29,X,1.94,1.97}});
        }
        Parte[Gesso].Profilo({{-53.5,-19.,.115,.115}, {53.5,-19.,.115,.115}});

        const FLinearColor Tinte[Numero] = {
            FLinearColor(.205f,.087f,.034f), FLinearColor(.071f,.024f,.012f),
            FLinearColor(.41f,.226f,.065f), FLinearColor(.83f,.77f,.61f)};
        for (int32 I = 0; I < Numero; ++I)
        {
            UMaterialInstanceDynamic* Mat = UMaterialInstanceDynamic::Create(Base, Arco);
            if (!Mat) return false;
            Mat->SetVectorParameterValue(TEXT("Color"), Tinte[I]);
            const FSuperficie& S = Parte[I];
            Arco->SetMaterial(I, Mat);
            Arco->CreateMeshSection_LinearColor(I, S.Punti, S.Indici, S.Normali, S.UV, {}, {}, false);
        }
        return true;
    }
}

// GolaFinaleZero::Ritorno, subito dopo FinishSpawning.
bool GolaMiraArco(AGolaFoe* Mira)
{
    using namespace GolaArcoGesso;
    if (!Duellante(Mira)) return false;
    USkeletalMeshComponent* Corpo = Mira->GetMesh();
    const USkeletalMesh* Modello = IsValid(Corpo) ? Corpo->GetSkeletalMeshAsset() : nullptr;
    if (!IsValid(Modello) || Modello->GetFName() != FName(TEXT("SK_Cittadino_4")) ||
        !Modello->GetSkeleton() || !Corpo->IsRegistered()) return false;

    if (UProceduralMeshComponent* Presente = Trova(Mira)) return InMano(Presente, Corpo);

    FTransform Locale;
    if (!Presa(Modello, Locale))
    {
        UE_LOG(LogTemp, Warning, TEXT("[MIRA_ARCO] Presa sinistra assente o fuori scala"));
        return false;
    }
    UMaterialInterface* Base = LoadObject<UMaterialInterface>(nullptr, TEXT("/Game/LaGola/M_Gola.M_Gola"));
    if (!Base) return false;
    UProceduralMeshComponent* Arco = NewObject<UProceduralMeshComponent>(Mira);
    Arco->ComponentTags.Add(Segno);
    Arco->SetCanEverAffectNavigation(false);
    Arco->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Arco->SetCollisionResponseToAllChannels(ECR_Ignore);
    Arco->SetGenerateOverlapEvents(false);
    Arco->SetReceivesDecals(false);
    Arco->SetupAttachment(Corpo, Mano);
    Arco->SetRelativeTransform(Locale);
    if (!Costruisci(Arco, Base))
    {
        Arco->DestroyComponent();
        return false;
    }
    Arco->RegisterComponent();
    if (!InMano(Arco, Corpo))
    {
        Arco->DestroyComponent();
        return false;
    }

    // Cittadino_4 nella copia UE misura 1.674 unita'. Correggere una sola volta
    // il componente visivo di questa Mira, senza spostare attore o capsula.
    const double Altezza = Modello->GetBounds().BoxExtent.Z * 2.;
    const double Attuale = Altezza * Corpo->GetRelativeScale3D().Z;
    if (Altezza >= 1. && Altezza <= 2.5 && Attuale >= 1. && Attuale <= 2.5)
        Corpo->SetRelativeScale3D(Corpo->GetRelativeScale3D() * 100.);
    UE_LOG(LogTemp, Display, TEXT("[MIRA_ARCO] hand_l presa=%s corpo=%.2f scala=%.3f arco=%.1f cm"),
        *Locale.GetTranslation().ToString(), Altezza, Corpo->GetRelativeScale3D().Z,
        110. * Arco->GetComponentScale().Z);
    return true;
}

// Per il PM: nel ramo di attacco di UpdateAnim, prima di GfClipAttacco.
// L'indice corrente e' privato di AGolaFoe. Non dedurre il tiro dalla durata
// o da Attack2, che nel duello viene usata anche per il colpo ravvicinato.
bool GolaMiraTiro(AGolaFoe* Mira, int32 IndiceAttacco)
{
    if (!GolaArcoGesso::Duellante(Mira) || !Mira->Def.Attacks.IsValidIndex(IndiceAttacco) ||
        Mira->Def.Attacks[IndiceAttacco].Kind != EGolaAtk::Proiettile) return false;
    const float Attesa = Mira->GetWindup();
    if (Attesa <= 0.f) return false;
    if (Mira->CurAnim == TEXT("Shoot_Bow") && Mira->AnimLock > 0.f) return true;
    if (!GolaArcoGesso::InMano(GolaArcoGesso::Trova(Mira), Mira->GetMesh())) return false;

    // PlayAnim di GolaFoe controlla scheletro, durata e compressione editor.
    // Shoot_Bow dura 1 s. In humanoid.py il rilascio va da 0.62 a 0.72.
    Mira->PlayAnim(TEXT("Shoot_Bow"), false, Attesa + .25f);
    if (Mira->CurAnim != TEXT("Shoot_Bow") || Mira->AnimLock <= 0.f) return false;
    Mira->GetMesh()->SetPlayRate(FMath::Clamp(.67f / Attesa, .35f, 2.5f));
    return true;
}
