#include "GolaAtelier.h"
#include "GolaAppearance.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Animation/MorphTarget.h"

namespace GolaAtelier
{
const TArray<FCampo>& Scheda(int32 Pagina)
{
    static const TArray<FCampo> Pagine[] = {
        {   // Origine
            { TEXT("Specie"), TEXT("Specie"), {TEXT("Umano"), TEXT("Elfo"), TEXT("Orco"), TEXT("Nano"), TEXT(""), TEXT("Demone"), TEXT("Elfo scuro")} },
            { TEXT("ProfiloAtelier"), TEXT("Profilo"), {TEXT("I"), TEXT("II"), TEXT("III"), TEXT("IV"), TEXT("V")} },
            { TEXT("Sesso"), TEXT("Base"), {TEXT("Femminile"), TEXT("Maschile"), TEXT("Neutra")} },
            { TEXT("Voce"), TEXT("Voce"), {TEXT("Grave"), TEXT("Media"), TEXT("Chiara"), TEXT("Acuta")} },
            { TEXT("Altezza"), TEXT("Statura"), {} },
            { TEXT("Eta"), TEXT("Segni del tempo"), {} },
        },
        {   // Corpo
            { TEXT("Altezza"), TEXT("Statura"), {} },
            { TEXT("Corporatura"), TEXT("Corporatura"), {} },
            { TEXT("Grasso"), TEXT("Massa grassa"), {} },
            { TEXT("Muscoli"), TEXT("Muscolatura"), {} },
            { TEXT("Spalle"), TEXT("Spalle"), {} },
            { TEXT("Deltoidi"), TEXT("Deltoidi"), {} },
            { TEXT("Braccia"), TEXT("Bicipiti"), {} },
            { TEXT("Torace"), TEXT("Profondità torace"), {} },
            { TEXT("Seno"), TEXT("Volume seno"), {} },
            { TEXT("Seno_Base"), TEXT("Ampiezza seno"), {} },
            { TEXT("Seno_Altezza"), TEXT("Altezza seno"), {} },
            { TEXT("Vita"), TEXT("Girovita"), {} },
            { TEXT("Fianchi"), TEXT("Fianchi"), {} },
            { TEXT("Glutei"), TEXT("Proiezione glutei"), {} },
            { TEXT("Glutei_Altezza"), TEXT("Altezza glutei"), {} },
            { TEXT("Cosce"), TEXT("Cosce"), {} },
            { TEXT("Polpacci"), TEXT("Polpacci"), {} },
            { TEXT("Collo"), TEXT("Collo"), {} },
            { TEXT("Mani"), TEXT("Mani"), {} },
            { TEXT("Piedi"), TEXT("Piedi"), {} },
        },
        {   // Volto
            { TEXT("NasoPreset"), TEXT("Profilo nasale"), {TEXT("Naturale"), TEXT("All’insù"), TEXT("Discendente"), TEXT("Alla francese"), TEXT("Aquilino"), TEXT("Storto")} },
            { TEXT("Naso_Lungo"), TEXT("Lunghezza naso"), {} },
            { TEXT("Naso_Largo"), TEXT("Larghezza naso"), {} },
            { TEXT("Naso_Ponte"), TEXT("Ponte nasale"), {} },
            { TEXT("Naso_Punta"), TEXT("Punta del naso"), {} },
            { TEXT("Naso_Sporge"), TEXT("Sporgenza naso"), {} },
            { TEXT("Naso_Narici"), TEXT("Narici"), {} },
            { TEXT("Naso_Deviazione"), TEXT("Deviazione naso"), {} },
            { TEXT("Mascella_Larga"), TEXT("Mascella"), {} },
            { TEXT("Zigomi"), TEXT("Zigomi"), {} },
            { TEXT("Mento_Lungo"), TEXT("Lunghezza mento"), {} },
            { TEXT("Mento_Sporge"), TEXT("Profilo mento"), {} },
            { TEXT("Mento_Fossetta"), TEXT("Fossetta"), {} },
            { TEXT("Guance"), TEXT("Guance"), {} },
            { TEXT("Fronte_Alta"), TEXT("Fronte"), {} },
            { TEXT("Orecchie"), TEXT("Dimensione orecchie"), {} },
            { TEXT("Orecchie_Sporgenti"), TEXT("Apertura orecchie"), {} },
            { TEXT("PuntaElfica"), TEXT("Punta elfica"), {} },
            { TEXT("Eta"), TEXT("Segni del tempo"), {} },
        },
        {   // Tratti
            { TEXT("Occhi_Grandi"), TEXT("Dimensione occhi"), {} },
            { TEXT("Occhi_Distanti"), TEXT("Distanza occhi"), {} },
            { TEXT("Occhi_Alti"), TEXT("Altezza occhi"), {} },
            { TEXT("Occhi_Taglio"), TEXT("Taglio occhi"), {} },
            { TEXT("Occhi_Aperti"), TEXT("Palpebre"), {} },
            { TEXT("Occhi_Borse"), TEXT("Borse"), {} },
            { TEXT("Sopracciglia_Alte"), TEXT("Altezza sopracciglia"), {} },
            { TEXT("Sopracciglia_Angolo"), TEXT("Arco sopracciglia"), {} },
            { TEXT("Bocca_Larga"), TEXT("Larghezza bocca"), {} },
            { TEXT("Bocca_Alta"), TEXT("Altezza bocca"), {} },
            { TEXT("Bocca_Angoli"), TEXT("Angoli della bocca"), {} },
            { TEXT("Labbro_Sopra"), TEXT("Labbro superiore"), {} },
            { TEXT("Labbro_Sotto"), TEXT("Labbro inferiore"), {} },
        },
        {   // Parti
            { TEXT("Cintura"), TEXT("Cintura"), {TEXT("Nessuna"), TEXT("Ambra"), TEXT("Acciaio"), TEXT("Granato"), TEXT("Giada"), TEXT("Ametista")} },
            { TEXT("Capelli"), TEXT("Capelli"), {TEXT("Rasati"), TEXT("Treccia"), TEXT("Corti"), TEXT("Coda"), TEXT("Lunghi"), TEXT("Afro"), TEXT("Corti I"), TEXT("Corti II"), TEXT("Onde"), TEXT("Raccolti"), TEXT("Treccia elfica"), TEXT("Chignon"), TEXT("Selvaggi"), TEXT("Caschetto"), TEXT("Spettinati")} },
            { TEXT("Sopr"), TEXT("Sopracciglia"), {TEXT("I"), TEXT("II"), TEXT("III"), TEXT("IV"), TEXT("V")} },
            { TEXT("Barba"), TEXT("Barba"), {TEXT("Nessuna"), TEXT("Fauno"), TEXT("Incolta"), TEXT("Vichinga"), TEXT("Baffi"), TEXT("Barba e baffi")} },
            { TEXT("Corna"), TEXT("Corna"), {TEXT("Nessuna"), TEXT("Ariete della Cenere"), TEXT("Lame del Vespro"), TEXT("Corona di Vetro"), TEXT("Palchi del Rovo"), TEXT("Spira del Custode")} },
            { TEXT("CornaLung"), TEXT("Dimensione corna"), {} },
            { TEXT("Zanne"), TEXT("Zanne"), {TEXT("Nessuna"), TEXT("I"), TEXT("II"), TEXT("III"), TEXT("IV"), TEXT("V")} },
            { TEXT("Orecchini"), TEXT("Orecchini"), {TEXT("Nessuno"), TEXT("I"), TEXT("II"), TEXT("III"), TEXT("IV"), TEXT("V")} },
            { TEXT("Diadema"), TEXT("Diadema"), {TEXT("Nessuno"), TEXT("I"), TEXT("II"), TEXT("III"), TEXT("IV"), TEXT("V")} },
            { TEXT("Abito"), TEXT("Abito"), {TEXT("Tunica"), TEXT("Farsetto"), TEXT("Tonaca")} },
            { TEXT("Guanti"), TEXT("Guanti"), {TEXT("Senza"), TEXT("Cuoio")} },
            { TEXT("Cappuccio"), TEXT("Cappuccio"), {TEXT("Abbassato"), TEXT("Alzato")} },
            { TEXT("MostraElmo"), TEXT("Elmo in vista"), {TEXT("No"), TEXT("Sì")} },
        },
        {   // Tinte
            { TEXT("Pelle_R"), TEXT("Incarnato · Rosso"), {} },
            { TEXT("Pelle_G"), TEXT("Incarnato · Verde"), {} },
            { TEXT("Pelle_B"), TEXT("Incarnato · Blu"), {} },
            { TEXT("Iride_R"), TEXT("Iride · Rosso"), {} },
            { TEXT("Iride_G"), TEXT("Iride · Verde"), {} },
            { TEXT("Iride_B"), TEXT("Iride · Blu"), {} },
            { TEXT("Chioma_R"), TEXT("Capelli e barba · Rosso"), {} },
            { TEXT("Chioma_G"), TEXT("Capelli e barba · Verde"), {} },
            { TEXT("Chioma_B"), TEXT("Capelli e barba · Blu"), {} },
            { TEXT("Stoffa_R"), TEXT("Tessuto · Rosso"), {} },
            { TEXT("Stoffa_G"), TEXT("Tessuto · Verde"), {} },
            { TEXT("Stoffa_B"), TEXT("Tessuto · Blu"), {} },
            { TEXT("Cuoio_R"), TEXT("Cuoio · Rosso"), {} },
            { TEXT("Cuoio_G"), TEXT("Cuoio · Verde"), {} },
            { TEXT("Cuoio_B"), TEXT("Cuoio · Blu"), {} },
        },
    };
    return Pagine[FMath::Clamp(Pagina, 0, 5)];
}

namespace
{
    // Ordine del selettore. La Fata è riservata ai personaggi non giocanti.
    constexpr EGolaSpecie Specie[] = {EGolaSpecie::Umano, EGolaSpecie::Elfo, EGolaSpecie::ElfoScuro,
        EGolaSpecie::Orco, EGolaSpecie::Nano, EGolaSpecie::Demone};
    int32 Posizione(EGolaSpecie Tipo)
    {
        for (int32 I = 0; I < 6; ++I) if (Specie[I] == Tipo) return I;
        return 0;
    }

    // Mantiene gli indici ed i campi usati dal vecchio corpo anche quando si carica un salvataggio.
    constexpr int32 Capelli[] = {14,6,1,5,4,3,2,0,7,11,8,9,10,13,12};
    constexpr int32 Barbe[] = {0,3,5,1,2,4};
    const FString& CampoBase(const FString& Nome)
    {
        static const TMap<FString, FString> Alias = {
            { TEXT("Mascella_Larga"), TEXT("Mascella") }, { TEXT("Mento_Sporge"), TEXT("Mento") },
            { TEXT("Naso_Lungo"), TEXT("Naso") }, { TEXT("Naso_Largo"), TEXT("NasoLargo") },
            { TEXT("Occhi_Grandi"), TEXT("Occhi") }, { TEXT("Occhi_Distanti"), TEXT("OcchiDist") },
            { TEXT("Bocca_Larga"), TEXT("Bocca") }, { TEXT("Fronte_Alta"), TEXT("Fronte") },
            { TEXT("Sopr"), TEXT("Sopracciglia") }
        };
        if (const FString* Trovato = Alias.Find(Nome)) return *Trovato;
        return Nome;
    }

    bool CursoreNuovo(const FString& Nome)
    {
        return Nome == TEXT("Deltoidi") || Nome == TEXT("Seno_Base") || Nome == TEXT("Seno_Altezza")
            || Nome == TEXT("Glutei_Altezza") || Nome == TEXT("Naso_Deviazione") || Nome == TEXT("PuntaElfica");
    }

    int32 Massimo(const FString& Nome)
    {
        if (Nome == TEXT("ProfiloAtelier")) return 4;
        if (Nome == TEXT("NasoPreset") || Nome == TEXT("Cintura") || Nome == TEXT("Zanne")
            || Nome == TEXT("Orecchini") || Nome == TEXT("Diadema")) return 5;
        if (Nome == TEXT("Abito")) return 2;
        if (Nome == TEXT("Cappuccio") || Nome == TEXT("Guanti")) return 1;
        return INDEX_NONE;
    }

    FLinearColor DaRGB(uint32 RGB)
    {
        return FLinearColor::FromSRGBColor(FColor((RGB >> 16) & 255, (RGB >> 8) & 255, RGB & 255));
    }

    void Colora(FGolaAppearance& A, const FString& Nome, uint32 RGB)
    {
        // I 24 bit di un colore sRGB sono interi rappresentabili esattamente in un float.
        if (Nome == TEXT("Pelle")) A.Pelle = DaRGB(RGB);
        else if (Nome == TEXT("Iride")) A.OcchiColore = DaRGB(RGB);
        else if (Nome == TEXT("Chioma")) A.CapelliColore = DaRGB(RGB);
        else A.Tratti.Add(Nome, static_cast<float>(RGB));
    }

    bool Canale(const FString& Nome)
    {
        return Nome.EndsWith(TEXT("_R")) || Nome.EndsWith(TEXT("_G")) || Nome.EndsWith(TEXT("_B"));
    }
}

bool Attivo(const FGolaAppearance& A)
{
    return A.Tratti.Contains(TEXT("ProfiloAtelier"));
}

FLinearColor Tinta(const FGolaAppearance& A, const FString& Campo)
{
    if (Campo == TEXT("Pelle")) return A.Pelle;
    if (Campo == TEXT("Iride")) return A.OcchiColore;
    if (Campo == TEXT("Chioma")) return A.CapelliColore;
    const float* Codice = A.Tratti.Find(Campo);
    if (Codice && FMath::IsFinite(*Codice)) return DaRGB(static_cast<uint32>(FMath::Clamp(*Codice, 0.f, 16777215.f)));
    return DaRGB(Campo == TEXT("Cuoio") ? 0x755545 : 0x435365);
}

float Valore(const FGolaAppearance& A, const FString& Campo)
{
    if (Canale(Campo))
    {
        const FColor RGB = Tinta(A, Campo.LeftChop(2)).ToFColor(true);
        return (Campo.EndsWith(TEXT("_R")) ? RGB.R : Campo.EndsWith(TEXT("_G")) ? RGB.G : RGB.B) / 255.f;
    }
    if (Campo == TEXT("Capelli") || Campo == TEXT("Barba"))
    {
        const bool bCapelli = Campo == TEXT("Capelli");
        const int32* Indici = bCapelli ? Capelli : Barbe;
        for (int32 I = 0; I < (bCapelli ? 15 : 6); ++I)
            if (Indici[I] == (bCapelli ? A.Capelli : A.Barba)) return static_cast<float>(I);
        return 0.f;
    }
    if (Campo == TEXT("Corna")) return static_cast<float>(FMath::Clamp(A.Corna, 0, 5));
    const int32 Max = Massimo(Campo);
    if (Max >= 0) return FMath::Clamp(A.Tratti.FindRef(Campo), 0.f, static_cast<float>(Max));
    if (CursoreNuovo(Campo))
    {
        const float* V = A.Tratti.Find(Campo);
        return V ? FMath::Clamp(*V, 0.f, 1.f) : .5f;
    }
    return FGolaCreator::Get(A, CampoBase(Campo));
}

int32 Indice(const FGolaAppearance& A, const FString& Campo)
{
    return FMath::RoundToInt(Valore(A, Campo));
}

void Imposta(FGolaAppearance& A, const FString& Campo, float V)
{
    if (!FMath::IsFinite(V)) return;
    if (Canale(Campo))
    {
        const FString Nome = Campo.LeftChop(2);
        FColor RGB = Tinta(A, Nome).ToFColor(true);
        const uint8 Byte = static_cast<uint8>(FMath::RoundToInt(FMath::Clamp(V, 0.f, 1.f) * 255.f));
        if (Campo.EndsWith(TEXT("_R"))) RGB.R = Byte;
        else if (Campo.EndsWith(TEXT("_G"))) RGB.G = Byte;
        else RGB.B = Byte;
        Colora(A, Nome, (uint32(RGB.R) << 16) | (uint32(RGB.G) << 8) | uint32(RGB.B));
        return;
    }
    const int32 I = FMath::RoundToInt(V);
    if (Campo == TEXT("ProfiloAtelier")) { Profilo(A, I); return; }
    if (Campo == TEXT("Capelli")) { A.Capelli = Capelli[FMath::Clamp(I, 0, 14)]; return; }
    if (Campo == TEXT("Barba")) { A.Barba = Barbe[FMath::Clamp(I, 0, 5)]; return; }
    if (Campo == TEXT("Sesso")) { A.Sesso = static_cast<EGolaSesso>(FMath::Clamp(I, 0, 2)); return; }
    const int32 Max = Massimo(Campo);
    if (Max >= 0) A.Tratti.Add(Campo, static_cast<float>(FMath::Clamp(I, 0, Max)));
    else if (CursoreNuovo(Campo)) A.Tratti.Add(Campo, FMath::Clamp(V, 0.f, 1.f));
    else FGolaCreator::Set(A, CampoBase(Campo), V);
}

void Profilo(FGolaAppearance& A, int32 IndiceProfilo)
{
    const int32 P = FMath::Clamp(IndiceProfilo, 0, 4);
    const int32 S = Posizione(A.Specie);
    A.Specie = Specie[S];
    A.Tratti.Add(TEXT("ProfiloAtelier"), static_cast<float>(P));
    A.VoltoBase = 0;
    // Si azzerano solo i controlli dell'atelier. Nome, voce, elmo e metadati restano al giocatore.
    for (int32 Pagina = 1; Pagina <= 4; ++Pagina)
        for (const FCampo& Riga : Scheda(Pagina))
            if (Riga.Nome != TEXT("MostraElmo")) Imposta(A, Riga.Nome, Riga.Opzioni.IsEmpty() ? .5f : 0.f);

    struct FBase { const TCHAR* Nome; int32 Dati[5]; bool bScelta; };
    static constexpr FBase Basi[] = {
        { TEXT("Sesso"), { 0, 1, 0, 1, 2 }, true },
        { TEXT("NasoPreset"), { 3, 4, 1, 5, 2 }, true },
        { TEXT("Capelli"), { 1, 2, 10, 7, 11 }, true },
        { TEXT("Sopr"), { 0, 1, 2, 3, 4 }, true },
        { TEXT("Cintura"), { 1, 2, 3, 4, 5 }, true },
        { TEXT("Barba"), { 0, 0, 0, 5, 0 }, true },
        { TEXT("Abito"), { 1, 0, 1, 1, 0 }, true },
        { TEXT("Altezza"), { 55, 75, 60, 42, 50 }, false },
        { TEXT("Muscoli"), { 43, 100, 36, 74, 35 }, false },
        { TEXT("Grasso"), { 35, 29, 44, 86, 17 }, false },
        { TEXT("Vita"), { 29, 39, 12, 76, 38 }, false },
        { TEXT("Fianchi"), { 64, 47, 94, 58, 43 }, false },
        { TEXT("Glutei"), { 64, 50, 100, 58, 39 }, false },
        { TEXT("Seno"), { 59, 0, 100, 0, 17 }, false },
        { TEXT("Seno_Base"), { 58, 50, 84, 50, 50 }, false },
        { TEXT("Cosce"), { 57, 71, 82, 72, 41 }, false },
        { TEXT("Spalle"), { 45, 75, 47, 62, 46 }, false },
        { TEXT("Eta"), { 13, 21, 17, 68, 31 }, false },
        { TEXT("Deltoidi"), { 50, 68, 50, 50, 50 }, false },
        { TEXT("Braccia"), { 50, 78, 50, 50, 50 }, false },
    };
    for (const FBase& Base : Basi)
        Imposta(A, Base.Nome, Base.Dati[P] / (Base.bScelta ? 1.f : 100.f));

    struct FOrigine { const TCHAR* Nome; int32 Dati[6]; };
    static constexpr FOrigine Origini[] = {
        { TEXT("PuntaElfica"), { 0, 80, 92, 12, 0, 52 } },
        { TEXT("Mascella_Larga"), { 46, 43, 47, 86, 68, 56 } },
        { TEXT("Occhi_Taglio"), { 50, 72, 80, 47, 43, 65 } },
        { TEXT("Zigomi"), { 53, 75, 81, 62, 53, 70 } },
        { TEXT("Collo"), { 50, 50, 50, 76, 76, 50 } },
    };
    for (const FOrigine& Origine : Origini)
        Imposta(A, Origine.Nome, Origine.Dati[S] / 100.f);
    if (A.Specie == EGolaSpecie::Nano) { A.Corporatura = .65f; A.Spalle += .08f; }
    if (A.Specie == EGolaSpecie::Orco) { A.Spalle += .09f; A.Muscoli = FMath::Min(1.f, A.Muscoli + .12f); }
    A.Corna = A.Specie == EGolaSpecie::Demone ? P + 1 : 0;
    Imposta(A, TEXT("Zanne"), A.Specie == EGolaSpecie::Orco ? float(P + 1) : 0.f);
    Imposta(A, TEXT("Orecchini"), P == 0 ? float(S % 5 + 1) : 0.f);
    Imposta(A, TEXT("Diadema"), P == 4 ? float(S % 5 + 1) : 0.f);

    static constexpr uint32 Pelle[] = { 0xfff5ee, 0xfff1de, 0x968caa, 0x9fba82, 0xf3d9c1, 0xd57c78 };
    static constexpr uint32 Iride[] = { 0xb8e4fa, 0xffd999, 0xd4e0ff, 0xb8edc1, 0xb2cfff, 0xffbd74 };
    static constexpr uint32 Chioma[] = { 0xa17153, 0x674337, 0xefc796, 0x372b26, 0xc2b9ae };
    static constexpr uint32 Argento[] = { 0xecded2, 0xaeaab6, 0xf5e9d8, 0xafa0a3, 0xebedef };
    static constexpr uint32 Stoffa[6][5] = {
        { 0x435365, 0x575756, 0x80445e, 0x53696c, 0x614633 },
        { 0x47645a, 0x36675c, 0x507576, 0x665c39, 0x365764 },
        { 0x574362, 0x402e52, 0x783e68, 0x393452, 0x534167 },
        { 0x71523c, 0x4f5c46, 0x673c35, 0x584136, 0x64583f },
        { 0x85442a, 0x644832, 0x445a64, 0x544231, 0x9a722f },
        { 0x62273a, 0x5b2526, 0x892c3d, 0x523243, 0x3d303b },
    };
    Colora(A, TEXT("Pelle"), Pelle[S]);
    Colora(A, TEXT("Iride"), Iride[S]);
    Colora(A, TEXT("Chioma"), A.Specie == EGolaSpecie::ElfoScuro ? Argento[P] : Chioma[P]);
    Colora(A, TEXT("Stoffa"), Stoffa[S][P]);
    Colora(A, TEXT("Cuoio"), 0x755545);
}

void Inizia(FGolaAppearance& A, bool bSpecchio)
{
    if (Attivo(A)) return;
    if (!bSpecchio) { Profilo(A, 0); return; }
    // Al primo accesso allo specchio non si sostituiscono i lineamenti del vecchio salvataggio.
    A.Tratti.Add(TEXT("ProfiloAtelier"), 0.f);
    if (!A.Tratti.Contains(TEXT("PuntaElfica")))
        A.Tratti.Add(TEXT("PuntaElfica"), A.Specie == EGolaSpecie::Elfo || A.Specie == EGolaSpecie::ElfoScuro ? .85f : 0.f);
}

void CambiaSpecie(FGolaAppearance& A, int32 Direzione)
{
    A.Specie = Specie[(Posizione(A.Specie) + (Direzione < 0 ? 5 : 1)) % 6];
    Profilo(A, Indice(A, TEXT("ProfiloAtelier")));
}

void Casuale(FGolaAppearance& A)
{
    A.Specie = Specie[FMath::RandRange(0, 5)];
    Profilo(A, FMath::RandRange(0, 4));
    for (int32 Pagina = 1; Pagina <= 3; ++Pagina)
        for (const FCampo& Riga : Scheda(Pagina))
            if (Riga.Opzioni.IsEmpty())
                Imposta(A, Riga.Nome, Valore(A, Riga.Nome) + FMath::FRandRange(-.1f, .1f));
    Imposta(A, TEXT("Capelli"), float(FMath::RandRange(0, 14)));
}

TMap<FName, float> Pesi(const FGolaAppearance& A)
{
    const auto Segno = [](float V) { return 2.f * V - 1.f; };
    const auto Pos = [](float V) { return FMath::Max(0.f, V); };
    const float M = Segno(A.Muscoli), G = Segno(A.Grasso), B = FMath::Clamp(A.Seno, 0.f, 1.f);
    const float Punta = Valore(A, TEXT("PuntaElfica"));
    const int32 Naso = Indice(A, TEXT("NasoPreset"));
    TMap<FName, float> Risultato;
    Risultato.Reserve(99);
    Risultato.Add(TEXT("Tratto_Nano"), A.Specie == EGolaSpecie::Nano ? 1.f : 0.f);
    Risultato.Add(TEXT("Tratto_Orco"), A.Specie == EGolaSpecie::Orco ? 1.f : 0.f);
    Risultato.Add(TEXT("Orecchio_Lama"), Punta);
    Risultato.Add(TEXT("Femminile"), A.Sesso == EGolaSesso::Femminile ? 1.f : 0.f);
    Risultato.Add(TEXT("Maschile"), A.Sesso == EGolaSesso::Maschile ? 1.f : 0.f);
    Risultato.Add(TEXT("Fisico_Atleta"), Pos(M));
    Risultato.Add(TEXT("Muscoli"), Pos(M) * .65f);
    Risultato.Add(TEXT("Gracile"), Pos(-M));
    Risultato.Add(TEXT("Pesante"), Pos(G) * .7f);
    Risultato.Add(TEXT("Magro"), Pos(-G));
    Risultato.Add(TEXT("Addome_Massa"), Pos(G));
    Risultato.Add(TEXT("Torso_Compatto"), Segno(A.Corporatura));
    Risultato.Add(TEXT("Spalle_Larghe"), Segno(A.Spalle) * .72f);
    Risultato.Add(TEXT("Deltoidi"), Segno(Valore(A, TEXT("Deltoidi"))));
    Risultato.Add(TEXT("Bicipiti"), Segno(A.Braccia));
    Risultato.Add(TEXT("Busto_Profondo"), Segno(A.Torace));
    Risultato.Add(TEXT("Vita_Larghezza"), Segno(A.Vita));
    Risultato.Add(TEXT("Fianchi_Ampiezza"), Segno(A.Fianchi));
    Risultato.Add(TEXT("Glutei_Proiezione"), FMath::Max(-.4f, Segno(A.Glutei)));
    Risultato.Add(TEXT("Glutei_Altezza"), Segno(Valore(A, TEXT("Glutei_Altezza"))));
    Risultato.Add(TEXT("Seno_Proiezione"), FMath::Pow(B, 1.65f));
    Risultato.Add(TEXT("Torace_Piatto"), Pos(1.f - 2.8f * B));
    Risultato.Add(TEXT("Seno_Altezza"), Segno(Valore(A, TEXT("Seno_Altezza"))) * B);
    Risultato.Add(TEXT("Seno_Base"), Segno(Valore(A, TEXT("Seno_Base"))) * B);
    Risultato.Add(TEXT("Cosce_Volume"), Segno(A.Cosce));
    Risultato.Add(TEXT("Polpacci_Volume"), Segno(A.Polpacci));
    Risultato.Add(TEXT("Collo_Grosso"), Segno(A.Collo));
    Risultato.Add(TEXT("Mani_Grandi"), Segno(A.Mani));
    Risultato.Add(TEXT("Piedi_Grandi"), Segno(A.Piedi));
    Risultato.Add(TEXT("Orecchie_Elfo"), Punta * 1.2f);
    Risultato.Add(TEXT("Orecchie_Grandi"), Segno(A.Orecchie));
    Risultato.Add(TEXT("Viso_Vecchio"), A.Eta * .9f);
    Risultato.Add(TEXT("Naso_Deviazione"), Segno(Valore(A, TEXT("Naso_Deviazione"))) + (Naso == 5 ? .83f : 0.f));
    Risultato.Add(TEXT("Naso_Francese"), Naso == 3 ? 1.f : 0.f);
    Risultato.Add(TEXT("Naso_Dorso"), Naso == 4 ? 1.f : 0.f);

    // Uno stesso cursore può pilotare un morph con segno e la coppia positivo/negativo di un altro pezzo.
    static constexpr float Inclinazione[] = {0.f, 1.f, -1.f, .49f, -.52f, 0.f};
    static constexpr float Ponte[] = {0.f, -.2f, .3f, -.48f, .65f, .25f};
    for (int32 Pagina = 2; Pagina <= 3; ++Pagina)
    {
        for (const FCampo& Riga : Scheda(Pagina))
        {
            const FString& Nome = Riga.Nome;
            float Peso = Segno(Nome == TEXT("NasoPreset") ? Naso / 100.f : Valore(A, Nome));
            if (Nome == TEXT("Naso_Punta")) Peso += Inclinazione[Naso];
            if (Nome == TEXT("Naso_Ponte")) Peso += Ponte[Naso];
            Risultato.Add(FName(*(Nome + TEXT("_P"))), FMath::Clamp(Peso, 0.f, 1.45f));
            Risultato.Add(FName(*(Nome + TEXT("_M"))), FMath::Clamp(-Peso, 0.f, 1.45f));
        }
    }
    return Risultato;
}

float PesoMorph(FName Nome, const TMap<FName, float>& Valori)
{
    const float* Peso = Valori.Find(Nome);
    if (!Peso)
    {
        // Alcuni FBX aggiungono il nome del deformante. Conservare il nome esatto sulla mesh.
        const FString Completo = Nome.ToString();
        for (int32 I = 0; I + 1 < Completo.Len() && !Peso; ++I)
            if (Completo[I] == '_' || Completo[I] == '.')
                Peso = Valori.Find(FName(*Completo + I + 1, FNAME_Find));
    }
    return Peso && FMath::IsFinite(*Peso) ? *Peso : 0.f;
}

int32 Applica(USkeletalMeshComponent* Parte, const TMap<FName, float>& Valori)
{
    if (!IsValid(Parte)) return 0;
    Parte->ClearMorphTargets();
    const USkeletalMesh* Mesh = Parte->GetSkeletalMeshAsset();
    if (!Mesh) return 0;
    int32 Applicati = 0;
    for (const UMorphTarget* Forma : Mesh->GetMorphTargets())
    {
        if (!Forma) continue;
        const FName Nome = Forma->GetFName();
        const float Peso = PesoMorph(Nome, Valori);
        if (!FMath::IsNearlyZero(Peso))
        {
            Parte->SetMorphTarget(Nome, Peso);
            ++Applicati;
        }
    }
    return Applicati;
}
}
