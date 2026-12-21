#include "GolaTraccia.h"

#include "HAL/FileManager.h"
#include "HAL/PlatformTime.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Guid.h"
#include "Misc/Parse.h"
#include "Misc/Paths.h"

namespace GolaTracciaInterna
{
    struct FSessione
    {
        FString Id;
        FString File;
        double Inizio = 0.0;
        int64 UltimoMs = 0;
        int64 ByteScritti = 0;
        int32 Sequenza = 0;
        int32 Aiuti = 0;
        int32 PassiPiano = 0;
        bool bPrimaChiusa = false;
        bool bAttiva = false;
    };

    static FSessione Stato;

    // Una prova esplicita prevale sul giocatore automatico. La ripresa
    // dipende sempre dall'esito del caricamento, mai dal nome dello slot.
    static const TCHAR* Avvio(bool bRipresa)
    {
        if (bRipresa) return TEXT("inizio ripresa");
        const TCHAR* Riga = FCommandLine::Get();
        static const TCHAR* const Prove[] = {
            TEXT("collaudo"), TEXT("foto"), TEXT("camminata"), TEXT("annotastrati"),
            TEXT("girodecine"), TEXT("arena"), TEXT("provaripresa"), TEXT("rileggipartita"),
            TEXT("provastoria"), TEXT("provaatelier"), TEXT("fotogiro"), TEXT("nomostri"),
            TEXT("triangoli"), TEXT("salta"), TEXT("atelier"), TEXT("prova"),
            TEXT("fotoprese"), TEXT("scaldaddc"), TEXT("provadiscesa")
        };
        for (const TCHAR* Opzione : Prove)
        {
            if (FParse::Param(Riga, Opzione)) return TEXT("inizio prova");
        }
        int32 Ignorato = 0;
        if (FParse::Value(Riga, TEXT("arena="), Ignorato) ||
            FParse::Value(Riga, TEXT("provaripresa="), Ignorato) ||
            FParse::Value(Riga, TEXT("girostrati="), Ignorato) ||
            FParse::Value(Riga, TEXT("provastoria="), Ignorato))
        {
            return TEXT("inizio prova");
        }
        if (FParse::Param(Riga, TEXT("partita")) || FParse::Param(Riga, TEXT("guidata")))
        {
            return TEXT("inizio guidata");
        }
        return TEXT("inizio nuova_partita");
    }

    static bool Ammesso(const FString& Testo)
    {
        // Esclude anche NUL incorporati, tab, separatori di riga e testo libero.
        if (Testo.IsEmpty() || Testo.Len() > 32) return false;
        for (int32 Indice = 0; Indice < Testo.Len(); ++Indice)
        {
            const TCHAR C = Testo[Indice];
            if (!(C >= 'a' && C <= 'z') && !(C >= '0' && C <= '9') &&
                C != '_' && C != ' ' && C != '/') return false;
        }
        static const TCHAR* const Fissi[] = {
            TEXT("ninna_nyx"), TEXT("ninna_erebo"), TEXT("finale_fondo 101"),
            TEXT("abel_prima_fase"), TEXT("abel_seconda_fase"), TEXT("offerta_accettata"),
            TEXT("soglia_servi_superata"), TEXT("gigante_qte 7/7"), TEXT("finale_gigante"),
            TEXT("vene 3/3"), TEXT("brucia"), TEXT("bevi"), TEXT("abel_riemerso"),
            TEXT("abel_sconfitto"), TEXT("fine finale_fatto")
        };
        for (const TCHAR* Voce : Fissi)
        {
            if (Testo.Equals(Voce, ESearchCase::CaseSensitive)) return true;
        }

        FString Tipo;
        FString Numero;
        if (!Testo.Split(TEXT(" "), &Tipo, &Numero) || Numero.IsEmpty() ||
            Numero.Len() > 3 || Numero[0] == '0') return false;
        int32 Piano = 0;
        for (int32 Indice = 0; Indice < Numero.Len(); ++Indice)
        {
            const TCHAR Cifra = Numero[Indice];
            if (Cifra < '0' || Cifra > '9') return false;
            Piano = Piano * 10 + (Cifra - '0');
        }
        if (Piano < 1 || Piano > 100) return false;
        if (Tipo == TEXT("ingresso") || Tipo == TEXT("chiave") || Tipo == TEXT("uscita_giocata"))
            return true;
        if (Tipo == TEXT("tana_aperta") || Tipo == TEXT("padroni_sconfitti"))
            return Piano % 10 == 0;
        if (Tipo == TEXT("avamposto") || Tipo == TEXT("discesa_avamposto"))
            return Piano % 20 == 0 && Piano < 100;
        return false;
    }

    static void Interrompi()
    {
        Stato.bAttiva = false;
        UE_LOG(LogTemp, Warning, TEXT("[TRACCIA_GOLA] Traccia interrotta. Sessione incompleta."));
    }

    static void Scrivi(const FString& Testo)
    {
        if (!Stato.bAttiva) return;
        if (Stato.Sequenza >= 999999999)
        {
            Interrompi();
            return;
        }
        const bool bPrima = Stato.Sequenza == 0;
        const int64 Tempo = bPrima ? 0 : FMath::Max(Stato.UltimoMs,
            static_cast<int64>((FPlatformTime::Seconds() - Stato.Inizio) * 1000.0));
        const FString Record = FString::Printf(
            TEXT("id=%s seq=%d ms=%lld aiuti=%d evento=%s\n"),
            *Stato.Id, Stato.Sequenza + 1, static_cast<long long>(Tempo), Stato.Aiuti, *Testo);

        // Una riga ASCII per volta. Nessuna riscrittura di sessioni precedenti.
        IFileManager& Gestore = IFileManager::Get();
        const uint32 Opzioni = bPrima ? FILEWRITE_NoReplaceExisting : FILEWRITE_Append;
        const int64 Attesi = Stato.ByteScritti + Record.Len();
        if ((!bPrima && Gestore.FileSize(*Stato.File) != Stato.ByteScritti) ||
            !FFileHelper::SaveStringToFile(Record, *Stato.File,
                FFileHelper::EEncodingOptions::ForceUTF8WithoutBOM, &Gestore, Opzioni) ||
            Gestore.FileSize(*Stato.File) != Attesi)
        {
            Interrompi();
            return;
        }
        Stato.ByteScritti = Attesi;
        Stato.UltimoMs = Tempo;
        ++Stato.Sequenza;
        if (Testo == TEXT("fine finale_fatto")) Stato.bAttiva = false;
    }
}

#if !UE_BUILD_SHIPPING
// La prova lunga deve leggere i fatti già registrati, senza crearne di nuovi.
int32 GolaPassiDiscesaEstesa()
{
    const auto& S = GolaTracciaInterna::Stato;
    return S.bAttiva && S.Aiuti == 1 && S.bPrimaChiusa == (S.PassiPiano == 3)
        ? S.PassiPiano : INDEX_NONE;
}

class AGolaCharacter;
extern void GolaProvaDiscesaTick(AGolaCharacter*, float, const FString&, int32);
void GolaTracciaDiscesa(AGolaCharacter* P, float Dt)
{
    check(IsInGameThread());
    const auto& Sessione = GolaTracciaInterna::Stato;
    if (Sessione.bAttiva) GolaProvaDiscesaTick(P, Dt, Sessione.Id, Sessione.Aiuti);
    else GolaProvaDiscesaTick(P, Dt, FString(), -1);
}
#endif

void GolaTracciaInizio(bool bRipresa)
{
    check(IsInGameThread());
    using namespace GolaTracciaInterna;
    Stato = FSessione{};
    const FString Cartella = FPaths::ProjectSavedDir() / TEXT("Tracce");
    if (!IFileManager::Get().DirectoryExists(*Cartella) &&
        !IFileManager::Get().MakeDirectory(*Cartella, true))
    {
        Interrompi();
        return;
    }
    Stato.Id = FGuid::NewGuid().ToString(EGuidFormats::Digits);
    Stato.File = Cartella / (Stato.Id + TEXT(".txt"));
    Stato.Inizio = FPlatformTime::Seconds();
    Stato.bAttiva = true;
    if (FParse::Param(FCommandLine::Get(), TEXT("partitadio"))) GolaTracciaAiuto();
    Stato.bPrimaChiusa = bRipresa;
    Scrivi(Avvio(bRipresa));
}

void GolaTracciaAiuto()
{
    check(IsInGameThread());
    using namespace GolaTracciaInterna;
    if (!Stato.bAttiva) return;
    if (Stato.Aiuti == MAX_int32)
    {
        Interrompi();
        return;
    }
    ++Stato.Aiuti;
}

void GolaTraccia(const FString& Evento)
{
    check(IsInGameThread());
    using namespace GolaTracciaInterna;
    if (!Stato.bAttiva) return;
    if (!Ammesso(Evento))
    {
        Interrompi();
        return;
    }
    Scrivi(Evento);
    if (Evento == TEXT("chiave 1")) GolaPassoPiano(1, 1, TEXT("chiave"));
}

void GolaPassoInterrotto()
{
    GolaTracciaInterna::Stato.bPrimaChiusa = true;
}

void GolaPassoPiano(int32 Da, int32 A, const TCHAR* Via)
{
    check(IsInGameThread());
    auto& S = GolaTracciaInterna::Stato;
    if (!S.bAttiva || S.bPrimaChiusa) return;
    const bool bInizio = S.PassiPiano == 0 && Da == 0 && A == 1;
    const bool bChiave = S.PassiPiano == 1 && Da == 1 && A == 1;
    const bool bFine = Da == 1 && ((A == 0 && S.PassiPiano > 0) || (A == 2 && S.PassiPiano == 2));
    if (!bInizio && !bChiave && !bFine) { S.bPrimaChiusa = true; return; }
    ++S.PassiPiano;
    UE_LOG(LogTemp, Display, TEXT("[PASSO_PIANO] id=%s seq=%d aiuti=%d da=%d a=%d via=%s"),
        *S.Id, S.PassiPiano, S.Aiuti, Da, A, Via);
    S.bPrimaChiusa = bFine;
}
