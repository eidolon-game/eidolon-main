cd /d/LaGola; until ! tasklist | grep -qiE "UnrealEditor(-Cmd)?.exe"; do sleep 3; done
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/compila.ps1 -Paralleli 4 2>&1 | tail -1; grep -aE "error C" Saved/cc_compila.log | head -5
for a in "-girodecine" ""; do powershell -NoProfile -ExecutionPolicy Bypass -File Tools/misura_avvio.ps1 -Sec 330 -Log dec.log -Arg "-annotastrati $a -novideo -AssetGatherAll=false -DisablePlugins=$(cat Tools/plugin_spenti.txt)" | tail -1; grep -a "RAGGIUNGIBILE" Saved/Logs/dec.log | sed 's/.*RAGG/RAGG/'; done
