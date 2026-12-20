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
            TEXT("provadiscesa"), TEXT("chiudidiscesa"), TEXT("provaripresa"), TEXT("guidata"), TEXT("arena"), TEXT("prova"), TEXT("salta"),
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
        Campione->Armi.AddDefaulted();
        Campione->Stalla.AddDefaulted();
        Campione->Npcs.AddDefaulted();
        Campione->Npcs[0].Routine.AddDefaulted();
        Campione->Look.Corporatura = .375f;
        Campione->Look.Muscoli = .375f;
        Campione->Look.Grasso = .375f;
        Campione->Look.Torace = .375f;
        Campione->Look.Seno = .375f;
        Campione->Look.Vita = .375f;
        Campione->Look.Fianchi = .375f;
        Campione->Look.Glutei = .375f;
        Campione->Look.Mani = .375f;
        Campione->Look.Gambe = .375f;
        Campione->Look.Cosce = .375f;
        Campione->Look.Polpacci = .375f;
        Campione->Look.Piedi = .375f;
        Campione->Look.Collo = .375f;
        Campione->Look.Testa = .375f;
        Campione->Look.Zigomi = .375f;
        Campione->Look.Mento = .375f;
        Campione->Look.Naso = .375f;
        Campione->Look.NasoLargo = .375f;
        Campione->Look.Occhi = .375f;
        Campione->Look.OcchiDist = .375f;
        Campione->Look.Bocca = .375f;
        Campione->Look.Labbra = .375f;
        Campione->Look.Orecchie = .375f;
        Campione->Look.Fronte = .375f;
        Campione->Look.Tatuaggi = 1;
        Campione->Look.Trucco = 1;
        Campione->Look.Piercing = 1;
        Campione->Look.CornaCurva = .375f;
        Campione->Stalla[0].Resistenza = .375f;
        Campione->Stalla[0].Coraggio = .375f;
        Campione->Stalla[0].Carico = .375f;
        Campione->Stalla[0].Fame = .375f;
        Campione->Stalla[0].Salute = .375f;
        Campione->WStats.Fuoco = .375f;
        Campione->WStats.Gelo = .375f;
        Campione->WStats.Tuono = .375f;
        Campione->WStats.Sacro = .375f;
        Campione->WStats.Vuoto = .375f;
        Campione->WStats.Bestia = .375f;
        Campione->WStats.Spirito = .375f;
        Campione->WStats.NonMorto = .375f;
        Campione->Npcs[0].Routine[0].H1 = 18.f;
        Campione->Npcs[0].Coscienza = .375f;
        Campione->Npcs[0].Estroversione = .375f;
        Campione->Npcs[0].Gradevolezza = .375f;
        Campione->Npcs[0].Nevroticismo = .375f;
        Campione->Npcs[0].ValPieta = .375f;
        Campione->Npcs[0].ValAvidita = .375f;
        Campione->Npcs[0].ValConcilio = .375f;
        Campione->Npcs[0].ValGola = .375f;
        Campione->Npcs[0].Fiducia = .375f;
        Campione->Npcs[0].Paura = .375f;
        Campione->Npcs[0].Rispetto = .375f;
        Campione->Npcs[0].Romance = .375f;
        Campione->Npcs[0].bMet = true;
        Campione->Npcs[0].bOffended = true;
        Campione->Npcs[0].bLeftTown = true;
        Campione->Armi[0].V.Resistenza = .375f;
        Campione->Armi[0].V.Velocita = .375f;
        Campione->Armi[0].V.Magia = .375f;
        Campione->Armi[0].WHPMax = 64.f;
        if (!Valido(*Campione)) return Ko(TEXT("campione"));
        TArray<uint8> Dati;
        if (!UGameplayStatics::SaveGameToMemory(Campione, Dati) || Dati.Num() < 32) return Ko(TEXT("scrittura"));
        const TCHAR* Motivo = TEXT("lettura");
        const UGolaSaveGame* Letto = Decodifica(Dati, &Motivo);
        if (!Letto) return Ko(Motivo);
        if (Letto->Monete != Campione->Monete) return Ko(TEXT("monete"));
        if (Letto->Armi.Num() != 1 || Letto->Stalla.Num() != 1 ||
            Letto->Npcs.Num() != 1 || Letto->Npcs[0].Routine.Num() != 1) return Ko(TEXT("elenchi"));
        if (Letto->Look.Corporatura != Campione->Look.Corporatura) return Ko(TEXT("Look.Corporatura"));
        if (Letto->Look.Muscoli != Campione->Look.Muscoli) return Ko(TEXT("Look.Muscoli"));
        if (Letto->Look.Grasso != Campione->Look.Grasso) return Ko(TEXT("Look.Grasso"));
        if (Letto->Look.Torace != Campione->Look.Torace) return Ko(TEXT("Look.Torace"));
        if (Letto->Look.Seno != Campione->Look.Seno) return Ko(TEXT("Look.Seno"));
        if (Letto->Look.Vita != Campione->Look.Vita) return Ko(TEXT("Look.Vita"));
        if (Letto->Look.Fianchi != Campione->Look.Fianchi) return Ko(TEXT("Look.Fianchi"));
        if (Letto->Look.Glutei != Campione->Look.Glutei) return Ko(TEXT("Look.Glutei"));
        if (Letto->Look.Mani != Campione->Look.Mani) return Ko(TEXT("Look.Mani"));
        if (Letto->Look.Gambe != Campione->Look.Gambe) return Ko(TEXT("Look.Gambe"));
        if (Letto->Look.Cosce != Campione->Look.Cosce) return Ko(TEXT("Look.Cosce"));
        if (Letto->Look.Polpacci != Campione->Look.Polpacci) return Ko(TEXT("Look.Polpacci"));
        if (Letto->Look.Piedi != Campione->Look.Piedi) return Ko(TEXT("Look.Piedi"));
        if (Letto->Look.Collo != Campione->Look.Collo) return Ko(TEXT("Look.Collo"));
        if (Letto->Look.Testa != Campione->Look.Testa) return Ko(TEXT("Look.Testa"));
        if (Letto->Look.Zigomi != Campione->Look.Zigomi) return Ko(TEXT("Look.Zigomi"));
        if (Letto->Look.Mento != Campione->Look.Mento) return Ko(TEXT("Look.Mento"));
        if (Letto->Look.Naso != Campione->Look.Naso) return Ko(TEXT("Look.Naso"));
        if (Letto->Look.NasoLargo != Campione->Look.NasoLargo) return Ko(TEXT("Look.NasoLargo"));
        if (Letto->Look.Occhi != Campione->Look.Occhi) return Ko(TEXT("Look.Occhi"));
        if (Letto->Look.OcchiDist != Campione->Look.OcchiDist) return Ko(TEXT("Look.OcchiDist"));
        if (Letto->Look.Bocca != Campione->Look.Bocca) return Ko(TEXT("Look.Bocca"));
        if (Letto->Look.Labbra != Campione->Look.Labbra) return Ko(TEXT("Look.Labbra"));
        if (Letto->Look.Orecchie != Campione->Look.Orecchie) return Ko(TEXT("Look.Orecchie"));
        if (Letto->Look.Fronte != Campione->Look.Fronte) return Ko(TEXT("Look.Fronte"));
        if (Letto->Look.Tatuaggi != Campione->Look.Tatuaggi) return Ko(TEXT("Look.Tatuaggi"));
        if (Letto->Look.Trucco != Campione->Look.Trucco) return Ko(TEXT("Look.Trucco"));
        if (Letto->Look.Piercing != Campione->Look.Piercing) return Ko(TEXT("Look.Piercing"));
        if (Letto->Look.CornaCurva != Campione->Look.CornaCurva) return Ko(TEXT("Look.CornaCurva"));
        if (Letto->Stalla[0].Resistenza != Campione->Stalla[0].Resistenza) return Ko(TEXT("Stalla[0].Resistenza"));
        if (Letto->Stalla[0].Coraggio != Campione->Stalla[0].Coraggio) return Ko(TEXT("Stalla[0].Coraggio"));
        if (Letto->Stalla[0].Carico != Campione->Stalla[0].Carico) return Ko(TEXT("Stalla[0].Carico"));
        if (Letto->Stalla[0].Fame != Campione->Stalla[0].Fame) return Ko(TEXT("Stalla[0].Fame"));
        if (Letto->Stalla[0].Salute != Campione->Stalla[0].Salute) return Ko(TEXT("Stalla[0].Salute"));
        if (Letto->WStats.Fuoco != Campione->WStats.Fuoco) return Ko(TEXT("WStats.Fuoco"));
        if (Letto->WStats.Gelo != Campione->WStats.Gelo) return Ko(TEXT("WStats.Gelo"));
        if (Letto->WStats.Tuono != Campione->WStats.Tuono) return Ko(TEXT("WStats.Tuono"));
        if (Letto->WStats.Sacro != Campione->WStats.Sacro) return Ko(TEXT("WStats.Sacro"));
        if (Letto->WStats.Vuoto != Campione->WStats.Vuoto) return Ko(TEXT("WStats.Vuoto"));
        if (Letto->WStats.Bestia != Campione->WStats.Bestia) return Ko(TEXT("WStats.Bestia"));
        if (Letto->WStats.Spirito != Campione->WStats.Spirito) return Ko(TEXT("WStats.Spirito"));
        if (Letto->WStats.NonMorto != Campione->WStats.NonMorto) return Ko(TEXT("WStats.NonMorto"));
        if (Letto->Npcs[0].Routine[0].H1 != Campione->Npcs[0].Routine[0].H1) return Ko(TEXT("Npcs[0].Routine[0].H1"));
        if (Letto->Npcs[0].Coscienza != Campione->Npcs[0].Coscienza) return Ko(TEXT("Npcs[0].Coscienza"));
        if (Letto->Npcs[0].Estroversione != Campione->Npcs[0].Estroversione) return Ko(TEXT("Npcs[0].Estroversione"));
        if (Letto->Npcs[0].Gradevolezza != Campione->Npcs[0].Gradevolezza) return Ko(TEXT("Npcs[0].Gradevolezza"));
        if (Letto->Npcs[0].Nevroticismo != Campione->Npcs[0].Nevroticismo) return Ko(TEXT("Npcs[0].Nevroticismo"));
        if (Letto->Npcs[0].ValPieta != Campione->Npcs[0].ValPieta) return Ko(TEXT("Npcs[0].ValPieta"));
        if (Letto->Npcs[0].ValAvidita != Campione->Npcs[0].ValAvidita) return Ko(TEXT("Npcs[0].ValAvidita"));
        if (Letto->Npcs[0].ValConcilio != Campione->Npcs[0].ValConcilio) return Ko(TEXT("Npcs[0].ValConcilio"));
        if (Letto->Npcs[0].ValGola != Campione->Npcs[0].ValGola) return Ko(TEXT("Npcs[0].ValGola"));
        if (Letto->Npcs[0].Fiducia != Campione->Npcs[0].Fiducia) return Ko(TEXT("Npcs[0].Fiducia"));
        if (Letto->Npcs[0].Paura != Campione->Npcs[0].Paura) return Ko(TEXT("Npcs[0].Paura"));
        if (Letto->Npcs[0].Rispetto != Campione->Npcs[0].Rispetto) return Ko(TEXT("Npcs[0].Rispetto"));
        if (Letto->Npcs[0].Romance != Campione->Npcs[0].Romance) return Ko(TEXT("Npcs[0].Romance"));
        if (Letto->Npcs[0].bMet != Campione->Npcs[0].bMet) return Ko(TEXT("Npcs[0].bMet"));
        if (Letto->Npcs[0].bOffended != Campione->Npcs[0].bOffended) return Ko(TEXT("Npcs[0].bOffended"));
        if (Letto->Npcs[0].bLeftTown != Campione->Npcs[0].bLeftTown) return Ko(TEXT("Npcs[0].bLeftTown"));
        if (Letto->Armi[0].V.Resistenza != Campione->Armi[0].V.Resistenza) return Ko(TEXT("Armi[0].V.Resistenza"));
        if (Letto->Armi[0].V.Velocita != Campione->Armi[0].V.Velocita) return Ko(TEXT("Armi[0].V.Velocita"));
        if (Letto->Armi[0].V.Magia != Campione->Armi[0].V.Magia) return Ko(TEXT("Armi[0].V.Magia"));
        if (Letto->Armi[0].WHPMax != Campione->Armi[0].WHPMax) return Ko(TEXT("Armi[0].WHPMax"));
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
