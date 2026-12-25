"""Reconcile the animation index with the pinned Eidolon catalogues."""
import csv
import hashlib
import io
import json
import re
import subprocess
from collections import Counter
from pathlib import Path

H=Path(__file__).resolve().parent
ROOT=H.parents[2]
S=json.loads((H/'sources.json').read_text())
BASE,PREVIEW,DIRECTION=(S[k] for k in ('base','preview','direction'))
K='char.kael'
C='abyss_catacomb_crawler'
G='abyss_001_grate'
P='env_asset_wall_stone'
BL='verificato in Blender'
NA='non applicabile'
BLOCK='bloccato'
TODO='da fare'
AN='animabile'
REC='statico interattivo'
FIX='statico'
URL='https://github.com/eidolon-game/eidolon-main/'
REG='docs/game/regia-campagna/Eidolon-Regia/'
RUNTIME='Source/Eidolon/EidolonCharacter.cpp'
ART='docs/studio/art/'
CAT='Content/AnimationContracts/catalog.json'
EQUIP='Content/Eidolon/Equipment/registry.json'
STORY='docs/studio/narrative/screenplay/'
MIGRATION='docs/migration/asset.tsv'
STATES=[TODO,'in lavorazione',BL,'pronto all’import','importato in UE','verificato in gameplay',BLOCK,NA]
ROWS=[]
ASSETS={}
FILES={}
PACKS={}
def git(*args):
    return subprocess.check_output(['git',*args],cwd=ROOT)
def content(path,rev=BASE):
    data=git('show',rev+':'+path)
    FILES[rev+':'+path]=hashlib.sha256(data).hexdigest()
    return data.decode('utf-8-sig')
def data(path,rev=BASE):
    return json.loads(content(path,rev))
def put(asset,kind,rig,source):
    if asset not in ASSETS:
        ASSETS[asset]=(kind,rig,source)
    return asset
def row(asset,case,move,release,pair,status,limit,ticket=207,proof='',rig='',source='',group='asset'):
    kind,base,src=ASSETS[asset]
    assert status in STATES and limit
    if status==BL:
        assert proof in PACKS
        p=PACKS[proof]
        proof=proof+' · '+p['checks']
        ticket=p['issue']
        rig+=' · '+p['sha256'][:12]
    ROWS.append(dict(asset=asset,classe=kind,rig=rig or base,caso=case,stati_movimenti=move,
                     transizione_interruzione=release,interazione=pair,esito=status,
                     prova=proof,limite_o_prossimo_test=limit,ticket='#'+str(ticket),fonte=source or src,tipo=group))
def pack(entry,path,code,comment):
    rev=entry['sha']
    folder=Path(path).parent.as_posix()
    lag='ContactStudy' in path
    prefix='lag_' if lag else ''
    files=[path,folder+'/proof/'+('lag.json' if lag else 'checks.json')]
    files.extend(folder+'/proof/'+prefix+v+'.mp4' for v in ['game','close'])
    if code=='208A':
        files.extend(folder+'/A_Kael_'+n+'.glb' for n in ('Dodge','Hit','Light'))
    sums=dict()
    for line in git('show',rev+':'+folder+'/SHA256SUMS').decode().splitlines():
        digest,name=line.split(None,1)
        sums[folder+'/'+name.lstrip('*./')]=digest
    values=[]
    for f in files:
        binary=git('show',rev+':'+f)
        assert hashlib.sha256(binary).hexdigest()==sums[f],f
        values.append(binary)
    checks=json.loads(values[1])
    assert checks.get('study_sha256' if lag else 'source_sha256',checks.get('source',sums[path]))==sums[path],path
    if code=='208A':
        for name,f in zip(('Dodge','Hit','Light'),files[4:]):
            assert checks['clips'][name]['sha256']==sums[f]
            assert not checks['clips'][name]['constant_root']
    if code=='216M':
        assert checks['sha256']==sums[path]
    if code=='214A':
        assert checks['studio']==sums[path] and checks['sweep']['count']['B']=={'bar':0,'room':0}
    if lag:
        assert checks['source_sha256']==sums[folder+'/Pursuit.blend']
    url=URL+'blob/'+rev+'/'
    PACKS[code]={**entry,'comment':comment,'source':path,'sha256':sums[path],
                 'delivery':URL+'issues/'+str(entry['issue'])+'#issuecomment-'+str(comment),
                 'blend':url+path,'checks':url+files[1],'game':url+files[2],'close':url+files[3],
                 'hashes':{f:sums[f] for f in files}}
def proofs():
    for e in S['reference']:
        for path in git('ls-tree','-r','--name-only',e['sha'],'ContentSource').decode().splitlines():
            if path.endswith('.blend'):
                extra={'KaelArms.blend':('208H',7987143070),'ContactStudy.blend':('240L',7970623199)}
                code,comment=extra.get(Path(path).name,(str(e['pr']),7970155344 if e['pr']==240 else e['comment']))
                pack(e,path,code,comment)
    for code,e in S['updates'].items():
        pack(e,e['source'],code,e['comment'])
    for asset,rig in [(K,'Kael R02 · #88'),(C,'22 · S2 #104'),(G,'rigido #119'),(P,'rigido #113')]:
        put(asset,REC if asset==P else AN,rig,'#207 · #91')
    for code,asset,rig,move,release,pair,limit in [
        ('208',K,'R02 17','corsa 400 → frenata → Q avanti → riposo','F72 → F102 → F115 → F162','suole / piano','moto esterno ipotetico'),
        ('208H',K,'R02 47 + 17','spalle → gomito → polso → apertura dita','atterraggio e distensione','dita / abiti','su 17 dita solidali, orlo R02'),
        ('208Q',K,'R02 47','da fermo → Q → ricezione → riposo','0°, ±45°, ±90°, partenza F102 → F114','suole / piano / moto esterno','stessa azione locale su cinque traiettorie, yaw simulato fino a 540°/s'),
        ('208F',K,'R02 47','corsa → Q durante frenata → volo → riposo','F73, F78 e F83 senza attesa','suole / piano / schivata','tre interruzioni su traiettoria preparata'),
        ('208R',K,'R02 47','Q nel settore posteriore → rotazione → trasferimento del peso','±135° e mezzo giro in entrambi i versi, primo appoggio F115','stivali / suolo / mano sinistra / pantaloni','vettore e verso imposti, yaw dell’attore simulato'),
        ('208O',K,'R02 47 + rigido #113','Q da fermo → arresto vicino alla parete → ricezione corta','F105 −5°, F108 0°, F111 +5°','capsula / pietra / suole','parete nota a F102, arresto integrale ipotizzato, scorrimento UE da verificare'),
        ('232',K,'R02 17','Q → W diritto → corsa','F120 → F128 destro → F146','punta sinistra / piano','accelerazione proposta'),
        ('232H',K,'R02 47 + 17','riapertura → W → ciclo delle braccia','F120 → F146','dita / corpo / suole','comando simulato, solo diritto'),
        ('230',K,'R02 17','400 → 650 → 400','Shift e rilascio','suole / piano','rampe da misurare'),
        ('212',K,'R02 17','passo → svolta sul posto → salto → atterraggio','perno → F210 → F271,25','piano / suole','terreno piano'),
        ('226',K,'R02 17','partenza → curva in cammino','perno interno → passo destro','suole / cambio direzione','una curva preparata'),
        ('210',C,'22','marcia → preparazione → morso','F64 → F97 → F172','sei zampe / terreno','portata fissa, cfr. 236R'),
        ('234',C,'22','avviso della gola e carico','F69–88 → attacco','visibilità dietro Kael','leggere anche senza riquadro'),
        ('228',C,'22 + R02 17','morso → separazione','F96–98','stivale / mandibola','140 cm, capsula anticipa la pelle'),
        ('236',K,'R02 17 + 22','risposta al morso non letale','F97 → arretra → riposo','sinistro / mandibola','senza parata, da fermo'),
        ('236R',C,'22 + R02 17','affondo ridotto → ferita → rilascio','125,130,135,140 cm e ±12° a 130','denti / cuoio / sei appoggi','sei condizioni finite, lato ferito da validare'),
        ('236R',K,'R02 17 + 22','Q in allontanamento → morso mancato','F82 → separazione → F148','stivale / mandibola','diritto, inseguimento separato'),
        ('236G',K,'R02 47 + 22','guardia → morso → assorbimento → rilascio','F66 o F95, rilascio F80 o F127, tenuta, 11,99 o 12 stamina','stivale / mandibola / appoggi','sei posizionamenti sulla B centrale, altri stati a 130 cm, danno fornito'),
        ('238',C,'22','rotazione su schivata laterale','tenuta → passo aggiuntivo','Kael / impronte','rotazione da fermo'),
        ('240',C,'22','morso mancato → rincorsa → arresto','F33 → F34 → F81 → F86','Kael mobile / 180 cm/s','ordine Kael prima'),
        ('240L',C,'22','rincorsa con ritardo di un aggiornamento','presa → distacco','appoggi / bersaglio mobile','tick simulato'),
        ('214',G,'rigido #119','sgancio → apertura → battuta','F24 → F84 → ritorno','capsula / pietra','39/54 sovrapposizioni'),
        ('214S',G,'rigido + R02 17','sprint 650 → varco → distacco','battuta breve F64, ripasso simulato','corpo / grata / pietra','29/54 richiedono scomparsa, nessuna predizione UE'),
        ('208W',P,'rigido + R02 47','dolore → appoggio → rilascio','77–80 cm, ±5° e uscita anticipata','palmo / parete / suole','posa proposta C3, senza traslazione della parete'),
        ('208G','ValdrisRecruitSword.glb','Valdris 02 #115 + R02 47','avvicinamento → serraggio → sollevamento → posa → rilascio','±24 mm e ±5°, interruzione F22, mancato','dita destre di Kael / cuoio / guardia / pomo','sostegno virtuale, nessun socket o attacco assegnato'),
        ('216P','abyss_ossuary_tick','29 + R02 17','mira → passo di Kael → balzo → ferita → recupero 0,65 s','254,8 cm −7°, 274,4 cm 0°, 294 cm +7°','mandibola destra / stivale sinistro','passo concluso prima del colpo, mandibola 43–47 ms dopo Land ipotizzato'),
        ('216P',K,'R02 17 + 29','Q laterale → balzo mancato → recupero 1,35 s','mira iniziale asse comune, Q a F40','Zecca / Kael mobile','mancato geometrico, segnale di danno e stato UE da verificare'),
        ('216W','abyss_ossuary_tick','29 + rigido #113','balzo → arresto su parete → assorbimento → Ready','137,2 cm −2°, 156,8 cm 0°, 196 cm +2°','mandibole / pietra / otto appoggi','parete calibrata, nessun giocatore presente'),
        ('216','abyss_ossuary_tick','29','preavviso → balzo mancato → appoggi','F39 → F58,2 → F62','otto zampe / terreno','corsa libera'),
        ('218P','abyss_lintel_mantis','26 + R02 17','picchiata → arresto XY → spalla → separazione → recupero 0,85 s','288, 320, 356,92 cm con Kael a −8°, 0°, +8°','lama destra / spallina destra / polsini','discesa verticale dopo il blocco solo ipotizzata, misurare la quota in UE'),
        ('218P',K,'R02 17 + 26','Q laterale → picchiata mancata → recupero lungo','Q a F57, bersaglio iniziale a 400 cm, arrivo 480 cm','Kael in movimento / traiettoria bloccata alla partenza','ingresso assiale, assenza di danno da verificare in partita'),
        ('218','abyss_lintel_mantis','26','mensola → picchiata → recupero','uscita libera a 480 cm','lame / piano','a 320 cm resta alta'),
        ('220P','abyss_marrow_ram','15 + R02 17','carica → stop anticipato → muso e ginocchio → recupero 1,15 s → ritorno','292, 308 e 328 cm, −9°, passo a 49 cm/s, +9°','testa / ginocchio di Kael / appoggi','stop imposto, testa e spalla destra fino a 131 coppie di triangoli contro 125 in #220'),
        ('220P',K,'R02 17 + 15','Q laterale → carica mancata → frenata libera → ritorno','Q a F69, corsia libera a 900 cm, recupero 0,85 s e marcia indietro a 210 cm/s','Kael in movimento / asse della carica','nessuna traversa sul percorso, verificare arresto dello sweep di ritorno'),
        ('220','abyss_marrow_ram','15','due raschiate → carica → urto','F67 → traversa → recupero','muso / traversa','616 cm, verificare volume'),
        ('222P','abyss_mortar_leech','12 + R02 17','preavviso → estensione → panno → distacco → recupero','235, 320, 480 cm, rotazioni −8° e +9°, passo a 49 cm/s, colpo a F51','filamento / indicatore / ginocchio di Kael','raccordo visivo proposto, il segnale non ha collisione e resta separato'),
        ('222P',K,'R02 17 + 12','Q laterale o copertura → mancato → recupero','Q a F39, uscita di 170 cm o piano interposto a 240 cm','Kael in movimento / fascia della lancia / copertura','piano preparato, confermare interposizione imprevista al tick'),
        ('222','abyss_mortar_leech','12','ancoraggio → stoccata → rientro','F51 → secondo ciclo','punta / otto prese','punta 155,64 cm, lancia distinta'),
        ('224P','abyss_mine_borer','17 + R02 17','carica → muro o ginocchio → esposizione → rientro','207,78 e 488,89 cm, angoli −9° e +9°, passo a 49 cm/s, rientro a 230 cm/s','muso / panno di Kael / muro / piastre','stop preparato, sovrapposizione nota zampa destra e piastra'),
        ('224P',K,'R02 17 + 17','Q laterale → carica mancata → ritorno al controllo','Q a F84, uscita su muro basso o corsia libera a 770 cm','Kael in movimento / asse di carica / parete','detriti controllati con regola separata, verificare visibilità e danno allo sweep'),
        ('224','abyss_mine_borer','17','avvicinamento → carica → piastre','F84 → F156 → chiusura','testa / volume','scarto 40,24 cm, apertura piena 1,63 s')]:
        if code not in PACKS:
            continue
        put(asset,AN,rig,PACKS[code]['source'])
        row(asset,code,move,release,pair,BL,limit,proof=code,rig=rig,source=PACKS[code]['blend'],group='sequenza')

def pending():
    scene=S['scene']
    rule='Source/Eidolon/FirstDescentScene/SceneRules.h'
    comp='Source/Eidolon/Private/FirstDescentScene/FirstDescentSceneComponent.cpp'
    for ref,sha in [(comp,scene['component']),('docs/game/first-descent-scene/SHA256SUMS',scene['manifest'])]:
        content(ref,scene['revision'])
        assert FILES[scene['revision']+':'+ref]==sha
    trace=content(comp,scene['testRig'])
    assert FILES[scene['testRig']+':'+comp]==scene['testComponent']
    assert all(n in trace for n in ('Hand_R','Foot_L','Foot_R'))
    rules=content(rule,scene['revision'])
    assert 'ContactStart = .20' in rules and 'ContactEnd = .32' in rules and 'SwingEnd = .45' in rules
    # Keep the new manual scene distinct from both the ordinary code and the Windows baseline.
    for key,move,release,pair,test in [
        ('Dodge','Q avanti F102–162','primo appoggio → moto o riposo','mano destra / Valdris 02 / suolo','1 s, ritorno immediato al movimento, 160 e 400 cm/s in ingresso'),
        ('Hit','morso non parato F97–165','moto, difesa o sconfitta','stivale / mandibola / spada','68/60 s, danno positivo non letale, confermare assenza di doppia risposta'),
        ('Light','leggero destro da fermo e a vuoto','Q prima della risoluzione, ostacolo, ripresa','mano / Valdris 02 / Strisciante','0,45 s, segmento 13–91 cm fra 0,20 e 0,32 s, distinguere volume, superficie, danno'),
        ('Jump','salto armato F15–76, assorbimento F81','tetto → caduta → atterraggio','lama / soffitto a 300 cm','ipotesi #247, controllare margine, piede, polso senza modificare il salto originale')]:
        limit={'Dodge':'F102–162, lama 23 → 0 incroci sulle superfici esterne, dito fisso nel cuoio',
               'Hit':'risposta al segnale, il rig di #246 a 140 cm rimane a 633 mm dal corpo',
               'Light':'fendente 0,45 s, sfera e dorso divergono agli angoli, controlli C++ separati dal gioco',
               'Jump':'solo proposta Blender, a F36,56 con centro 203,273 cm si stima 273,348 cm'}[key]
        row(K,'scena.'+key,move,release,pair,BL,limit,proof='208A',rig='R02 17 · #151 e presa #247',source=PACKS['208A']['blend'],group='sequenza')
        row(K,'UE.'+key,move,release,pair,BLOCK,'Brendon + Sviluppo · scheletro, socket Hand.R sorgente / Hand_R nella riprova #252, import animazione sola e compressione, tracce e video a 30 e 60 fps · '+test,244,rig='R03Fit da misurare',source=scene['revision']+':'+comp,group='runtime')
    for who,key,move,release,pair,ticket,test in [
        (K,'ripeti','Q → secondo Started','prima o dopo scadenza, scarto senza coda','suole / suolo / marker',207,'F120 e F122 condizionali, 25 stamina e guardia'),
        (K,'devia','cambio input in aria','sterzata o rilascio, ripresa del movimento','piede / terreno',207,'conservare impulso e confrontare due profili di volo'),
        (C,'bersaglio','aggancio mobile in portata','cambio yaw, interruzione, recupero','mandibole / stivale',235,'confrontare distanze sotto 125 cm e bersaglio ancora in movimento al colpo'),
        (G,'varco.armato','attraversamento armato','perno, centro, corsie parallele e ripasso','spada / battente della sala #244',213,'distinguere mesh della sala da studio e scarto immediato'),
        (K,'salto.corsa','stacco in corsa e ricontatto anticipato','rilascio, appoggio, ripartenza','suole / piano',211,'raccordare la traiettoria in movimento ai campioni della traccia Windows')]:
        done={
            'salto.corsa':('212J','R02 17 · #151','155 cm/s su campioni Windows, 400, 650, arrivo previsto a 600 ms, appoggi sotto 0,53 mm'),
            'ripeti':('208C','R02 47','secondo impulso F120, F122 o F126 solo se consentito, timer C++ isolato'),
            'devia':('208C','R02 47','27 percorsi con quattro accelerazioni simulate e neutro, variazione angolare fino a 5,30°'),
            'bersaglio':('236M','22 + R02 17','110, 117, 123 cm, passo laterale al morso, uscita da 138 a 154 cm'),
            'varco.armato':('214A','rigido sala #246 + R02 17 + Valdris #115','spada 41 → 0 percorsi con incrocio, 69 scomparse su 99, corpo intero al centro da 350 cm')}
        code,rig,limit=done[key]
        row(who,'locale.'+key,move,release,pair,BL,limit,proof=code,rig=rig,source=PACKS[code]['blend'],group='sequenza')

def followup():
    for who,case,move,release,pair,code,rig,limit in [
        (K,'locale.passo','cammino a 87,2 cm/s → ripresa del ciclo','ciclo da 25/24 o 1 s, verifica al confine dello stop','stivali / appoggi / segnale','226W','R02 17 · Walk, #252','0,234 mm nella fascia di 2 mm, anticipo di 54,17 ms della soglia, ascolto da verificare'),
        ('env_asset_door_frame','locale.C','distacco da parete → rotazione → arco','tre corsie e arresto prima del varco','Kael / muro / pietra / uscita','208E','rigido #113 + R02 17','Y 481/500/519, oltre 40 cm di margine nei campioni, nessun viaggio eseguito')]:
        row(who,case,move,release,pair,BL,limit,proof=code,rig=rig,source=PACKS[code]['blend'],group='sequenza')
    for who,key,move,release,pair,code,rig,limit in [
        ('GuildDesk.glb','DE','arrivo al banco → risposta → congedo','tre fermate, uscita prima di 003','Kael / banco #139 e registro #141','208D','R02 17 + 14 e 15 rigidi','dal centro delle cornee, uscita prima del corridoio. Documento e scambio col funzionario da verificare'),
        ('GuildBunk.glb','FG','arrivo in corsia → lume → cuscino → uscita','tre direzioni e rinuncia prima della risposta','Kael / letti #137 e lume #152','208B','R02 17 + letto 13 e lume rigidi','Cuscino inferiore, la camera a 45 cm ne perde il centro a Testata. 15 cm da proporre. Notte e alba da provare in UE'),
        ('env_asset_veyr_drawing','J','esame del volto disegnato e della spada','uscita anticipata e rilettura','Kael / pigmento sul foglio','208V','R02 17 + #155','tre ingressi. Campo da 50 mm avvicinato per evitare il viso di Kael. Lyra assente'),
        ('env_asset_veyr_folded_clothes','K','esame della manica sul sedile','interruzione prima della risposta e ripresa','Kael / lino e bordo del polsino','208V','R02 17 + #157','tre ingressi. Supporto provvisorio e polsino immobile. Elara assente'),
        ('env_asset_veyr_birth_record','L','lettura del registro già aperto','uscita senza conferma e ripresa','Kael / tre punti del campo libero a destra','208V','R02 17 + #158','tre ingressi. Sei ordini di selezione e rilettura per J–L. Testo, Darius e salvataggio assenti')]:
        row(who,'locale.'+key,move,release,pair,BL,limit,proof=code,rig=rig,source=PACKS[code]['blend'],group='sequenza')
    for who,key,move,release,pair,code,limit in [
        (K,'pesante','pesante → taglio → distensione','bersaglio fermo e in rincorsa, mancato e copertura','Kael / Valdris / Strisciante','208P','5 traiettorie preparate, scarto 0,296–0,390 mm. Danno al comando, taglio 416–462 ms dopo, scelta curva aperta'),
        (K,'ferita.uscita','morso → guardia o leggero → ripresa','comando a F100, F112, F123 e rilascio','Kael / Strisciante / lama','236E','sei casi fra 125 e 140 cm, anche a +12°. 81 comandi isolati. Maschera da concordare'),
        (C,'zampa','raccolta della zampa anteriore → affondo','contatto e rilascio col ginocchio aperto','testa / zampa / stivale','236E','58 incroci campionati fra testa e zampa eliminati sulle sei pose di Reach. A 140 cm nessun cambio'),
        (K,'ferita.Q','morso a vuoto o ferita → Q posteriore → recupero','prima del morso e tre fasi di uscita, due versi del giro','Kael / stivali / arma / Strisciante','240B','125–140 cm. Deriva entro 0,431 mm a 960 Hz. Nel mancato picco polso 78,62 → 81,45 mm a 240 Hz'),
        (C,'rincorsa','rientro dopo il morso → rincorsa → arresto','dopo il mancato e su tre distacchi tardivi','sei appoggi / Kael / terreno','240B','180 cm/s in rettilineo, arrivo previsto a 140 cm, 12 prove isolate. Svolta e ostacolo in 240C'),
        (K,'sconfitta','salute esaurita → movimento disabilitato','guardia con stamina 12 e 11,99. Passo in due direzioni','Kael / arma / morso / suolo','236D','48 casi isolati con sconfitta, sopravvivenza, copertura e immunità. Cedimento proposto, ripristino in UE da verificare'),
        (C,'fine.morso','impatto letale → distacco → arresto','nessun riarmo con giocatore sconfitto','testa / zampe / gamba di Kael','236D','quattro distanze 117–140 cm. Corretto il secondo contatto a +12°. Rientro visivo proposto, logica arrestata'),
        (C,'risposta','danno non letale → prosecuzione del preavviso','danno letale e rimozione immediata, rifiuto del leggero','lama / Strisciante / mandibole / stivale','234R','4 entrate fra 125 e 140 cm, ±12°, morso a F97. 30 prove C++ isolate. Nessun ritardo della risoluzione')]:
        row(who,'locale.'+key,move,release,pair,BL,limit,proof=code,rig='R02 47 + 22 + Valdris #115',source=PACKS[code]['blend'],group='sequenza')
    for who,key,move,release,pair,code,rig,limit in [
        (K,'sprint','corsa → sprint → guardia sul passo → corsa','pressione breve e lunga, rilascio Shift in appoggio','presa / arma / corsa','230F','R02 47 + Valdris #115','quattro frenate. Punta 1.309 → 48,1 mm a 240 Hz. Rampa del centro da misurare'),
        (K,'inversione','corsa 400 → inversione → nuova direzione','±90°, ±135°, due versi indietro e due rilasci dopo 17 fotogrammi','rotazione / suole / terreno','226I','R02 17','otto percorsi. Deriva entro 0,521 mm a 960 Hz. Yaw dopo il rilascio da misurare'),
        (K,'passo.guardia','passo laterale armato → F → risposta → ripresa','F anticipata, tardiva e rilasciata prima del morso','spada / polso / ferita / stivali','236S','R02 47 + 22 + Valdris #115','tre contatti a 42–57 cm/s e un mancato. Guardia logica indipendente dalla posizione delle mani'),
        (C,'passo.morso','preavviso → morso → ritiro sul passo','Kael in movimento a 110–123 cm, uscita da portata e rincorsa breve','testa / zampe / stivale / suolo','236S','22 + R02 47 + Valdris #115','F97 denti a 0,157–0,240 mm, oltre 105 mm nel mancato. A 110 cm il minimo anticipa la decisione di 3,39 ms')]:
        row(who,'locale.'+key,move,release,pair,BL,limit,proof=code,rig=rig,source=PACKS[code]['blend'],group='sequenza')
    for who,key,move,release,pair,code,rig,limit in [
        (C,'rincorsa.piedi','morso → Q → rincorsa diretta → arresto','quattro distacchi, mancato con raccordo ai quattro cambi di mira','piedi e tibie adiacenti / impronte','240F','22 + R02 47 + Valdris #115','562 su 3.444 istanti di incrocio a zero. Deriva entro 0,125 mm a 960 Hz. Cambiare Strisciante a F143,25 e Kael a F146'),
        (C,'rincorsa.svolta','rincorsa → secondo cambio di mira → arresto','tre percorsi liberi e uno contro la pietra dopo la seconda Q','sei appoggi / Kael / ambiente','240C','22 + R02 47 + Valdris #115','deriva entro 0,028 mm a 960 Hz. In 21 su 63 prove C++ libere nessun nuovo preavviso entro 3 s. Riprodurre il bordo di 140 cm in UE'),
        (K,'Q.curva','prima ricezione → seconda Q → cambio di lato → riposo','−90° e +90° su due tempi, −45° e schivata oltre la pietra','suole / lama / Strisciante / lastra','240C','R02 47 + 22 + Valdris #115','stacco corretto, 194 punti a 960 Hz e presa entro 0,005 mm. Sul blocco margine di Kael e spada sopra 304 mm. Sweep simulato'),
        ('abyss_mine_borer','perforatore.piastra','spinta → fine della carica → apertura → chiusura → ritorno','impatto obliquo, parete e corsia libera','piastra posteriore destra / zampa','224C','17 #224 + forma muscolo / R02 17','su 3.412 istanti, 1.922 incroci a zero. Curva locale su 562 vertici. Confermare la deformazione del componente con Asset 3D e Sviluppo'),
        (K,'perforatore.risposta','impatto → trasferimento di peso → separazione','due angoli, passo al colpo, Q laterale con ostacolo o via libera','ginocchio / muso / parete','224C','R02 17 + 17 #224','2.727 campioni sugli stessi cinque casi. Tempi e distanze di Stop invariati. Nessun test del danno in gioco'),
        (C,'risposta.vicino','preavviso → reazione locale → affondo ravvicinato → distacco','125 cm, 130 cm a ±12°, 130 cm con attacco negato','testa / zampa / arma / stivale','234C','22 + R02 47 + Valdris #115','58 incroci a zero sulle quattro entrate di Counter. Controllare ginocchio e piede dopo compressione'),
        (K,'leggero.vicino','leggero → taglio → morso ricevuto → ripresa','tre finestre e un comando rifiutato a stamina 11,99','presa / lama / capo / mandibole / stivale','234C','R02 47 + 22 + Valdris #115','lama a 0,254–0,484 mm e dente a 0,019–0,285 mm. Tempi conservati rispetto a Counter. Restano i limiti del danno immediato'),
        ('abyss_ossuary_tick','zecca.passo','mira bloccata → balzo → stivale → ritiro → ripresa','254,8 / 274,4 / 294 cm, −7° / 0° / +7°','mandibola sinistra / stivale / otto appoggi','216M','S06 29 + R02 17','277 istanti di incrocio a zero. Minimi 0,144–0,313 mm, 37–43 ms dopo lo stop imposto. Sweep da confrontare'),
        (K,'passo.zecca','passo in corso → ferita → ricomposizione','stivale in volo oppure cammino oltre la mira a 87,2 cm/s','caviglia / Zecca / suole','216M','R02 17 + S06 29','caviglia a 122–134 cm/s al contatto. Nel mancato margine >157 mm, nessuna Q. Solo studio'),
        ('abyss_marrow_ram','ariete.ritorno','recupero → rientro → arresto → ripartenza → base','−5°, 0°, +6°, due o quattro appoggi al blocco. Corsia libera e occupata','testa / spalle / zoccoli / Kael','220R','15 #149 + R02 17','deriva 409,482 → 0,089 mm. Apertura spalle 92 mm per lato proposta per il rientro. Attesa imposta, primo sweep da misurare'),
        (K,'passo.ariete','cammino → incrocio → uscita dalla corsia','ripresa anticipata e ritardata a −5°, transito libero','equipaggiamento / groppa / stivali / zoccoli','220R','R02 17 + 15 #149','65 incroci a zero ritardando la ripresa del centro. Nessun timer prescritto. Danno e collisione da verificare in UE')]:
        row(who,'locale.'+key,move,release,pair,BL,limit,proof=code,rig=rig,source=PACKS[code]['blend'],group='sequenza')
    for who,key,move,release,pair,code,issue,test in [
        ('abyss_lintel_mantis','mantide.passo','mira bloccata → picchiata → impatto sul passo → rilascio','ingressi laterali a più distanze e uscita dalla mira','spalla / falce / appoggi','218P',217,'misurare ricezione su Kael ancora in moto, separare blocco e ipotesi di discesa'),
        ('abyss_marrow_ram','ariete.spalle','raschiata → carica → blocco → rientro','carica a vuoto, arresto su Kael fermo e in movimento','testa / spalle / zoccoli / Kael','220P',219,'verificare la soluzione del rientro su tutta la carica e mantenere il contatto esterno')]:
        row(who,'locale.'+key,move,release,pair,TODO,'Animazione · '+test,issue,source=PACKS[code]['blend'],group='studio locale')

def gameplay():
    runtime=content(RUNTIME,PREVIEW)
    assert all(t in runtime for t in ['LaunchCharacter','LightAttack','HeavyAttack','StartBlock','InteractAction'])
    for case,move,out,pair,next_test in [
        ('Q.fermo','Q da fermo, fallback avanti','lancio → aria → atterraggio','suolo','misurare perdita di appoggio a velocità iniziale zero'),
        ('Q.lato','Q laterale e diagonale sui due lati','ultimo input normalizzato → cambio input in aria','capsula / mondo','yaw, velocità e AirControl 0,25'),
        ('Q.freno','Q durante frenata','sostituzione XY/Z senza attesa','suole / piano','misurare interruzione prima dell’arresto'),
        ('Q.indietro','Q diagonale posteriore e indietro','rotazione in volo → primo e secondo appoggio','corpo / terreno','verificare input memorizzato, verso del mezzo giro, yaw e angolo reale ai contatti'),
        ('Q.ostacolo','Q contro parete','interruzione → recupero raccorciato','corpo / pietra','tracciare primo sweep, componente tangente e ritorno al controllo'),
        ('Q.uscita','rilascio e deviazione','uscita dal recupero prima di Idle','W / muro','misurare arresto fisico e sostituire la traiettoria preparata'),
        ('Q.rifiuto','in aria, parata, stamina <25, invulnerabilità, sconfitta','nessuna coda, nuovo Started','Q / B','tracciare primo impulso valido e spesa, 30 e 60 fps'),
        ('Q.ripetuta','nuova Q dopo 0,30 s','se a terra e valida, altrimenti scarto','timer / appoggio','F120 e F122 sono casi separati, non garanzie'),
        ('movimento','assi avanti, indietro, diagonali e laterali','partenza, inversione, rilascio, muro','pavimento / ostacoli','distinguere direzione input e yaw effettivo'),
        ('sprint','Shift fuori guardia, rilascio e guardia','rientro da 650 al limite ordinario','piede / terreno','misurare rampe e arresto'),
        ('volo','salto, caduta, atterraggio','rilascio e ricontatto anticipato','terreno / dislivello','misurare velocità Z e impronta al primo frame a terra'),
        ('guardia','F tenuto → danno → rilascio','Completed, Canceled, sconfitta','corpo / morso','provare soglia 12, 12→3 danni se stamina sufficiente'),
        ('leggero','attacco leggero, costo 12','riarmo 0,45 s, rifiuto in guardia','mano / spada / nemico','20 danni immediati, visibilità, soglia 260 cm e direzione'),
        ('pesante','attacco pesante, costo 28','riarmo 0,95 s, rifiuto se esaurito','mano / spada / nemico','40 danni immediati, soglia dot 0,25, mobile, mancato e copertura'),
        ('ferita','ferita in movimento','attacco, guardia o schivata durante risposta','avversario / corpo','priorità e lato ferito al tick'),
        ('sconfitta','esaurimento salute → movimento disabilitato','guardia azzerata → ripresa da verificare','corpo / suolo','posa terminale e ripristino senza evento residuo'),
        ('comandi','E, M, R, scelta finale 1–4','pressione valida, distanza, rifiuto e ripresa','personaggio / punti narrativi','confermare quali comandi hanno un gesto visibile')]:
        row(K,case,move,out,pair,BLOCK,'Sviluppo + Brendon · '+next_test,207,source=PREVIEW+':'+RUNTIME,group='runtime')
    for case,move,out,contact,ticket in [
        ('impatto','preavviso 550 ms → risoluzione unica','cambio lato, 140→150→140 cm','quota ±180, visibilità, immunità, parata',209),
        ('vicino','appoggio a meno di 125 cm o yaw continuo','accorciare senza estendere','mandibola'+' / lato colpito',235),
        ('rincorsa','ripartenza a 180'+' cm/s','bersaglio fuori portata, muro, recupero 1,25 s','appoggi / collisioni',239),
        ('fine','danno non letale → preparazione mantenuta','sconfitta → Destroy, stop se Kael assente','nessuna morte differita implicita',209)]:
        row(C,case,move,out,contact,BLOCK,'Sviluppo + Brendon · tempo effettivo, segnali residui e resa a 30/60',ticket,source='#209/7987199707',group='runtime')
    row(G,'uscita','sgancio → interruzione vicino al perno','cambio direzione, salvataggio e ripasso','Kael / varco',BLOCK,'Brendon · dopo sgancio immediato tracciare gate_fallback, ritorno 489/490 e ripristino C3 già aperto senza secondo segnale',213,group='runtime')
    clips=data(CAT,PREVIEW)
    for clip in clips['clips']:
        code=clip['id']
        spec=code.split('.')[-1]
        proposed=spec in ('combo','counter','parry','climb','titan_climb')
        row(K if spec not in ('companion','creature','boss') else put(code,AN,'ruolo',CAT),
            code,spec,clip['root_motion'],'catalogo → assegnazione',BLOCK,
            'Sviluppo · confermare regola e ancoraggi prima di animare' if proposed else
            'Sviluppo + Brendon · asset nullo nel catalogo, associazione, interruzione e rientro UE',
            source=PREVIEW+':'+CAT,group='proposta' if proposed else 'contratto')
    contract='Content/Eidolon/Creatures/Data/titan_climb_contract.json'
    for seg in data(contract)['segments']:
        asset=put(seg['id'],REC,'riferimento locale proposto',contract)
        row(asset,'titan_climb',' → '.join(a['id'] for a in seg['anchors']),'presa, trasferimento, perdita e sgancio',
            'quattro arti / Titano',BLOCK,'Sviluppo + Asset 3D · segmento mobile, trasformazioni, invalidazione e grafo',group='proposta')

def catalogues():
    path=ART+'characters/catalog.json'
    for person in data(path)['characters']:
        a=put(person['id'],AN,person['rig']+' · specifica',path)
        if a==K:
            continue
        row(a,'corpo',person['role']+' · '+', '.join(person['variants']),'entrata → gesto di scena → uscita',
            'partner nel copione',BLOCK,
            'Asset 3D · assegnare rig infantile, volto e proporzioni proprie' if a=='char.noah' else
            'Asset 3D · confermare corpo, espressioni, costume e posizionamento',196 if a=='char.riven' else 207)
    path=ART+'creatures/bestiary.json'
    for creature in data(path)['entries']:
        a=put(creature['id'],AN,'specifica · '+creature['rig'],path)
        row(a,'bestiario',creature['locomotion']+' · '+', '.join(creature['attacks']),
            ' → '.join(creature['animations']),creature['vulnerability'],BLOCK,
            'Sviluppo + Asset 3D · archetipo proposto, convalidare mossa, varianti e rig prima di attribuirla al gioco',
            source=path,group='proposta')
    for x in data(EQUIP)['assets']:
        family=x['family']
        inert=family in ('herb','ore','potion','key','journal','sigil','heart')
        worn=family in ('armor','clothing','necklace','ring','relic')
        a=put(x['asset_id'],REC if inert else AN,'candidato '+str(x.get('socket_candidate') or 'senza socket'),EQUIP)
        row(a,x['legacy_id'],'inventario / ispezione' if inert else 'posa indossata' if worn else 'presa / uso',
            'conferma e uscita' if inert else 'movimento, impatto e rimozione' if worn else 'aggancio, azione, rilascio',
            family+' / '+('interazione' if inert else 'corpo' if worn else 'mano'),BLOCK,
            'Regia · confermare se esiste un gesto fisico oltre alla transazione' if inert else
            'Asset 3D + Sviluppo · verificare elemento assegnato, socket, ingombri, occlusioni e deformazione',
            114 if family=='sword' else 207,group='specifica')
    kit='Content/Eidolon/Environment/FirstDescent/kit-manifest.json'
    for item in data(kit)['assets']:
        a=item['id']
        role={'env_asset_dorm_bunk':'riposo confermato dopo il rapporto','env_asset_floor_stone':'appoggi di Kael',
              'env_asset_door_frame':'passaggio dopo conferma','env_asset_wall_stone':'appoggio alla parete',
              'env_asset_toy_wood':'continuità visiva a casa Veyr'}.get(a)
        put(a,REC if role else FIX,'rigido',kit)
        if a==P:
            row(a,'C3','arrivo → osservazione → conferma','uscita dal raggio e rientro, C3 → C4','E / parete',BLOCK,'Regia + Sviluppo · posizione nel raggio, visibilità e ritorno camera',109,group='runtime')
        elif role and a!='env_asset_toy_wood':
            row(a,'contesto',role,'ingresso, uscita e ripresa','Kael',BLOCK,'Brendon · verificare allineamento e ripristino nella stanza',109)
        else:
            if role:
                ASSETS[a]=(FIX,'rigido',kit)
            row(a,'statico','fermo','—','—',NA,'riferimento di scena senza gesto previsto sul modello',source=kit)
    for a,case,ticket in [('env_asset_veyr_drawing','J · disegno',155),('env_asset_veyr_folded_clothes','K · abiti',157),('env_asset_veyr_birth_record','L · registro di nascita',158)]:
        put(a,REC,'rigido #'+str(ticket),'#111 · ch_02_sc_007')
        row(a,case,'avvicinamento → ispezione','uscita, ripresa e riconoscimento unico','sguardo / reperto fermo',BLOCK,
            'Regia + Brendon · verificare sguardo, portata e tre reperti distinti, senza presa',ticket)
    loc=ART+'environment/location-catalog.json'
    for x in data(loc)['locations']:
        a=put(x['id'],FIX,'luogo',loc)
        row(a,'ambiente',x['name'],'—','—',NA,'luogo di ambientazione, gesti ed elementi mobili registrati separatamente')

def encounters():
    for key,creature,level,owner,check in [
        ('OssuaryTick','abyss_ossuary_tick',2,215,'Sviluppo + Brendon · aggancio, sweep e danno UE su bersaglio ancora in moto, 30 e 60 fps'),
        ('LintelMantis','abyss_lintel_mantis',3,217,'Sviluppo + Brendon · decidere la quota dopo lo sweep e collaudare la nicchia angolata, danno e rientro a 30 e 60 fps'),
        ('CenserHagfish','abyss_censer_hagfish',4,207,'verificare corpo ormeggiato e volume attivo'),
        ('MarrowRam','abyss_marrow_ram',5,219,'Sviluppo + Brendon · confermare distanza del volume, ritorno bloccato, avvio successivo e danno a 30 e 60 fps'),
        ('RattleMillipede','abyss_rattle_millipede',6,207,'pattuglia → portata → uscita su cambio bersaglio'),
        ('MortarLeech','abyss_mortar_leech',7,221,'Sviluppo + Brendon · decidere rapporto visivo fra lancia e filamento, copertura variabile al tick, danno a 30 e 60 fps'),
        ('VaultPincer','abyss_vault_pincer',8,207,'guardia → spazzata, interruzione e spazio davanti all’argano'),
        ('Rootclaw','abyss_rootclaw',10,207,'congelamento della mira, schivata e fine corsia'),
        ('ForestStalker','abyss_forest_stalker',11,207,'perdita bersaglio e rientro, sweep e balzo'),
        ('Riftroot','abyss_riftroot_tangle',20,207,'mira, ritiro delle radici e disimpegno'),
        ('MineBorer','abyss_mine_borer',21,223,'Sviluppo + Brendon · stop imprevisto, testa e piastre, detriti senza secondo colpo e rientro a 30 e 60 fps')]:
        path='Source/Eidolon/Dungeons/Eidolon'+key+'Rules.h'
        rule=content(path,PREVIEW)
        enums=dict(re.findall(r'enum class (\w+)\s*\{([^}]+)\}',rule))
        put(creature,AN,'rig di destinazione da confermare',path)
        phases=' → '.join(e.strip() for e in enums['Phase'].split(','))
        for move in enums.get('Move',key).split(','):
            row(creature,f'Abisso {level} · '+move.strip(),phases,'danno, mancato e rientro','Kael / '+key,
                TODO if owner not in (207,215,217,219,221,223) else BLOCK,('Sviluppo + Asset 3D · associare rig e casi, ' if owner==207 else '')+check,
                owner,source=PREVIEW+':'+path,group='runtime')
    mechanisms={
        2:'gate',3:'lever gate',4:'sluice_west sluice_east gate water',5:'latch collision_beam side_bridge gate',
        6:'sarcophagus winch rings counterweight counterweight_seat gate',7:'mirrors gate',8:'winch gate',
        9:'upper_route lower_route gate',10:'gate',11:'gate',13:'stair_release shortcut gate',
        14:'drain_upper drain_lower water gate',15:'pin_pickup pin_seat pin walkway gate',
        16:'counterweight_release counterweight gate',17:'rotating_bridge gate',18:'latch gate',20:'gate',21:'gate'}
    for level,items in mechanisms.items():
        path=f'Content/Eidolon/Data/Dungeons/abyss_{level:03}_authored.json'
        spec=data(path,PREVIEW)
        for key in items.split():
            assert key in spec,(path,key)
            ref=f'abyss_{level:03}.{key}'
            kind=REC if key in ['pin_pickup','pin_seat','collision_beam','upper_route','lower_route','counterweight_seat'] else AN
            desc=spec[key]
            if isinstance(desc,dict):
                ref=desc.get('id',ref)
            a=put(ref,kind,'riferimento di livello',path+'#'+key)
            intent={'gate':'chiusura → condizione → varco','water':'livello prima e dopo scarico',
                    'collision_beam':'carica → urto → sgancio','counterweight':'raccolta → trasporto → posa',
                    'rotating_bridge':'rotazione e approdo','pin':'raccolta → sede',
                    'mirrors':'orientamento e allineamento','rings':'percorso attorno agli anelli'}.get(key,key)
            row(a,'meccanismo',intent,'validità, uscita, secondo uso, ripresa','Kael / '+key,
                BLOCK,'Sviluppo + Asset 3D · distinguere segnale logico da pezzo mobile, confermare perno e punto di interazione',
                source=PREVIEW+':'+path+'#'+key,group='livello')

def narrative():
    docs={}
    for fp in git('ls-tree','-r','--name-only',BASE,STORY).decode().splitlines():
        if not fp.endswith('.md'):
            continue
        text=content(fp)
        for name,part in re.findall(r'^## ((?:ch|ending)_\d+_sc_\d+)[^\n]*\n(.*?)(?=^## |\Z)',text,re.M|re.S):
            scene=next((x for x in part.splitlines() if x.strip() and not x.startswith('- ')),'')
            voices=list(dict.fromkeys(re.findall(r'_dl_\d+ — ([^:\n]+):',part)))
            docs[name]=(fp,scene,voices)
    shots={x['id']:x for x in data(ART+'animation/first_descent_shots.json')['scenes']}
    refs=content(REG+'Riferimenti.md',DIRECTION)
    ordered=re.findall(r'^\| \[((?:ch|ending)_\d+_sc_\d+)\]',refs,re.M)
    assert set(docs)==set(ordered) and len(ordered)==84
    for name in ordered:
        path,scene,voices=docs[name]
        shot=shots.get(name,{})
        a=put(name,'scena','attori da assegnare',path+'#'+name)
        moves=' → '.join(i['action'] for i in shot.get('shots',[])) or scene
        row(a,shot.get('storyboard_id','copione'),moves,'ingresso, interruzione, ripresa, camera e controllo',
            ' / '.join(voices) or scene,BLOCK,'Regia + Asset 3D · confermare attori e vincoli di scena prima della prova congiunta',
            109 if shot else 207,group='scena')
    for line in content(REG+'Piani.md',DIRECTION).splitlines():
        if not line.startswith('| `AbyssFloor'):
            continue
        items=[re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',x).strip(' `') for x in line.strip('|').split('|')]
        for name,action in [(items[0],items[2]),(items[3],items[4])]:
            put(name,'piano','contesto di prova',DIRECTION+':'+REG+'Piani.md')
            row(name,'percorso',action,'entrata, esito, ripresa e uscita','personaggio / piano',BLOCK,
                'Regia + Sviluppo · associare le entità reali e distinguere il prototipo dalla campagna',group='piano')

def classify(name):
    key=name.lower()
    if name.endswith(('.wav','.mp4')):
        return FIX,'supporto audio o video, nessun rig da muovere'
    if 'ucx_' in key or '/proof/' in key:
        return FIX,'volume di controllo o campione di verifica, nessun gesto autonomo'
    if any(w in key for w in ('abiti','nascite','disegno','ledger','registrationdesk','recruitbed','banco','exitmarker','brazier','parete','lastricato','arco','catacombs','door_frame','noahwoodensword','fit.glb','blockout.glb','dorm_lume')):
        return REC,'verificare ispezione o contatto nel contesto di scena'
    if any(w in key for w in ('sword','weapon','kael','crawler','stalker','hagfish','mantis','ram.','leech','tick','pincer','millipede','rootclaw','riftroot','door_leaf','veyr_open','grate','combatgate','borer','latch','ladder','handwheel','hollow_trunk_pin','canal_gate','bridge','aegisseal')):
        return AN,'variante da riconciliare con rig o azione effettivamente assegnata'
    return FIX,'studio statico senza movimento proprio specificato, verificare gli elementi separati'

def inventory():
    def record(ref,path,digest,source,clip,group):
        kind,why=classify(path)
        key=ref+'/'+digest[:16]
        put(key,kind,digest,source)
        row(key,Path(path).name,clip or ('statico' if kind==FIX else 'associazione da verificare'),
            '—' if kind==FIX else 'controllare ingresso, rilascio, ripristino',path,
            NA if kind==FIX else BLOCK,why if kind==FIX else 'Asset 3D + Brendon · '+why,group=group)
    for x in csv.DictReader(io.StringIO(content(MIGRATION)),delimiter='\t'):
        record('tools',x['percorsi_tools'],x['SHA256'],MIGRATION+'#'+x['blob'],x['clip'],'impronta')
    for line in git('ls-tree','-r',PREVIEW).decode().splitlines():
        meta,path=line.split('\t',1)
        if path.lower().endswith(('.glb','.blend','.fbx','.uasset','.gltf')):
            record('preview',path,meta.split()[-1],PREVIEW+':'+path,'','file')
    cat='docs/studio/production/prima-discesa-catalogo-3d.md'
    for name,rev,source in re.findall(r'\[([a-zA-Z0-9_]+\.glb)\]\(https://github.com/eidolon-game/eidolon-main/blob/([a-f0-9]{40})/([^)]*)\)',content(cat,PREVIEW)):
        if name=='Grate.glb':
            continue
        kind,why=classify(name)
        if name in ('Veyr.glb','Torch.glb','NoahVest.glb','Anomaly.glb'):
            kind=AN
        elif name in ('GuildBunk.glb','GuildDesk.glb','GuildLedger.glb','Catacombs.glb'):
            kind=REC
        put(name,kind,rev,source)
        row(name,'A–M',name,'evento e ripristino' if kind!=FIX else '—','scena di riferimento',NA if kind==FIX else BLOCK,
            'modello fermo nel catalogo A–M' if kind==FIX else 'Asset 3D + Sviluppo · associare modello ed evento nella scena',
            126 if name=='Veyr.glb' else 114 if 'Sword' in name else 207,rig=rev,source=rev+':'+source,group='studio')

def other_contracts():
    reg='docs/studio/production/asset-register.md'
    content(reg)
    for name,value in [('mostri comuni',225),('giganti',75),('titani',25),('incontri principali',20),
                       ('armi',60),('set armatura',30),('reliquie',7),('sigilli',2)]:
        a=put(name,'obiettivo','quantità approvata',reg)
        row(a,str(value),'assegnazione delle identità','stati e uscite per famiglia','associazione ai partner reali',
            BLOCK,'Regia + Asset 3D · fornire la corrispondenza tra voci canoniche e rig senza dedurla dal numero di concept',group='obiettivo')
    for key,move,pair,reason in [
        ('addetto alla registrazione','ricezione e registrazione','Kael / banco / registro','mani, foglio e punto di vista'),
        ('kit reclute','abiti durante spostamenti','corpo / equipaggiamento','ingombro, pieghe e differenze fra corpi'),
        ('fodero','presa ed estrazione da confermare','cintura / spada','associazione, lato, scala e portata'),
        ('insegna di registrazione','lettura','sguardo / banco','posizione, occlusioni e ripresa del controllo')]:
        put(key,REC if key=='insegna di registrazione' else AN,'ruolo del lotto 1',reg)
        row(key,'prima discesa',move,'entrata, eventuale interruzione e rientro',pair,BLOCK,
            'Regia + Asset 3D · confermare '+reason)
    info=data('Content/Eidolon/Data/equipment-art/manifest.json')
    assert set(x['id'] for x in info['assets'])==set(x['legacy_id'] for x in data(EQUIP)['assets'])
    rpg=data('Content/Eidolon/Data/RPG/catalog_v2.json',PREVIEW)
    alias={x['asset_id']:x for x in rpg['aliases']}
    assert len(alias)==63 and {x['id']:x['asset_id'] for x in rpg['items']}=={x['item_id']:x['asset_id'] for x in alias.values()}
    for r in ROWS:
        if r['tipo']=='specifica' and r['asset'] in alias:
            x=alias[r['asset']]
            assert x['legacy_id']==r['caso']
            r['caso']+=' → '+x['item_id']
    assert set(alias)<=set(ASSETS)
    index=data(ART+'characters/identity-map.json')
    ids={x['id']:x['legacy_id'] for x in index['entries']}
    assert len(ids)==27 and set(ids.values())<=set(ASSETS)
    row(K,'varianti',' / '.join(next(x['variants'] for x in index['entries'] if x['id']=='kael')),
        'cambio costume o ruolo','corpo / silhouette',BLOCK,'Asset 3D · confrontare le varianti con R02 per ingombri e deformazioni',
        source=ART+'characters/identity-map.json')
    profiles='Content/Eidolon/Data/npc_ai_profiles.json'
    for x in data(profiles,PREVIEW)['profiles']:
        a=put(ids.get(x['id'],x['id']),AN,'profilo NPC',profiles)
        row(a,'routine',' → '.join(e['activity'] for e in x['routine']),'cambio fascia, interruzione, ripresa',
            x['role']+' / ambiente',BLOCK,'Regia + Sviluppo · associare profilo, azioni osservabili e attore prima di animare',
            196 if a=='char.riven' else 207,source=PREVIEW+':'+profiles,group='profilo')
    for scope in data(CAT,PREVIEW)['cinematics']:
        a=put(scope['id'],'regia','nessuna associazione',CAT)
        row(a,'capitolo '+str(scope['chapter']),'sequenza cinematografica','entrata, uscita e ritorno al controllo',
            'camera / attori',BLOCK,'Regia · assegnare sequenza e attori alle scene, incluse le uscite anticipate',group='regia')
    sound=ART+'audio/event-id-map.json'
    for x in data(sound)['records']:
        a=put(x['id'],'audio','evento',sound)
        row(a,x['legacy_id'],'segnale audio','—','—',NA,'nessuna trasformazione geometrica sul suono, sincronismo a carico del gesto',group='audio')
    assembly='Content/Eidolon/Environment/FirstDescent/assembly-studies.json'
    for x in data(assembly)['studies']:
        a=put(x['id'],'set','posizioni proposte',assembly)
        row(a,x['poi'],'ingresso e percorrenza','uscita e ripresa',', '.join(dict.fromkeys(i['asset_id'] for i in x['placements'])),
            BLOCK,'Regia + Brendon · confermare posizioni, occlusioni, contatti e continuità al ripristino',109,group='set')
    world='Content/Eidolon/Data/OpenWorld/world_v2.json'
    for x in data(world)['nodes']:
        a=put('world/'+x['id'],'luogo','nodo proposto',world)
        row(a,'mappa',x['biome'],'—','—',NA,'nodo di navigazione, le varianti di stato hanno righe separate',group='luogo')
    for x in data(world)['variants']:
        a=put(x['id'],'set','variante di stato',world)
        row(a,'continuità',x['node'],'ingresso, uscita, ricaricamento','visibilità degli elementi di scena',BLOCK,
            'Regia + Sviluppo · controllare presenti, assenti e ripristino nel capitolo interessato',group='set')

def generate():
    for mapping in (ROWS,ASSETS,FILES,PACKS):
        mapping.clear()
    for collect in [proofs,gameplay,pending,catalogues,encounters,narrative,inventory,other_contracts,followup]:
        collect()
    buf=io.StringIO()
    table=csv.DictWriter(buf,fieldnames=ROWS[0],delimiter='\t',lineterminator='\n')
    table.writeheader()
    table.writerows(ROWS)
    body=buf.getvalue()
    def counts(field):
        return dict(Counter(r[field] for r in ROWS))
    ids={r['asset']:r['classe'] for r in ROWS if r['classe'] in [AN,REC,FIX] and r['tipo'] not in ['impronta','file']}
    # Related Blender cases are context only. Integration has its own status.
    relations={
        'Q.fermo':['208Q'],'Q.lato':['208Q'],'Q.indietro':['208R'],'Q.freno':['208','208F'],'Q.ostacolo':['208O'],'Q.uscita':['232','232H'],
        'Q.rifiuto':['208Q'],'Q.ripetuta':['208'],'movimento':['208','212','226','226W','208E'],
        'sprint':['230','214S'],'volo':['212','212J'],'guardia':['236G'],'ferita':['236','236R','236G'],
        'impatto':['228','236R','236G'],'vicino':['236R'],'rincorsa':['238','240','240L'],
        'uscita':['214','214S'],'C3':['208W'],'Abisso 2 · OssuaryTick':['216','216W','216P','216M'],
        'Abisso 3 · LintelMantis':['218','218P'],'Abisso 5 · MarrowRam':['220','220P','220R'],
        'Abisso 7 · MortarLeech':['222','222P'],'Abisso 21 · MineBorer':['224','224P']}
    for code,links in [('230F',('sprint','guardia')),('226I',('movimento',)),('236S',('impatto','guardia','vicino','rincorsa','ferita'))]:
        for case in links:
            relations[case].append(code)
    relations['leggero']=['208A','234R']
    relations['sconfitta']=['236D']
    relations['pesante']=['208P']
    relations['fine']=['234R']
    for case in ('leggero','impatto','vicino'):
        relations[case].append('234C')
    relations['impatto'].append('234R')
    relations['comandi']=['208D','208B','208V']
    for action in ('Dodge','Hit','Light','Jump'):
        relations['UE.'+action]=['208A']
    for code,links in [('208C',('Q.ripetuta','Q.rifiuto','Q.lato','Q.uscita')),('236M',('impatto','vicino','ferita')),('214A',('uscita','sprint'))]:
        for case in links:
            relations[case].append(code)
    for code,links in [('236E',('vicino','guardia','leggero','ferita')),('240B',('Q.indietro','ferita','rincorsa','impatto')),('236D',('guardia','fine','impatto'))]:
        for case in links:
            relations[case].append(code)
    for case in ('Q.lato','Q.ripetuta','rincorsa'):
        relations[case].append('240C')
    relations['rincorsa'].append('240F')
    relations['Abisso 21 · MineBorer'].append('224C')
    for case,refs in relations.items():
        assert any(r['tipo']=='runtime' and r['caso']==case for r in ROWS),case
        assert set(refs)<=PACKS.keys()
    # Attribute a paired study to its source encounter only once.
    breakdown={}
    for code,p in PACKS.items():
        area={215:'Abisso 2',217:'Abisso 3',219:'Abisso 5',221:'Abisso 7',223:'Abisso 21'}.get(p['issue'],'Prima Discesa e movimenti comuni')
        item=breakdown.setdefault(area,dict(packages=[],cases=0))
        item['packages'].append(code)
        item['cases']+=sum(r['esito']==BL and r['prova'].split()[0]==code for r in ROWS)
    summary=dict(rows=len(ROWS),types=counts('tipo'),levels={k:counts('esito').get(k,0) for k in STATES},
                 catalog=Counter(ids.values()),packages=len(PACKS),by_sequence=breakdown,
                 verified_ids=sorted({r['asset'] for r in ROWS if r['esito']==BL}))
    report=dict(summary=summary,matrix_sha256=hashlib.sha256(body.encode()).hexdigest(),
                decisions=S.get('decisions',{}),proof=PACKS,sources=FILES,related_studies_only=relations)
    return body,json.dumps(report,indent=2,ensure_ascii=False)+'\n'

if __name__=='__main__':
    matrix,report=generate()
    (H/'matrix.tsv').write_text(matrix)
    (H/'evidence.json').write_text(report)
    print(json.loads(report)['summary'])
