# (27 nov) dopo giro_sera: compila tutto il codice nuovo, rifà i video dell'arena (Annis, Gashadokuro, Leshy, Chimera) e lancia il collaudo
cd /d/LaGola; S=Saved/cc_giro_dopo.txt; echo "inizio $(date +%H:%M)" > $S
until ! tasklist | grep -qiE "UnrealEditor|UnrealBuildTool|cl.exe"; do sleep 10; done
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/compila.ps1 -Paralleli 4 2>&1 | tail -1 >> $S; grep -aE "error C|error LNK" Saved/cc_compila.log | head -8 >> $S
if grep -q "DLL NUOVA" $S; then
  for n in 1 2 3 4; do bash Tools/giro_combat.sh nocomp arena=$n >> Saved/giro_dopo_out.txt 2>&1; rm -rf Saved/Video/arena_$n; mkdir -p Saved/Video/arena_$n; cp Saved/Video/combat_fogli/* Saved/Video/arena_$n/ 2>/dev/null; cp Saved/Video/combat/intro_0040.png Saved/Video/arena_$n/ 2>/dev/null; grep -a "\[MOSSA\]" Saved/Logs/clipc.log | sed 's/.*\[MOSSA\]/MOSSA/' | head -8 > Saved/Video/arena_$n/mosse.txt; echo "arena $n: $(ls Saved/Video/arena_$n | wc -l) file $(date +%H:%M)" >> $S; done
  bash Tools/giro_notte.sh >> Saved/giro_dopo_out.txt 2>&1; tail -3 Saved/giro_dopo_out.txt >> $S
fi
echo "FINE $(date +%H:%M)" >> $S
