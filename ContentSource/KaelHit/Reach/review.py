"""Paired review from the matrices of the reopened rig at 130 cm."""
from pathlib import Path
import sys
import json
import subprocess
import numpy as np
from PIL import Image,ImageDraw
H=Path(__file__).resolve().parent
W=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(H.parent))
import review as studio

p=dict(np.load(W/'pair.npz'))
p['track']=np.full(len(p['K']),1.54)
p['Kfeet']=p['feet']
p['Kmarkers']=np.zeros_like(p['Kfeet'])
for i in range(len(p['K'])):
    for j in [0,1]:
        if p['Kfeet'][i,j,2]<.002:
            p['Kmarkers'][i,j]=p['Kfeet'][i,j]
            p['Kmarkers'][i,j,2]=1
camera=studio.camera
def view(close,d):
    if not close:
        return camera(False,d)
    eye=np.array([-1.65,-1.50,.49])
    focus=np.array([0.,-1.024,.29])
    t=.215
    proj=np.array([[studio.H/studio.W/t,0,0,0],[0,1/t,0,0],[0,0,-1.002,-.1001],[0,0,-1,0]])
    return eye,proj @ studio.look(eye,focus)
studio.camera=view
if '--compose' not in sys.argv:
    render=studio.setup(H.parents[1]/'FirstDescentRig/SK_CrawlerStrike.glb',p)
    for i in range(len(p['K'])):
        f=64+i
        for key in ('A','B'):
            p['crawler']=p[key]
            if key=='A' or 82<f<117:
                pair=render('K',i)
            for v,im in enumerate(pair):
                im.save(W/f'{key}{v}_{f}.png',compress_level=1)
        if f%10==0:
            print(f,flush=True)
info=json.loads((H/'proof/checks.json').read_text())
case=info['cases'][0]
def panel(v,f,slow):
    img=Image.new('RGB',(1600,920),studio.NAVY)
    d=ImageDraw.Draw(img)
    def cap(x,y,text,n=22,col=studio.WHITE,anchor='lm'):
        studio.caption(d,x,y,text,n,col,'Semibold',anchor)
    cap(28,38,'STRISCIANTE    /    Kael',28)
    cap(800,38,'Mandibola e stivale' if v else 'Camera di studio   ·   3,50 m',25,studio.MUTED,'mm')
    cap(1572,38,'Fuori motore   /   '+('⅓×' if slow else '1×'),24,studio.TEAL,'rm')
    for j,key in enumerate('AB'):
        x=800*j
        col=(studio.GOLD,studio.TEAL)[j]
        with Image.open(W/f'{key}{v}_{f}.png') as frame:
            img.paste(frame,(x,76))
        d.rounded_rectangle((x+19,95,x+330,140),6,fill=studio.NAVY)
        cap(x+32,117,('A    Affondo fisso','B    Affondo accorciato')[j],23,col)
        hit=f in case[key+('_overlap' if j else '_overlap_92_102')]
        if f<92 or f>102:
            text='Distanza fra i centri   130 cm'
        elif hit:
            text='Intersezione con lo stivale'
        else:
            gap=dict(case['gap_frame_mm'] if j else info['A_130_gap'])[f]
            text=('Dente – superficie    %.2f mm'%gap).replace('.',',')
        cap(x+400,779,text,24,'#FFA080' if hit else col,'mm')
    d.line((800,76,800,819),fill=studio.NAVY,width=3)
    title=next(t for start,t in [(165,'Riposo'),(149,'Rientro'),(119,'Nuovo appoggio'),(105,'Distacco'),(98,'Reazione'),(97,'Morso'),(82,'Affondo'),(64,'Preavviso')] if f>=start)
    cap(27,855,title,26)
    cap(800,855,'F97   morso     /     F119   tallone arretrato     /     F149   ritorno',22,studio.MUTED,'mm')
    cap(1570,855,f'F {f}',24,studio.WHITE,'rm')
    d.line((28,892,1572,892),fill='#415864',width=4)
    d.line((28,892,28+(f-64)/108*1544,892),fill=studio.TEAL,width=4)
    return img
for v,name in enumerate(('game','close')):
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x920','-r','60','-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(H/'proof'/(name+'.mp4'))]
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as pipe:
        for repeat in (1,3):
            for f in range(64,173):
                data=panel(v,f,repeat==3).tobytes()
                for _ in range(repeat):
                    pipe.stdin.write(data)
    if pipe.returncode:
        raise RuntimeError(cmd)
sheet=Image.new('RGB',(1600,920))
for i,f in enumerate((92,97,101,119)):
    sheet.paste(panel(1,f,False).resize((800,460)),(800*(i%2),460*(i//2)))
sheet.save(H/'proof/contact.jpg',quality=95)
