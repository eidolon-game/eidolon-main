# (25 nov) in fila, mai due Unreal insieme: compila -> collaudo -> foto dei piani
cd /d/LaGola; libero() { until ! tasklist | grep -qiE "UnrealEditor(-Cmd)?.exe|cl.exe|compila"; do sleep 3; done; }
libero; powershell -NoProfile -ExecutionPolicy Bypass -File Tools/compila.ps1 -Paralleli 4 2>&1 | tail -1
libero; powershell -NoProfile -ExecutionPolicy Bypass -File Tools/prova_umana.ps1 -Modo "-collaudo -novideo" -Timeout ${TC:-1800} -Log collaudo_run.log -SogliaGB 0.4; taskkill //F //IM UnrealEditor.exe >/dev/null 2>&1
grep -aE "COLLAUDO\] (KO|FINE|RISULT|TOT)" Saved/Logs/collaudo_run.log | cut -c30-220 | tail -24; tail -2 Saved/collaudo.txt 2>/dev/null | cut -c1-200
