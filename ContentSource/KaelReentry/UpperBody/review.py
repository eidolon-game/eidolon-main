"""Re-use #208's R02 renderer. Feed #232's footprints and new matrices."""
from pathlib import Path
import subprocess
import sys
import numpy as np
from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
pilot, upper, work = map(lambda x: Path(x).resolve(), sys.argv[1:4])
sys.path.insert(0, str(upper))
import review as source

source.HERE = HERE  # footprint record in the parent folder of this revision
p = dict(np.load(work / 'poses.npz'))
frames = range(96,182)
if '--compose' not in sys.argv:
    render = source.setup(pilot, p)
    for f in frames:
        b = render('B', f)
        for key, images in [('B', b), ('A', b if f <= 120 else render('A', f))]:
            for i, im in enumerate(images):
                im.save(work / f'{key}{i}_{f:03}.png', compress_level=1)
        if f % 10 == 0:
            print(f, flush=True)

steps = [(96, 'Carico'), (102, 'Schivata'), (115, 'Atterraggio'), (120, 'Comando W'),
         (124, 'Spinta sinistra'), (128, 'Appoggio destro'), (146, 'Corsa')]
def panel(f, view, slow):
    im = Image.new('RGB',(1600, 1060 if view else 840), source.NAVY)
    d = ImageDraw.Draw(im)
    def cap(x,y,text,size=22,col=source.WHITE,anchor='lm'):
        source.caption(d,x,y,text,size,col,'Semibold',anchor)
    cap(28,38,'KAEL    /    Ripartenza su W',29)
    cap(800,38,'Braccio e mano destra' if view else 'Camera di studio   ·   3,50 m',25,source.MUTED,'mm')
    cap(1572,38,'Fuori motore    /    '+('⅓×' if slow else '1×'),24,source.TEAL,'rm')
    for i, k in enumerate('AB'):
        x=i*800
        color=(source.GOLD,source.TEAL)[i]
        with Image.open(work / f'{k}{view}_{f:03}.png') as image:
            im.paste(image,(x,76))
        d.rounded_rectangle((x+18,95,x+255,143),7,fill=source.NAVY)
        cap(x+32,118,('A    Taglio su #232','B    Raccordo')[i],22,color)
        if view:
            with Image.open(work / f'{k}2_{f:03}.png') as detail:
                im.paste(detail,(x,740))
            arm, gap = source.measures(p,k,f)
            cap(x+424,802,'Gomito',20,source.MUTED)
            cap(x+763,802,arm,27,color,'rm')
            cap(x+424,864,'Pollice – indice',20,source.MUTED)
            cap(x+763,864,gap,27,color,'rm')
            cap(x+424,926,'Distanza fra estremità delle ossa',17,source.MUTED)
    d.line((800,76,800,im.height-90),fill=source.NAVY,width=3)
    y=im.height-54
    cap(28,y,next(title for n,title in reversed(steps) if f>=n),25)
    cap(800,y,'F120   W      /      F128   destro      /      F146   ciclo',22,source.MUTED,'mm')
    cap(1572,y,f'F {f:03}',25,source.WHITE,'rm')
    d.line((28,y+32,1572,y+32),fill='#435863',width=4)
    d.line((28,y+32,28+1544*(f-96)/85,y+32),fill=source.TEAL,width=4)
    return im

for view,name in enumerate(('game','close')):
    cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',
         '1600x1060' if view else '1600x840','-r','60','-i','-','-an','-c:v','libx264',
         '-threads','3','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',
         str(HERE / 'proof' / (name+'.mp4'))]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
        for repeat in (1,3):
            for f in frames:
                data=panel(f,view,repeat>1).tobytes()
                for _ in range(repeat):
                    pipe.stdin.write(data)
    if pipe.returncode:
        raise RuntimeError(cmd)
sheet = Image.new('RGB',(1600,1060))
for i,f in enumerate((120,121,128,146)):
    sheet.paste(panel(f,1,False).resize((800,530)),(800*(i%2),530*(i//2)))
sheet.save(HERE / 'proof/contact.jpg',quality=93)
