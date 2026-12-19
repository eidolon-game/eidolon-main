"""Cieli degli strati. Sorgenti Poly Haven CC0, una foto per strato e una notte condivisa."""
import json
import os
from pathlib import Path
import struct

DST = "/Game/LaGola/Cieli"
CATALOGO = Path(__file__).resolve().parents[2] / "Tools" / "cieli_polyhaven.json"
NOTTE = "qwantani_night_puresky"


def dimensioni_jpeg(path):
    """Controlla la proiezione prima di caricare texture in Unreal."""
    with path.open("rb") as f:
        if f.read(2) != b"\xff\xd8":
            raise ValueError(f"JPEG non riconosciuto {path.name}")
        while f.read(1) == b"\xff":
            mark = f.read(1)
            while mark == b"\xff":
                mark = f.read(1)
            if mark in (b"", b"\xd9", b"\xda"):
                break
            block = f.read(2)
            if len(block) != 2:
                break
            length, = struct.unpack(">H", block)
            if length < 2:
                break
            if mark in (b"\xc0", b"\xc1", b"\xc2") and length >= 8:
                header = f.read(5)
                if len(header) != 5:
                    break
                _, h, w = struct.unpack(">BHH", header)
                return w, h
            f.seek(length - 2, 1)
    raise ValueError(f"Dimensioni JPEG assenti {path.name}")


def sorgenti(root):
    root = Path(root).resolve(strict=True)
    ids = [row["id"] for row in json.loads(CATALOGO.read_text(encoding="utf-8-sig"))]
    if len(ids) != 10 or len(set(ids)) != 10 or ids[3] != NOTTE:
        raise ValueError("Catalogo dei cieli incompleto")
    files = {}
    for key in ids:
        path = (root / (key + ".jpg")).resolve(strict=True)
        if not path.is_relative_to(root) or dimensioni_jpeg(path) not in ((4096, 2048), (8192, 4096)):
            raise ValueError(f"Usare un cielo equirettangolare di gioco per {key}")
        files[key] = path
    return files


def carica(ue, nome, path):
    lib = ue.EditorAssetLibrary
    dest = f"{DST}/{nome}"
    if lib.does_asset_exist(dest):
        tex = lib.load_asset(dest)
        if not isinstance(tex, ue.Texture2D):
            raise RuntimeError(f"Tipo errato in {dest}")
        return tex
    task = ue.AssetImportTask()
    task.filename = str(path)
    task.destination_path = DST
    task.destination_name = nome
    task.automated = True
    task.save = False
    task.replace_existing = False
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    textures = [obj for obj in task.get_objects() if isinstance(obj, ue.Texture2D)]
    if len(textures) != 1 or textures[0].get_path_name() != dest + "." + nome:
        raise RuntimeError(f"Importazione ambigua {nome}")
    tex = textures[0]
    tex.set_editor_property("lod_group", ue.TextureGroup.TEXTUREGROUP_SKYBOX)
    tex.set_editor_property("never_stream", False)
    tex.set_editor_property("max_texture_size", 4096)
    tex.set_editor_property("address_x", ue.TextureAddress.TA_WRAP)
    tex.set_editor_property("address_y", ue.TextureAddress.TA_CLAMP)
    tex.set_editor_property("srgb", True)
    if not lib.save_loaded_asset(tex):
        raise RuntimeError(f"Salvataggio fallito {nome}")
    return tex


HLSL = r"""
struct GS {
 float h(float2 p){ int2 qi = int2(floor(p*10.0 + 0.5)); uint2 q = uint2(qi) * uint2(1597334673u, 3812015801u); uint k = (q.x ^ q.y) * 1597334673u; k ^= k >> 16; k *= 2246822519u; k ^= k >> 13; return float(k & 16777215u) / 16777216.0; }   // (24 nov) hash intero: quello con frac() dava valori diversi allo stesso vertice in celle vicine (tagli dritti nelle onde)
 float n(float2 p){ float2 i=floor(p), f=frac(p); f=f*f*(3.0-2.0*f);
   return lerp(lerp(h(i),h(i+float2(1,0)),f.x), lerp(h(i+float2(0,1)),h(i+float2(1,1)),f.x), f.y); }
 float fbm(float2 p){ float s=0.0, a=0.5; for(int k=0;k<5;k++){ s+=a*n(p); p=p*2.03+float2(1.7,9.2); a*=0.5; } return s; }
 float3 vor(float2 p){ float2 i=floor(p), f=frac(p); float d1=8.0, d2=8.0, id=0.0;
   for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++){ float2 g=float2(x,y); float2 o=float2(h(i+g), h(i+g+17.3)); float2 r=g+o-f; float d=dot(r,r);
     if(d<d1){ d2=d1; d1=d; id=h(i+g+5.1); } else if(d<d2) d2=d; }
   return float3(sqrt(d1), sqrt(d2)-sqrt(d1), id); }
};
GS g;
const float MzPI = 3.14159265;
float3 d = normalize(-CV);
float tm = T;
float2 uv = float2(atan2(d.y, d.x)/(2.0*MzPI) + 0.5 + Giro, acos(clamp(d.z,-1.0,1.0))/MzPI);
float2 dx = ddx(uv), dy = ddy(uv); dx.x -= round(dx.x); dy.x -= round(dy.x);
float3 base = Texture2DSampleGrad(Tex, TexSampler, uv, dx, dy).rgb;
float3 notte = Texture2DSampleGrad(Notte, NotteSampler, uv, dx, dy).rgb;
float3 sd = normalize(SoleDir);
float cs = dot(d, sd);
float el = d.z;
float2 pz = d.xy / (abs(d.z) + 0.3);
float3 c = base * Tinta;
int tipo = (int)round(Tipo);

if (tipo == 0) {            // CRIPTE DI SALE: cielo pallido visto dal pozzo, cristalli di sale che brillano sospesi
  float l = dot(c, float3(0.3,0.59,0.11));
  c = lerp(c, l*float3(0.92,0.97,1.06), 0.55);
  float2 q = pz*22.0; float2 cl = floor(q); float r = g.h(cl);
  float2 fp = frac(q) - 0.5 - (float2(g.h(cl+3.1), g.h(cl+7.7)) - 0.5)*0.6;
  float tw = pow(saturate(sin(tm*(1.2+r*3.0) + r*40.0)), 8.0);
  c += Accento * smoothstep(0.12, 0.0, length(fp)) * step(0.75, r) * (0.3 + tw) * saturate(el*3.0) * 4.0;
  c += Accento * 0.18 * g.fbm(pz*1.6 + tm*0.01) * saturate(el*2.0);
}
else if (tipo == 1) {       // BOSCO ROVESCIATO: luce dorata, alone del sole, spore che salgono
  c += Accento * (pow(saturate(cs), 90.0)*4.0 + pow(saturate(cs), 7.0)*0.5);
  float2 q = float2(uv.x*140.0, uv.y*70.0 + tm*0.06); float2 cl = floor(q); float r = g.h(cl);
  float2 fp = frac(q) - 0.5 - (float2(g.h(cl+1.3), g.h(cl+2.9)) - 0.5)*0.7;
  c += float3(0.95,1.0,0.55) * smoothstep(0.18, 0.0, length(fp)) * step(0.9, r) * (0.5 + 0.5*sin(tm*1.7 + r*30.0)) * 3.0;
}
else if (tipo == 2) {       // LAGO DEGLI ANNEGATI: coltre bassa, luna annegata dietro le nubi, nebbia che corre sull'orizzonte
  float3 md = normalize(float3(-0.45, 0.3, 0.42));
  float mo = dot(d, md);
  float vel = 1.0 - saturate(dot(base, float3(0.3,0.59,0.11))*1.6);
  c += float3(0.78,0.88,0.92) * (smoothstep(0.99930, 0.99960, mo)*0.9*(0.4+0.6*vel) + pow(saturate(mo), 30.0)*0.35);
  float mist = g.fbm(float2(uv.x*14.0 + tm*0.006, el*9.0 - tm*0.002));
  c = lerp(c, Accento, saturate(mist*1.5 - 0.35) * saturate(1.0 - el*2.8) * 0.9);
}
else if (tipo == 3) {       // CALDERA BIANCA: notte gelata con l'aurora (verde-ciano in basso, rosso in alto)
  float a = atan2(d.y, d.x); float band = 0.0;
  for (int k = 0; k < 3; k++) {
    float ph = g.fbm(float2(a*2.5 + k*7.0 + tm*0.02, tm*0.015 + k*3.0));
    float ce = 0.28 + 0.38*ph;
    float rays = 0.7 + 0.3*g.fbm(float2(a*45.0 + k*13.0, tm*0.25));
    float sh = smoothstep(ce - 0.015, ce + 0.01, el) * exp(-max(el - ce, 0.0)*5.0) * rays;
    band += sh * (0.7 - 0.18*k);
  }
  float3 aur = lerp(float3(0.1,1.0,0.7), float3(0.85,0.15,0.45), saturate((el - 0.35)*2.2));
  c = c*1.2 + aur * band * Accento.r * saturate(el*4.0);
}
else if (tipo == 4) {       // MARE SEPOLTO: il mare sopra la testa, visto da sotto
  if (el > 0.0) {
    float2 pp = d.xy / max(el, 0.03);
    float2 w1 = float2(g.fbm(pp*1.3 + tm*0.07), g.fbm(pp*1.3 + float2(5.2,1.3) - tm*0.06)) - 0.5;
    float cw = el + dot(w1, normalize(d.xy + 0.0001))*0.08;
    float win = smoothstep(0.63, 0.72, cw);                            // finestra di Snell (48,6 gradi): fuori, riflessione totale
    float3 sky2 = Texture2DSampleLevel(Tex, TexSampler, uv + w1*0.05, 2.0).rgb * Tinta;
    float caus = pow(1.0 - abs(g.n(pp*5.0 + tm*0.25)*2.0 - 1.0), 7.0) + pow(1.0 - abs(g.n(pp*9.0 - tm*0.31)*2.0 - 1.0), 9.0);
    float3 sea = Accento*(0.35 + 0.9*saturate(el)) + Accento*caus*0.5*saturate(el*2.0) + float3(0.6,0.9,1.0)*caus*0.08;
    float zen = smoothstep(0.5, 1.0, el);   // (24 nov, Brendon) niente buco nel mare: verso lo zenit l acqua e solo piu chiara, per la luce della Gola che filtra
    c = sea + (Accento*2.4 + float3(0.18,0.32,0.36))*zen*(0.75 + 0.5*caus) + sky2*0.0;
    float2 lv = pp*0.18 - float2(frac(tm*0.0035)*10.0 - 5.0, 0.7);   // leviatano: sagoma scura che passa lenta
    float body = smoothstep(0.42, 0.34, length(lv*float2(0.32, 1.25))) + smoothstep(0.22, 0.15, length((lv - float2(-1.55, 0.0))*float2(1.0, 2.6)));
    c *= 1.0 - saturate(body)*0.75*saturate(el*3.0);
    c = lerp(Accento*0.12, c, saturate(el*4.0));
  } else c = Accento*0.12;
}
else if (tipo == 5) {       // SELVA DI PIETRA VIVA: vortice di tempesta e fulmini
  float r = length(pz); float th = atan2(pz.y, pz.x) + tm*0.04 + 1.6/(r + 0.35);
  float cl = g.fbm(float2(cos(th), sin(th))*r*2.2 + tm*0.015);
  c = c*0.5*(0.55 + 0.9*cl);
  float slot = floor(tm*0.9); float rs = g.h(float2(slot, 3.7)); float ft = frac(tm*0.9);
  float fl = (rs > 0.3) ? exp(-ft*8.0)*(0.7 + 0.3*sin(tm*80.0)) : 0.0;
  float a = atan2(d.y, d.x); float da = a - g.h(float2(slot, 1.1))*6.283; da -= 6.283*round(da/6.283);
  float jag = (g.fbm(float2(el*22.0, slot)) - 0.5)*0.16;
  float bolt = exp(-abs(da - jag)*260.0) * step(0.02, el) * step(el, 0.55 + rs*0.3);
  c += Accento * (fl*cl*1.8 + bolt*fl*12.0);
}
else if (tipo == 6) {       // SOLE NERO: disco nero, corona di fuoco bianco-oro, stelle in pieno giorno
  c = c*0.3 + notte*0.9*saturate(el*3.0);
  float an = acos(clamp(cs, -1.0, 1.0)); const float MzR = 0.075;
  float3 t1 = normalize(cross(sd, float3(0,0,1))); float3 t2 = cross(t1, sd);
  float phi = atan2(dot(d, t2), dot(d, t1));
  float ray = g.fbm(float2(phi*5.0, tm*0.04))*0.7 + g.n(float2(phi*38.0, tm*0.15))*0.3;
  float co = exp(-max(an - MzR, 0.0)/(0.012 + 0.07*ray*ray));
  c += Accento * co * 5.0 + Accento*pow(saturate(cs), 5.0)*0.15;
  c = lerp(c, float3(0.0,0.0,0.0), smoothstep(MzR + 0.0015, MzR - 0.0015, an));
}
else if (tipo == 7) {       // ROVESCIO DEL TEMPO: il cielo è andato in pezzi, ogni scheggia è un'ora diversa
  float3 v = g.vor(pz*3.4 + (float2(g.fbm(pz*2.0), g.fbm(pz*2.0 + 7.0)) - 0.5)*1.4 + float2(0.0, tm*0.004));
  float id = v.z;
  float2 off = float2(g.h(float2(id,1.0)) - 0.5, (g.h(float2(id,2.0)) - 0.5)*0.15) + float2(-tm*0.003*(id - 0.5), 0.0);
  float3 alt = (id < 0.3) ? Texture2DSampleLevel(Notte, NotteSampler, uv + off, 1.0).rgb*1.5
             : (id < 0.6) ? Texture2DSampleLevel(Tex, TexSampler, uv + off, 1.0).rgb*float3(0.55,0.7,1.15)
             : Texture2DSampleLevel(Tex, TexSampler, uv + off*0.3, 1.0).rgb*float3(1.3,0.85,0.55)*(0.7 + 0.6*g.h(float2(id,3.0)));
  c = lerp(c, alt*Tinta, step(0.2, frac(id*7.3)));
  float crack = smoothstep(0.018, 0.0, v.y) * saturate(g.fbm(pz*9.0)*2.4 - 0.7);
  c = c*(1.0 - crack*0.7) + Accento*crack*2.5*(0.6 + 0.4*sin(tm*1.3 + id*20.0)) * saturate(el*3.0 + 0.5);
}
else if (tipo == 8) {       // IL VENTRE: membrana rossa traslucida, vene che pulsano col battito
  float3 v = g.vor(pz*1.7 + (float2(g.fbm(pz*2.5), g.fbm(pz*2.5 + 4.0)) - 0.5)*1.8);
  float vein = smoothstep(0.02 + 0.05*g.n(pz*3.0), 0.0, v.y) * saturate(g.fbm(pz*4.0 + 2.0)*2.2 - 0.5);
  float beat = pow(saturate(sin(tm*2.3)), 14.0) + 0.6*pow(saturate(sin(tm*2.3 - 0.55)), 14.0);
  c = c*(0.65 + 0.35*beat) + Accento*vein*(0.4 + 1.6*beat)*saturate(el*2.0 + 0.4);
  c += Accento*0.25*pow(g.fbm(pz*1.4 + tm*0.02), 3.0)*(1.0 + beat);
}
else {                      // LA BOCCA: cielo cremisi, nubi, stelle nelle zone scure, braci che salgono
  float l = dot(c, float3(0.3,0.59,0.11));
  c = lerp(c, l*Tinta*2.2, 0.85);
  c += notte*float3(1.0,0.35,0.3)*0.35*saturate(1.0 - l*2.0)*saturate(el*3.0);
  { // (24 nov) il PALATO: pieghe di carne umida che salgono verso la gola (prima era un cielo stellato viola)
    float2 pp2 = d.xy / max(el + 0.28, 0.06); float2 w2 = float2(g.fbm(pp2*0.8), g.fbm(pp2*0.8 + 7.3)) - 0.5;
    float rg = 1.0 - abs(g.fbm(float2(length(pp2 + w2*1.4)*2.6 - tm*0.01, 0.5 + atan2(d.y, d.x)*0.4))*2.0 - 1.0);
    float vn = pow(1.0 - abs(g.n(pp2*3.2 + w2*2.0)*2.0 - 1.0), 12.0);
    float3 carne = lerp(float3(0.035,0.003,0.005), float3(0.42,0.04,0.045), pow(saturate(rg), 3.0)) + float3(0.5,0.02,0.04)*vn*0.35;
    carne *= 0.8 + 0.2*sin(tm*0.7);   // respira
    c = lerp(c, carne, 0.85*saturate(el*4.0)); }
  float2 q = float2(uv.x*220.0, uv.y*110.0 + tm*0.14); float2 cl = floor(q); float r = g.h(cl);
  float2 fp = frac(q) - 0.5 - (float2(g.h(cl+1.7), g.h(cl+4.4)) - 0.5)*0.6;
  c += Accento * smoothstep(0.13, 0.0, length(fp)) * step(0.965, r) * (0.4 + 0.6*sin(tm*6.0 + r*50.0)) * 2.5;
}
// (15 nov) SOTTO L ORIZZONTE: e l abisso della Gola, non la meta bassa della foto (dagli affacci si vedeva un pavimento grigio chiaro)
if (el < 0.0 && tipo != 4) {
  float2 uvm = float2(uv.x, acos(clamp(-d.z, -1.0, 1.0)) / MzPI);
  float3 sotto = Texture2DSampleLevel(Tex, TexSampler, uvm, 2.0).rgb * Tinta;
  float3 abisso = (tipo == 1) ? float3(0.05, 0.03, 0.08) : float3(0.015, 0.012, 0.014);
  c = lerp(c, lerp(sotto * 0.4 + abisso, abisso, saturate(-el * 1.4)), saturate(-el * 3.0));
}
return max(c * Luce, 0.0);
"""


def prepare(root):
    import unreal

    files = sorgenti(root)
    AT = unreal.AssetToolsHelpers.get_asset_tools()
    EAL = unreal.EditorAssetLibrary
    mel = unreal.MaterialEditingLibrary
    P = DST + "/M_GolaCielo"
    emissive = unreal.MaterialProperty.MP_EMISSIVE_COLOR
    present = EAL.does_asset_exist(P)
    if present:
        previous = EAL.load_asset(P)
        if not isinstance(previous, unreal.Material) or not mel.get_material_property_input_node(previous, emissive):
            raise RuntimeError("Materiale del cielo preesistente non valido. Conservato senza modifiche.")
    tex0 = notte0 = None
    for key, path in files.items():
        tex = carica(unreal, "T_Cielo_" + key, path)
        if tex0 is None:
            tex0 = tex
        if key == NOTTE:
            notte0 = tex
        unreal.log_warning(f"[CIELI] disponibile {key}")
    if present:
        unreal.log_warning("[CIELI] PASS 10 cieli, materiale conservato")
        return
    if not tex0 or not notte0:
        raise RuntimeError("Cielo di base o di notte assente")
    m = AT.create_asset("M_GolaCielo", "/Game/LaGola/Cieli", unreal.Material, unreal.MaterialFactoryNew())
    if not m:
        raise RuntimeError("Impossibile creare il materiale del cielo")
    m.set_editor_property("shading_model", unreal.MaterialShadingModel.MSM_UNLIT)
    m.set_editor_property("two_sided", True)
    m.set_editor_property("is_sky", True)

    def par(cls, name, x, y, val=None):
        e = mel.create_material_expression(m, cls, x, y); e.set_editor_property("parameter_name", name)
        if val is not None: e.set_editor_property("default_value", val)
        return e

    cu = mel.create_material_expression(m, unreal.MaterialExpressionCustom, -300, 0)
    cu.set_editor_property("code", HLSL)
    cu.set_editor_property("output_type", unreal.CustomMaterialOutputType.CMOT_FLOAT3)
    nomi = ["CV", "T", "Tex", "Notte", "Tipo", "Luce", "Giro", "Tinta", "Accento", "SoleDir"]
    ins = []
    for nm in nomi:
        ci = unreal.CustomInput(); ci.set_editor_property("input_name", nm); ins.append(ci)
    cu.set_editor_property("inputs", ins)
    cv = mel.create_material_expression(m, unreal.MaterialExpressionCameraVectorWS, -900, -300)
    tm = mel.create_material_expression(m, unreal.MaterialExpressionTime, -900, -220)
    tx = mel.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, -900, -120); tx.set_editor_property("parameter_name", "Cielo"); tx.set_editor_property("texture", tex0)
    tn = mel.create_material_expression(m, unreal.MaterialExpressionTextureObjectParameter, -900, 40); tn.set_editor_property("parameter_name", "Notte"); tn.set_editor_property("texture", notte0)
    tipo = par(unreal.MaterialExpressionScalarParameter, "Tipo", -900, 200, 0.0)
    luce = par(unreal.MaterialExpressionScalarParameter, "Luce", -900, 280, 1.0)
    giro = par(unreal.MaterialExpressionScalarParameter, "Giro", -900, 360, 0.0)
    tin = par(unreal.MaterialExpressionVectorParameter, "Tinta", -900, 440, unreal.LinearColor(1, 1, 1, 1))
    acc = par(unreal.MaterialExpressionVectorParameter, "Accento", -900, 600, unreal.LinearColor(1, 0.8, 0.5, 1))
    sole = par(unreal.MaterialExpressionVectorParameter, "SoleDir", -900, 760, unreal.LinearColor(0.5, 0.2, 0.4, 1))
    for e, nm in [(cv, "CV"), (tm, "T"), (tx, "Tex"), (tn, "Notte"), (tipo, "Tipo"), (luce, "Luce"), (giro, "Giro"), (tin, "Tinta"), (acc, "Accento"), (sole, "SoleDir")]:
        ok = mel.connect_material_expressions(e, "", cu, nm)
        if not ok:
            raise RuntimeError(f"Collegamento del cielo fallito {nm}")
    if not mel.connect_material_property(cu, "", emissive):
        raise RuntimeError("Uscita del cielo scollegata")
    mel.recompile_material(m)
    if not mel.get_material_property_input_node(m, emissive) or not EAL.save_loaded_asset(m):
        raise RuntimeError("Salvataggio del materiale del cielo fallito")
    unreal.log_warning("[CIELI] PASS 10 cieli, materiale creato")


if __name__ == "__main__":
    prepare(os.environ.get("GOLA_CIELI", r"D:\Fab_Download\PolyHaven\cieli"))
