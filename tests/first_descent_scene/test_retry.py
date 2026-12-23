"""Exercise the room's HUD strings without loading Unreal or a campaign profile."""
from itertools import product
import os
from pathlib import Path
import subprocess
import tempfile
import unittest

SRC = Path(__file__).resolve().parents[2] / "Source/Eidolon"

HARNESS = r"""
#include "UI/EidolonDescentLayout.h"
#include <iostream>
#include <string>
#define TEXT(value) value
using FString = std::string;

#if UE_BUILD_DEVELOPMENT
struct UFirstDescentSceneComponent {};
#endif
struct Pawn {
    bool Scene, Dead;
    bool IsDefeated() const { return Dead; }
    template<class T> T* FindComponentByClass() const {
        static T instance;
        return Scene ? &instance : nullptr;
    }
};
struct Objective { FString GetPrompt() const { return "objective"; } };

void draw(const Pawn& Player, bool bItalian) {
    const auto Grid = EidolonLayout::Arrange(1280,720);
    const float Scale=Grid.Scale, Width=Grid.Width, Unit=23*Scale, Middle=640;
    const int Ink=0, Gold=1, Ivory=2;
    const Objective Mode{};
    const FString Bearing="direction";
    auto DrawRect=[](int, float, float, float, float) {};
    auto Label=[](FString text, float, float, int, float) { std::cout << text << '\n'; };
    // HUD
}
int main() {
    for (bool scene : {false,true}) for (bool dead : {false,true}) for (bool it : {false,true}) {
        draw({scene,dead}, it);
        std::cout << "---\n";
    }
}
"""


class Retry(unittest.TestCase):
    def test_room_and_campaign(self):
        hud = (SRC / "EidolonArenaHUD.cpp").read_text(encoding="utf-8")
        start = hud.index("const float Left = Grid.CardX")
        end = hud.index("const float LetterHeight", start)
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "hud.cpp"
            src.write_text(HARNESS.replace("// HUD", hud[start:end]), encoding="utf-8")
            exe = src.with_suffix(".exe" if os.name == "nt" else "")
            for dev in (0, 1):
                subprocess.run([os.environ.get("CXX", "c++"), "-std=c++17", "-Wall", "-Wextra", "-Werror",
                                f"-DUE_BUILD_DEVELOPMENT={dev}", "-I", SRC, src, "-o", exe], cwd=tmp, check=True)
                reports = subprocess.check_output([exe], text=True).split("---\n")
                self.assertEqual(len(reports), 9)
                for (attached, dead, it), text in zip(product((False, True), repeat=3), reports):
                    scene = dev and attached
                    with self.subTest(dev=dev, attached=attached, dead=dead, it=it):
                        self.assertIn("Pausa" if it else "Pause", text)
                        if scene and dead:
                            self.assertCountEqual(text.splitlines(), [
                                "Sconfitta" if it else "Defeated",
                                "P / Menu  Pausa" if it else "P / Menu  Pause",
                                "R / Y  Riparti dall'ingresso" if it else "R / Y  Restart at the entrance",
                            ])
                            continue
                        for prompt in ("objective", "direction", "E / X"):
                            self.assertIn(prompt, text)
                        if dead:
                            self.assertIn("Riprendi dal salvataggio" if it else "Retry checkpoint", text)
                        elif scene:
                            self.assertIn("Spada" if it else "Sword", text)
                            self.assertNotIn("Pesante" if it else "Heavy", text)
                        else:
                            self.assertIn("Pesante" if it else "Heavy", text)


if __name__ == "__main__":
    unittest.main()
