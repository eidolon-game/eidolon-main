# (28 nov) musiche mancanti a blocchi di 9 (ComfyUI riavviato fra un blocco e l altro: dopo ~25 brani finiva la memoria della scheda), poi import in Unreal
cd /d/LaGola
powershell -NoProfile -ExecutionPolicy Bypass -File Tools/ferma_comfy.ps1; sleep 10
for g in 1 2 3 4; do powershell -NoProfile -ExecutionPolicy Bypass -File D:/AI/musica.ps1 -Avvia -Max 9 > Saved/musica_out.txt 2>&1; powershell -NoProfile -ExecutionPolicy Bypass -File Tools/ferma_comfy.ps1; sleep 10; done
echo "brani: $(ls Content_Raw/Musica | wc -l)"
until ! tasklist | grep -qi UnrealEditor; do sleep 10; done
"/d/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" D:/LaGola/LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_musica_import.py -unattended -nosplash -nopause -log=musimp.log >/dev/null 2>&1
grep -ah "\[MUSICA\]" Saved/Logs/musimp.log | sed "s/.*\[MUSICA\]/MUSICA/" | sort -u | tail -3
