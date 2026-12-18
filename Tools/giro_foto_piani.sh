# (25 nov) foto di tutti i biomi con la vista del giocatore: Saved/Foto/piano_NNN_arrivo|stanza.png
cd /d/LaGola; until ! tasklist | grep -qiE "UnrealEditor(-Cmd)?.exe"; do sleep 3; done
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/compila.ps1 -Paralleli 4 2>&1 | tail -1; grep -aE "error C" Saved/cc_compila.log | head -5
rm -f Saved/Foto/piano_*.png
for k in ${GIRI:-0 7 13}; do powershell -NoProfile -ExecutionPolicy Bypass -File Tools/misura_avvio.ps1 -Sec ${SEC:-330} -Log gf$k.log -Arg "-annotastrati -fotogiro -triangoli -girostrati=$k -AssetGatherAll=false -novideo -DisablePlugins=$(cat Tools/plugin_spenti.txt)"; done
ls Saved/Foto/piano_* | wc -l; grep -ahE "PRECARICA\] giro" Saved/Logs/gf*.log | cut -c30-110; ls -t Saved/Crashes | head -1
