# Impostazioni condivise dai collaudi e dal gioco con poca memoria.
# Restano attive le dipendenze runtime. L'importazione usa una sessione separata.
function Get-GolaArgomentiRidotti {
    $plugins = 'Cascade,HairStrands,EnhancedInput,ProceduralMeshComponent,InterchangeAssets,Interchange,Niagara,ChaosSolverPlugin,ChaosCloth,AnimationData,ACLPlugin,ControlRig,IKRig,RigLogic,FullBodyIK,Metasound,SoundFields,Synthesis,GameplayAbilities,GameplayCameras,WorldConditions'
    @(
        '-GolaLeggera','-GolaMisuraRAM','-NoEnginePlugins',"-EnablePlugins=$plugins",
        '-DisablePython','-NoPythonPipInstall','-NoLiveCoding','-CoreLimit=3',
        '-AsyncTextureCompilationMaxConcurrency=1','-AsyncStaticMeshCompilationMaxConcurrency=1',
        '-AsyncSkinnedAssetCompilationMaxConcurrency=1','-AssetGatherAll=false',
        '-ini:Engine:[SystemSettings]:r.Streaming.PoolSize=192,[SystemSettings]:r.Streaming.MaxTempMemoryAllowed=16,[SystemSettings]:r.Streaming.MipBias=1,[SystemSettings]:r.Shadow.MaxResolution=512,[SystemSettings]:r.Shadow.MaxCSMResolution=512,[SystemSettings]:r.SSR.Quality=0,[SystemSettings]:r.MotionBlurQuality=0,[SystemSettings]:r.VolumetricFog=0,[SystemSettings]:r.BloomQuality=0'
    )
}

function Get-GolaComandiRidotti {
    'scalability 0,gola.Risoluzione 62,gola.FpsMax 30,t.MaxFPS 30,r.Streaming.PoolSize 192,r.Streaming.MipBias 1,r.SkeletalMeshLODBias 1,sg.ShadowQuality 0,sg.EffectsQuality 0,sg.GlobalIlluminationQuality 0'
}
