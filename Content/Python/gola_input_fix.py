"""Aggiunge i modificatori a WASD in IMC_Gola (UE 5.8: le mappature stanno in default_key_mappings.mappings).
W -> Y+ (swizzle), S -> Y- (swizzle+negate), D -> X+, A -> X- (negate). Look: mouse Y invertito -> negate Y."""
import unreal
imc = unreal.load_asset('/Game/LaGola/Input/IMC_Gola')
dk = imc.get_editor_property('default_key_mappings'); ms = list(dk.get_editor_property('mappings'))
def mod(kind):
    if kind == 'swz': return unreal.new_object(unreal.InputModifierSwizzleAxis, outer=imc)
    return unreal.new_object(unreal.InputModifierNegate, outer=imc)
want = {'W': ['swz'], 'S': ['swz', 'neg'], 'D': [], 'A': ['neg']}
out = []
for m in ms:
    a = m.get_editor_property('action'); k = str(m.get_editor_property('key').get_editor_property('key_name'))
    if a and a.get_name() == 'IA_Move' and k in want:
        m.set_editor_property('modifiers', [mod(x) for x in want[k]])
    out.append(m)
dk.set_editor_property('mappings', out); imc.set_editor_property('default_key_mappings', dk)
unreal.EditorAssetLibrary.save_asset('/Game/LaGola/Input/IMC_Gola')
for m in imc.get_editor_property('default_key_mappings').get_editor_property('mappings')[:4]:
    print('MAPFIX', m.get_editor_property('key').get_editor_property('key_name'), [x.get_class().get_name() for x in m.get_editor_property('modifiers')])
