// Incluso una volta da GolaGameMode.cpp. Nessuna modifica al formato UGolaSaveGame.
#include "Misc/EngineVersion.h"
#include "Misc/Guid.h"
#include "Serialization/CustomVersion.h"
#include "Serialization/MemoryReader.h"
#include "Serialization/ObjectAndNameAsStringProxyArchive.h"
#include "UObject/ObjectVersion.h"

namespace GolaRipresa
{
    constexpr int64 MaxByte = 64 * 1024 * 1024;
    constexpr const TCHAR* Personale = TEXT("LaGola_0");
    constexpr const TCHAR* Collaudo = TEXT("LaGola_collaudo");
    static bool bPersonaleProtetto = false;
    static bool bCopiaEseguita = false;
    static bool bProvaFallita = false;

    static FString ScegliSlot(const TCHAR* Riga)
    {
        // Anche un solo argomento, senza il comando principale o con valore
        // mancante, deve isolare sia Continua che il salvataggio automatico.
        static const TCHAR* const Prove[] = {
            TEXT("collaudo"), TEXT("collaudodal"), TEXT("partita"), TEXT("partitadio"),
            TEXT("partitainizio"), TEXT("partitapiani"), TEXT("partitasec"), TEXT("rileggipartita"),
            TEXT("provadiscesa"), TEXT("provaripresa"), TEXT("guidata"), TEXT("arena"), TEXT("prova"), TEXT("salta"),
            TEXT("atelier"), TEXT("provaatelier"), TEXT("provastoria"), TEXT("storiaprova"),
            TEXT("storia"), TEXT("provaprese"), TEXT("camminata"), TEXT("camminatasec"),
            TEXT("annotastrati"), TEXT("girodecine"), TEXT("girostrati"), TEXT("verificapiano"),
            TEXT("foto"), TEXT("fotocielida"), TEXT("fotocmd"), TEXT("fotoeidolon"),
            TEXT("fotofunghipiano"), TEXT("fotointerno"), TEXT("fotomostro"), TEXT("fotopiano"),
            TEXT("fotosolo"), TEXT("fotozona"), TEXT("fotozonapiano"), TEXT("fotogiro"),
            TEXT("triangoli"), TEXT("osserva"), TEXT("oss360"), TEXT("ossfoto"),
            TEXT("ossgiri"), TEXT("hitches"), TEXT("novideo"), TEXT("video"), TEXT("senzafoto"),
            TEXT("nomostri"), TEXT("scaldaddc"), TEXT("precaricask"), TEXT("diagpiazza"),
            TEXT("statdump"), TEXT("stili"), TEXT("registra"),
            TEXT("clipcombat"), TEXT("clipcombatpiano"), TEXT("clipmare"), TEXT("clipcamlato"),
            TEXT("GolaProvaAudio"), TEXT("RenderOffscreen"), TEXT("NullRHI"),
            TEXT("EidolonProvaBraci"), TEXT("EidolonProvaKael"), TEXT("EidolonSmokeLog"),
            TEXT("EidolonSmokeProfile")
        };
        const FString Comandi(Riga);
        bool bProva = false;
        for (const TCHAR* Nome : Prove)
        {
            if (FParse::Param(Riga, Nome) || Comandi.Contains(FString(Nome) + TEXT("=")))
            {
                bProva = true;
                break;
            }
        }
        const TCHAR* Cursore = Riga;
        FString Arg;
        int32 Id = 0;
        bool bIdVisto = false;
        while (*Cursore)
        {
            const TCHAR* Prima = Cursore;
            FParse::Token(Cursore, Arg, false);
            if (Cursore == Prima) return Collaudo;
            if (!Arg.StartsWith(TEXT("-")) && !Arg.StartsWith(TEXT("/"))) continue;
            int32 Inizio = 1;
            while (Inizio < Arg.Len() && Arg[Inizio] == '-') ++Inizio;
            const FString Opzione = Arg.Mid(Inizio).ToLower();
            if (Opzione.StartsWith(TEXT("foto")) || Opzione.StartsWith(TEXT("prova")) ||
                Opzione.StartsWith(TEXT("partita")) || Opzione.StartsWith(TEXT("collaudo")))
                bProva = true;
            int32 Uguale = INDEX_NONE;
            const bool bValore = Opzione.FindChar('=', Uguale);
            const FString NomeArg = bValore ? Opzione.Left(Uguale) : Opzione;
            for (const TCHAR* Nome : Prove)
                if (NomeArg.Equals(Nome, ESearchCase::IgnoreCase)) { bProva = true; break; }
            if (NomeArg != TEXT("provaripresa")) continue;
            if (bIdVisto || !bValore) return Collaudo;
            bIdVisto = true;
            for (int32 I = Uguale + 1; I < Opzione.Len(); ++I)
            {
                const int32 Cifra = Opzione[I] - '0';
                if (Cifra < 0 || Cifra > 9 || Id > (MAX_int32 - Cifra) / 10) return Collaudo;
                Id = Id * 10 + Cifra;
            }
        }
        if (Id > 0 && FParse::Param(Riga, TEXT("partita")) && !FParse::Param(Riga, TEXT("collaudo")))
            return FString::Printf(TEXT("LaGola_QA_%d"), Id);
        return bProva ? Collaudo : Personale;
    }

    static bool Valido(const UGolaSaveGame& D)
    {
        if (D.Version != 1 || D.Cls > uint8(EGolaClass::Pistolero) || D.Rank > uint8(EGuildRank::S) ||
            D.Look.Sesso > EGolaSesso::Neutro || D.Look.Specie > EGolaSpecie::ElfoScuro ||
            D.Familiar < -1 || D.Familiar > int32(EFamiliarKind::Spettro) ||
            D.Level < 1 || D.DeepestFloor < 0 || D.DeepestFloor > 101 ||
            D.Checkpoint < 1 || D.Checkpoint > 101) return false;
        for (const float V : {D.HP, D.MaxHP, D.Stamina, D.MaxStamina, D.Sete, D.Vuoto, D.Lacer,
                              D.WeaponWHP, D.World.Hour, D.World.Onore, D.World.AsseGola,
                              D.MediaMostri, D.MiraLegame, D.FamDegrado, D.Pg.XpPersonaggio, D.Pg.Magia})
            if (!FMath::IsFinite(V)) return false;
        if (D.HP <= 0.f || D.MaxHP <= 0.f || D.MaxStamina <= 0.f ||
            FMath::Abs(D.World.Onore) > 100.f || FMath::Abs(D.World.AsseGola) > 100.f) return false;
        for (float V : D.Stati) if (!FMath::IsFinite(V)) return false;
        for (const auto& Tratto : D.Look.Tratti) if (!FMath::IsFinite(Tratto.Value)) return false;
        for (const float V : {D.Look.Altezza, D.Look.Corporatura, D.Look.Muscoli, D.Look.Grasso,
                              D.Look.Spalle, D.Look.Torace, D.Look.Seno, D.Look.Vita, D.Look.Fianchi,
                              D.Look.Glutei, D.Look.Braccia, D.Look.Mani, D.Look.Gambe, D.Look.Cosce,
                              D.Look.Polpacci, D.Look.Piedi, D.Look.Collo, D.Look.Testa})
            if (!FMath::IsFinite(V)) return false;
        // Non imporre lunghezze moderne agli array dei vecchi salvataggi.
        const auto Ha = [&D](const TCHAR* Chiave) { return D.Flags.Contains(Chiave); };
        const int32 EsitiNerys = int32(Ha(TEXT("nerys_libera"))) + int32(Ha(TEXT("nerys_uccisa"))) + int32(Ha(TEXT("nerys_denunciata")));
        if (EsitiNerys > 1 || (Ha(TEXT("nerys_mappa")) && !Ha(TEXT("nerys_libera")))) return false;
        const bool bNyx = Ha(TEXT("ninna_nyx")), bErebo = Ha(TEXT("ninna_erebo"));
        const bool bBevi = Ha(TEXT("fin_bevi")), bBrucia = Ha(TEXT("fin_brucia"));
        const bool bDentro = Ha(TEXT("fin_dentro")), bAvvio = Ha(TEXT("fin_iniziato"));
        if ((bNyx && bErebo) || (bBevi && bBrucia) || ((bBevi || bBrucia) && !bDentro) ||
            (!bAvvio && (bDentro || Ha(TEXT("fin_villaggio")) || Ha(TEXT("fin_qte")) || Ha(TEXT("fin_ombra")))) ||
            (bAvvio && D.DeepestFloor != 101) || (Ha(TEXT("fin_ombra")) && !(bNyx || bErebo)) ||
            (Ha(TEXT("fin_abel_caduto")) && (!bBevi || !Ha(TEXT("fin_alleanza"))))) return false;
        if (bNyx || bErebo)
        {
            for (int32 I = 1; I <= 7; ++I)
                if (!D.Flags.Contains(FString::Printf(TEXT("verso_%d"), I))) return false;
            if (bDentro || Ha(TEXT("fin_villaggio")) || Ha(TEXT("fin_qte")) || Ha(TEXT("fin_alleanza"))) return false;
        }
        return true;
    }

    // LoadGameFromSlot può restituire un oggetto parzialmente letto. Usiamo
    // lo stesso archivio di Unreal, limitato alla classe e al formato UE5 del progetto.
    static UGolaSaveGame* Decodifica(const TArray<uint8>& Dati, const TCHAR** Motivo = nullptr)
    {
        const auto Rifiuta = [Motivo](const TCHAR* Causa) -> UGolaSaveGame*
        {
            if (Motivo) *Motivo = Causa;
            return nullptr;
        };
        if (Dati.IsEmpty() || Dati.Num() < 32 || Dati.Num() > MaxByte) return Rifiuta(TEXT("dimensione"));
        FMemoryReader Lettore(Dati, true);
        Lettore.ArMaxSerializeSize = Dati.Num();
        int32 Firma = 0, Formato = 0;
        Lettore << Firma << Formato;
        if (Lettore.IsError() || Firma != 0x53415647 || Formato != 3) return Rifiuta(TEXT("firma_formato"));
        FPackageFileVersion Pacchetto;
        FEngineVersion Motore;
        Lettore << Pacchetto;
        Lettore << Motore;
        if (Lettore.IsError() || Motore.GetMajor() != 5 || !GPackageFileUEVersion.IsCompatible(Pacchetto) ||
            Pacchetto < EUnrealEngineObjectCurrentVersion::INITIAL_VERSION) return Rifiuta(TEXT("versione"));
        Lettore.SetUEVer(Pacchetto);
        Lettore.SetEngineVer(Motore);
        int32 FormatoVersioni = 0, Numero = 0;
        Lettore << FormatoVersioni;
        const int64 Posizione = Lettore.Tell();
        Lettore << Numero;
        if (Lettore.IsError() || FormatoVersioni != int32(ECustomVersionSerializationFormat::Optimized) ||
            Numero < 0 || Numero > (Lettore.TotalSize() - Lettore.Tell()) / 20) return Rifiuta(TEXT("numero_versioni"));
        Lettore.Seek(Posizione);
        FCustomVersionContainer Versioni;
        Versioni.Serialize(Lettore, ECustomVersionSerializationFormat::Optimized);
        if (Lettore.IsError()) return Rifiuta(TEXT("lettura_versioni"));
        Lettore.SetCustomVersions(Versioni);
        FString Classe;
        Lettore << Classe;
        if (Lettore.IsError() || Classe != UGolaSaveGame::StaticClass()->GetPathName() || Lettore.AtEnd()) return Rifiuta(TEXT("classe"));
        // Il solo terminatore delle proprietà non costituisce una partita.
        if (Lettore.TotalSize() - Lettore.Tell() <= 9) return Rifiuta(TEXT("corpo_vuoto"));
        UGolaSaveGame* D = NewObject<UGolaSaveGame>(GetTransientPackage());
        FObjectAndNameAsStringProxyArchive Archivio(Lettore, false);
        D->Serialize(Archivio);
        if (Archivio.IsError() || Lettore.IsError()) return Rifiuta(TEXT("proprieta"));
        if (Lettore.Tell() != Lettore.TotalSize()) return Rifiuta(TEXT("fine_archivio"));
        return Valido(*D) ? D : Rifiuta(TEXT("stato"));
    }

    // Solo su richiesta. Nessun accesso al disco, nemmeno per i casi negativi.
    static bool ProvaInMemoria()
    {
        auto Ko = [](const TCHAR* Passaggio)
        {
            UE_LOG(LogTemp, Warning, TEXT("[ARCHIVIO_TEST] KO fase=%s"), Passaggio);
            return false;
        };
        if (ScegliSlot(TEXT("-provaarchivio")) != Collaudo) return Ko(TEXT("slot_prova"));
        if (ScegliSlot(TEXT("-partita -provaripresa=7")) != TEXT("LaGola_QA_7")) return Ko(TEXT("slot_qa"));
        if (ScegliSlot(TEXT("-partita -provaripresa=7 -provaripresa=8")) != Collaudo) return Ko(TEXT("slot_doppio"));
        if (ScegliSlot(TEXT("-partita -provaripresa=2147483648")) != Collaudo) return Ko(TEXT("slot_limite"));
        if (ScegliSlot(TEXT("-game")) != Personale) return Ko(TEXT("slot_normale"));
        UGolaSaveGame* Campione = NewObject<UGolaSaveGame>(GetTransientPackage());
        Campione->Flags = { TEXT("ysmera_liberata"), TEXT("mira_ricetta_perfetta"), TEXT("fin_iniziato"),
                            TEXT("fin_dentro"), TEXT("fin_brucia") };
        Campione->DeepestFloor = 101;
        // Ogni valore deve differire dal predefinito per rilevare omissioni di UHT.
        Campione->MaxHP = 173.f;
        Campione->Stamina = 74.f;
        Campione->MaxStamina = 132.f;
        Campione->Vuoto = 19.f;
        Campione->Lacer = 6.f;
        Campione->Sete = 7.f;
        Campione->XP = 8;
        Campione->StatVita = 9;
        Campione->StatStamina = 10;
        Campione->StatForza = 11;
        Campione->StatDestrezza = 12;
        Campione->StatSpirito = 13;
        Campione->FreePoints = 14;
        Campione->PerkPoints = 15;
        Campione->Potions = 16;
        Campione->AcquaBenedetta = 17;
        Campione->MountsOwned = 18;
        Campione->MountKind = 1;
        Campione->BountyHave = 20;
        Campione->BountyFloor = 21;
        Campione->BountyPay = 22;
        Campione->BountyPts = 23;
        Campione->WeaponABS = 24;
        Campione->ReStagno = 25;
        Campione->SaleCollected = 27;
        Campione->Checkpoint = 100;
        Campione->Familiar = int32(EFamiliarKind::Corvo);
        Campione->Monete = 723;
        if (!Valido(*Campione)) return Ko(TEXT("campione"));
        TArray<uint8> Dati;
        if (!UGameplayStatics::SaveGameToMemory(Campione, Dati) || Dati.Num() < 32) return Ko(TEXT("scrittura"));
        const TCHAR* Motivo = TEXT("lettura");
        const UGolaSaveGame* Letto = Decodifica(Dati, &Motivo);
        if (!Letto) return Ko(Motivo);
        if (Letto->Monete != Campione->Monete) return Ko(TEXT("monete"));
        if (Letto->Flags != Campione->Flags) return Ko(TEXT("scelte"));
        if (Letto->Familiar != Campione->Familiar) return Ko(TEXT("famiglio"));
        if (Letto->DeepestFloor != 101 || Letto->Checkpoint != 100) return Ko(TEXT("piano"));
        if (Letto->MaxHP != Campione->MaxHP) return Ko(TEXT("MaxHP"));
        if (Letto->Stamina != Campione->Stamina) return Ko(TEXT("Stamina"));
        if (Letto->MaxStamina != Campione->MaxStamina) return Ko(TEXT("MaxStamina"));
        if (Letto->Vuoto != Campione->Vuoto) return Ko(TEXT("Vuoto"));
        if (Letto->Lacer != Campione->Lacer) return Ko(TEXT("Lacer"));
        if (Letto->Sete != Campione->Sete) return Ko(TEXT("Sete"));
        if (Letto->XP != Campione->XP) return Ko(TEXT("XP"));
        if (Letto->StatVita != Campione->StatVita) return Ko(TEXT("StatVita"));
        if (Letto->StatStamina != Campione->StatStamina) return Ko(TEXT("StatStamina"));
        if (Letto->StatForza != Campione->StatForza) return Ko(TEXT("StatForza"));
        if (Letto->StatDestrezza != Campione->StatDestrezza) return Ko(TEXT("StatDestrezza"));
        if (Letto->StatSpirito != Campione->StatSpirito) return Ko(TEXT("StatSpirito"));
        if (Letto->FreePoints != Campione->FreePoints) return Ko(TEXT("FreePoints"));
        if (Letto->PerkPoints != Campione->PerkPoints) return Ko(TEXT("PerkPoints"));
        if (Letto->Potions != Campione->Potions) return Ko(TEXT("Potions"));
        if (Letto->AcquaBenedetta != Campione->AcquaBenedetta) return Ko(TEXT("AcquaBenedetta"));
        if (Letto->MountsOwned != Campione->MountsOwned) return Ko(TEXT("MountsOwned"));
        if (Letto->MountKind != Campione->MountKind) return Ko(TEXT("MountKind"));
        if (Letto->BountyHave != Campione->BountyHave) return Ko(TEXT("BountyHave"));
        if (Letto->BountyFloor != Campione->BountyFloor) return Ko(TEXT("BountyFloor"));
        if (Letto->BountyPay != Campione->BountyPay) return Ko(TEXT("BountyPay"));
        if (Letto->BountyPts != Campione->BountyPts) return Ko(TEXT("BountyPts"));
        if (Letto->WeaponABS != Campione->WeaponABS) return Ko(TEXT("WeaponABS"));
        if (Letto->ReStagno != Campione->ReStagno) return Ko(TEXT("ReStagno"));
        if (Letto->SaleCollected != Campione->SaleCollected) return Ko(TEXT("SaleCollected"));
        Dati.Add(1);
        if (Decodifica(Dati)) return Ko(TEXT("coda_accettata"));
        Dati.SetNum(Dati.Num() - 2);
        if (Decodifica(Dati)) return Ko(TEXT("tronco_accettato"));
        Dati.SetNum(8);
        if (Decodifica(Dati)) return Ko(TEXT("prefisso_accettato"));
        Campione->Flags.Add(TEXT("fin_bevi"));
        Dati.Reset();
        if (!UGameplayStatics::SaveGameToMemory(Campione, Dati)) return Ko(TEXT("scrittura_conflitto"));
        if (Decodifica(Dati, &Motivo)) return Ko(TEXT("conflitto_accettato"));
        if (FCString::Strcmp(Motivo, TEXT("stato")) != 0) return Ko(Motivo);
        return true;
    }

    enum class ELettura { Assente, Valida, Errore };

    static ELettura Leggi(const FString& Slot, TArray<uint8>& Dati, UGolaSaveGame*& Risultato)
    {
        if (bProvaFallita) return ELettura::Errore;
        const FString File = FPaths::ProjectSavedDir() / TEXT("SaveGames") / (Slot + TEXT(".sav"));
        const int64 Misura = IFileManager::Get().FileSize(*File);
        const bool bEsiste = UGameplayStatics::DoesSaveGameExist(Slot, 0);
        if (!bEsiste && Misura < 0 && !IFileManager::Get().FileExists(*File)) return ELettura::Assente;
        if (bEsiste && Misura != 0 && Misura <= MaxByte &&
            UGameplayStatics::LoadDataFromSlot(Dati, Slot, 0) && (Misura < 0 || Dati.Num() == Misura))
        {
            Risultato = Decodifica(Dati);
            if (Risultato) return ELettura::Valida;
        }
        if (Slot == Personale) bPersonaleProtetto = true;
        return ELettura::Errore;
    }

    static bool Preparato(const FString& Slot)
    {
        if (bProvaFallita) return false;
        if (Slot != Personale) return true;
        if (bPersonaleProtetto) return false;
        TArray<uint8> Vecchi;
        UGolaSaveGame* Precedente = nullptr;
        const ELettura Stato = Leggi(Slot, Vecchi, Precedente);
        if (Stato == ELettura::Errore) return false;
        if (Stato == ELettura::Assente || bCopiaEseguita) return true;
        const FString Cartella = FPaths::ProjectSavedDir() / TEXT("SaveGames") / TEXT("Copie");
        const FString Nome = Slot + TEXT("_") + FDateTime::Now().ToString(TEXT("%Y%m%d_%H%M%S")) +
                             TEXT("_") + FGuid::NewGuid().ToString() + TEXT(".sav");
        IFileManager& File = IFileManager::Get();
        if (!File.MakeDirectory(*Cartella, true) ||
            !FFileHelper::SaveArrayToFile(Vecchi, *(Cartella / Nome), &File, FILEWRITE_NoReplaceExisting)) return false;
        bCopiaEseguita = true;
        return true;
    }
}
