#pragma once
#include "CoreMinimal.h"

class USkeletalMeshComponent;
struct FGolaAppearance;

// Le scelte di abiti e ornamenti usano gli indici dell'atelier, non quelli dei vecchi salvataggi.
namespace GolaAtelier
{
    bool Attivo(const FGolaAppearance& A);
    void Profilo(FGolaAppearance& A, int32 IndiceProfilo);
    int32 Indice(const FGolaAppearance& A, const FString& Campo);
    FLinearColor Tinta(const FGolaAppearance& A, const FString& Campo);
    TMap<FName, float> Pesi(const FGolaAppearance& A);
    float PesoMorph(FName Nome, const TMap<FName, float>& Valori);
    int32 Applica(USkeletalMeshComponent* Parte, const TMap<FName, float>& Valori);

    struct FCampo
    {
        FString Nome;
        FString Etichetta;
        TArray<FString> Opzioni;
    };
    const TArray<FCampo>& Scheda(int32 Pagina);
    float Valore(const FGolaAppearance& A, const FString& Campo);
    void Imposta(FGolaAppearance& A, const FString& Campo, float V);
    void Inizia(FGolaAppearance& A, bool bSpecchio);
    void CambiaSpecie(FGolaAppearance& A, int32 Direzione);
    void Casuale(FGolaAppearance& A);
}
