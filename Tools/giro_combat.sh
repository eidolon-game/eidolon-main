# (27 nov) giro del combattimento nuovo, tutto in fila (un solo Unreal alla volta):
#   [aur] retarget delle clip di Aurora sul protagonista (commandlet gola_aurora_rt.py)
#   compila (Tools/compila.ps1) -> video del combattimento a 60 fps (-foto -clipcombat) -> fogli di fotogrammi in Saved/Video/combat_fogli
# Uso: bash Tools/giro_combat.sh [aur] [nocomp] [piano=N]
cd /d/LaGola; until ! tasklist | grep -qi "UnrealEditor"; do sleep 3; done
U="/d/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe"
FF="/d/Foodja Ads D/_tools/ffmpeg.exe"
PIANO=2; ARENA=""; for a in "$@"; do case $a in piano=*) PIANO=${a#piano=};; arena=*) ARENA="-arena=${a#arena=}";; esac; done
case " $* " in *" aur "*)
  "$U" D:/LaGola/LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_aurora_rt.py -unattended -nosplash -nopause -log=aur.log >/dev/null 2>&1
  grep -ah "\[RETARGET\]" Saved/Logs/aur.log | sed 's/.*\[RETARGET\]/RT/' | grep -E "ERRORE|trovate|create|riepilogo|MANCANTE|FINE" | cut -c1-300
  until ! tasklist | grep -qi "UnrealEditor"; do sleep 3; done;;
esac
case " $* " in *" nocomp "*) ;; *)
  powershell -NoProfile -ExecutionPolicy Bypass -File Tools/compila.ps1 -Paralleli 4 2>&1 | tail -1; grep -aE "error C|error LNK" Saved/cc_compila.log | head -8;;
esac
rm -rf Saved/Video/combat Saved/Video/combat_fogli; mkdir -p Saved/Video/combat_fogli
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/misura_avvio.ps1 -Sec 380 -Log clipc.log -Arg "-foto -clipcombat -clipcombatpiano=$PIANO $ARENA -benchmark -fps=60 -ResX=1280 -ResY=720 -novideo -AssetGatherAll=false -DisablePlugins=$(cat Tools/plugin_spenti.txt)"
N=$(ls Saved/Video/combat 2>/dev/null | wc -l); echo "fotogrammi: $N"
grep -ah "\[CLIP\]" Saved/Logs/clipc.log | sed 's/.*\[CLIP\]/CLIP/' | grep -v "mostro vita" | head -20
grep -aE "Fatal|Assertion|Unhandled" Saved/Logs/clipc.log | head -3
# fogli: 16 fotogrammi a 60 fps per volta (0,27 s), 4x4, ognuno col suo numero
if [ "$N" -gt 0 ]; then
  for s in 0 16 32 48 64 80 96 112 160 176 192 208 260 276 292 308 330 346 362 378 500 520 560 600; do
    [ $s -lt $N ] || continue
    "$FF" -loglevel error -y -start_number $s -i Saved/Video/combat/f%04d.png -vf "scale=400:-1,drawtext=text='%{frame_num}':start_number=$s:x=6:y=6:fontsize=22:fontcolor=yellow,tile=4x4" -frames:v 1 Saved/Video/combat_fogli/foglio_$(printf %04d $s).png
  done
  "$FF" -loglevel error -y -framerate 60 -i Saved/Video/combat/f%04d.png -vf "scale=1280:-2" -c:v libx264 -pix_fmt yuv420p -crf 20 Saved/Video/combat_fogli/combattimento_60fps.mp4
  ls Saved/Video/combat_fogli | wc -l
fi
