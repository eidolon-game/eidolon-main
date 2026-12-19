#include "../Source/LaGola/GolaPassoGriglia.h"
#include <cassert>
#include <cstdio>

int main()
{
    // Larghezza 5. Da 0 la strada svolta a 3, poi a 13 e a 12.
    const int Via[] = {0, 0, 1, 2, -1, -1, -1, -1, 3, -1, -1, -1, 13, 8, 14};
    const auto Passo = [&](int A, int B) { return GolaPassoGriglia(Via, 15, A, B); };
    assert(Passo(0, 0) == -1);
    assert(Passo(0, 1) == 1);
    assert(Passo(0, 2) == 2);
    assert(Passo(0, 12) == 3);
    assert(Passo(1, 8) == 3);
    assert(Passo(2, 8) == 3);
    assert(Passo(3, 12) == 13);
    assert(Passo(8, 12) == 13);
    assert(Passo(0, 14) == -1);
    assert(Passo(0, 15) == -1);
    assert(Passo(0, 4) == -1);
    const int Retta[] = {1, 2, 3, 4, 4};
    assert(GolaPassoGriglia(Retta, 5, 4, 0) == 1);
    std::puts("PASS 12 percorsi, svolte e casi limite");
}
