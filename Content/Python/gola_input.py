"""La Gola — crea (o ripara) le Input Action e il Mapping Context usati da AGolaCharacter.
La cartella /Game/LaGola/Input era vuota: senza questi asset il personaggio non risponde ai tasti.
Esegui: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_input.py -nullrhi
oppure dalla console Python dell'editor: exec(open(r'D:/LaGola/Content/Python/gola_input.py').read())

Movimento (vedi AGolaCharacter::Move): MoveInput.Y = avanti/indietro, MoveInput.X = destra/sinistra.
  W -> Y+  (swizzle)      S -> Y-  (swizzle + negate)
  D -> X+                 A -> X-  (negate)"""
import unreal
ROOT = "/Game/LaGola"; AT = unreal.AssetToolsHelpers.get_asset_tools(); EAL = unreal.EditorAssetLibrary
if not EAL.does_directory_exist(ROOT + "/Input"): EAL.make_directory(ROOT + "/Input")

def create(name, cls):
    """InputActionFactory / InputMappingContextFactory non sono esposte a Python in UE 5.8 (per questo la cartella era vuota):
    1) factory=None -> Unreal sceglie da solo la factory che supporta la classe; 2) DataAssetFactory con la classe giusta."""
    a = None
    try: a = AT.create_asset(name, ROOT + "/Input", cls, None)
    except Exception as e: unreal.log_warning("gola_input: create_asset(None) %s: %s" % (name, e))
    if not a:
        f = unreal.DataAssetFactory(); f.set_editor_property("data_asset_class", cls)
        a = AT.create_asset(name, ROOT + "/Input", cls, f)
    if not a: raise RuntimeError("impossibile creare " + name)
    return a

def make_ia(name, vtype):
    path = f"{ROOT}/Input/{name}"
    ia = unreal.load_asset(path) if EAL.does_asset_exist(path) else create(name, unreal.InputAction)
    ia.set_editor_property("value_type", vtype); EAL.save_asset(path); return ia

IA = {}
for n in ("IA_Move", "IA_Look"): IA[n] = make_ia(n, unreal.InputActionValueType.AXIS2D)
BOOLS = [("IA_Attack", "LeftMouseButton"), ("IA_Block", "RightMouseButton"), ("IA_Roll", "SpaceBar"), ("IA_Interact", "E"),
         ("IA_View", "V"), ("IA_Grab", "Q"), ("IA_Throw", "R"), ("IA_Class1", "One"), ("IA_Class2", "Two"), ("IA_Class3", "Three"),
         ("IA_Class4", "Four"), ("IA_Dono1", "LeftShift"), ("IA_Dono2", "F"), ("IA_Dono3", "G"), ("IA_Pause", "Escape"),
         ("IA_Potion", "H"), ("IA_Compass", "B"), ("IA_Drink", "J"), ("IA_Skills", "K")]
for n, _ in BOOLS: IA[n] = make_ia(n, unreal.InputActionValueType.BOOLEAN)
unreal.log("gola_input: %d input action pronte" % len(IA))

imc_path = ROOT + "/Input/IMC_Gola"
imc = unreal.load_asset(imc_path) if EAL.does_asset_exist(imc_path) else create("IMC_Gola", unreal.InputMappingContext)
try: imc.unmap_all()
except Exception: pass

def K(name):
    k = unreal.Key()
    for how in ("key_name", "KeyName"):
        try: k.set_editor_property(how, name); return k
        except Exception: pass
    try:
        k.import_text(name); return k
    except Exception: pass
    raise RuntimeError("tasto non creabile: " + name)
MOVE = [("W", ["swz"]), ("S", ["swz", "neg"]), ("D", []), ("A", ["neg"])]
for k, _ in MOVE: imc.map_key(IA["IA_Move"], K(k))
imc.map_key(IA["IA_Look"], K("Mouse2D"))
for n, k in BOOLS: imc.map_key(IA[n], K(k))

# modificatori sul movimento: map_key restituisce una copia, quindi si lavora sull'array e lo si rimette
want = {k: mods for k, mods in MOVE}
def mk(kind):
    if kind == "swz": return unreal.new_object(unreal.InputModifierSwizzleAxis, outer=imc)
    return unreal.new_object(unreal.InputModifierNegate, outer=imc)
done = False
for prop in ("mappings", "default_key_mappings"):
    try:
        holder = imc.get_editor_property(prop)
        arr = holder if isinstance(holder, unreal.Array) else holder.get_editor_property("mappings")
        out = []
        for m in arr:
            kn = str(m.get_editor_property("key").get_editor_property("key_name"))
            if m.get_editor_property("action") == IA["IA_Move"] and kn in want:
                m.set_editor_property("modifiers", [mk(x) for x in want[kn]])
            out.append(m)
        if isinstance(holder, unreal.Array): imc.set_editor_property(prop, out)
        else: holder.set_editor_property("mappings", out); imc.set_editor_property(prop, holder)
        done = True; unreal.log("gola_input: modificatori WASD impostati via '%s'" % prop); break
    except Exception as e:
        unreal.log_warning("gola_input: proprieta' %s non usabile: %s" % (prop, e))
if not done: unreal.log_error("gola_input: non riesco a impostare i modificatori di WASD (il movimento sara' storto)")
EAL.save_asset(imc_path)
unreal.log("gola_input: IMC_Gola salvato")
