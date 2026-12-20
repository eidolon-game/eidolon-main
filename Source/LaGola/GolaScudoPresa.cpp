// Solo SM_W_Scudo. Il componente sinistro resta sul socket hand_l anche in parata.
#include "GolaScudoCenere.h"
#include "Components/SkeletalMeshComponent.h"
#include "Math/RotationMatrix.h"
#include "ProceduralMeshComponent.h"
#include "UObject/Package.h"

namespace GolaScudoCenere
{
    namespace Presa
    {
        static const FName Marchio(TEXT("GolaManigliaScudo"));
        constexpr double Stacco = 14.; // cm dal centro presa al piano mediano. Umbo interno 8 cm.

        // Profilo di rivoluzione chiuso con due fondelli. Ordine dei triangoli UE.
        struct FManiglia
        {
            TArray<FVector> Punti, Normali;
            TArray<FVector2D> UV;
            TArray<int32> Facce;

            void Tondo(FVector Centro, FVector Asse, double Da, double A, double Raggio)
            {
                constexpr int32 Lati = 12;
                const FVector U = FVector::UpVector;
                const FVector V = FVector::CrossProduct(Asse, U);
                const int32 Inizio = Punti.Num();
                for (int32 J = 0; J <= Lati; ++J)
                {
                    const double F = double(J) / Lati;
                    const double Angolo = (J == Lati ? 0. : UE_TWO_PI * F);
                    const FVector N = U * FMath::Cos(Angolo) + V * FMath::Sin(Angolo);
                    for (int32 K = 0; K < 2; ++K)
                    {
                        Punti.Add(Centro + Asse * (K ? A : Da) + N * Raggio);
                        Normali.Add(N);
                        UV.Emplace(F, double(K));
                    }
                    const int32 B = Inizio + J * 2;
                    if (J) Facce.Append({B-2, B-1, B, B, B-1, B+1});
                }
                for (int32 K = 0; K < 2; ++K)
                {
                    const FVector N = K ? Asse : -Asse;
                    const int32 C = Punti.Add(Centro + Asse * (K ? A : Da));
                    Normali.Add(N);
                    UV.Emplace(.5, .5);
                    for (int32 J = 0; J < Lati; ++J)
                    {
                        const FVector P = Punti[Inizio + J * 2 + K];
                        const FVector D = (P - Punti[C]) / (2. * Raggio);
                        Punti.Add(P);
                        Normali.Add(N);
                        UV.Emplace(.5 + FVector::DotProduct(D,U), .5 + FVector::DotProduct(D,V));
                        const int32 I = C + 1 + J;
                        const int32 L = C + 1 + (J+1) % Lati;
                        Facce.Append({C, K ? L : I, K ? I : L});
                    }
                }
            }

            void Sezione(UProceduralMeshComponent* Pezzo, int32 Indice, UMaterialInterface* Materiale) const
            {
                Pezzo->SetMaterial(Indice, Materiale);
                Pezzo->CreateMeshSection_LinearColor(Indice, Punti, Facce, Normali, UV, {}, {}, false);
            }
        };

        static UProceduralMeshComponent* Monta(UStaticMeshComponent* Disco)
        {
            UMaterialInterface* Legno = nullptr;
            UMaterialInterface* Ferro = nullptr;
            const auto& Parti = Disco->GetStaticMesh()->GetStaticMaterials();
            for (int32 J = 0; J < Parti.Num(); ++J)
            {
                const UMaterialInterface* Orig = Parti[J].MaterialInterface;
                if (!Orig) continue;
                if (Orig->GetFName() == TEXT("M_W_legno")) Legno = Disco->GetMaterial(J);
                if (Orig->GetFName() == TEXT("M_W_ferro_scuro")) Ferro = Disco->GetMaterial(J);
            }
            if (!Legno || !Ferro) return nullptr;

            UProceduralMeshComponent* Ponte = NewObject<UProceduralMeshComponent>(Disco->GetOwner());
            Ponte->ComponentTags.Add(Marchio);
            Ponte->SetCanEverAffectNavigation(false);
            Ponte->SetCollisionEnabled(ECollisionEnabled::NoCollision);
            Ponte->SetGenerateOverlapEvents(false);
            Ponte->SetupAttachment(Disco);
            // Nel pacchetto UE il fronte e' +Y. Impugnatura in X e due staffe
            // fuori dalla calotta, con piedini affondati nella tavola di 3,5 cm.
            FManiglia Asta, Staffe;
            const FVector X = FVector::ForwardVector, Y = FVector::RightVector;
            const FVector PresaLocale = -Stacco * Y;
            Asta.Tondo(PresaLocale, X, -11., 11., 1.45);
            for (double Lato : {-1., 1.})
            {
                const FVector Attacco = X * (10.5 * Lato);
                Staffe.Tondo(Attacco, Y, -Stacco, -1.35, 1.12);
                Staffe.Tondo(Attacco, Y, -2.55, -1.45, 2.45);
                Staffe.Tondo(PresaLocale + Attacco, X, -1.4, 1.4, 1.74);
                Staffe.Tondo(PresaLocale + X * (8.2 * Lato), X, -.35, .35, 1.58);
            }
            Asta.Sezione(Ponte, 0, Legno);
            Staffe.Sezione(Ponte, 1, Ferro);
            Ponte->RegisterComponent();
            return Ponte;
        }

        static bool Allinea(UStaticMeshComponent* Disco, const USkeletalMeshComponent* Corpo)
        {
            static const FName Dita[] = {TEXT("finger2-1_L"), TEXT("finger3-1_L"),
                TEXT("finger4-1_L"), TEXT("finger5-1_L")};
            FVector Nocche[4];
            for (int32 J = 0; J < 4; ++J)
            {
                const int32 Osso = Corpo->GetBoneIndex(Dita[J]);
                if (Osso == INDEX_NONE) return false;
                Nocche[J] = Corpo->GetBoneTransform(Osso).GetLocation();
            }
            // Coordinate mondiali per gestire anche lo scheletro con radice scalata 100.
            const double Scala = Disco->GetComponentScale().Y;
            const FVector Polso = Corpo->GetSocketLocation(Disco->GetAttachSocketName());
            const FVector Centro = .5 * (Nocche[1] + Nocche[2]) - Polso;
            const FVector Larghezza = Nocche[0] - Nocche[3];
            if (Scala <= 0. || !FMath::IsWithinInclusive(Larghezza.Size() / Scala, 4., 10.)
                || !FMath::IsWithinInclusive(Centro.Size() / Scala, 5., 15.)) return false;
            const FVector Palmo = FVector::CrossProduct(Larghezza, Centro).GetSafeNormal();
            if (Palmo.IsNearlyZero()) return false;
            const FVector Impugnatura = Polso + .82 * Centro + (2.15 * Scala) * Palmo;
            // In Block il palmo si gira verso l'alto. Ruotare attorno alla presa
            // verso il fronte del personaggio senza seguire la torsione del polso.
            const AActor* Portatore = Disco->GetOwner();
            const FVector Alto = Portatore->GetActorUpVector();
            const double Alzata = FMath::Clamp(FVector::DotProduct(Palmo, Alto), 0., 1.);
            const FVector Fronte = ((Alzata - 1.) * Palmo - .45 * Portatore->GetActorRightVector()
                + (1.35 * Alzata) * Portatore->GetActorForwardVector()).GetSafeNormal();
            const FVector Asse = (1. - Alzata) * Larghezza.GetSafeNormal() + Alzata * Alto;
            if (FVector::CrossProduct(Fronte, Asse).SizeSquared() < .001) return false;
            const FQuat Verso = FRotationMatrix::MakeFromYX(Fronte, Asse).ToQuat();
            const FVector Pos = Impugnatura + (Stacco * Scala) * Fronte;
            if (Pos.ContainsNaN() || Verso.ContainsNaN()) return false;
            Disco->SetWorldLocationAndRotation(Pos, Verso);
            return true;
        }
    }

    void AggiornaPresa(UStaticMeshComponent* Disco)
    {
        if (!IsValid(Disco)) return;
        UProceduralMeshComponent* Ponte = nullptr;
        for (USceneComponent* Figlio : Disco->GetAttachChildren())
            if (IsValid(Figlio) && Figlio->ComponentHasTag(Presa::Marchio))
            {
                Ponte = Cast<UProceduralMeshComponent>(Figlio);
                break;
            }
        const UStaticMesh* Modello = Disco->GetStaticMesh();
        static const FName Scudo(TEXT("SM_W_Scudo"));
        static const FName Pacchetto(TEXT("/Game/LaGola/Weapons/SM_W_Scudo"));
        if (!Modello || Modello->GetFName() != Scudo || Modello->GetOutermost()->GetFName() != Pacchetto
            || Disco->ComponentHasTag(TEXT("GolaArmaSinistra")))
        {
            if (Ponte) Ponte->DestroyComponent();
            return;
        }

        const USkeletalMeshComponent* Corpo = Cast<USkeletalMeshComponent>(Disco->GetAttachParent());
        const bool bMostra = Disco->IsVisible() && !Disco->bHiddenInGame && Disco->GetOwner()
            && IsValid(Corpo) && Disco->GetAttachSocketName() == TEXT("hand_l")
            && Presa::Allinea(Disco, Corpo);
        if (bMostra && !Ponte) Ponte = Presa::Monta(Disco);
        if (Ponte && Ponte->IsVisible() != bMostra) Ponte->SetVisibility(bMostra);
    }
}
