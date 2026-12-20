#include "GolaUltimeParole.h"

#include "Misc/FileHelper.h"
#include "Misc/Paths.h"

namespace GolaVociPatto
{
    struct FVoce
    {
        const TCHAR* Frase;
        const TCHAR* Nomi[6];
    };

    // INDIZI_PER_PIANO.md, sezioni Voci. Ogni riga è un'identità, non un prefisso.
    // Le terze forme citate in TRAMA §6 sono solo alias, non nuove evoluzioni.
    static const FVoce Canone[] = {
        { TEXT("Il re è sceso con un fagotto. È risalito con le mani vuote."),
          { TEXT("Annis Faccia Blu"), TEXT("Annis dalle Mille Dita"), TEXT("Annis che Culla"), TEXT("Annis") } },
        { TEXT("Il Tempio aveva il grano. Il Tempio ha sempre il grano."),
          { TEXT("Gashadokuro"), TEXT("Re delle Ossa Cave"), TEXT("Gashadokuro Sazio") } },
        { TEXT("Il bosco si ricorda la strada. Tu no. Torna su."),
          { TEXT("Leshy Antico"), TEXT("Leshy dalle Radici Nere"), TEXT("Leshy che Dimentica"), TEXT("Leshy") } },
        { TEXT("Non nominare gli dei scesi, perché ascoltano."),
          { TEXT("Chimera"), TEXT("Chimera dai Tre Cuori"), TEXT("Chimera Concorde") } },
        { TEXT("La mia pelle è nel vostro Tempio. Leggetela."),
          { TEXT("Nuckelavee"), TEXT("Nuckelavee Scorticato"), TEXT("Nuckelavee Rivestito") } },
        { TEXT("Siamo scesi in cento. Siamo rimasti in due."),
          { TEXT("Cuore di Ghiaccio"), TEXT("Cuore di Ghiaccio Rovente"), TEXT("Cuore di Ghiaccio che Batte") } },
        { TEXT("Brucialo, Portatore. Quando si sveglia, brucialo dal cuore."),
          { TEXT("Surtr Capovolto"), TEXT("Surtr dalla Fiamma Nera"), TEXT("Surtr Spento"), TEXT("Surtr") } },
        { TEXT("Profumo di zuppa. Chi ti aspetta, Portatore?"),
          { TEXT("Hafgufa"), TEXT("Hafgufa l'Arcipelago"), TEXT("Hafgufa che Chiama") } },
        { TEXT("Il Tempio non le cala tutte. Le migliori se le tiene."),
          { TEXT("Il Pastore Pietrificato"), TEXT("Il Pastore che Cammina"), TEXT("Il Pastore del Gregge Grigio"),
            TEXT("Il Pastore"), TEXT("Pastore Pietrificato"), TEXT("Pastore") } },
        { TEXT("Ora la gola è più larga. Potrà passare."),
          { TEXT("Madre di Pietra"), TEXT("Madre dai Mille Figli"), TEXT("Madre Sterile") } },
        { TEXT("Io l'ho portato su. Nove lune fa."),
          { TEXT("Camazotz"), TEXT("Camazotz di Xibalba"), TEXT("Camazotz Porta") } },
        // 69: la rivelazione è distinta dal sesto verso, già affidato a GolaNinna.
        { TEXT("Quello nella tua culla non è tuo fratello."),
          { TEXT("morrigan_risparmiata"), TEXT("Morrigan"), TEXT("Morrigan, la Regina del Velluto"),
            TEXT("Morrigan, Regina del Velluto"), TEXT("Morrigan la Regina del Velluto") } },
        { TEXT("Un re, un patto, un fratello. Ogni mille anni."),
          { TEXT("Ouroboros di Cenere"), TEXT("Ouroboros Spezzato"), TEXT("Ouroboros Nuovo"), TEXT("Ouroboros") } },
        { TEXT("Sale, miele, fungo lucente… e qualcuno che manca."),
          { TEXT("La Lingua"), TEXT("La Lingua che Assaggia"), TEXT("La Lingua Sazia"), TEXT("Lingua") } },
        { TEXT("Allora mangerà lui."),
          { TEXT("Falag"), TEXT("Falag che Inghiotte"), TEXT("Falag Libero") } },
        // 95: versione completa di INDIZI e TRAMA Atto IV. La tabella riassuntiva omette lo scudiero.
        { TEXT("Ho acceso la Fiamma sul mio scudiero. Il fagotto era il mio fratellino. Ora è il tuo."),
          { TEXT("La Prima Gola"), TEXT("La Prima Gola Sazia"), TEXT("La Prima Gola che Ricorda"),
            TEXT("Prima Gola"), TEXT("Prima Gola Sazia"), TEXT("Prima Gola che Ricorda") } }
    };

    static FString Chiave(FString Nome)
    {
        Nome.RemoveFromStart(TEXT("\uFEFF"));
        Nome.ReplaceInline(TEXT("’"), TEXT("'"));
        TArray<FString> Parti;
        Nome.ParseIntoArrayWS(Parti);
        Nome = FString::Join(Parti, TEXT(" "));
        // Solo suffissi generati da BossTitolo e BossFinisciEvoluzione, in ordine inverso.
        static const TCHAR* const Titoli[] = {
            TEXT(" — l'Asceso"), TEXT(", l'Errante"), TEXT(", Divoratore di Uomini"),
            TEXT(" di Brace"), TEXT(" di Brina"), TEXT(" del Tuono"), TEXT(" dei Venti"),
            TEXT(" degli Abissi"), TEXT(" delle Spine"), TEXT(", l'Ingordo"), TEXT(", il Satollo"),
            TEXT(", dalle Mille Bocche"), TEXT(", Mai Sazio"), TEXT(", Gonfio di Carne")
        };
        for (const TCHAR* Titolo : Titoli) Nome.RemoveFromEnd(Titolo, ESearchCase::IgnoreCase);
        return Nome.ToLower();
    }

    static bool Riservata(const FString& K)
    {
        // Blocca anche le varianti con epiteti. Bukavac tace e il Kraken mostra la perla.
        // Tam, Rahu, Bakunawa, la resa delle regine, il duello del 100 e Abel hanno regia propria.
        int32 Fine = 0;
        while (Fine < K.Len() && K[Fine] != ' ' && K[Fine] != ',') ++Fine;
        const FString Primo = K.Left(Fine);
        static const TCHAR* const Speciali[] = {
            TEXT("bukavac"), TEXT("kraken"), TEXT("tam"), TEXT("cronomante"), TEXT("rahu"),
            TEXT("bakunawa"), TEXT("erebo"), TEXT("nyx"), TEXT("abel"), TEXT("morrigan"),
            TEXT("scarlatta"), TEXT("zaffira"), TEXT("marina"), TEXT("folgore"), TEXT("smeralda"),
            TEXT("brezza"), TEXT("aurora"), TEXT("notturna"), TEXT("regina"), TEXT("regine"), TEXT("ysmera")
        };
        for (const TCHAR* Speciale : Speciali) if (Primo == Speciale) return true;
        return K == TEXT("il") || K == TEXT("la") || K == TEXT("le") || K == TEXT("re") ||
            K == TEXT("prima") || K == TEXT("gola") || K == TEXT("madre") || K == TEXT("cuore") ||
            K == TEXT("le regine") || K == TEXT("le regine e morrigan") || K == TEXT("il velluto") ||
            K == TEXT("il patto") || K == TEXT("la regina del velluto");
    }

    // Estensioni locali solo per altri nomi esatti. Il file non può cambiare il canone.
    static TMap<FString, FString> LeggiExtra()
    {
        TMap<FString, FString> Extra;
        const FString File = FPaths::ProjectDir() / TEXT("Content_Raw/Dati/ultime_parole.txt");
        TArray<FString> Righe;
        if (!FPaths::FileExists(File) || !FFileHelper::LoadFileToStringArray(Righe, *File)) return Extra;
        for (FString& Riga : Righe)
        {
            Riga.TrimStartAndEndInline();
            FString Nome, Testo;
            if (Riga.IsEmpty() || Riga[0] == '#' || !Riga.Split(TEXT("|"), &Nome, &Testo)) continue;
            const FString K = Chiave(Nome);
            Testo.TrimStartAndEndInline();
            if (K.IsEmpty() || K[0] == '#' || Riservata(K) || Testo.IsEmpty() || Testo.Contains(TEXT("|"))) continue;
            if (FString* Precedente = Extra.Find(K))
            {
                // In caso di conflitto nessun vincitore arbitrario, neanche con una terza riga.
                if (!Precedente->Equals(Testo, ESearchCase::CaseSensitive)) Precedente->Empty();
            }
            else Extra.Add(K, Testo);
        }
        return Extra;
    }
}

// Anche le forme evolute usano il primo nome del gruppo nel diario.
// Le eventuali voci locali non possono sbloccare indizi.
FString GolaIdentitaPadroni(const FString& Nome)
{
    const FString K = GolaVociPatto::Chiave(Nome);
    for (const GolaVociPatto::FVoce& Voce : GolaVociPatto::Canone)
        for (const TCHAR* Alias : Voce.Nomi)
            if (Alias && K.Equals(Alias, ESearchCase::IgnoreCase)) return FString(Voce.Nomi[0]);
    return FString();
}

FString GolaUltimeParole(const FString& Nome)
{
    const FString K = GolaVociPatto::Chiave(Nome);
    if (K.IsEmpty()) return FString();
    for (const GolaVociPatto::FVoce& Voce : GolaVociPatto::Canone)
        for (const TCHAR* Alias : Voce.Nomi)
            if (Alias && K.Equals(Alias, ESearchCase::IgnoreCase)) return FString(Voce.Frase);
    if (GolaVociPatto::Riservata(K)) return FString();
    static const TMap<FString, FString> Extra = GolaVociPatto::LeggiExtra();
    return Extra.FindRef(K);
}
