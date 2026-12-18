# (24 nov) giro del protagonista, tutto in fila: [mat] materiali, [imp] reimport completo, compila, foto -fotopg
cd /d/LaGola; until ! tasklist | grep -qi "UnrealEditor"; do sleep 3; done
U="/d/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
case " $* " in *" exp "*) "/d/SteamLibrary/steamapps/common/Blender/blender.exe" -b --python D:/LaGola/Tools/Blender/protagonista_esporta.py 2>&1 | grep -E "ESPORTATI|rror";; esac
S=""; case " $* " in *" imp "*) S=gola_pg_import.py;; *" mat "*) S=gola_pg_materiali.py; sed 's/^    for f in sorted(glob.glob(RAW + "\/\*.fbx")):/    for f in []:/' Content/Python/gola_pg_import.py > Content/Python/gola_pg_materiali.py;; esac
[ -n "$S" ] && "$U" D:/LaGola/LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/$S -unattended -nosplash -log=pgm.log >/dev/null 2>&1 && grep -ah "PGIMP" Saved/Logs/pgm.log | grep -v LogInit | sed 's/.*PGIMP/PGIMP/' | grep -E "Corpo|FINE|ERR|NON |senza"
until ! tasklist | grep -qi "UnrealEditor"; do sleep 3; done
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/compila.ps1 -Paralleli 4 2>&1 | tail -1; grep -aE "error C|error LNK" Saved/cc_compila.log | head -5
rm -f Saved/Foto/pg_*.png; powershell -NoProfile -ExecutionPolicy Bypass -File Tools/misura_avvio.ps1 -Sec ${SEC:-150} -Log pgf.log -Arg "-fotopg -AssetGatherAll=false -novideo -DisablePlugins=$(cat Tools/plugin_spenti.txt)"
ls Saved/Foto/pg_* | wc -l; grep -aE "missing usage|Failed to compile" Saved/Logs/pgf.log | head -4 | cut -c1-200
