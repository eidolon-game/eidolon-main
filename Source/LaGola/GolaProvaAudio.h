#pragma once

// Solo prove esplicite avviate da Tools/prova_audio_unione.ps1, su una mappa vuota.
#if !UE_BUILD_SHIPPING
#include "AudioDevice.h"
#include "HAL/IConsoleManager.h"
#include "UObject/Package.h"
#include "ISubmixBufferListener.h"
#include "Containers/Ticker.h"
#include "Engine/World.h"
#include "GameFramework/GameModeBase.h"
#include "Misc/ScopeLock.h"

namespace GolaProvaAudio
{
    struct FMisura
    {
        double Secondi = 0.0;
        double Energia = 0.0;
        float Picco = 0.f;
        int64 Campioni = 0;
        int64 Attivi = 0;
        int32 Hz = 0;
        int32 Canali = 0;
        bool Errore = false;

        double Rms() const { return Campioni ? FMath::Sqrt(Energia / double(Campioni)) : 0.0; }
    };

    // Il master riceve il PCM prima di -muteaudio. Conserviamo solo gli aggregati.
    class FMisuratore final : public ISubmixBufferListener
    {
        FCriticalSection Blocco;
        FMisura Dati;

    public:
        virtual bool IsRenderingAudio() const override { return true; }
        virtual const FString& GetListenerName() const override
        {
            static const FString Nome(TEXT("GolaProvaAudio"));
            return Nome;
        }

        virtual void OnNewSubmixBuffer(const USoundSubmix*, float* PCM, int32 N, int32 Canali,
                                       int32 Hz, double) override
        {
            FScopeLock Lock(&Blocco);
            if (!PCM || N <= 0 || Hz <= 0 || Canali <= 0 || N % Canali != 0 ||
                (Dati.Campioni && (Hz != Dati.Hz || Canali != Dati.Canali)))
            {
                Dati.Errore = true;
                return;
            }
            Dati.Hz = Hz;
            Dati.Canali = Canali;
            Dati.Secondi += double(N / Canali) / Hz;
            Dati.Campioni += N;
            for (int32 I = 0; I < N; ++I)
            {
                const float Amp = FMath::Abs(PCM[I]);
                if (!FMath::IsFinite(Amp)) { Dati.Errore = true; return; }
                Dati.Picco = FMath::Max(Dati.Picco, Amp);
                Dati.Energia += double(Amp) * Amp;
                if (Amp > 0.0001f) ++Dati.Attivi;
            }
        }

        FMisura Leggi(bool Azzera = false)
        {
            FScopeLock Lock(&Blocco);
            const FMisura Copia = Dati;
            if (Azzera) Dati = FMisura{};
            return Copia;
        }
    };

    struct FEsempio { const TCHAR* Tipo; const TCHAR* Percorso; };
    static constexpr FEsempio Esempi[] = {
        { TEXT("FX"), TEXT("/Game/LaGola/Audio/S_Cassa") },
        { TEXT("VOCE"), TEXT("/Game/LaGola/Audio/Voci/V_00360bf1_F") },
        { TEXT("MUSICA"), TEXT("/Game/LaGola/Musica/M_Soglia_Calma") }
    };

    struct FSessione
    {
        TWeakObjectPtr<UWorld> Mondo;
        FAudioDeviceHandle Dispositivo;
        TSharedRef<FMisuratore, ESPMode::ThreadSafe> Master = MakeShared<FMisuratore, ESPMode::ThreadSafe>();
        TWeakObjectPtr<UAudioComponent> Canale;
        int32 Indice = 0;
        bool InAscolto = false;
        double Scadenza = 0.0;

        explicit FSessione(UWorld* InMondo) : Mondo(InMondo), Dispositivo(InMondo->GetAudioDevice()) {}

        bool Fine(const TCHAR* Errore)
        {
            if (Canale.IsValid()) Canale->Stop();
            if (Dispositivo)
                Dispositivo->UnregisterSubmixBufferListener(Master, Dispositivo->GetMainSubmixObject());
            if (Errore)
            {
                UE_LOG(LogTemp, Error, TEXT("[GOLA_AUDIO] FAIL indice=%d motivo=%s"), Indice, Errore);
            }
            else
            {
                UE_LOG(LogTemp, Display, TEXT("[GOLA_AUDIO] PASS esempi=3 silenzi=4"));
            }
            FPlatformMisc::RequestExit(false);
            return false;
        }

        bool Tick()
        {
            if (!Mondo.IsValid() || !Dispositivo ||
                Dispositivo->GetRenderMode() != Audio::EDeviceRenderMode::NonRealtime ||
                Mondo->GetAudioDeviceRaw() != Dispositivo.GetAudioDevice())
                return Fine(TEXT("dispositivo cambiato"));
            if (FPlatformTime::Seconds() > Scadenza) return Fine(TEXT("timeout master"));
            const FMisura D = Master->Leggi();
            if (D.Errore) return Fine(TEXT("PCM non valido"));
            if (!InAscolto)
            {
                // Dopo Stop attendiamo anche la coda del mixer. Verifica finale a sorgenti spente.
                if (D.Secondi < 0.35) return true;
                Master->Leggi(true);
                if (D.Picco > 0.00001f) return true;
                UE_LOG(LogTemp, Display, TEXT("[GOLA_AUDIO] SILENZIO indice=%d secondi=%.3f picco=%.8f"),
                       Indice, D.Secondi, D.Picco);
                if (Indice == int32(UE_ARRAY_COUNT(Esempi))) return Fine(nullptr);
                const FEsempio& Caso = Esempi[Indice];
                USoundBase* Suono = GolaSoundPath(Caso.Percorso);
                if (!Suono || Suono->GetOutermost()->GetName() != Caso.Percorso)
                    return Fine(TEXT("risorsa mancante o diversa"));
                Canale = UGameplayStatics::SpawnSound2D(Mondo.Get(), Suono, 0.6f);
                if (!Canale.IsValid() || !Canale->IsPlaying()) return Fine(TEXT("riproduzione non avviata"));
                InAscolto = true;
                Scadenza = FPlatformTime::Seconds() + 18.0;
                return true;
            }

            // Campioni sopra -80 dBFS per almeno 10 ms equivalenti e RMS sopra -100 dBFS.
            if (D.Secondi < 1.0) return true;
            const bool Segnale = D.Attivi >= int64(D.Canali) * D.Hz / 100 && D.Rms() > 0.00001;
            if (!Segnale && D.Secondi < 8.0) return true;
            const FEsempio& Caso = Esempi[Indice];
            UE_LOG(LogTemp, Display, TEXT("[GOLA_AUDIO] PCM tipo=%s asset=%s hz=%d canali=%d secondi=%.3f campioni=%lld attivi=%lld rms=%.8f picco=%.8f"),
                   Caso.Tipo, Caso.Percorso, D.Hz, D.Canali, D.Secondi,
                   static_cast<long long>(D.Campioni), static_cast<long long>(D.Attivi), D.Rms(), D.Picco);
            if (!Segnale) return Fine(TEXT("segnale insufficiente"));
            if (Canale.IsValid()) Canale->Stop();
            Canale.Reset();
            Master->Leggi(true);
            ++Indice;
            InAscolto = false;
            Scadenza = FPlatformTime::Seconds() + 12.0;
            return true;
        }
    };

    static void Avvia(UWorld* Mondo)
    {
        const TCHAR* Args = FCommandLine::Get();
        if (!FParse::Param(Args, TEXT("GolaProvaAudio"))) return;
        static bool Avviata = false;
        if (Avviata) return;
        Avviata = true;
        FString Suffix;
        if (!FParse::Param(Args, TEXT("NonRealtimeAudio")) || !FApp::IsAudioMuted() || GolaSenzaAudio() ||
            !FParse::Value(Args, TEXT("-saveddirsuffix="), Suffix) || !Suffix.StartsWith(TEXT("AudioQA")) ||
            !FPaths::ProjectSavedDir().EndsWith(TEXT("Saved_") + Suffix + TEXT("/")) ||
            !Mondo || Mondo->WorldType != EWorldType::Game || !Mondo->AllowAudioPlayback() ||
            Mondo->GetOutermost()->GetName() != TEXT("/Engine/Maps/Entry") ||
            !Mondo->GetAuthGameMode() || Mondo->GetAuthGameMode()->GetClass() != AGameModeBase::StaticClass())
        {
            UE_LOG(LogTemp, Error, TEXT("[GOLA_AUDIO] FAIL isolamento o parametri"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        const auto Prova = MakeShared<FSessione>(Mondo);
        FAudioDeviceHandle& Device = Prova->Dispositivo;
        if (!Device || Device->GetRenderMode() != Audio::EDeviceRenderMode::NonRealtime)
        {
            UE_LOG(LogTemp, Error, TEXT("[GOLA_AUDIO] FAIL richiesto mixer NonRealtime"));
            FPlatformMisc::RequestExit(false);
            return;
        }
        UE_LOG(LogTemp, Display, TEXT("[GOLA_AUDIO] INIZIO NonRealtime muteaudio profilo=%s"), *Suffix);
        Device->RegisterSubmixBufferListener(Prova->Master, Device->GetMainSubmixObject());
        Prova->Scadenza = FPlatformTime::Seconds() + 12.0;
        FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateLambda(
            [Prova](float) { return Prova->Tick(); }), 0.05f);
    }

    static FAutoConsoleCommandWithWorld Comando(
        TEXT("gola.ProvaAudio"), TEXT("Misura il master nella sessione offline isolata."),
        FConsoleCommandWithWorldDelegate::CreateStatic(&Avvia));
}
#endif
