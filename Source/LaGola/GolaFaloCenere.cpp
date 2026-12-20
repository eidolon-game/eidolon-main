// Il braciere delle discese ha già carboni e un treppiede. Gli elementi
// aggiunti appartengono al suo attore, anche dopo la posa sul terreno.
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/Actor.h"
#include "Materials/MaterialInterface.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/CommandLine.h"
#include "Misc/PackageName.h"
#include "Misc/Parse.h"
#include "ProceduralMeshComponent.h"

namespace GolaCeri
{
    UMaterialInterface* Materiale(AActor* Host, UMaterialInterface* Base, bool& bAnimata);
}

namespace GFaloCenere
{
    struct FBraciere
    {
        TArray<FVector> Punti, Normali;
        TArray<FVector2D> Dati;
        TArray<int32> Facce;

        void Corpo(const FVector& Da, const FVector& Asse, double Altezza, double Raggio,
                   int32 Lati, double Fase, int32 Tipo)
        {
            constexpr double Quota[] = {0.,.14,.31,.52,.76,.93};
            constexpr double Pancia[] = {.32,.88,1.,.73,.42,.16};
            constexpr double Brace[] = {.58,.88,1.,.95,.74,.51};
            constexpr int32 Anelli = static_cast<int32>(UE_ARRAY_COUNT(Quota));
            const int32 Primo = Punti.Num();
            auto U = [Tipo](double T)
            {
                return Tipo==0 ? T : (Tipo==1 ? 1.2+.7*T : 2.1+.8*T);
            };
            for (int32 K=0; K<Anelli; ++K)
            {
                const double T = Quota[K];
                const FVector Centro = Da+Asse*(T*T)+FVector(0.,0.,T*Altezza);
                for (int32 I=0; I<Lati; ++I)
                {
                    const double A = (Fase+static_cast<double>(I)/Lati)*2.*UE_DOUBLE_PI+.33*T;
                    const FVector Bordo(FMath::Cos(A),FMath::Sin(A),0.);
                    const double R = Raggio*(Tipo==1 ? Brace[K] : Pancia[K])*(1.+.117*FMath::Sin(3.*A+3.*T));
                    Punti.Add(Centro+Bordo*R);
                    Normali.Add((Bordo+FVector(0.,0.,T-.31)).GetSafeNormal());
                    Dati.Emplace(U(T),Fase);
                }
            }
            const int32 Sotto = Punti.Add(Da);
            Normali.Add(-FVector::UpVector);
            Dati.Emplace(U(0.),Fase);
            const int32 Sopra = Punti.Add(Da+Asse+FVector(0.,0.,Altezza));
            Normali.Add(FVector::UpVector);
            Dati.Emplace(U(1.),Fase);
            for (int32 I=0; I<Lati; ++I)
            {
                int32 A=Primo+I, B=Primo+(I+1)%Lati;
                Facce.Append({Sotto,A,B});
                for (int32 K=1; K<Anelli; ++K)
                {
                    Facce.Append({A,A+Lati,B, B,A+Lati,B+Lati});
                    A+=Lati;
                    B+=Lati;
                }
                Facce.Append({Sopra,B,A});
            }
        }

        void Accendi(bool bVivo)
        {
            // Le basi iniziano dentro il carbone, fra 93,6 e 108,5 cm.
            static constexpr double Focolai[][4] =
            {
                {0.,0.,63.,8.4}, {-12.,-6.,39.,5.8}, {12.,0.,42.,5.4},
                {-6.,12.,31.,6.1}, {6.,-12.,46.,5.7}, {-12.,12.,27.,4.3},
                {12.,12.,38.,4.5}, {-6.,-18.,24.,3.8}, {18.,-6.,28.,4.1}
            };
            int32 Ordine = 0;
            for (const auto& F : Focolai)
            {
                const double Fase = FMath::Frac(.373+.61803399*Ordine++);
                const FVector Inizio(F[0],F[1],97.);
                const FVector Punta(-F[0]*.37+3.*FMath::Cos(Fase*6.28),-F[1]*.42,0.);
                Corpo(Inizio,Punta,F[2],F[3],8,Fase,0);
            }
            if (!bVivo) return;
            for (int32 I=0; I<16; ++I)
            {
                const double Fase = FMath::Frac(.237+.61803399*I);
                const double A = 2.*UE_DOUBLE_PI*I/16.;
                const FVector Verso(FMath::Cos(A),FMath::Sin(A),0.);
                Corpo(Verso*(20.4+3.1*FMath::Sin(5.*A))+FVector(0.,0.,95.),
                      Verso*.61,6.6+3.4*Fase,1.77+1.4*Fase,5,Fase,1);
                if (I<11)
                    Corpo(Verso*13.+FVector(0.,0.,102.),Verso*.2,1.58+1.76*Fase,.27+.19*Fase,4,Fase,2);
            }
        }
    };
}

bool GolaFaloCenere(AActor* Fuoco)
{
    if (!IsValid(Fuoco) || FParse::Param(FCommandLine::Get(),TEXT("nofalocenere"))) return false;
    auto* Cesto = Fuoco->FindComponentByClass<UStaticMeshComponent>();
    UStaticMesh* Modello = Cesto ? Cesto->GetStaticMesh() : nullptr;
    if (!IsValid(Modello) || Modello->GetFName()!=FName(TEXT("SM_Abyss001_CheckpointBrazier"))) return false;
    static const FName Marchio(TEXT("GolaFaloAcceso"));
    if (Fuoco->Tags.Contains(Marchio)) return true;
    const FBox Limiti = Modello->GetBoundingBox();
    if (!Limiti.IsValid) return false;
    const FVector Ingombro = Limiti.GetSize();
    const double Scala = Ingombro.Z/108.47665;
    if (Scala<=0. || !FMath::IsNearlyEqual(Ingombro.X/Scala,74.,8.) ||
                     !FMath::IsNearlyEqual(Ingombro.Y/Scala,77.,8.))
    {
        UE_LOG(LogTemp, Warning,TEXT("[FALO] Verificare assi e ingombro del braciere %s"),*Ingombro.ToString());
        return false;
    }
    auto CaricaFuoco = [](const TCHAR* Nome) -> UMaterialInterface*
    {
        const FString Pacchetto = FString(TEXT("/Game/LaGola/Materiali/")) + Nome;
        if (!FPackageName::DoesPackageExist(Pacchetto)) return nullptr;
        return LoadObject<UMaterialInterface>(nullptr, *(Pacchetto+TEXT(".")+Nome),
                                              nullptr,LOAD_NoWarn | LOAD_Quiet);
    };
    UMaterialInterface* Mat = CaricaFuoco(TEXT("M_GolaFaloAmbra"));
    const bool bAmbra = Mat != nullptr;
    float Vigore = 1.f;
    if (bAmbra)
    {
        float Prova = 1.f;
        if (FParse::Value(FCommandLine::Get(),TEXT("vigorefalo="),Prova) && FMath::IsFinite(Prova))
        {
            if (auto* Dinamico = UMaterialInstanceDynamic::Create(Mat, Fuoco))
            {
                Vigore = FMath::Clamp(Prova,.18f,2.f);
                Dinamico->SetScalarParameterValue(TEXT("Vigore"), Vigore);
                Mat = Dinamico;
            }
        }
    }
    else Mat = CaricaFuoco(TEXT("M_GolaFaloCenere"));
    const bool bVivo = Mat!=nullptr;
    bool bMovimento = false;
    if (!Mat) Mat = GolaCeri::Materiale(Fuoco,nullptr,bMovimento);
    if (!Mat) return false;
    auto* Fiamme = NewObject<UProceduralMeshComponent>(Fuoco,TEXT("FiammeBivacco"));
    if (!Fiamme) return false;
    Fiamme->SetupAttachment(Cesto);
    Fiamme->SetRelativeLocation(FVector(0.,0.,Limiti.Min.Z));
    Fiamme->SetRelativeScale3D(FVector(Scala));
    Fiamme->SetCanEverAffectNavigation(false);
    Fiamme->SetCollisionEnabled(ECollisionEnabled::NoCollision);
    Fiamme->SetGenerateOverlapEvents(false);
    Fiamme->SetCastShadow(false);
    Fiamme->SetReceivesDecals(false);
    Fiamme->SetRenderCustomDepth(true);
    Fiamme->SetCustomDepthStencilValue(1);
    Fiamme->SetBoundsScale(2.15f);
    Fiamme->SetCullDistance(5900.f);
    GFaloCenere::FBraciere Geometria;
    Geometria.Accendi(bVivo);
    Fiamme->SetMaterial(0,Mat);
    Fiamme->CreateMeshSection_LinearColor(0, Geometria.Punti,Geometria.Facce,Geometria.Normali,Geometria.Dati,{}, {},false);
    Fiamme->RegisterComponent();
    if (!Fiamme->IsRegistered()) { Fiamme->DestroyComponent(); return false; }
    Fuoco->Tags.Add(Marchio);
    UE_LOG(LogTemp, Display, TEXT("[FALO] modello=%s fiamme=9 braci=%d faville=%d triangoli=%d materiale=%s vigore=%.3f"),
           *Modello->GetName(),bVivo?16:0,bVivo?11:0,Geometria.Facce.Num()/3,
           bAmbra?TEXT("ambra"):(bVivo?TEXT("bivacco"):(bMovimento?TEXT("cera"):TEXT("fermo"))),Vigore);
    return true;
}
