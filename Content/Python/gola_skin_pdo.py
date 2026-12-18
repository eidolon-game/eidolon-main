"""(20 nov) M_GolaSkin4: SpintaProfondita -> World Position Offset lungo la normale, SOLO sotto i vestiti.
Maschera dalla posizione a riposo (Pre-Skinned Local Position, uguale in ogni animazione): niente testa (Z > TestaZ), niente piedi (Z < PiediZ),
niente mani e avambracci (|X| > ManiX). Sul corpo del giocatore il codice mette SpintaProfondita negativa: la pelle si ritira sotto i vestiti.
Default 0 = nessun effetto (mostri e il resto invariati). Rifa il grafo da capo a ogni lancio. Log [PDO]."""
import unreal
def log(s): unreal.log_warning("[PDO] " + str(s))
P = "/Game/LaGola/Materials/M_GolaSkin4"
mel = unreal.MaterialEditingLibrary
m = unreal.load_asset(P)
E = lambda cls, x, y: mel.create_material_expression(m, cls, x, y)
def par(nome, val, x, y):
    p = E(unreal.MaterialExpressionScalarParameter, x, y); p.set_editor_property("parameter_name", nome); p.set_editor_property("default_value", val); return p
def c(a, b, pin=""): return mel.connect_material_expressions(a, "", b, pin)
def mask(src, r, g, b, x, y):
    k = E(unreal.MaterialExpressionComponentMask, x, y); k.set_editor_property("r", r); k.set_editor_property("g", g); k.set_editor_property("b", b); k.set_editor_property("a", False); c(src, k); return k
def bin_(cls, a, b, x, y):
    o = E(cls, x, y); c(a, o, "A"); c(b, o, "B"); return o
def sat(a, x, y):
    s = E(unreal.MaterialExpressionSaturate, x, y); c(a, s); return s
def lineare(v, soglia, larg, verso, x, y):   # saturate((soglia - v) / larg) se verso=1, saturate((v - soglia) / larg) se verso=-1
    d = bin_(unreal.MaterialExpressionSubtract, soglia, v, x, y) if verso > 0 else bin_(unreal.MaterialExpressionSubtract, v, soglia, x, y)
    return sat(bin_(unreal.MaterialExpressionDivide, d, larg, x + 150, y), x + 300, y)
if not m: log("materiale non trovato")
else:
    X0, Y0 = -2400, 600
    pre = E(unreal.MaterialExpressionPreSkinnedPosition, X0, Y0)
    px = E(unreal.MaterialExpressionAbs, X0 + 300, Y0); c(mask(pre, True, False, False, X0 + 150, Y0), px)
    pz = mask(pre, False, False, True, X0 + 150, Y0 + 120)
    larg = par("MascheraMorbida", 5.0, X0 + 150, Y0 + 260)
    m1 = lineare(px, par("ManiX", 42.0, X0 + 300, Y0 - 120), larg, 1, X0 + 450, Y0)
    m2 = lineare(pz, par("TestaZ", 143.0, X0 + 300, Y0 + 120), larg, 1, X0 + 450, Y0 + 140)
    m3 = lineare(pz, par("PiediZ", 14.0, X0 + 300, Y0 + 300), larg, -1, X0 + 450, Y0 + 300)
    msk = bin_(unreal.MaterialExpressionMultiply, bin_(unreal.MaterialExpressionMultiply, m1, m2, X0 + 900, Y0 + 60), m3, X0 + 1050, Y0 + 150)
    n = E(unreal.MaterialExpressionVertexNormalWS, X0 + 900, Y0 + 300)
    sp = par("SpintaProfondita", 0.0, X0 + 900, Y0 + 400)
    wpo = bin_(unreal.MaterialExpressionMultiply, bin_(unreal.MaterialExpressionMultiply, n, sp, X0 + 1050, Y0 + 350), msk, X0 + 1200, Y0 + 250)
    log("WPO: %s" % mel.connect_material_property(wpo, "", unreal.MaterialProperty.MP_WORLD_POSITION_OFFSET))
    mel.recompile_material(m)
    unreal.EditorAssetLibrary.save_asset(P); log("salvato")
