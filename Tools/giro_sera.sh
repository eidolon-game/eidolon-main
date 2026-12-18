# (27 nov sera) giro completo, un processo pesante alla volta:
# 1) attende la compilazione in corso e ricompila se serve  2) retarget delle clip di Aurora
# 3) video dell'arena per Annis (1) e Gashadokuro (2) -> Saved/Video/arena_1, arena_2 (fogli e mp4)
# 4) musiche con ACE-Step (D:\AI\musica.ps1, ComfyUI chiuso alla fine)  5) import delle musiche in Unreal
cd /d/LaGola; S=Saved/cc_giro_sera.txt; echo "inizio $(date +%H:%M)" > $S
until ! tasklist | grep -qiE "UnrealBuildTool|cl.exe|link.exe"; do sleep 10; done
until ! tasklist | grep -qi "UnrealEditor"; do sleep 5; done
case " $* " in *" nocomp "*) ;; *) powershell -NoProfile -ExecutionPolicy Bypass -File Tools/compila.ps1 -Paralleli 4 2>&1 | tail -1 >> $S; grep -aE "error C|error LNK" Saved/cc_compila.log | head -5 >> $S;; esac
echo "compilato $(date +%H:%M)" >> $S
case " $* " in *" noaur "*) ;; *) bash Tools/giro_combat.sh aur nocomp arena=1 >> $S 2>&1; rm -rf Saved/Video/arena_1; cp -r Saved/Video/combat_fogli Saved/Video/arena_1 2>/dev/null; cp Saved/Video/combat/intro_0050.png Saved/Video/arena_1/ 2>/dev/null;; esac
echo "arena 1 $(date +%H:%M)" >> $S
bash Tools/giro_combat.sh nocomp arena=2 >> $S 2>&1; rm -rf Saved/Video/arena_2; cp -r Saved/Video/combat_fogli Saved/Video/arena_2 2>/dev/null
echo "arena 2 $(date +%H:%M)" >> $S
case " $* " in *" nomus "*) ;; *)
  until [ -f /d/ComfyUI_Gola/ComfyUI/models/checkpoints/ace_step_1.5_turbo_aio.safetensors ] && [ $(stat -c %s /d/ComfyUI_Gola/ComfyUI/models/checkpoints/ace_step_1.5_turbo_aio.safetensors) -ge 10025478736 ]; do sleep 30; done
  powershell -NoProfile -ExecutionPolicy Bypass -File D:/AI/musica.ps1 -Avvia >> $S 2>&1
  powershell -NoProfile -Command "Get-CimInstance Win32_Process | Where-Object { \$_.CommandLine -like '*ComfyUI_Gola*main.py*' } | ForEach-Object { Stop-Process -Id \$_.ProcessId -Force }"
  sleep 5
  "/d/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" D:/LaGola/LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_musica_import.py -unattended -nosplash -nopause -log=musimp.log >/dev/null 2>&1
  grep -ah "\[MUSICA\]" Saved/Logs/musimp.log | sed 's/.*\[MUSICA\]/MUSICA/' | tail -5 >> $S;;
esac
echo "FINE $(date +%H:%M)" >> $S
