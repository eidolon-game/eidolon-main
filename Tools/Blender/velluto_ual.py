"""animazioni vere (Universal Animation Library, CC0) per succubi, regine, cortigiane e il marito"""
import sys; sys.path.insert(0,'./bl')
import bpy
from player_ual import run
LOTTA=[('Idle','Idle_Loop',None,None),('Walk','Walk_Formal_Loop',None,None),('Run','Jog_Fwd_Loop',None,None),
       ('Attack','Sword_Attack',(8,32),22),('Attack2','Punch_Jab',None,None),('Bite','Punch_Cross',(2,22),18),('Kiss','Interact',None,None),
       ('Jump','Jump_Loop',None,None),('FlyingKick','Jump_Start',None,None),('Hurt','Hit_Chest',None,None),('Death','Death01',None,None),
       ('Kneel','Crouch_Idle_Loop',None,None),('Dance','Dance_Loop',None,None),('Talk','Idle_Talking_Loop',None,None),
       ('Command','Spell_Simple_Shoot',None,None),('Cast','Spell_Simple_Shoot',None,None)]
CIVILE=[('Idle','Idle_Loop',None,None),('Walk','Walk_Formal_Loop',None,None),('Talk','Idle_Talking_Loop',None,None),('Dance','Dance_Loop',None,None),
        ('Sit','Sitting_Idle_Loop',None,None),('SitTalk','Sitting_Talking_Loop',None,None),('Hurt','Hit_Chest',None,None),('Death','Death01',None,None)]
MARITO=[('Idle','Sitting_Idle_Loop',None,None),('Talk','Sitting_Talking_Loop',None,None),('Walk','Walk_Loop',None,None),('Hurt','Hit_Chest',None,None),('Death','Death01',None,None)]
names=sys.argv[sys.argv.index('--')+1:]
for n in names:
    plan = MARITO if n=="Marito" else CIVILE if n.startswith("Cortigiana_") else LOTTA
    try: run(blend=f'./bl/blend/{n}.blend', plan=plan, out_name=n); print('FATTO',n,flush=True)
    except Exception as e: print('ERRORE',n,e,flush=True)
