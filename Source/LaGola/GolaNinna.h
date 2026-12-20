#pragma once

#include "CoreMinimal.h"

class AGolaGameMode;
class AGolaCharacter;

namespace GolaNinna
{
    void Lettura(AGolaGameMode*, const TCHAR*, const FString&, const FString&);
}

// Diario: indici 0..18, poi 19 per il foglio strappato (da mostrare fra 17 e 18).
int32 GolaPagineTotali();
FString GolaPagina(int32 I);
// Ninna nanna: indici 1..7. Per indici non validi entrambe le letture restituiscono testo vuoto.
FString GolaVerso(int32 I);
bool GolaSetteVersi(const AGolaGameMode* GM);

// Chiamare dopo la costruzione di Soglia, della locanda e del piano, e dopo la morte di Bakunawa.
// Sostituisce il sorteggio precedente. Salvare GM->Flags dopo la prima inizializzazione.
void GolaIndiziPiano(AGolaGameMode* GM);
// In Interact, subito dopo K = Best->Kind: se Usa restituisce true, terminare.
// Altrimenti chiamare Dialogo e proseguire con l'interazione ordinaria.
bool GolaIndizioUsa(AGolaGameMode* GM, const FString& K, AGolaCharacter* P);
void GolaIndizioDialogo(AGolaGameMode* GM, const FString& K, AGolaCharacter* P);

#if !UE_BUILD_SHIPPING
int32 GolaPianoPrimaPagina(AGolaGameMode* GM);
#endif
