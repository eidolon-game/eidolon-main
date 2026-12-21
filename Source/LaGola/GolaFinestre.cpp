// Soglia. Case e botteghe di Cenere hanno dieci aperture per piano.
// I due gruppi degli infissi seguono la stessa quota e rotazione dei muri.
#include "GolaGameMode.h"
#include "GolaEsterniCenere.h"
#include "Components/HierarchicalInstancedStaticMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Materials/Material.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"

extern UStaticMesh* GolaNuovoModello(const TCHAR*, const TCHAR*);

namespace GolaFinestre
{
    struct FLotto
    {
        TWeakObjectPtr<AActor> Case;
        TWeakObjectPtr<UMaterialInstanceDynamic> Miele;
        TArray<FTransform> Vetri, Imposte;
        int32 Edifici = 0;
        float Ultimo = -1.f;
    };
    static FLotto Lotto;

    static int32 Livelli(const TCHAR* Nome)
    {
        if (!Nome || FCString::Strncmp(Nome,TEXT("Casa_"),5) != 0 || FCString::Strlen(Nome) < 15) return 0;
        if (!FCString::Strstr(Nome,TEXT("_lotto_"))) return 0;
        const int32 Indice = FCString::Atoi(Nome+5);
        return Indice >= 1 && Indice <= 12 ? 1+(Indice-1)/4 : 0;
    }

    static void Facciate(FLotto& Dati, const FEsternoCenere& Ed, const FVector& Centro,
                         double Yaw, const FVector& Scala, int32 Piani)
    {
        const FTransform Casa(FRotator(0., Yaw, 0.), Centro, Scala);
        // Il seme decorativo non consuma il generatore delle stanze o dei nemici.
        const uint32 Zona = static_cast<uint32>(FMath::RoundToInt(Centro.X))*1597334677u ^
                            static_cast<uint32>(FMath::RoundToInt(Centro.Y))*3812015801u;
        int32 Ordine = 0;
        auto Apertura = [&](const FVector& Punto, double Verso, double Larghezza, double Altezza, double Cardine)
        {
            // La Gilda e le botteghe hanno scale diverse lungo strada e in profondita.
            // Su un fianco la larghezza della finestra segue l'asse Y del fabbricato.
            const bool bFianco = FMath::Abs(Verso) == 90.;
            const double L = bFianco ? Scala.Y : Scala.X;
            const double P = bFianco ? Scala.X : Scala.Y;
            const FTransform Luogo(FRotator(0.,Yaw+Verso,0.),Casa.TransformPosition(Punto),FVector(L,P,Scala.Z));
            const FTransform Infisso(FQuat::Identity,FVector::ZeroVector,FVector(Larghezza/71.,1.,Altezza/112.));
            Dati.Vetri.Add(Infisso*Luogo);
            const uint32 Id = Zona + static_cast<uint32>(++Ordine)*2654435761u;
            if (Cardine <= 0. || (Id%7u)<2u) return;
            for (const int32 Lato : {-1,1})
            {
                if ((Id%7u)==2u && Lato==-1) continue;
                const double Angolo = 3. + static_cast<double>((Id >> (Lato>0 ? 8 : 13)) % 15u);
                const double Alfa = FMath::DegreesToRadians(Angolo);
                const FVector Polo(Lato*(Cardine+11.75*FMath::Cos(Alfa)), -.55-11.75*FMath::Sin(Alfa), 0.);
                // Il bordo dell'anta rimane sul cardine anche se la pianta viene stirata.
                const double X = FMath::Cos(Alfa)*L;
                const double Y = FMath::Sin(Alfa)*P;
                const double Rotazione = L == P ? Angolo : FMath::RadiansToDegrees(FMath::Atan2(Y,X));
                const double Estensione = L == P ? L : FMath::Sqrt(X*X+Y*Y);
                Dati.Imposte.Emplace(FRotator(0.,Yaw+Verso-Lato*Rotazione,0.),
                                     Luogo.TransformPosition(Polo), FVector(Estensione,P,Scala.Z));
            }
        };
        for (int32 Piano = 0; Piano < Piani; ++Piano)
        {
            const double Z = Piano*295.;
            for (const int32 S : {-1,1})
            {
                for (const int32 L : {-1,1})
                {
                    Apertura({L*Ed.Larg*.292, S*(Ed.Prof*.5+21.), Z+167.}, S<0 ? 0. : 180., 71.,112.,53.);
                    Apertura({S*(Ed.Larg*.5+21.4), L*Ed.Prof*.36, Z+160.}, S*90.,65.,110.,48.);
                }
                Apertura({S*(Ed.Larg*.5+10.4), 0., Z+167.}, S*90.,115.,135.,0.);
            }
        }
        ++Dati.Edifici;
    }

    static int32 LivelliPiazza(const FString& Nome)
    {
        if (Nome.StartsWith(TEXT("Casa_"))) return Livelli(*Nome);
        if (Nome == TEXT("S06_S06_Tempio_della_Fiamma_Vigile")) return 4;
        if (Nome == TEXT("Stalla_Stalla_Stalla") || Nome == TEXT("S11_S11_Sela_e_Tam")) return 1;
        if (Nome == TEXT("Banca_Banca") || Nome == TEXT("Biblioteca_Biblioteca") ||
            Nome == TEXT("Municipio_Municipio") || Nome == TEXT("S05_S05_Gilda") ||
            Nome == TEXT("S07_Casa_del_Portatore") || Nome == TEXT("S10_S10_Gradino") ||
            Nome == TEXT("S13_Casa_del_Peccato") || Nome == TEXT("Teatro_Teatro") ||
            Nome == TEXT("Tribunale_Tribunale")) return 3;
        return 2;
    }

    static void Piazza(FLotto& Dati, UWorld* Mondo)
    {
        const auto* GM = Mondo ? Mondo->GetAuthGameMode<AGolaGameMode>() : nullptr;
        if (!GM) return;
        const int32 Inizio = Dati.Vetri.Num();
        const int32 CasePrima = Dati.Edifici;
        int32 Fucina = 0, Locanda = 0;
        TSet<const AActor*> Visti;
        static const FName TagEsterno(TEXT("GolaEsternoCenere"));
        for (AActor* A : GM->FloorActors)
        {
            if (!IsValid(A) || !A->ActorHasTag(TagEsterno) || Visti.Contains(A)) continue;
            Visti.Add(A);
            const auto* Esterno = Cast<AStaticMeshActor>(A);
            const auto* Componente = Esterno ? Esterno->GetStaticMeshComponent() : nullptr;
            const UStaticMesh* Mesh = Componente ? Componente->GetStaticMesh() : nullptr;
            if (!Mesh) continue;
            FString Nome = Mesh->GetName();
            if (!Nome.RemoveFromStart(TEXT("SM_"))) continue;
            const FBox Limiti = Mesh->GetBoundingBox();
            if (!Limiti.IsValid || Limiti.GetSize().Z <= 405.) continue;

            for (const FEsternoCenere& Ed : GolaEsterniCenere)
            {
                if (Nome != Ed.Nome) continue;
                // Inverti lo spostamento del pivot usato da House, fondazione inclusa.
                const FTransform& Posa = Componente->GetComponentTransform();
                const FVector Centro = Posa.TransformPosition(FVector(Ed.CentroX,Ed.CentroY,Limiti.Min.Z+405.));
                FVector Scala = Posa.GetScale3D();
                if (Scala.GetMin() <= 0.) break;
                if (FMath::Abs(Ed.Yaw) == 90.f) Swap(Scala.X,Scala.Y);
                const int32 Piani = LivelliPiazza(Nome);
                if (Piani <= 0) break;
                const int32 Prima = Dati.Vetri.Num();
                Facciate(Dati, Ed, Centro, Posa.Rotator().Yaw-Ed.Yaw, Scala, Piani);
                if (Nome == TEXT("S08_S08_Brannock")) Fucina += Dati.Vetri.Num()-Prima;
                if (Nome == TEXT("S10_S10_Gradino")) Locanda += Dati.Vetri.Num()-Prima;
                break; // Due ruoli di scuola condividono la geometria.
            }
        }
        UE_LOG(LogTemp, Display, TEXT("[INFISSI_PIAZZA] edifici=%d vetri=%d fucina=%d locanda=%d"),
               Dati.Edifici-CasePrima, Dati.Vetri.Num()-Inizio, Fucina, Locanda);
    }

    static void Gruppo(AActor* Host, UStaticMesh* Mesh, UMaterialInterface* Materiale,
                        const TArray<FTransform>& Pose, int32 Seme)
    {
        if (Pose.IsEmpty()) return;
        auto* Pezzi = NewObject<UHierarchicalInstancedStaticMeshComponent>(Host);
        Pezzi->SetupAttachment(Host->GetRootComponent());
        Pezzi->SetCanEverAffectNavigation(false);
        Pezzi->SetCollisionEnabled(ECollisionEnabled::NoCollision);
        Pezzi->SetGenerateOverlapEvents(false);
        Pezzi->SetCastShadow(false);
        Pezzi->SetReceivesDecals(false);
        Pezzi->bAffectDistanceFieldLighting = false;
        Pezzi->InstancingRandomSeed = Seme;
        Pezzi->SetStaticMesh(Mesh);
        Pezzi->SetMaterial(0, Materiale);
        Pezzi->SetCullDistances(0, 30000);
        Pezzi->RegisterComponent();
        Pezzi->AddInstances(Pose, false, true, false);
    }
}

void GolaFinestreVespro(UWorld* Mondo)
{
    auto& Dati = GolaFinestre::Lotto;
    if (!Mondo || !Dati.Miele.IsValid() || !Dati.Case.IsValid() || Dati.Case->GetWorld() != Mondo) return;
    const auto* GM = Mondo->GetAuthGameMode<AGolaGameMode>();
    if (!GM) return;
    const float Ora = GM->World.Hour;
    const float Sera = 1.f-FMath::SmoothStep(5.f,8.f,Ora)+FMath::SmoothStep(17.f,20.5f,Ora);
    if (FMath::Abs(Sera-Dati.Ultimo) < .004f) return;
    Dati.Miele->SetScalarParameterValue(TEXT("Vespro"), Sera);
    Dati.Ultimo = Sera;
}

void GolaFinestreRaccogli(AActor* Host, const FEsternoCenere& Ed, const FVector& Centro, float Yaw, float Scala)
{
    static const bool bSpente = FParse::Param(FCommandLine::Get(),TEXT("noinfissi"));
    if (!Host || bSpente || Scala <= 0.f) return;
    const int32 Piani = GolaFinestre::Livelli(Ed.Nome);
    if (!Piani) return;
    auto& Dati = GolaFinestre::Lotto;
    if (Dati.Case.Get() != Host)
    {
        Dati = GolaFinestre::FLotto();
        Dati.Case = Host;
    }
    GolaFinestre::Facciate(Dati, Ed, Centro, Yaw, FVector(Scala), Piani);
}

void GolaFinestrePosa(AActor* Host)
{
    auto& Dati = GolaFinestre::Lotto;
    if (!Host || Dati.Case.Get() != Host || Dati.Vetri.IsEmpty() || Dati.Miele.IsValid()) return;
    const TCHAR* Package = TEXT("/Game/LaGola/Materiali/M_GolaVetromiele");
    UMaterialInterface* Mat = FPackageName::DoesPackageExist(Package) ? LoadObject<UMaterialInterface>(
        nullptr,TEXT("/Game/LaGola/Materiali/M_GolaVetromiele.M_GolaVetromiele"),nullptr,LOAD_NoWarn | LOAD_Quiet) : nullptr;
    UStaticMesh* Finestra = GolaNuovoModello(TEXT("Oggetti"),TEXT("VetroMiele"));
    UStaticMesh* Imposta = GolaNuovoModello(TEXT("Oggetti"),TEXT("ImpostaCenere"));
    if (!Mat || !Mat->GetMaterial() || !Mat->GetMaterial()->GetUsageByFlag(MATUSAGE_InstancedStaticMeshes) ||
        !Finestra || !Imposta || Finestra->GetStaticMaterials().Num()!=1 || Imposta->GetStaticMaterials().Num()!=1 ||
        !FMath::IsNearlyEqual(Finestra->GetBoundingBox().GetSize().Z,140.8,1.) ||
        !FMath::IsNearlyEqual(Imposta->GetBoundingBox().GetSize().Z,122.,1.))
    {
        UE_LOG(LogTemp, Warning,TEXT("[INFISSI] Case originarie, verificare materiale, geometrie e scale"));
        return;
    }
    UMaterialInstanceDynamic* Miele = UMaterialInstanceDynamic::Create(Mat, Host);
    if (!Miele) return;
    GolaFinestre::Piazza(Dati, Host->GetWorld());
    Dati.Miele = Miele;
    GolaFinestreVespro(Host->GetWorld());
    GolaFinestre::Gruppo(Host, Finestra, Miele, Dati.Vetri, 50141);
    GolaFinestre::Gruppo(Host, Imposta, Miele, Dati.Imposte, 86927);
    UE_LOG(LogTemp, Display, TEXT("[INFISSI] case=%d vetri=%d ante=%d sera=%.3f"),
           Dati.Edifici,Dati.Vetri.Num(),Dati.Imposte.Num(),Dati.Ultimo);
    Dati.Vetri.Empty();
    Dati.Imposte.Empty();
}
