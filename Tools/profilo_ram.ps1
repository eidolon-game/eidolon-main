# Impostazioni condivise dai collaudi e dal gioco con poca memoria.
# Restano attive le dipendenze runtime. L'importazione usa una sessione separata.
function Get-GolaLimitiMemoria {
    param([switch]$MemoriaRidotta)
    if ($MemoriaRidotta) { return @{ Pool = 128; Mip = 2; Core = 2 } }
    return @{ Pool = 192; Mip = 1; Core = 3 }
}

function Get-GolaArgomentiRidotti {
    param([switch]$MemoriaRidotta)
    $limiti = Get-GolaLimitiMemoria -MemoriaRidotta:$MemoriaRidotta
    $plugins = 'Cascade,HairStrands,EnhancedInput,ProceduralMeshComponent,InterchangeAssets,Interchange,Niagara,ChaosSolverPlugin,ChaosCloth,AnimationData,ACLPlugin,ControlRig,IKRig,RigLogic,FullBodyIK,Metasound,SoundFields,Synthesis,GameplayAbilities,GameplayCameras,WorldConditions'
    @(
        '-GolaLeggera','-GolaMisuraRAM','-NoEnginePlugins',"-EnablePlugins=$plugins",
        '-DisablePython','-NoPythonPipInstall','-NoLiveCoding',"-CoreLimit=$($limiti.Core)",
        '-AsyncTextureCompilationMaxConcurrency=1','-AsyncStaticMeshCompilationMaxConcurrency=1',
        '-AsyncSkinnedAssetCompilationMaxConcurrency=1','-AssetGatherAll=false',
        "-ini:Engine:[SystemSettings]:r.Streaming.PoolSize=$($limiti.Pool),[SystemSettings]:r.Streaming.MaxTempMemoryAllowed=16,[SystemSettings]:r.Streaming.MipBias=$($limiti.Mip),[SystemSettings]:r.Shadow.MaxResolution=512,[SystemSettings]:r.Shadow.MaxCSMResolution=512,[SystemSettings]:r.SSR.Quality=0,[SystemSettings]:r.MotionBlurQuality=0,[SystemSettings]:r.VolumetricFog=0,[SystemSettings]:r.BloomQuality=0"
    )
}

function Get-GolaComandiRidotti {
    param([switch]$MemoriaRidotta)
    $limiti = Get-GolaLimitiMemoria -MemoriaRidotta:$MemoriaRidotta
    "scalability 0,gola.Risoluzione 62,gola.FpsMax 30,t.MaxFPS 30,r.Streaming.PoolSize $($limiti.Pool),r.Streaming.MipBias $($limiti.Mip),r.SkeletalMeshLODBias 1,sg.ShadowQuality 0,sg.EffectsQuality 0,sg.GlobalIlluminationQuality 0"
}
