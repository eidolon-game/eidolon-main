"""La Gola - NEMICI PROVVISORI (8 nov 2026).
Prende i modelli animati CC0 di Quaternius (scaricati in D:/Fab_Download/Nemici) e prepara un FBX per ogni nemico/padrone
in D:/LaGola/Content_Raw/Nemici/<Nome>/SK_<Nome>.fbx con:
 - scala giusta (vedi TAB: altezza/lunghezza "vera" in gioco divisa per Def.Scale, perche' il gioco moltiplica l'attore per Def.Scale),
 - muso verso -Y in Blender (stessa convenzione delle creature v4: export axis_forward='-Y', axis_up='Z'), piedi a Z=0,
 - un'unica mesh skinnata (i pezzi rigidi attaccati alle ossa diventano pelle pesata al 100% sul loro osso),
 - animazioni con nomi uniformi: Idle, Walk, Run, Attack1, Attack2, Hit, Death (+ Attack3, Special, Roar se ci sono).
   Quelle che il pacchetto non ha vengono SINTETIZZATE muovendo l'osso radice sopra l'Idle (affondo, balzo, sussulto, caduta).
Uso (in background):
  blender.exe -b --factory-startup --python D:/LaGola/Tools/Blender/nemici_provvisori.py -- [Nome1 Nome2 ...]
Senza nomi li fa tutti. Il resoconto va in D:/LaGola/Content_Raw/Nemici/_resoconto.json"""
import bpy, sys, os, math, json
from mathutils import Matrix, Vector, Quaternion, Euler
from bpy_extras import anim_utils

DL = "D:/Fab_Download/Nemici"
OUT = "D:/LaGola/Content_Raw/Nemici"
RPG = DL + "/Quaternius_RPGCharacters/x/RPG Characters - Nov 2020/FBX/"
SRC = {   # file, rotazione Z (gradi) per portare il muso a -Y, misura ('h' altezza, 'l' lunghezza Y, 'w' ingombro max X/Y)
    "Warrior": (RPG + "Warrior.fbx", 0, 'h'), "Rogue": (RPG + "Rogue.fbx", 0, 'h'), "Wizard": (RPG + "Wizard.fbx", 0, 'h'),
    "Cleric": (RPG + "Cleric.fbx", 0, 'h'), "Monk": (RPG + "Monk.fbx", 0, 'h'), "Ranger": (RPG + "Ranger.fbx", 0, 'h'),
    "Knight": (DL + "/Quaternius_Knight/x/Knight Character by @Quaternius/FBX/KnightCharacter.fbx", 0, 'h'),
    "Human": (DL + "/Quaternius_AnimatedHuman/x/Animated Human by @Quaternius/FBX/Animated Human.fbx", 0, 'h'),
    "UAL": (DL + "/Quaternius_UniversalAnimationLibrary/x/Animation Library[Standard]/Unreal Engine/AL_Standard.fbx", 0, 'h'),
    "Skeleton": (DL + "/Quaternius_AnimatedMonsterPack/x/Animated Monster Pack by @Quaternius/FBX/Skeleton.fbx", 0, 'h'),
    "Bat": (DL + "/Quaternius_AnimatedMonsterPack/x/Animated Monster Pack by @Quaternius/FBX/Bat.fbx", 0, 'w'),
    "Dragon": (DL + "/Quaternius_AnimatedMonsterPack/x/Animated Monster Pack by @Quaternius/FBX/Dragon.fbx", 0, 'w'),
    "Slime": (DL + "/Quaternius_AnimatedMonsterPack/x/Animated Monster Pack by @Quaternius/FBX/Slime.fbx", -90, 'h'),
    "Wolf": (DL + "/Quaternius_AnimalsVol2/x/Animal Pack Vol.2 by @Quaternius/FBX/Wolf.fbx", -90, 'l'),
    "Cat": (DL + "/Quaternius_AnimalsVol2/x/Animal Pack Vol.2 by @Quaternius/FBX/Cat.fbx", 90, 'l'),
    "Piranha": (DL + "/Quaternius_AnimalsVol2/x/Animal Pack Vol.2 by @Quaternius/FBX/Piranha.fbx", 0, 'l'),
    "Horse": (DL + "/Quaternius_FarmAnimals/x/Farm Animals by @Quaternius/FBX/Horse.fbx", 0, 'l'),
    "Cow": (DL + "/Quaternius_FarmAnimals/x/Farm Animals by @Quaternius/FBX/Cow.fbx", 0, 'l'),
    "Shark": (DL + "/Quaternius_Fish/x/Animated Fish Pack by @Quaternius/FBX/Shark.fbx", 0, 'l'),
    "Whale": (DL + "/Quaternius_Fish/x/Animated Fish Pack by @Quaternius/FBX/Whale.fbx", 0, 'l'),
    "Dolphin": (DL + "/Quaternius_Fish/x/Animated Fish Pack by @Quaternius/FBX/Dolphin.fbx", 0, 'l'),
    "Manta": (DL + "/Quaternius_Fish/x/Animated Fish Pack by @Quaternius/FBX/Manta ray.fbx", 0, 'w'),
}
# clip: nome -> (clip sorgente | "@Sorgente:Clip" | None=Idle/nuoto, velocita', sovrapposizione procedurale, fotogrammi se sintetica)
RPG_BASE = {"Idle": ("Idle",), "Walk": ("Walk",), "Run": ("Run",), "Hit": ("RecieveHit",), "Death": ("Death",)}
CLIPS = {
    "Warrior": dict(RPG_BASE, Attack1=("Sword_AttackFast",), Attack2=("Sword_Attack",), Attack3=("Punch",), Special=("Roll",)),
    "Rogue": dict(RPG_BASE, Attack1=("Dagger_Attack",), Attack2=("Dagger_Attack2",), Attack3=("Punch",), Special=("Roll",)),
    "Wizard": dict(RPG_BASE, Attack1=("Staff_Attack",), Attack2=("Spell1",), Attack3=("Punch",), Special=("Spell2",)),
    "Cleric": dict(RPG_BASE, Attack1=("Staff_Attack",), Attack2=("Spell1",), Attack3=("Punch",), Special=("Spell2",)),
    "Monk": dict(RPG_BASE, Attack1=("Attack",), Attack2=("Attack2",), Special=("Roll",)),
    "Ranger": dict(RPG_BASE, Attack1=("Punch",), Attack2=("Bow_Attack_Shoot",), Attack3=("Bow_Attack_Draw",), Special=("Roll",)),
    "Knight": {"Idle": ("Idle",), "Walk": ("Walking",), "Run": ("Run",), "Attack1": ("Run_swordAttack",), "Attack2": ("swordAttackJump",),
               "Hit": (None, 1, "hit", 14), "Death": ("Death",), "Special": ("Roll_sword",)},
    "Human": {"Idle": ("Idle",), "Walk": ("Walk",), "Run": ("Run",), "Attack1": ("Punch",), "Attack2": ("Punch", 0.7, "lunge"),
              "Hit": (None, 1, "hit", 14), "Death": ("Death",), "Special": ("Jump",)},
    "UAL": {"Idle": ("Idle_Loop",), "Walk": ("Walk_Loop",), "Run": ("Jog_Fwd_Loop",), "Attack1": ("Punch_Jab",), "Attack2": ("Sword_Attack",),
            "Attack3": ("Punch_Cross",), "Hit": ("Hit_Chest",), "Death": ("Death01",), "Special": ("Spell_Simple_Shoot",)},
    "Skeleton": {"Idle": ("Idle",), "Walk": ("Running", 0.6), "Run": ("Running",), "Attack1": ("Attack",), "Attack2": ("Attack", 0.7, "lunge"),
                 "Hit": (None, 1, "hit", 14), "Death": ("Death",), "Special": ("Spawn",)},
    "Bat": {"Idle": ("Flying",), "Walk": ("Flying",), "Run": ("Flying", 1.4), "Attack1": ("Attack",), "Attack2": ("Attack2",), "Hit": ("Hit",), "Death": ("Death",)},
    "Slime": {"Idle": ("Idle",), "Walk": ("Walk",), "Run": ("Walk", 1.5), "Attack1": ("Attack",), "Attack2": ("Attack", 0.6, "lunge"),
              "Hit": (None, 1, "hit", 14), "Death": ("Death",)},
    "Wolf": {"Idle": ("Idle",), "Walk": ("Walking",), "Run": ("Walking", 1.9), "Attack1": (None, 1, "lunge", 22), "Attack2": (None, 1, "hop", 30),
             "Hit": (None, 1, "hit", 14), "Death": (None, 1, "death", 36)},
    "Horse": {"Idle": ("Idle",), "Walk": ("Walk",), "Run": ("Run",), "Attack1": (None, 1, "lunge", 22), "Attack2": ("Jump",),
              "Hit": (None, 1, "hit", 14), "Death": ("Death",)},
    "Shark": {"Idle": ("Swim", 0.5), "Walk": ("Swim",), "Run": ("Swim", 1.6), "Attack1": ("Swim", 1, "lunge", 22), "Attack2": ("Swim", 1, "slam", 36),
              "Hit": ("Swim", 1, "hit", 14), "Death": ("Swim", 0.3, "belly", 40)},
    "Piranha": {"Idle": ("Swimming", 0.5), "Walk": ("Swimming",), "Run": ("Swimming", 1.6), "Attack1": ("Bite",), "Attack2": ("Bite", 0.8, "lunge"),
                "Hit": ("Swimming", 1, "hit", 14), "Death": ("Swimming", 0.3, "belly", 40)},
}
CLIPS["Dragon"] = CLIPS["Bat"]; CLIPS["Cat"] = CLIPS["Wolf"]; CLIPS["Cow"] = CLIPS["Horse"]
for _f in ("Whale", "Dolphin", "Manta"): CLIPS[_f] = CLIPS["Shark"]
# goblin: Attack1 veloce (pugnale), Attack2 a BALZO (pugnale + salto), Attack3 LANCIO (gesto del mago), schivata
CLIPS["Goblin"] = dict(CLIPS["Rogue"], Attack2=("Dagger_Attack2", 0.85, "hop"), Attack3=("@Wizard:Spell1",))
CLIPS["Hobgoblin"] = dict(CLIPS["Warrior"], Attack2=("Sword_Attack", 0.9, "lunge"))
CLIPS["ReGoblin"] = dict(CLIPS["Warrior"], Attack2=("Sword_Attack", 0.8, "lunge"), Roar=("@Wizard:Spell2",))

# nemico -> (sorgente, misura vera in gioco in metri, Def.Scale del codice, ritocchi, set di clip, nota)
TAB = {
    # ---- umanoidi ----
    "Goblin": ("Rogue", 1.1, 0.62, "goblin", "Goblin", "gracile, testa grande, pelle verde; gira in gruppo"),
    "Berretto_Rosso": ("Rogue", 1.2, 0.8, "goblin_rosso", "Goblin", "goblin col berretto rosso"),
    "Hobgoblin": ("Warrior", 1.95, 1.15, "hobgoblin", "Hobgoblin", "piu' grosso, armatura rozza"),
    "Re_dei_Goblin": ("Warrior", 2.2, 1.4, "re_goblin", "ReGoblin", "massiccio, corona e mantello"),
    "Ghoul": ("Monk", 1.8, 1.0, None, None, ""), "Ghoul_Anziano": ("Monk", 2.1, 1.2, None, None, ""),
    "Esploratore_Smarrito": ("Ranger", 1.8, 1.0, None, None, "arco: Attack2 = tiro"),
    "Soldato_Aurenne": ("Knight", 1.85, 1.05, None, None, ""),
    "Qalupalik": ("Wizard", 1.75, 1.05, None, None, ""),
    "Pesta_Rastrello": ("Cleric", 1.7, 1.0, None, None, "il bastone fa da rastrello"),
    "Pesta_Scopa": ("Cleric", 1.7, 1.0, None, None, "il bastone fa da scopa"),
    "Jorogumo": ("Wizard", 2.0, 1.3, None, None, "MANCA il ragno: solo la forma di donna"),
    "Strzyga": ("Rogue", 1.8, 1.0, None, None, ""),
    "Pellegrino_Senza_Volto": ("Cleric", 2.3, 1.2, None, None, "il volto c'e' ancora"),
    "Annegata": ("Cleric", 1.75, 1.0, None, None, ""),
    "Jotun_Caldera": ("Warrior", 4.0, 2.2, None, None, "gigante"),
    "Yuki_Onna": ("Wizard", 1.8, 1.0, None, None, ""),
    "Discensore_Gelato": ("Knight", 1.95, 1.1, None, None, ""),
    "Annegato_Sospeso": ("Human", 1.9, 1.1, None, None, ""),
    "Sirena_Rovescia": ("Wizard", 2.1, 1.2, None, None, "MANCA la coda di pesce"),
    "Statua_che_Respira": ("UAL", 2.5, 1.4, None, None, "manichino liscio"),
    "Golem_di_Muschio": ("Warrior", 3.2, 1.8, None, None, ""),
    "Ombra_Staccata": ("UAL", 1.8, 1.0, None, None, "manichino liscio"),
    "Eco_Solido": ("UAL", 2.3, 1.3, None, None, "manichino liscio"),
    "Cieco_Luminoso": ("Wizard", 2.8, 1.6, None, None, ""),
    "Vecchio_Bambino": ("Human", 1.3, 0.8, None, None, ""),
    "Soldato_di_Domani": ("Knight", 2.1, 1.2, None, None, ""),
    "Il_Tuo_Riflesso": ("UAL", 1.8, 1.0, None, None, "manichino: andrebbe il corpo del giocatore"),
    "Ricordo_Mangiato": ("Human", 1.8, 1.0, None, None, ""),
    "Dente_del_Patto": ("Warrior", 2.6, 1.5, None, None, ""),
    "Fata_Spenta": ("Wizard", 1.5, 0.9, None, None, "MANCANO le ali"),
    "Discensore_Rango_S": ("Knight", 1.95, 1.1, None, None, ""),
    "Guardia_Vigilanza": ("Knight", 1.85, 1.0, None, None, ""),
    # ---- non morti ----
    "Scheletro_Sale": ("Skeleton", 1.8, 1.0, None, None, ""), "Capitano_Ossa": ("Skeleton", 2.0, 1.1, None, None, ""),
    # ---- quadrupedi (misura = lunghezza muso-coda) ----
    "Ratto_Sale": ("Cat", 0.9, 0.6, None, None, "gatto al posto del ratto"),
    "Ratto_Madre": ("Cat", 1.8, 1.4, None, None, "gatto al posto del ratto"),
    "Barghest": ("Wolf", 2.0, 1.2, None, None, ""), "Capobranco": ("Wolf", 2.4, 1.35, None, None, ""),
    "Lupo_Basalto": ("Wolf", 2.2, 1.2, None, None, ""), "Nue": ("Wolf", 2.6, 1.4, None, None, ""),
    "Salamandra_Brina": ("Cat", 1.8, 1.1, None, None, "MANCA una lucertola"),
    "Peluda": ("Cow", 3.0, 1.6, None, None, ""), "Bukavac": ("Cow", 2.8, 1.6, None, None, ""),
    "Kelpie": ("Horse", 2.5, 1.3, None, None, ""), "Each_uisge": ("Horse", 2.8, 1.5, None, None, ""),
    # ---- volanti (misura = apertura) ----
    "Falena_Nera": ("Bat", 1.6, 0.9, None, None, "pipistrello al posto della falena"),
    "Mantide_di_Quarzo": ("Dragon", 2.0, 1.1, None, None, "MANCA un insetto"),
    "Grootslang_giovane": ("Dragon", 3.5, 2.0, None, None, "MANCA il serpente-elefante"),
    "Grootslang": ("Dragon", 4.0, 1.8, None, None, "MANCA il serpente-elefante"),
    # ---- acqua ----
    "Medusa_Pendula": ("Manta", 1.5, 1.0, None, None, "manta al posto della medusa"),
    "Denti_Erranti": ("Piranha", 0.8, 0.7, None, None, ""),
    # ---- informi (melma) ----
    "Spiritello_Leshy": ("Slime", 0.6, 0.7, None, None, ""), "Fuoco_Freddo": ("Slime", 0.8, 0.8, None, None, ""),
    "Coro_degli_Annegati": ("Slime", 1.6, 1.5, None, None, ""), "Granchio_di_Soffitto": ("Slime", 0.8, 1.3, None, None, "MANCA il granchio"),
    "Clessidra_Vivente": ("Slime", 1.6, 1.5, None, None, ""), "Polipo_di_Carne": ("Slime", 1.5, 1.6, None, None, "MANCANO i tentacoli"),
    "Feto_di_Pietra": ("Slime", 2.4, 2.0, None, None, ""), "Coro_di_Bocche": ("Slime", 2.0, 1.8, None, None, ""),
    "Mimic": ("Slime", 0.9, 1.0, None, None, "MANCA lo scrigno"),
    # ---- PADRONI ----
    "Annis_Faccia_Blu": ("Cleric", 3.0, 1.5, None, None, ""),
    "Gashadokuro": ("Skeleton", 6.0, 2.6, None, None, ""),
    "Leshy_Antico": ("Monk", 4.0, 2.2, None, None, "MANCANO corna/rami"),
    "Chimera": ("Wolf", 4.0, 2.4, None, None, "MANCANO le tre teste"),
    "Bukavac_Urlante": ("Cow", 4.5, 2.2, None, None, ""),
    "Nuckelavee": ("Horse", 4.0, 2.8, None, None, "MANCA il cavaliere fuso"),
    "Cuore_di_Ghiaccio": ("Slime", 3.0, 2.4, None, None, ""),
    "Surtr_Capovolto": ("Warrior", 6.0, 3.2, None, None, ""),
    "Kraken_Giovane": ("Slime", 3.0, 2.8, None, None, "MANCANO i tentacoli"),
    "Hafgufa": ("Whale", 6.0, 3.8, None, None, ""),
    "Il_Pastore_Pietrificato": ("UAL", 4.5, 2.6, None, None, ""),
    "Madre_di_Pietra": ("Cleric", 6.0, 4.0, None, None, ""),
    "Camazotz": ("Bat", 5.0, 2.4, None, None, ""),
    "Bakunawa": ("Dragon", 6.0, 4.5, None, None, "drago alato al posto del serpente"),
    "Cronomante_Cieco": ("Wizard", 4.0, 2.5, None, None, ""),
    "Ouroboros_di_Cenere": ("Shark", 6.0, 5.0, None, None, "squalo al posto del serpente"),
    "La_Lingua": ("Dolphin", 5.0, 3.5, None, None, ""),
    "Falag": ("Warrior", 6.0, 5.5, None, None, ""),
    "La_Prima_Gola": ("Cleric", 5.0, 3.0, None, None, ""),
    "Erebo": ("UAL", 6.0, 4.0, None, None, ""),
    "Nyx": ("Wizard", 4.0, 2.6, None, None, ""),
    "Rahu": ("Monk", 5.0, 3.0, None, None, ""),
    "Abel": ("Rogue", 2.2, 1.6, None, None, ""),
}

def log(*a): print("[NEMICI]", *a, flush=True)

def clean(name):
    n = name.split("|")[-1]
    for p in ("Bat_", "Dragon_", "Skeleton_", "Slime_"):
        if n.startswith(p): n = n[len(p):]
    return n

def channels(action):
    cb = anim_utils.action_get_channelbag_for_slot(action, action.slots[0]) if action.slots else None
    return list(cb.fcurves) if cb else []

def import_fbx(path):
    before = set(bpy.data.objects); before_a = set(bpy.data.actions)
    bpy.ops.import_scene.fbx(filepath=path)
    objs = [o for o in bpy.data.objects if o not in before]
    acts = [a for a in bpy.data.actions if a not in before_a]
    return objs, acts

def prepare(objs):
    """una sola mesh skinnata + armatura, posa di riposo"""
    rigs = [o for o in objs if o.type == 'ARMATURE']
    rig = max(rigs, key=lambda r: len(r.data.bones))   # il pipistrello ha anche una "EyeArmature" a parte
    for r in rigs: r.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    meshes = [o for o in objs if o.type == 'MESH']
    root = [b for b in rig.data.bones if not b.parent][0].name
    for m in meshes:
        mw = m.matrix_world.copy()
        has_arm = any(md.type == 'ARMATURE' and md.object == rig for md in m.modifiers) and any(vg.name in rig.data.bones for vg in m.vertex_groups)
        if not has_arm and not (m.parent_type == 'BONE' and m.parent == rig):
            for md in list(m.modifiers):
                if md.type == 'ARMATURE': m.modifiers.remove(md)
        if m.parent_type == 'BONE' and m.parent == rig and m.parent_bone:
            for vg in list(m.vertex_groups): m.vertex_groups.remove(vg)
            vg = m.vertex_groups.new(name=m.parent_bone); vg.add(list(range(len(m.data.vertices))), 1.0, 'REPLACE')
            md = m.modifiers.new("Armature", 'ARMATURE'); md.object = rig
        elif not has_arm:   # pezzo libero (occhi del pipistrello...): ogni vertice all'osso piu' vicino
            for vg in list(m.vertex_groups): m.vertex_groups.remove(vg)
            segs = [(b.name, rig.matrix_world @ b.head_local, rig.matrix_world @ b.tail_local) for b in rig.data.bones if b.use_deform]
            def nearest(p):
                best, bd = root, 1e9
                for n, a, b in segs:
                    ab = b - a; t = max(0.0, min(1.0, (p - a).dot(ab) / max(1e-9, ab.length_squared))); dd = (a + ab * t - p).length
                    if dd < bd: bd, best = dd, n
                return best
            for v in m.data.vertices:
                n = nearest(mw @ v.co); vg = m.vertex_groups.get(n) or m.vertex_groups.new(name=n); vg.add([v.index], 1.0, 'REPLACE')
            md = m.modifiers.new("Armature", 'ARMATURE'); md.object = rig
        for md in m.modifiers:
            if md.type == 'ARMATURE': md.object = rig
        m.parent = None; m.matrix_world = mw
    bpy.context.view_layer.update()
    # mesh: trasformazioni dentro i vertici
    for m in meshes:
        m.data = m.data.copy() if m.data.users > 1 else m.data
        m.data.transform(m.matrix_world); m.matrix_world = Matrix.Identity(4)
    bpy.ops.object.select_all(action='DESELECT')
    main = max(meshes, key=lambda o: len(o.vertex_groups) * 100000 + len(o.data.vertices))
    for m in meshes: m.select_set(True)
    bpy.context.view_layer.objects.active = main
    if len(meshes) > 1: bpy.ops.object.join()
    for r in rigs:
        if r != rig: bpy.data.objects.remove(r, do_unlink=True)
    return rig, main

def rest_bbox(mesh):
    dg = bpy.context.evaluated_depsgraph_get(); e = mesh.evaluated_get(dg)
    pts = [mesh.matrix_world @ v.co for v in e.data.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    return mn, mx

def bone_basis(vals, pb_mode):
    loc = Vector((vals.get(("location", 0), 0), vals.get(("location", 1), 0), vals.get(("location", 2), 0)))
    if ("rotation_quaternion", 0) in vals and pb_mode == 'QUATERNION':
        rot = Quaternion([vals.get(("rotation_quaternion", i), 1.0 if i == 0 else 0.0) for i in range(4)]).to_matrix().to_4x4()
    elif ("rotation_euler", 0) in vals:
        rot = Euler([vals.get(("rotation_euler", i), 0) for i in range(3)], pb_mode if pb_mode not in ('QUATERNION', 'AXIS_ANGLE') else 'XYZ').to_matrix().to_4x4()
    elif ("rotation_quaternion", 0) in vals:
        rot = Quaternion([vals.get(("rotation_quaternion", i), 1.0 if i == 0 else 0.0) for i in range(4)]).to_matrix().to_4x4()
    else: rot = Matrix.Identity(4)
    sc = Vector([vals.get(("scale", i), 1.0) for i in range(3)])
    return Matrix.Translation(loc) @ rot @ Matrix.Diagonal(sc.to_4d())

def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def overlay(kind, t, h, L, W):
    """matrice in spazio armatura applicata alle ossa radice (muso a -Y, su = +Z)"""
    I = Matrix.Identity(4)
    def about(pivot, axis, ang): return Matrix.Translation(pivot) @ Matrix.Rotation(ang, 4, axis) @ Matrix.Translation(-pivot)
    if kind == "lunge":   # affondo: avanti e giu', poi torna
        p = math.sin(math.pi * ease(t)) ** 1.5
        return Matrix.Translation((0, -0.25 * L * p, 0)) @ about(Vector((0, 0, 0.45 * h)), 'X', math.radians(18) * p)
    if kind == "hop":     # balzo in avanti
        u = ease((t - 0.1) / 0.65); z = 0.45 * h * math.sin(math.pi * u) if 0 < u < 1 else 0.0
        fw = 0.7 * max(L, 0.6 * h) * math.sin(math.pi * 0.5 * u) * (1 - ease((t - 0.8) / 0.2))
        return Matrix.Translation((0, -fw, z)) @ about(Vector((0, 0, 0.45 * h)), 'X', math.radians(14) * math.sin(math.pi * u))
    if kind == "hit":     # sussulto all'indietro
        p = math.sin(math.pi * t) * (1 - 0.3 * t)
        return Matrix.Translation((0, 0.06 * max(L, 0.4 * h) * p, 0)) @ about(Vector((0, 0, 0)), 'X', -math.radians(9) * p)
    if kind == "death":   # crolla su un fianco e resta giu'
        p = ease(t / 0.7)
        return about(Vector((0.45 * W, 0, 0)), 'Y', math.radians(85) * p) @ Matrix.Translation((0, 0, -0.05 * h * p))
    if kind == "belly":   # pesci: pancia all'aria e affonda
        p = ease(t / 0.8)
        return Matrix.Translation((0, 0, -0.3 * h * p)) @ about(Vector((0, 0, 0.5 * h)), 'Y', math.radians(180) * p)
    if kind == "slam":    # si impenna e sbatte giu'
        a = -math.radians(28) * math.sin(math.pi * ease(t / 0.55)) if t < 0.55 else math.radians(22) * math.sin(math.pi * ease((t - 0.55) / 0.45))
        return Matrix.Translation((0, -0.15 * L * ease(t), 0)) @ about(Vector((0, 0.2 * L, 0.3 * h)), 'X', a)
    return I

def bake_clip(rig, name, src, speed, kind, nframes, k, dims, roots):
    """crea l'azione 'name' campionando 'src' (velocita', sovrapposizione sulle radici)"""
    s0, s1 = src.frame_range
    srclen = max(1.0, s1 - s0)
    loop = kind is None and name in ("Idle", "Walk", "Run")
    if nframes: n = int(nframes)
    else: n = max(2, int(round(srclen / speed)))
    fcs = channels(src)
    act = bpy.data.actions.new("NEW_" + name); act.use_fake_user = False
    slot = act.slots.new(id_type='OBJECT', name=rig.name)
    strip = act.layers.new("Layer").strips.new(type='KEYFRAME')
    cb = strip.channelbag(slot, ensure=True)
    h, L, W = dims
    # raggruppa per osso
    per_bone = {}
    for fc in fcs:
        dp = fc.data_path
        if not dp.startswith('pose.bones["'): continue
        bn = dp.split('"')[1]; prop = dp.split('.')[-1]
        per_bone.setdefault(bn, []).append((prop, fc.array_index, fc))
    wrap = loop or (kind is not None and bool(nframes))   # cicli e clip sintetiche sopra l'Idle/nuoto: la base gira in tondo
    frames = [s0 + (i * speed) % srclen if wrap else min(s1, s0 + i * speed) for i in range(n + 1)]
    for bn, chans in per_bone.items():
        if bn not in rig.pose.bones: continue
        pb = rig.pose.bones[bn]
        if bn in roots and kind:
            rest = rig.data.bones[bn].matrix_local
            out = {("location", j): [] for j in range(3)}; out.update({("rotation_quaternion", j): [] for j in range(4)}); out.update({("scale", j): [] for j in range(3)})
            for i, sf in enumerate(frames):
                vals = {(p, ix): fc.evaluate(sf) for p, ix, fc in chans}
                for j in range(3):
                    if ("location", j) in vals: vals[("location", j)] *= k
                B = bone_basis(vals, pb.rotation_mode)
                D = overlay(kind, i / n, h, L, W)
                NB = rest.inverted() @ D @ rest @ B
                lo, ro, sc = NB.decompose()
                for j in range(3): out[("location", j)].append(lo[j]); out[("scale", j)].append(sc[j])
                for j in range(4): out[("rotation_quaternion", j)].append(ro[j])
            pb.rotation_mode = 'QUATERNION'
            items = [(p, ix, v) for (p, ix), v in out.items()]
        else:
            items = []
            for p, ix, fc in chans:
                v = [fc.evaluate(sf) for sf in frames]
                if p == "location": v = [x * k for x in v]
                items.append((p, ix, v))
        for p, ix, v in items:
            fc = cb.fcurves.new('pose.bones["%s"].%s' % (bn, p), index=ix, group_name=bn)
            fc.keyframe_points.add(len(v))
            co = []
            for i, x in enumerate(v): co += [float(i), float(x)]
            fc.keyframe_points.foreach_set("co", co)
            fc.keyframe_points.foreach_set("interpolation", [1] * len(v))   # LINEAR
            fc.update()
    # le radici senza canali nella sorgente ma con sovrapposizione
    if kind:
        for bn in roots:
            if bn in per_bone or bn not in rig.pose.bones: continue
            rest = rig.data.bones[bn].matrix_local; rig.pose.bones[bn].rotation_mode = 'QUATERNION'
            vals = {}
            for p, cnt in (("location", 3), ("rotation_quaternion", 4), ("scale", 3)):
                for ix in range(cnt):
                    v = []
                    for i in range(n + 1):
                        NB = rest.inverted() @ overlay(kind, i / n, h, L, W) @ rest
                        lo, ro, sc = NB.decompose(); v.append({"location": lo, "rotation_quaternion": ro, "scale": sc}[p][ix])
                    fc = cb.fcurves.new('pose.bones["%s"].%s' % (bn, p), index=ix, group_name=bn)
                    fc.keyframe_points.add(len(v)); co = []
                    for i, x in enumerate(v): co += [float(i), float(x)]
                    fc.keyframe_points.foreach_set("co", co); fc.update()
    return act

def weights_dominant(mesh):
    names = {vg.index: vg.name for vg in mesh.vertex_groups}; dom = []
    for v in mesh.data.vertices:
        best = max(v.groups, key=lambda g: g.weight, default=None)
        dom.append(names.get(best.group) if best else None)
    return dom

def add_part(mesh, rig, obj, bone, color):
    m = bpy.data.materials.new("M_" + obj.name); m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    if bsdf: bsdf.inputs["Base Color"].default_value = (*color, 1); bsdf.inputs["Roughness"].default_value = 0.5
    m.diffuse_color = (*color, 1)
    obj.data.materials.append(m)
    vg = obj.vertex_groups.new(name=bone); vg.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')
    bpy.ops.object.select_all(action='DESELECT'); obj.select_set(True); mesh.select_set(True)
    bpy.context.view_layer.objects.active = mesh; bpy.ops.object.join()

def tint(mesh, keys, color):
    for slot in mesh.material_slots:
        m = slot.material
        if not m or not any(kk in m.name.lower() for kk in keys): continue
        m.diffuse_color = (*color, 1)
        if m.use_nodes:
            b = next((nd for nd in m.node_tree.nodes if nd.type == 'BSDF_PRINCIPLED'), None)
            if b and not b.inputs["Base Color"].is_linked: b.inputs["Base Color"].default_value = (*color, 1)

def ritocchi(kind, rig, mesh):
    """goblin & co.: proporzioni e accessori (sulla posa di riposo; i pesi restano quelli originali)"""
    if not kind: return
    B = rig.data.bones
    head = B["Head"].head_local.copy(); head_top = B["Head_end"].tail_local.copy() if "Head_end" in B else head + Vector((0, 0, 0.3))
    dom = weights_dominant(mesh)
    arm = ("Shoulder", "UpperArm", "LowerArm", "Fist", "Thumb", "Weapon")
    legs = ("UpperLeg", "LowerLeg", "Foot")
    sh_z = B["UpperArm.L"].head_local.z
    if kind.startswith("goblin"):
        for v, d in zip(mesh.data.vertices, dom):
            c = v.co
            if d and d.startswith(("Head", "Neck")) and d != "Neck":
                v.co = head + (c - head) * 1.22                     # testa grande
            elif d and d.startswith(arm):
                v.co = Vector((c.x, c.y * 0.78, sh_z + (c.z - sh_z) * 0.78))   # braccia sottili
            elif d and d.startswith(legs):
                side = "L" if d.endswith(".L") else "R"; bx = B["UpperLeg." + side].head_local.x
                v.co = Vector((bx + (c.x - bx) * 0.75, c.y * 0.75, c.z))      # gambe magre
            else:
                v.co = Vector((c.x * 0.8, c.y * 0.8, c.z))                     # busto stretto
        tint(mesh, ("skin", "face", "body"), (0.28, 0.38, 0.14))
        ears = []
        hv = [v.co for v, d in zip(mesh.data.vertices, dom) if d == "Head"]
        hx = max(abs(c.x) for c in hv) if hv else 0.25; hz = (min(c.z for c in hv) + max(c.z for c in hv)) / 2 if hv else head.z + 0.2
        hy = sum(c.y for c in hv) / len(hv) if hv else head.y
        for sx in (1, -1):   # orecchie a punta che escono dal cappuccio
            bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.07, radius2=0.0, depth=0.42,
                                            location=Vector((sx * (hx + 0.12), hy, hz + 0.05)), rotation=(0, sx * math.radians(70), 0))
            ears.append(bpy.context.active_object)
        for e in ears: add_part(mesh, rig, e, "Head", (0.28, 0.38, 0.14))
        if kind == "goblin_rosso":
            hv = [v.co for v, d in zip(mesh.data.vertices, dom) if d == "Head"]
            if hv: head_top = Vector((head.x, sum(c.y for c in hv) / len(hv), max(c.z for c in hv) - 0.08))
            bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.24, radius2=0.03, depth=0.45, location=head_top + Vector((0, 0.04, 0.12)), rotation=(math.radians(15), 0, 0))
            add_part(mesh, rig, bpy.context.active_object, "Head", (0.55, 0.04, 0.03))
    elif kind == "hobgoblin":
        for v, d in zip(mesh.data.vertices, dom):
            if d and not d.startswith(arm + legs + ("Head",)): v.co = Vector((v.co.x * 1.1, v.co.y * 1.12, v.co.z))
        tint(mesh, ("skin", "face"), (0.33, 0.36, 0.2))
    elif kind == "re_goblin":
        for v, d in zip(mesh.data.vertices, dom):
            c = v.co
            if d and d.startswith(arm): v.co = Vector((c.x, c.y * 1.2, sh_z + (c.z - sh_z) * 1.2))
            elif d and d.startswith(legs):
                side = "L" if d.endswith(".L") else "R"; bx = B["UpperLeg." + side].head_local.x
                v.co = Vector((bx + (c.x - bx) * 1.15, c.y * 1.15, c.z))
            elif d and not d.startswith("Head"): v.co = Vector((c.x * 1.18, c.y * 1.2, c.z))
        tint(mesh, ("skin", "face"), (0.3, 0.36, 0.16))
        # corona: anello di punte appoggiato sulla testa (sul punto piu' alto della mesh della testa, non sulla punta dell'osso)
        hv = [v.co for v, d in zip(mesh.data.vertices, dom) if d == "Head"]
        if hv: head_top = Vector((head.x, sum(c.y for c in hv) / len(hv), max(c.z for c in hv) - 0.04))
        r = 0.2
        bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=0.09, location=head_top + Vector((0, 0, -0.02)))
        crown = [bpy.context.active_object]
        for i in range(6):
            a = i / 6 * math.tau
            bpy.ops.mesh.primitive_cone_add(vertices=4, radius1=0.05, radius2=0, depth=0.16, location=head_top + Vector((r * math.cos(a), r * math.sin(a), 0.1)))
            crown.append(bpy.context.active_object)
        bpy.ops.object.select_all(action='DESELECT')
        for c in crown: c.select_set(True)
        bpy.context.view_layer.objects.active = crown[0]; bpy.ops.object.join()
        add_part(mesh, rig, crown[0], "Head", (0.8, 0.6, 0.12))
        # mantello: lastra dietro la schiena (+Y), dalle spalle alle ginocchia
        top = B["Torso"].tail_local.z if "Torso" in B else sh_z; bot = B["LowerLeg.L"].head_local.z
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0.32, (top + bot) / 2))
        cape = bpy.context.active_object; cape.scale = (0.75, 0.04, top - bot); bpy.ops.object.transform_apply(scale=True)
        add_part(mesh, rig, cape, "Torso", (0.35, 0.03, 0.04))

def build(name):
    src, real, gsc, mod, clipset, note = TAB[name]
    path, rotz, measure = SRC[src]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objs, acts = import_fbx(path)
    fps = bpy.context.scene.render.fps
    clipdef = CLIPS[clipset or src]
    ext = {}
    for tgt, spec in clipdef.items():
        if spec[0] and spec[0].startswith("@"):
            es, ec = spec[0][1:].split(":")
            o2, a2 = import_fbx(SRC[es][0])
            for a in a2:
                if clean(a.name) == ec: ext[spec[0]] = a
                else: bpy.data.actions.remove(a)
            for o in o2: bpy.data.objects.remove(o, do_unlink=True)
    rig, mesh = prepare(objs)
    srcacts = {clean(a.name): a for a in acts}
    # scala e orientamento
    mn, mx = rest_bbox(mesh)
    R = Matrix.Rotation(math.radians(rotz), 4, 'Z')
    d = (R.to_3x3() @ (mx - mn)); d = Vector([abs(x) for x in d])
    dim = d.z if measure == 'h' else d.y if measure == 'l' else max(d.x, d.y)
    target = real / gsc
    s = target / dim
    M1 = R @ Matrix.Scale(s, 4)
    k = (M1 @ rig.matrix_world).to_scale()[0]
    rig.matrix_world = M1 @ rig.matrix_world; mesh.matrix_world = M1 @ mesh.matrix_world
    bpy.context.view_layer.update()
    mn, mx = rest_bbox(mesh); c = (mn + mx) / 2
    T = Matrix.Translation((-c.x, -c.y, -mn.z))
    rig.matrix_world = T @ rig.matrix_world; mesh.matrix_world = T @ mesh.matrix_world
    bpy.context.view_layer.update()
    for o in (mesh, rig):
        bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
        bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    mesh.parent = rig; mesh.matrix_parent_inverse = Matrix.Identity(4)
    for md in mesh.modifiers:
        if md.type == 'ARMATURE': md.object = rig
    ritocchi(mod, rig, mesh)
    mn, mx = rest_bbox(mesh); dims = (mx.z - mn.z, mx.y - mn.y, mx.x - mn.x)
    roots = [b.name for b in rig.data.bones if not b.parent]
    made = {}
    for tgt, spec in clipdef.items():
        sname = spec[0]; speed = spec[1] if len(spec) > 1 else 1.0; kind = spec[2] if len(spec) > 2 else None; nf = spec[3] if len(spec) > 3 else None
        if sname is None: sname = "Idle" if "Idle" in srcacts else next(iter(srcacts))
        a = ext.get(sname) or srcacts.get(sname)
        if not a: log(name, "manca la clip", sname); continue
        made[tgt] = bake_clip(rig, tgt, a, speed, kind, nf, k, dims, roots)
    for a in list(bpy.data.actions):
        if not a.name.startswith("NEW_"): bpy.data.actions.remove(a)
    for tgt, a in made.items(): a.name = tgt; a.use_fake_user = True
    rig.name = "Armature"; rig.data.name = "Armature"; mesh.name = "SK_" + name
    for pb in rig.pose.bones: pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    rig.data.pose_position = 'POSE'
    if not rig.animation_data: rig.animation_data_create()
    rig.animation_data.action = None
    folder = os.path.join(OUT, name); os.makedirs(folder, exist_ok=True)
    fbx = os.path.join(folder, "SK_%s.fbx" % name)
    bpy.ops.object.select_all(action='DESELECT'); mesh.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.export_scene.fbx(filepath=fbx, use_selection=True, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Y', axis_up='Z',
        add_leaf_bones=False, bake_anim=True, bake_anim_use_all_actions=True, bake_anim_use_nla_strips=False, bake_anim_force_startend_keying=True,
        bake_anim_simplify_factor=0.5, mesh_smooth_type='FACE', use_armature_deform_only=False, primary_bone_axis='Y', secondary_bone_axis='X')
    info = {"sorgente": src, "fbx": fbx, "altezza_fbx": round(dims[0], 2), "lunghezza_fbx": round(dims[1], 2), "larghezza_fbx": round(dims[2], 2),
            "scala_gioco": gsc, "misura_vera": real, "clip": {t: int(made[t].frame_range[1]) for t in made}, "materiali": [s.material.name for s in mesh.material_slots if s.material],
            "fps": fps, "nota": note}
    log(name, json.dumps(info))
    return info

if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    names = argv or list(TAB.keys())
    os.makedirs(OUT, exist_ok=True)
    rp = os.path.join(OUT, "_resoconto.json")
    try: res = json.load(open(rp, encoding="utf-8"))
    except Exception: res = {}
    for n in names:
        try: res[n] = build(n)
        except Exception as e:
            import traceback; traceback.print_exc(); res[n] = {"errore": str(e)}; log(n, "ERRORE", e)
        json.dump(res, open(rp, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
