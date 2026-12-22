"""Procedural ledger marks. Reuse the pinned S05 paper, tooling, binding and weaving."""
from hashlib import sha256
from pathlib import Path

src = Path(__file__).resolve().parents[2] / 'Studio/Tools/recovery/guild-ledger/atlas.py'
raw = src.read_bytes()
if sha256(raw).hexdigest() != 'de216f81db92ab4cfbcfd513a8aa611cbdabb29ab2b689b238076c50827e2731':
    raise ValueError('Different S05 atlas recipe')
prefix, tail = raw.decode().split('def inkwork(side):')
exec(compile(prefix, str(src), 'exec'))


def inkwork(side):
    # Draw in physical page coordinates. No glyph set or language.
    masks = [Image.new('L', (W, H)) for _ in range(3)]
    ink, red, gold = [ImageDraw.Draw(a) for a in masks]
    rand = Random(3408 + side)
    def path(d, pts, w=2, val=220):
        d.line(pts, int(val), w, joint='curve')

    def sprig(cx, cy, sx, sy, n, d, other):
        # Alternating, tapered leaves around a bending stem.
        stem = [(cx+sx*t, cy+sy*10*math.sin(t*.048)) for t in range(n)]
        path(d, stem, 4)
        for t in range(11, n-10, 21):
            x0,y0 = stem[t]
            up = sy*(1 if (t//21)%2 else -1)
            a = rand.randrange(18,29)
            b = rand.randrange(12,22)
            d.polygon([(x0,y0),(x0+sx*6,y0+up*12),(x0+sx*a,y0+up*b),
                       (x0+sx*(a-9),y0+up*4)],rand.randrange(200,256))
            path(other, [(x0,y0),(x0+sx*(a-6),y0+up*(b-4))],2)
            other.ellipse((x0-3,y0-up*13-3,x0+3,y0-up*13+3),221)

    def quill(d,x0,y0,room,size):
        # Pressure changes on the downstroke, slanted ovals, lifted nib and long returns.
        end = x0+room
        x = x0
        slope = rand.uniform(-.017,.016)
        while x < end-15:
            h = rand.uniform(12,23)*size
            a = rand.uniform(11,21)*size
            b = y0 + (x-x0)*slope + rand.uniform(-2,2)
            r = rand.choice([0,1,1,2,2,3,4,5])
            tone = rand.randrange(154,256)
            w = rand.choice([3,4,5,6])
            def stroke(pts,width):
                path(d,[(x+i*a,b+j*h) for i,j in pts],width,tone)
            if r == 0:
                stroke([(-.3,-.15),(.2,-1.6),(.8,-2.1),(.7,-1.3),(.1,-.54)],2)
                stroke([(.54,-1.3),(.06,0),(.8,-.22)],w)
            elif r in (1,2):
                stroke([(-.1,-.18),(.51,-1.03),(1.1,-.92),(.91,-.44),(.38,-.28)],2)
                stroke([(.48,-1),(.04,-.25),(.27,0)],w)
                stroke([(.27,0),(1.02,-.21)],2)
                if r == 1:
                    stroke([(1,-.87),(.77,-.1)],w)
            elif r == 3:
                stroke([(-.24,-.25),(.4,-.85),(1,-.9)],3)
                stroke([(.9,-.93),(.16,.49)],w)
                stroke([(.16,.49),(-.42,.71),(-.68,.41),(.29,-.12),(1,-.28)],2)
            else:
                stroke([(-.13,-.13),(.65,-1),(.21,-.14),(.39,0)],3)
                stroke([(.65,-.91),(.21,-.14)],w)
                stroke([(.39,0),(1.1,-.36)],2)
                if r==5:
                    stroke([(.28,-1.29),(1.4,-1.63)],3)
            x+=a
            if rand.random()<.24:
                x+=rand.uniform(9,19)
        if rand.random()<.38:
            path(d,[(x-17,b),(x+6,b-6),(x+14,b-5),(x+3,b+5),(x-30,b+10)],2,155)

    # Margin towards the sewn gutter. Side zero is the left leaf.
    offset = 13 if side else -13
    for j,d,w,t in [(0,ink,3,217),(7,red,6,228),(19,gold,3,223),(41,red,2,154)]:
        d.rounded_rectangle((66+j+offset,74+j,958-j+offset,1358-j),12,outline=t,width=w)
    for x0,sx in [(93+offset,1),(931+offset,-1)]:
        for y0,sy in [(99,1),(1333,-1)]:
            red.ellipse((x0-22,y0-22,x0+22,y0+22),246)
            gold.ellipse((x0-15,y0-15,x0+15,y0+15),199)
            ink.ellipse((x0-8,y0-8,x0+8,y0+8),229)
            sprig(x0+sx*31, y0+sy*6, sx, sy, 138, red, gold)
    for i,(l,r) in enumerate([(122,229),(234,601),(606,729),(734,903)]):
        d = ink if i in (0,2) else red
        d.rectangle((l,147,r,228),219)
        gold.rectangle((l+6,154,r-6,222),outline=199,width=2)
        if i==1:
            for sign in (-1,1):
                sprig(416+sign*10,187,sign,1,152,gold,d)
        else:
            quill(gold,l+18,199,r-l-32,1.37)
    for i,a in enumerate((122,229,235,601,730,736,903)):
        path(red,[(a,233),(a+rand.uniform(-2,2),790),(a,1291)],3 if i in (1,3,4) else 2,205)
    for i in range(17):
        b=249+i*65
        path(ink,[(121,b),(436,b+rand.uniform(-2,2)),(903,b+rand.uniform(-3,2))],1,127)
        if i in (0,5,11,16):
            path(red,[(119,b-6),(907,b-5)],3,187)
    for i in range(10 if side else 16):
        b=296+i*65+rand.randrange(-5,6)
        n=rand.randint(1,5)
        for j in range(n):
            a=146+j*14
            path(red,[(a+10,b-28),(a,b)],rand.randint(3,6),rand.randint(165,244))
        if n>=4:
            path(ink,[(138,b-1),(147+n*14,b-22)],3)
        quill(ink,256,b,rand.uniform(144,320),rand.uniform(1.04,1.39))
        if i%6!=4:
            quill(ink,618,b,rand.uniform(47,90),1)
        if i%4!=2:
            quill(red if rand.random()<.46 else ink,751,b,rand.uniform(69,130),1.17)
        if i in ((3,7) if side else (1,9,14)):
            path(red,[(248,b-9),(521,b-16),(580,b-21)],3,207)
        if i in (4,10,15):
            path(ink,[(750,b+9),(871,b+4),(890,b-1)],3,188)
    return [np.array(m,dtype='f')/255 for m in masks]


body='grid(1024,1440)'+tail.split('grid(1024,1440)')[1].split('for k,m in maps.items():')[0]
body=body.replace('[128,38,17]', '[99,23,14]').replace('[183,121,44]', '[216,158,67]')
exec(compile(body, str(src), 'exec'))
for k,quality in [('BC',89),('N',80),('ORM',77)]:
    Image.fromarray(maps[k]).save(dst/f'T_Ledger15_{k}.jpg',quality=quality,subsampling=0,optimize=True)
