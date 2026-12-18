cd /d/LaGola; until ! tasklist | grep -qiE "UnrealEditor(-Cmd)?.exe"; do sleep 3; done
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/compila.ps1 -Paralleli 4 2>&1 | tail -1; grep -aE "error C" Saved/cc_compila.log | head -5
rm -f Saved/Foto/posa_*.png; powershell -NoProfile -ExecutionPolicy Bypass -File Tools/misura_avvio.ps1 -Sec 110 -Log pose.log -Arg "-fotopose -AssetGatherAll=false -novideo -DisablePlugins=$(cat Tools/plugin_spenti.txt)"; ls Saved/Foto/posa_* | wc -l
