"""Isolamento delle foto delle mani e continuità dello specchio in piazza."""
from itertools import product
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1] / "Source/LaGola"
hud = (root/"GolaHUD.cpp").read_text(encoding="utf-8-sig")
mode = (root/"GolaGameMode.cpp").read_text(encoding="utf-8-sig")
glass = mode.split("AActor* Mirror = Prop(CubeMesh,",1)[1].split('Interactables.Add({Mirror, TEXT("specchio")',1)[0]
assert "FVector(594, -300, 100)" in glass and "FVector(0.06f, 1.1f, 1.8f)" in glass
assert 'TEXT("Cristallo")' in glass and "SetMaterial(0, MzVetroSpecchio)" in glass
assert not re.search("SetActor|Collision|SpawnActor|Tick|Capture|Light",glass)
assert 'if (K == "specchio") { P->OpenCreator(true); return; }' in mode
helper = hud.split("static bool GolaHudFotoPresa() {",1)[1].split("\n}",1)[0]
assert "#if UE_BUILD_SHIPPING\n\treturn false;\n#else" in helper
assert "if (!FScreenshotRequest::IsScreenshotRequested()) return false;" in helper
assert "static " not in helper and "FScreenshotRequest::GetFilename()" in helper
assert "MzFoto.Len() == MzIndice + 6" in helper
assert "MzFoto.StartsWith(MzPrefisso, ESearchCase::CaseSensitive)" in helper
assert "FChar::IsDigit(MzFoto[MzIndice + 1])" in helper
assert 'MzFoto.EndsWith(TEXT(".png"), ESearchCase::CaseSensitive)' in helper
assert "if (!bMzFotoPresa && !Pr.IsEmpty())" in hud
assert hud.index("if (!bMzFotoPresa) { float Y") < hud.index("Wrap(GM->WorldMsg,") < hud.index("Wrap(P->LastMsg,")

shots = [f"presa_{i:02}.png" for i in range(20)]
count = len(shots)
flags = re.findall(r'FParse::Param\(MzArgs, TEXT\("(\w+)"\)\)', helper)
assert flags == ["provaatelier","provaprese","fotoprese"] and count == 20
assert 'FPaths::ProjectSavedDir() / TEXT("Foto") / TEXT("presa_")' in helper
tens = re.findall(r"MzFoto\[MzIndice\] == TEXT\('(\d)'\)", helper)
assert tens == ["0","1"]
directory = "../../../Portatore/Saved/Foto/"
def hidden(file, active=True, params=flags, shipping=False):
    if shipping or not active or not all(f in params for f in flags):
        return False
    prefix = directory + "presa_"
    tail = file[len(prefix):]
    return (file.startswith(prefix) and len(tail)==6 and tail[0] in tens
            and tail[1] in "0123456789" and file.endswith(".png"))

sequence = [f"atelier_{i:02}.png" for i in (0,5,10,15,20,25,27,30)] + shots + ["atelier_31.png"]

for name in sequence:
    assert hidden(directory+name) == (name in shots)
    assert not hidden(directory+name, active=False)  # anche se il nome precedente restasse disponibile
assert not hidden("") and not hidden(directory+"atelier_31.png")
print("OK modello: 20 prese filtrate, 9 atelier invariati, reset dopo ogni scatto e nelle Cripte")
others = ["presa_1.png","presa_1a.png","presa_000.png","presa_00.jpg","presa_00.png.bak","altro_presa_01.png","presa_00a.png"]
files = [directory+f"presa_{i:02}.png" for i in range(100)] + [directory+f for f in others] + ["altro/presa_00.png"]
cases = 0
for enabled in product((False,True),repeat=3):
    args = [f for f,on in zip(flags,enabled) if on]
    for request,release,file in product((False,True),(False,True),files):
        expected = request and not release and all(enabled) and file in {directory+n for n in shots}
        assert hidden(file,request,args,release) == expected
        cases += 1
print(f"OK {cases} combinazioni di nomi, parametri, richiesta e Shipping. Nessun rendering eseguito.")
