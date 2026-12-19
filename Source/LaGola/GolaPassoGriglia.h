#pragma once

// I predecessori sono quelli della visita per caselle ortogonali.
// Invertendo il percorso conserva solo i primi tre passi. Sul rettilineo
// guarda avanti, ma alla prima svolta punta al centro della curva.
inline int GolaPassoGriglia(const int* Precedente, int Conteggio, int Inizio, int Fine)
{
    if (!Precedente || Inizio < 0 || Inizio >= Conteggio || Fine < 0 || Fine >= Conteggio)
        return -1;
    int Primo = -1, Secondo = -1, Terzo = -1;
    int Attuale = Fine;
    for (int Restano = Conteggio; Attuale != Inizio; --Restano)
    {
        if (!Restano || Attuale < 0 || Attuale >= Conteggio) return -1;
        Terzo = Secondo;
        Secondo = Primo;
        Primo = Attuale;
        Attuale = Precedente[Attuale];
    }
    const int Direzione = Primo - Inizio;
    if (Secondo < 0 || Secondo - Primo != Direzione) return Primo;
    return Terzo >= 0 && Terzo - Secondo == Direzione ? Terzo : Secondo;
}
