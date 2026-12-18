#!/bin/bash
# (29 nov) Prepara nella cache texture, modelli e animazioni prima che Brendon giochi: niente scatti da costruzione in partita.
# 1) commandlet: scrive l elenco (Saved/Precarica/scalda.txt)  2) gioco con -scaldaddc: carica e costruisce tutto, poi si chiude.
# Uso: bash Tools/scalda_ddc.sh [noelenco]   (un solo Unreal alla volta; registri Saved/Logs/scalda.log e scalda_gioco.log)
cd /d/LaGola; export MSYS_NO_PATHCONV=1
if [ "$1" != "noelenco" ]; then
  "/d/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor-Cmd.exe" D:/LaGola/LaGola.uproject -run=pythonscript     -script=D:/LaGola/Content/Python/gola_scalda_ddc.py -unattended -nosplash -log=scalda.log > /dev/null 2>&1
  grep -a "\[SCALDA\]" Saved/Logs/scalda.log | sed 's/.*\[SCALDA\]/[SCALDA]/' | tail -2
fi
"D:/Epic Games/UE_5.8/Engine/Binaries/Win64/UnrealEditor.exe" D:/LaGola/LaGola.uproject /Game/LaGola/Maps/Gola -game -unattended -dx12 -AssetGatherAll=false -DisablePlugins=MetaHumanCharacter,ModelingToolsEditorMode,PythonScriptPlugin,EditorScriptingUtilities,ConcertMain,ConcertSyncClient,Takes,ImgMedia,MediaPlate,TmvMedia,AvfMedia,AppleImageUtils,Mutable,ChaosVD,GPUReshape,RenderDocPlugin,PixWinPlugin,PerforceSourceControl,SubversionSourceControl,PlasticSourceControl,ResonanceAudio,DatasmithContent,GLTFExporter,Fracture,GooglePAD,AndroidPermission,AndroidFileServer,MobilePatchingUtils,ArchVisCharacter,Paper2D,VariantManagerContent,NFORDenoise,NNEDenoiser,AudioInsights,CQTest,N10XSourceCodeAccess,CLionSourceCodeAccess -ExecCmds="gola.FpsMax 90,gola.Risoluzione 70,t.MaxFPS 90,r.VSync 0,sg.ShadowQuality 1,sg.EffectsQuality 2,sg.ViewDistanceQuality 1,sg.FoliageQuality 1,sg.GlobalIlluminationQuality 0,sg.ReflectionQuality 1,r.Lumen.Reflections.Allow 0" -windowed -resx=960 -resy=540 -scaldaddc -novideo -log=scalda_gioco.log > /dev/null 2>&1
grep -a "\[SCALDA\]" Saved/Logs/scalda_gioco.log | sed 's/.*\[SCALDA\]/[SCALDA]/' | tail -3
echo "texture costruite: $(grep -ac 'Building texture' Saved/Logs/scalda_gioco.log)"
