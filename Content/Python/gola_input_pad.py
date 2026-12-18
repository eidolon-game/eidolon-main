"""La Gola — aggiunge a IMC_Gola le frecce per muoversi e tutti i comandi del controller (Xbox/PlayStation).
Si può rilanciare: non duplica le mappature già presenti.
Esegui: UnrealEditor-Cmd.exe LaGola.uproject -run=pythonscript -script=D:/LaGola/Content/Python/gola_input_pad.py -nullrhi -unattended"""
import unreal
EAL = unreal.EditorAssetLibrary
imc = unreal.load_asset('/Game/LaGola/Input/IMC_Gola')
def IA(n): return unreal.load_asset('/Game/LaGola/Input/' + n)
def K(name):
    k = unreal.Key(); k.set_editor_property('key_name', name); return k
PAD = [('IA_Move', 'Gamepad_Left2D'), ('IA_Look', 'Gamepad_Right2D'),
       ('IA_Move', 'Up'), ('IA_Move', 'Down'), ('IA_Move', 'Left'), ('IA_Move', 'Right'),
       ('IA_Attack', 'Gamepad_RightTrigger'), ('IA_Block', 'Gamepad_LeftTrigger'), ('IA_Roll', 'Gamepad_FaceButton_Right'),
       ('IA_Interact', 'Gamepad_FaceButton_Bottom'), ('IA_Grab', 'Gamepad_FaceButton_Left'), ('IA_Throw', 'Gamepad_FaceButton_Top'),
       ('IA_View', 'Gamepad_RightThumbstick'), ('IA_Dono1', 'Gamepad_LeftShoulder'), ('IA_Dono2', 'Gamepad_RightShoulder'),
       ('IA_Dono3', 'Gamepad_LeftThumbstick'), ('IA_Potion', 'Gamepad_DPad_Up'), ('IA_Drink', 'Gamepad_DPad_Down'),
       ('IA_Compass', 'Gamepad_DPad_Left'), ('IA_Skills', 'Gamepad_Special_Left'), ('IA_Pause', 'Gamepad_Special_Right')]
def mappings():
    dk = imc.get_editor_property('default_key_mappings'); return dk, list(dk.get_editor_property('mappings'))
dk, ms = mappings()
have = set((m.get_editor_property('action').get_name() if m.get_editor_property('action') else '', str(m.get_editor_property('key').get_editor_property('key_name'))) for m in ms)
added = 0
for a, k in PAD:
    if (a, k) in have: continue
    imc.map_key(IA(a), K(k)); added += 1
# modificatori: frecce come WASD, levetta destra con zona morta e un po' più veloce
def neg(): return unreal.new_object(unreal.InputModifierNegate, outer=imc)
def swz(): return unreal.new_object(unreal.InputModifierSwizzleAxis, outer=imc)
def dz():
    m = unreal.new_object(unreal.InputModifierDeadZone, outer=imc)
    try: m.set_editor_property('lower_threshold', 0.2)
    except Exception: pass
    return m
def scal(x, y):
    m = unreal.new_object(unreal.InputModifierScalar, outer=imc)
    try: m.set_editor_property('scalar', unreal.Vector(x, y, 1.0))
    except Exception: pass
    return m
want = {('IA_Move', 'Up'): lambda: [swz()], ('IA_Move', 'Down'): lambda: [swz(), neg()], ('IA_Move', 'Right'): lambda: [], ('IA_Move', 'Left'): lambda: [neg()],
        ('IA_Move', 'Gamepad_Left2D'): lambda: [dz()], ('IA_Look', 'Gamepad_Right2D'): lambda: [dz(), scal(2.2, 1.6)]}
dk, ms = mappings(); out = []
for m in ms:
    a = m.get_editor_property('action'); k = str(m.get_editor_property('key').get_editor_property('key_name'))
    key = (a.get_name() if a else '', k)
    if key in want: m.set_editor_property('modifiers', want[key]())
    out.append(m)
dk.set_editor_property('mappings', out); imc.set_editor_property('default_key_mappings', dk)
EAL.save_asset('/Game/LaGola/Input/IMC_Gola')
print('PADFIX aggiunte %d, totale %d mappature' % (added, len(out)))
