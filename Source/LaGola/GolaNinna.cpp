#include "GolaNinna.h"

#include "GolaCharacter.h"
#include "GolaGameMode.h"
#include "Components/PointLightComponent.h"
#include "Engine/StaticMesh.h"
#include "Math/RandomStream.h"
#include "Misc/Guid.h"

UStaticMesh* GolaNuovoModello(const TCHAR* Gruppo, const TCHAR* Nome);

namespace GolaNinna
{
    // Gli indici del diario preesistente non cambiano. Il foglio strappato si legge fra 17 e 18.
    constexpr int32 Strappata = 19;
    constexpr int32 UltimoVerso = 7;

    const TCHAR* const Pagine[] = {
        TEXT("«Il Concilio dice che il Grigiore è una malattia. Mia madre è diventata grigia in una settimana: prima le mani, poi la voce. Scendo per lei. Scendo perché ce lo chiedono.»"),
        TEXT("«Al terzo piano un uomo con la divisa di Aurenne mi ha chiesto come si chiamava sua figlia. Non ho avuto il coraggio di rispondergli che non lo sapevo nemmeno io.»"),
        TEXT("«Gli elfi del quartiere sputano a terra quando passiamo. Ghorza dice che hanno i loro motivi. Non me li ha voluti dire. Ha solo detto: \"Chiedi ai vostri re.\"»"),
        TEXT("«Brannock dice che i nani hanno smesso di scendere tre generazioni fa. Non per paura: per vergogna. Le prime scale della Gola le hanno scavate loro, a pagamento.»"),
        TEXT("«Le cronache della Chiesa parlano del Cuore del Patto: chi lo tocca riscrive chi vive e quanto. Il Concilio vuole che siamo noi a toccarlo. Nessuno dice cosa succede agli altri.»"),
        TEXT("«Sotto il sale ho trovato incisioni naniche. Raccontano di re umani che scesero \"a mani vuote e risalirono pieni\". Pieni di cosa?»"),
        TEXT("«Il Grigiore non mi fa più paura. Mi fa paura che, ogni volta che muoio e mi risveglio, il fuoco mi sembra un po' meno caldo.»"),
        TEXT("«Ho incontrato un Errante che ripeteva un nome. Non il suo: il mio. Credo che il Grigiore ricordi chi stai per diventare, prima di te.»"),
        TEXT("«Tra le radici del bosco c'era una fata morta. Aveva la taglia di una bambina e il viso di una vecchia. Le fate dovrebbero vivere mille anni.»"),
        TEXT("«I demoni non attaccano per fame. Ci guardano come si guarda chi ti ha chiuso fuori di casa e poi ha cambiato la serratura.»"),
        TEXT("«Sotto il ventesimo piano la Gola smette di essere una grotta. Le pareti sono tiepide. Ho appoggiato l'orecchio: batte piano, come un cuore che non ha fretta.»"),
        TEXT("«Le voci del fondo ripetono \"ridacci quello che è nostro\". Stanotte lo dicevano con la voce di mio padre.»"),
        TEXT("«Ho bevuto l'acqua benedetta e per un'ora le voci hanno taciuto. Poi una ha riso. Ha detto: anche quella l'avete presa da noi.»"),
        TEXT("«Ho capito cosa portarono su i re: un pezzo della vita degli altri popoli. Per questo noi umani siamo nel mondo. Per questo il mondo ci rivuole indietro.»"),
        TEXT("«Eppure la guerra degli dei finì quel giorno. Se non avessero rubato, forse oggi non ci sarebbe nessuno, né umano né elfo, a odiarsi.»"),
        TEXT("«Al quarantesimo piano ho incontrato un altro Portatore. Il suo sangue brillava. Ha detto: \"Il Cuore mi tiene vivo. Lo sento masticare.\"»"),
        TEXT("«Il Portatore è morto stanotte, sorridendo. Dal suo petto è uscita una luce piccola che è scesa da sola, verso il fondo. Non scappava. Tornava a casa.»"),
        TEXT("«In fondo si può scegliere: rubare ancora, restituire tutto, o tenerlo per sé. Ho cercato un quarto modo per trenta piani. Non c'è.»"),
        TEXT("«Se trovi queste pagine: non fidarti di chi ti manda giù. E non fidarti di chi ti dice di restare su. Decidi tu. È l'unica cosa che nessuno può rubarti.» E.M."),
        TEXT("Sulla placca, Elia Mezzacorda, rango S. Fra le dita dello scheletro c'è un foglio.\n")
        TEXT("«Al sessantacinquesimo Ahaltocob mi ha offerto il quarto modo. Il primo figlio che nascerà nella casa dove ho dormito l'ultima notte sarà un Portatore che non si ferma. Alla terza campana avrà in cambio un angolo di quella casa. Ho detto sì.»\n")
        TEXT("Sul retro riconosci la tua via. Nella roccia, accanto al manico della lanterna, leggi «Perdonate la casa. Io non posso.»")
    };

    const TCHAR* const Versi[] = {
        TEXT("«Dormi, che il pozzo non ha fondo.»"),
        TEXT("«Dormi, che il sale non fa male.»"),
        TEXT("«Le campane suonano sott'acqua, e nessuno le sente.»"),
        TEXT("«Chiudi gli occhi nella neve: la neve chiude i suoi.»"),
        TEXT("«Il mare sta sopra e la barca sta sotto: canta con me, e non cadrà.»"),
        TEXT("«Chi ti culla ha le mani buie, ma non ti lascerà.»"),
        TEXT("«Dormi, gigante, dormi: domani è la prossima volta.»"),
    };
    static_assert(UE_ARRAY_COUNT(Pagine) == Strappata + 1);
    static_assert(UE_ARRAY_COUNT(Versi) == UltimoVerso);

    FString FlagPagina(int32 I) { return FString::Printf(TEXT("pagina_%d"), I); }
    FString FlagVerso(int32 I) { return FString::Printf(TEXT("verso_%d"), I); }

    // Un solo seme della partita, mai ricavato da ora, geometria o numero di ritrovamenti.
    int32 Seme(AGolaGameMode* GM)
    {
        const FString Prefisso = TEXT("ninna_seme_");
        for (const FString& Voce : GM->Flags)
        {
            if (Voce.StartsWith(Prefisso))
                return FCString::Atoi(*Voce + Prefisso.Len());
        }
        const int32 Nuovo = static_cast<int32>(FGuid::NewGuid().A & 0x7fffffffu);
        GM->Flags.Add(Prefisso + FString::FromInt(Nuovo));
        return Nuovo;
    }

    struct FScelta
    {
        int32 Pagina = INDEX_NONE;
        int32 Verso = INDEX_NONE;
    };

    FScelta Scelta(int32 SemePartita, int32 Piano)
    {
        FScelta Esito;
        if (Piano < 1 || Piano > 100) return Esito;
        const int32 Blocco = (Piano - 1) / 10;
        const int32 Offset = (Piano - 1) % 10;
        // I primi due versi si imparano a Soglia. Il sesto ha anche fonti dialogate.
        constexpr int32 Canti[] = {0, 0, 3, 4, 5, 0, 6, 0, 0, 7};
        const int32 Quante = Blocco < 6 ? 3 : (Blocco == 6 ? 1 : 0);
        FRandomStream Caso(SemePartita ^ ((Blocco + 1) * 104729));
        int32 Posti[] = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9};
        for (int32 I = 0; I <= Quante; ++I)
        {
            const int32 J = Caso.RandRange(I, 9);
            Swap(Posti[I], Posti[J]);
        }
        // Ordine narrativo delle pagine, senza subordinare il ritrovamento alla pagina precedente.
        for (int32 I = 0; I < Quante; ++I)
            for (int32 J = I + 1; J < Quante; ++J)
                if (Posti[J] < Posti[I]) Swap(Posti[I], Posti[J]);
        for (int32 I = 0; I < Quante; ++I)
            if (Offset == Posti[I]) Esito.Pagina = Blocco * 3 + I;
        if (Canti[Blocco] && Offset == Posti[Quante]) Esito.Verso = Canti[Blocco];
        return Esito;
    }

    const TCHAR* Fonte(int32 I)
    {
        switch (I)
        {
        case 1: return TEXT("Tobia, compagno di cordata del Lanternaio");
        case 2: return TEXT("La voce di Mira");
        case 3: return TEXT("La campana sommersa");
        case 4: return TEXT("Il canto della Yuki-onna");
        case 5: return TEXT("Il canto della Sirena Rovescia");
        case 6: return TEXT("La nicchia incisa");
        case 7: return TEXT("Il Ricordo Mangiato");
        default: return TEXT("");
        }
    }

    FString Ascolto(int32 I, bool bGesso)
    {
        const TCHAR* Scena = TEXT("");
        switch (I)
        {
        case 3: Scena = TEXT("Nessuna corda. Sotto il pelo dell'acqua la campana suona da sola."); break;
        case 4: Scena = TEXT("Nella neve senti la Yuki-onna. Questa volta la voce arriva fino alla fine del verso."); break;
        case 5: Scena = TEXT("Dal mare sopra la tua testa, una Sirena Rovescia ti invita a cantare con lei."); break;
        case 6: Scena = TEXT("Nella nicchia, sotto la polvere, segui le lettere con un dito."); break;
        case 7: Scena = bGesso ? TEXT("Il Ricordo Mangiato canticchia. Accanto alla freccia di Mira, il gesso ripete le sue parole.")
                              : TEXT("Il Ricordo Mangiato canticchia. Conosci già la fine di questa canzone."); break;
        default: break;
        }
        return FString(Scena) + TEXT(" ") + GolaVerso(I);
    }

    void Lettura(AGolaGameMode* GM, const TCHAR* Id, const FString& Titolo, const FString& Riga)
    {
        GM->CurDlg = FGolaDialogue();
        GM->CurDlg.Id = Id;
        GM->DlgNpc.Empty();
        // Il pannello del dialogo ha altezza fissa. Non troncare il foglio lungo.
        TArray<FString> Parole;
        Riga.ParseIntoArrayWS(Parole);
        for (const FString& Parola : Parole)
        {
            if (GM->CurDlg.Nodes.Num() == 0 || GM->CurDlg.Nodes.Last().Line.Len() + 1 + Parola.Len() > 110)
            {
                FGolaNode& Nuovo = GM->CurDlg.Nodes.AddDefaulted_GetRef();
                Nuovo.Speaker = Titolo;
            }
            FString& Testo = GM->CurDlg.Nodes.Last().Line;
            if (!Testo.IsEmpty()) Testo += TEXT(" ");
            Testo += Parola;
        }
        const int32 Tot = GM->CurDlg.Nodes.Num();
        for (int32 J = 0; J < Tot; ++J)
        {
            FGolaChoice Continua;
            Continua.Next = J + 1 < Tot ? J + 1 : INDEX_NONE;
            Continua.Text = J + 1 < Tot ? TEXT("Continua") : TEXT("Chiudi");
            GM->CurDlg.Nodes[J].Choices.Add(Continua);
        }
        GM->DlgNode = Tot > 0 ? 0 : INDEX_NONE;
    }

    bool Presente(const AGolaGameMode* GM, const FString& K)
    {
        for (const FInteractable& Oggetto : GM->Interactables)
            if (Oggetto.Kind == K && IsValid(Oggetto.Actor)) return true;
        return false;
    }

    // Resta nello stesso tratto calpestabile dell'arrivo o della tana. Una parete ferma la ricerca.
    FVector Posizione(const AGolaGameMode* GM, FIntPoint Centro)
    {
        const FIntPoint Direzioni[] = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}};
        FVector Migliore = GM->TileToWorld(Centro, 8.f);
        double Spazio = -1.;
        for (const FIntPoint& Direzione : Direzioni)
        {
            FIntPoint T = Centro;
            for (int32 Passo = 1; Passo <= 3; ++Passo)
            {
                T += Direzione;
                if (!GM->Walk(T)) break;
                const FVector Punto = GM->TileToWorld(T, 8.f);
                double Distanza = 450.;
                for (const FInteractable& Vicino : GM->Interactables)
                    if (IsValid(Vicino.Actor))
                        Distanza = FMath::Min(Distanza, static_cast<double>(FVector::Dist2D(Punto, Vicino.Actor->GetActorLocation())));
                if (Distanza > Spazio) { Spazio = Distanza; Migliore = Punto; }
                if (Spazio >= 400.) return Migliore;
            }
        }
        return Migliore;
    }

    bool OssaVisibili(const AGolaGameMode* GM)
    {
        if (GM->CurrentFloor != 70 || !GM->Walk(GM->Lair)) return false;
        const int32 Drago = GM->MajorBrainOf(70);
        return GM->Brains.IsValidIndex(Drago) && !GM->Brains[Drago].bAlive;
    }

    void Posa(AGolaGameMode* GM, int32 I, bool bPagina)
    {
        const FString Flag = bPagina ? FlagPagina(I) : FlagVerso(I);
        if (GM->Flags.Contains(Flag)) return;
        const FString K = FString(bPagina ? TEXT("pagina:") : TEXT("lore:verso:")) + FString::FromInt(I);
        if (Presente(GM, K)) return;
        const bool bOssa = bPagina && I == Strappata;
        const FVector Luogo = Posizione(GM, bOssa ? GM->Lair : GM->StairsUp);
        UStaticMesh* Modello = bPagina && !bOssa
            ? GolaNuovoModello(TEXT("Diario"), *FString::Printf(TEXT("P%02d_A"), I + 1))
            : nullptr;
        AActor* Oggetto = nullptr;
        if (Modello)
            Oggetto = GM->Prop(Modello, Luogo, FVector(1.f), FLinearColor(1.f, 1.f, 1.f, 0.f), false);
        if (!Oggetto && bPagina && GM->CubeMesh)
            Oggetto = GM->Prop(GM->CubeMesh, Luogo, FVector(0.38f, 0.26f, 0.015f), FLinearColor(0.85f, 0.71f, 0.44f), false);
        if (!Oggetto && !bPagina && GM->SphereMesh)
            Oggetto = GM->Prop(GM->SphereMesh, Luogo + FVector(0, 0, 35), FVector(0.18f), FLinearColor(0.32f, 0.67f, 0.92f), false);
        if (!Oggetto) return;
        // La luce appartiene al reperto e si spegne alla raccolta.
        UPointLightComponent* Luce = NewObject<UPointLightComponent>(Oggetto);
        Luce->SetupAttachment(Oggetto->GetRootComponent());
        Luce->SetAbsolute(false, false, true);
        Luce->SetCastShadows(false);
        Luce->SetIntensity(750.f);
        Luce->SetAttenuationRadius(340.f);
        Luce->SetLightColor(bPagina ? FLinearColor(1.f, 0.79f, 0.47f) : FLinearColor(0.35f, 0.76f, 1.f));
        Luce->RegisterComponent();
        Luce->SetWorldLocation(Luogo + FVector(0, 0, 82));
        const FString Etichetta = bPagina
            ? FString(bOssa ? TEXT("Le ossa del Lanternaio — Leggi il foglio strappato") : TEXT("Diario del Lanternaio — Leggi"))
            : FString(Fonte(I)) + (I == 6 ? TEXT(" — Leggi") : TEXT(" — Ascolta"));
        GM->Interactables.Add({Oggetto, K, Etichetta});
    }
}

int32 GolaPagineTotali()
{
    return static_cast<int32>(UE_ARRAY_COUNT(GolaNinna::Pagine));
}

FString GolaPagina(int32 I)
{
    if (I < 0 || I >= GolaPagineTotali()) return FString();
    return GolaNinna::Pagine[I];
}

FString GolaVerso(int32 I)
{
    if (I < 1 || I > GolaNinna::UltimoVerso) return FString();
    return GolaNinna::Versi[I - 1];
}

bool GolaSetteVersi(const AGolaGameMode* GM)
{
    if (!GM) return false;
    for (int32 I = 1; I <= GolaNinna::UltimoVerso; ++I)
        if (!GM->Flags.Contains(GolaNinna::FlagVerso(I))) return false;
    return true;
}

void GolaIndiziPiano(AGolaGameMode* GM)
{
    if (!GM || GM->CurrentFloor < 0 || GM->CurrentFloor > 100 || GM->FinFase != 0) return;
    if (GM->InInterior())
    {
        // La locanda crea due vecchi minatori. Uno diventa Tobia, l'altro resta un avventore.
        if (GM->InteriorKind == TEXT("inn") && !GolaNinna::Presente(GM, TEXT("ninna:tobia")))
        {
            for (FInteractable& Ospite : GM->Interactables)
            {
                if (Ospite.Kind != TEXT("avventore:Un vecchio minatore") || !IsValid(Ospite.Actor)) continue;
                Ospite.Kind = TEXT("ninna:tobia");
                Ospite.Label = TEXT("Parla con Tobia, il vecchio Discensore");
                break;
            }
        }
        return;
    }

    // A Soglia il seme entra già nel salvataggio prima della prima discesa.
    const int32 SemePartita = GolaNinna::Seme(GM);
    if (GM->CurrentFloor == 0)
    {
        for (FInteractable& Cartello : GM->Interactables)
        {
            if (Cartello.Kind == TEXT("luogo:servizio") && IsValid(Cartello.Actor)
                && Cartello.Label.StartsWith(TEXT("Cappella dei Sette Ceri — ")))
            {
                // Il nome prima del trattino resta quello della mappa. La seconda riga si legge sul posto.
                Cartello.Kind = TEXT("ninna:ceri");
                Cartello.Label += TEXT("\nSotto le candele leggi «Sette ceri, sette versi. Chi li canta tutti fa dormire il pozzo.»");
            }
        }
        return;
    }

    if (!GM->Walk(GM->StairsUp)) return;
    const GolaNinna::FScelta Indizi = GolaNinna::Scelta(SemePartita, GM->CurrentFloor);
    if (Indizi.Pagina != INDEX_NONE) GolaNinna::Posa(GM, Indizi.Pagina, true);
    if (Indizi.Verso != INDEX_NONE) GolaNinna::Posa(GM, Indizi.Verso, false);

    // La stanza del boss si chiude dopo cinque secondi. Il giocatore torna sulla casella Lair.
    if (GolaNinna::OssaVisibili(GM))
        GolaNinna::Posa(GM, GolaNinna::Strappata, true);
}

bool GolaIndizioUsa(AGolaGameMode* GM, const FString& K, AGolaCharacter* P)
{
    if (!GM || !P) return false;
    const bool bPagina = K.StartsWith(TEXT("pagina:"));
    const bool bCanto = K.StartsWith(TEXT("lore:verso:"));
    const bool bTobia = K == TEXT("ninna:tobia");
    const bool bCeri = K == TEXT("ninna:ceri");
    if (!bPagina && !bCanto && !bTobia && !bCeri) return false;
    if (GM->InDialogue() || GM->FinFase != 0) return true;

    // È il bersaglio appena scelto da Interact. Non si aggiungono elementi mentre Best è in uso.
    FInteractable* Scelto = nullptr;
    for (FInteractable& Voce : GM->Interactables)
    {
        if (Voce.Kind == K && IsValid(Voce.Actor) && Voce.Actor == GM->FocusActor.Get())
        {
            Scelto = &Voce;
            break;
        }
    }
    if (!Scelto) return true;
    if (bCeri)
    {
        if (GM->CurrentFloor != 0 || GM->InInterior()) return true;
        // E / A conserva la descrizione del servizio. L'iscrizione resta leggibile anche dopo il messaggio.
        FString Cartello, Descrizione;
        if (Scelto->Label.Split(TEXT("\n"), &Cartello, nullptr) && Cartello.Split(TEXT(" — "), nullptr, &Descrizione))
            GM->Msg(Descrizione);
        return true;
    }
    if (bTobia)
    {
        if (GM->CurrentFloor != 0 || GM->InteriorKind != TEXT("inn")) return true;
        GM->Flags.Add(GolaNinna::FlagVerso(1));
        const FString Ricordo = GM->Flags.Contains(GolaNinna::FlagPagina(GolaNinna::Strappata))
            ? TEXT("«Elia era il migliore di noi. Tu hai diritto di rimediare.»")
            : TEXT("«Ero in cordata con Elia. L'ultima notte dormì da una famiglia di Soglia. Quale, non lo so.»");
        GolaNinna::Lettura(GM, TEXT("ninna"), GolaNinna::Fonte(1),
            Ricordo + TEXT("\n«Sono sette. Io ne so uno. Mia nonna ne sapeva tre.»\n") + GolaVerso(1));
        return true;
    }

    if (GM->InInterior() || GM->CurrentFloor < 1 || GM->CurrentFloor > 100) return true;
    const FString Prefisso = bPagina ? TEXT("pagina:") : TEXT("lore:verso:");
    const FString Numero = K.Mid(Prefisso.Len());
    if (Numero.IsEmpty() || Numero.Len() > 2) return true;
    const int32 I = FCString::Atoi(*Numero);
    if (Numero != FString::FromInt(I)) return true;
    const FString Riga = bPagina ? GolaPagina(I) : GolaVerso(I);
    if (Riga.IsEmpty()) return true;
    if (bPagina && I == GolaNinna::Strappata)
    {
        if (!GolaNinna::OssaVisibili(GM)) return true;
    }
    else
    {
        const GolaNinna::FScelta Attesi = GolaNinna::Scelta(GolaNinna::Seme(GM), GM->CurrentFloor);
        if (I != (bPagina ? Attesi.Pagina : Attesi.Verso)) return true;
    }
    const FString Flag = bPagina ? GolaNinna::FlagPagina(I) : GolaNinna::FlagVerso(I);
    if (UPointLightComponent* Luce = Scelto->Actor->FindComponentByClass<UPointLightComponent>())
        Luce->SetVisibility(false);
    Scelto->Actor->SetActorHiddenInGame(true);
    Scelto->Actor->SetActorEnableCollision(false);
    Scelto->Kind = TEXT("letta");
    GM->FocusActor.Reset();
    if (GM->Flags.Contains(Flag)) return true;
    GM->Flags.Add(Flag);
    if (bPagina)
    {
        P->AddXP(40);
        GolaNinna::Lettura(GM, TEXT("pagina"), TEXT("Diario del Lanternaio"), Riga);
    }
    else
    {
        const bool bGesso = I == 7 && GM->World.Onore >= 0.f && !GM->Flags.Contains(TEXT("mira_morta"));
        GolaNinna::Lettura(GM, TEXT("ninna"), GolaNinna::Fonte(I), GolaNinna::Ascolto(I, bGesso));
    }
    return true;
}

void GolaIndizioDialogo(AGolaGameMode* GM, const FString& K, AGolaCharacter* P)
{
    if (!GM || !P || GM->FinFase != 0) return;
    // Qui niente menu né modifiche alle interazioni. Il chiamante prosegue con lo scambio normale.
    if (GM->CurrentFloor == 0)
    {
        if (GM->InteriorKind == TEXT("inn") && !GM->Flags.Contains(GolaNinna::FlagVerso(1))
            && (K == TEXT("avventore:Tobia") || ((K == TEXT("inn") || K == TEXT("avventore:Un vecchio minatore")) && !GolaNinna::Presente(GM, TEXT("ninna:tobia")))))
        {
            // Anche se il modello del minatore manca, Tobia si sente dal banco.
            GM->Flags.Add(GolaNinna::FlagVerso(1));
            GM->Msg(FString(TEXT("Tobia, dal fondo della locanda. «Sono sette. Io ne so uno. Mia nonna ne sapeva tre.» ")) + GolaVerso(1));
        }
        const bool bVisita = K == TEXT("door:casa_mia") && !GM->InInterior() && GM->DeepestFloor >= 10;
        const bool bFamiglia = GM->InteriorKind == TEXT("casa_mia")
            && (K == TEXT("fam_sorella") || K == TEXT("fam_neonato"));
        if ((bVisita || bFamiglia) && GM->DeepestFloor >= 5 && !GM->Flags.Contains(GolaNinna::FlagVerso(2)))
        {
            const bool bRicordo = GM->FamPath == 2 || GM->Flags.Contains(TEXT("mira_morta"))
                || GM->Flags.Contains(TEXT("mira_strada")) || GM->Flags.Contains(TEXT("mira_pugnalata"));
            GM->Flags.Add(GolaNinna::FlagVerso(2));
            GM->Msg(FString(bRicordo ? TEXT("Ti torna in mente la voce di Mira, accanto alla culla. ")
                : TEXT("Mira canta piano ad Abel. ")) + GolaVerso(2));
        }
    }
    if (GM->Flags.Contains(GolaNinna::FlagVerso(6))) return;
    // Il premio della resa resta quello scelto al piano 69 anche se cambia il karma.
    // Una partita precedente senza scelta registrata può recuperare il verso uscendo.
    const bool bMorrigan = GM->CurrentFloor == 69 && GM->Flags.Contains(TEXT("velluto_vinto"))
        && !GM->Flags.Contains(TEXT("velluto_corone"))
        && (GM->Flags.Contains(TEXT("morrigan_risparmiata")) || GM->World.Onore >= 0.f)
        && (K == TEXT("stairs_down") || K == TEXT("stairs_up") || K == TEXT("return") || K == TEXT("morrigan_risparmiata"));
    // Questo evento va passato solo dopo la liberazione effettiva, mai alla semplice rivolta.
    const bool bYsmera = K == TEXT("ysmera_liberata") && GM->World.Onore < 0.f
        && GM->CurrentFloor == 0 && GM->Flags.Contains(TEXT("ysmera_liberata"));
    if (bMorrigan || bYsmera)
    {
        GM->Flags.Add(GolaNinna::FlagVerso(6));
        GM->Msg(FString(bMorrigan ? TEXT("Morrigan. ") : TEXT("Ysmera. "))
            + TEXT("«Il settimo non lo canta nessuno da mille anni.» ") + GolaVerso(6));
    }
}

#if !UE_BUILD_SHIPPING
int32 GolaPianoPrimaPagina(AGolaGameMode* GM)
{
    const int32 Seme = GolaNinna::Seme(GM);
    for (int32 Piano = 1; Piano <= 10; ++Piano)
        if (GolaNinna::Scelta(Seme, Piano).Pagina == 0) return Piano;
    return INDEX_NONE;
}
#endif
