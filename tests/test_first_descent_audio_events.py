"""Compile the real damage and dodge bodies against small non-UE stand-ins.

Pass --s3 PATH_TO_105 to also check every ID against the separate S3 handoff.
"""
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "Source/Eidolon"
S3 = ROOT / "ContentSource/FirstDescentAudio/manifest.json"
S3_SHA = "adebb7d587930b796895dd2efabe2a1a36131df3b4a029f1bc2c0abf648baa4f"

STUBS = r"""
#include "Private/Audio/EidolonMinuteAudio.h"
#include <algorithm>
#include <cassert>
#include <iostream>

namespace FMath { using std::min; float Min(float A, float B) { return min(A, B); } }
struct FVector {
    FVector(float = 0, float = 0, float = 0) {}
    FVector GetSafeNormal2D() const { return {}; }
    bool IsNearlyZero() const { return true; }
    FVector operator*(float) const { return {}; }
    FVector operator+(FVector) const { return {}; }
};
struct Player {
    float Health = 100.f, Stamina = 100.f, InvulnerableTime = 0.f;
    bool bBlocking = false, Ground = true, Launched = false;
    bool IsDefeated() const { return Health <= 0.f; }
    Player* GetCharacterMovement() { return this; }
    bool IsMovingOnGround() const { return Ground; }
    void DisableMovement() { Ground = false; }
    FVector GetLastMovementInputVector() const { return {}; }
    FVector GetActorForwardVector() const { return {}; }
    void LaunchCharacter(FVector, bool, bool) { Launched = true; }
    void Dodge() DODGE_BODY
    float TakeDamage(float Amount) DAMAGE_BODY
};
"""

CHECKS = r"""
using namespace EidolonMinuteAudio;
int main()
{
    for (const auto& Item : Catalog) std::cout << Item.Event << ' ' << Item.Id << '\n';
    for (bool Guard : {false, true})
    for (bool Ground : {false, true})
    for (float Stamina : {0.f, 11.f, 12.f, 24.f, 25.f, 100.f})
    for (float Health : {1.f, 100.f})
    {
        Player P;
        P.Health = Health;
        P.Stamina = Stamina;
        P.bBlocking = Guard;
        P.Ground = Ground;
        Room R(1, 17);
        assert(R.Spawn(1, 68));
        const Action Strike{1, 68, 1};
        assert(R.PrepareBite(Strike).Count == 1);
        P.Dodge();
        const auto Roll = R.Dodge({1,17,1}, P.Launched);
        const bool Evaded = Ground && !Guard && Stamina >= 25.f;
        assert(Roll.Count == unsigned(Evaded));
        const float Before = P.Stamina;
        const float Applied = P.TakeDamage(12.f);
        const auto Hit = R.Bite(Strike, 12.f, Applied, P.Stamina < Before);
        const bool Blocked = Guard && Stamina >= 12.f;
        assert(Hit.Count == 1u + unsigned(!Evaded) + unsigned(Blocked));
        assert(Hit.Plays[0].Clip == Sound::Bite);
        if (Blocked) assert(Hit.Plays[1].Clip == Sound::Parry);
        if (!Evaded) {
            const auto& Damage = Hit.Plays[Hit.Count - 1];
            assert(Damage.Clip == Sound::Damage && Damage.At == Point::Kael);
            const float Fraction = Blocked ? (Health - P.Health) / 12.f : 1.f;
            assert(std::abs(Damage.Gain - .45f * Fraction) < 1.e-6f);
        }
        assert(!R.Bite(Strike, 12.f, Applied, Blocked).Count);
    }
}
"""


def method(code, signature):
    if code.count(signature) != 1:
        raise ValueError(f"Check extraction of {signature}")
    start = code.index("\n{", code.index(signature))
    return code[start:code.index("\n}", start) + 2]


class AudioEvents(unittest.TestCase):
    def test_combat_and_catalog(self):
        player = (SRC / "EidolonCharacter.cpp").read_text(encoding="utf-8")
        code = STUBS.replace("DODGE_BODY", method(player, "void AEidolonCharacter::Dodge()"))
        code = code.replace("DAMAGE_BODY", method(player, "float AEidolonCharacter::TakeDamage("))
        with tempfile.TemporaryDirectory() as work:
            source = Path(work) / "combat.cpp"
            source.write_text(code + CHECKS, encoding="utf-8")
            exe = source.with_suffix(".exe" if os.name == "nt" else "")
            subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-Wall", "-Wextra",
                            "-Werror", "-pedantic", "-I", SRC, source, "-o", exe], check=True)
            rows = subprocess.check_output([exe], text=True).splitlines()
        self.assertEqual(len(rows), 11)
        pairs = [tuple(row.split()) for row in rows]
        self.assertEqual(len({event for event, _ in pairs}), 11)
        self.assertEqual(len({name for _, name in pairs}), 11)
        if S3.exists():
            raw = S3.read_bytes()
            self.assertEqual(sha256(raw).hexdigest(), S3_SHA)
            self.assertEqual(pairs, [(cue["event"], cue["id"]) for cue in json.loads(raw)["cues"]])
            print("Matched 11 S3 events and IDs against", S3_SHA)


if __name__ == "__main__":
    if "--s3" in sys.argv:
        index = sys.argv.index("--s3")
        S3 = Path(sys.argv[index + 1]) / "ContentSource/FirstDescentAudio/manifest.json"
        if not S3.is_file():
            sys.exit(f"S3 manifest missing at {S3}")
        del sys.argv[index:index + 2]
    unittest.main()
