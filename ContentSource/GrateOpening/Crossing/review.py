"""Reproject the paired Blender transforms onto the original glTF triangles."""
import io
import json
import struct
import subprocess
import sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import moderngl as gl
H=Path(__file__).resolve().parent
W=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(W))
import stage as st

class Studio:
    def __init__(self,names):
        self.names=list(names)
        self.ctx=ctx=gl.create_standalone_context(backend='egl')
        ctx.enable(gl.DEPTH_TEST)
        vertex=st.VERT.replace('m[17]','m[50]')
        self.lit=ctx.program(vertex_shader=vertex,fragment_shader=st.FRAG)
        self.cast=ctx.program(vertex_shader=vertex,fragment_shader='#version 330\nvoid main(){}')
        self.size=(960,798)
        self.target=ctx.simple_framebuffer(self.size)
        self.depth=ctx.depth_texture((1024,1024))
        self.depth.repeat_x=self.depth.repeat_y=False
        self.shadow=ctx.framebuffer(depth_attachment=self.depth)
        self.lit['depthmap'].value=1
        self.triangles=[]
        self.convert=np.array([[1,0,0,0],[0,0,-1,0],[0,1,0,0],[0,0,0,1]])
        self.white=ctx.texture((1,1),3,b'\xff'*3)

    def mesh(self,source,index=None,skin=None):
        data=source.read_bytes()
        n=struct.unpack_from('<I',data,12)[0]
        doc=json.loads(data[20:20+n])
        buf=memoryview(data)[28+n:]
        def view(k):
            meta=doc['bufferViews'][k]
            i=meta.get('byteOffset',0)
            return buf[i:i+meta['byteLength']]
        def array(k):
            e=doc['accessors'][k]
            return np.frombuffer(view(e['bufferView']),{5126:'f',5121:'B',5123:'H',5125:'I'}[e['componentType']]).reshape(e['count'],-1)
        if index is None:
            order=np.array([self.names.index(doc['nodes'][i]['name']) for i in doc['skins'][0]['joints']])
        for obj in doc['meshes']:
            for pr in obj['primitives']:
                attr=pr['attributes']
                pos,norm,uv=[array(attr[key]) for key in ('POSITION','NORMAL','TEXCOORD_0')]
                joints=np.zeros((len(pos),4),'f')
                weights=np.zeros_like(joints)
                if index is None:
                    joints[:]=order[array(attr['JOINTS_0'])]
                    weights[:]=array(attr['WEIGHTS_0'])
                    if skin and doc['materials'][pr['material']]['name'].endswith('Oliva'):
                        for ids,side,bones,w in skin(pos@self.convert[:3,:3].T):
                            sorted_ids=np.argsort(-w,axis=1)[:,:4]
                            joints[ids]=np.array([self.names.index(n) for n in bones])[sorted_ids]
                            weights[ids]=np.take_along_axis(w,sorted_ids,axis=1)
                else:
                    joints[:,0]=index
                    weights[:,0]=1
                verts=self.ctx.buffer(np.column_stack([pos,norm,uv,joints,weights]).astype('f'))
                ix=self.ctx.buffer(array(pr['indices']).astype('i'))
                normal=self.ctx.vertex_array(self.lit,[(verts,'3f 3f 2f 4f 4f','pos','n','uv','j','w')],ix)
                cast=self.ctx.vertex_array(self.cast,[(verts,'3f 20x 4f 4f','pos','j','w')],ix)
                pbr=doc['materials'][pr['material']]['pbrMetallicRoughness']
                color=pbr.get('baseColorFactor',[1,1,1])[:3]
                tex=self.white
                if 'baseColorTexture' in pbr:
                    key=doc['textures'][pbr['baseColorTexture']['index']]['source']
                    image=Image.open(io.BytesIO(view(doc['images'][key]['bufferView']))).convert('RGB')
                    tex=self.ctx.texture(image.size,3,image.tobytes())
                    tex.build_mipmaps()
                self.triangles.append((normal,cast,color,tex,index))

    def render(self,transforms,cameras,focus,omit_shadow=None):
        m=np.repeat(np.eye(4)[None],50,axis=0)
        m[:len(transforms)]=transforms@self.convert
        sun=np.diag([.40,.40,-.21,1])@st.look(st.LIGHT*2.2+focus,np.array(focus))
        sun[2,3]-=.66
        for program in [self.cast,self.lit]:
            program['m'].write(st.mat(m))
            program['z'].value=0
        self.lit['sun'].write(st.mat(sun))
        self.cast['vp'].write(st.mat(sun))
        self.shadow.use()
        self.shadow.clear(depth=1)
        for _,cast,_,_,index in self.triangles:
            if omit_shadow is None or index!=omit_shadow:
                cast.render()
        self.depth.use(1)
        result=[]
        for eye,target,t in cameras:
            proj=np.array([[st.H/st.W/t,0,0,0],[0,1/t,0,0],[0,0,-1.002,-.1001],[0,0,-1,0]])
            vp=proj@st.look(np.array(eye),np.array(target))
            self.target.use()
            self.target.clear(.095,.13,.16,1,depth=1)
            self.lit['vp'].write(st.mat(vp))
            self.lit['eye'].value=tuple(eye)
            for normal,_,color,tex,index in self.triangles:
                self.lit['color'].value=color
                self.lit['shine'].value=.13 if index else .055
                tex.use(0)
                normal.render()
            result.append(Image.frombytes('RGB',self.size,self.target.read(components=3)).transpose(Image.Transpose.FLIP_TOP_BOTTOM).resize((800,664),Image.Resampling.LANCZOS))
        return result


def publish(dest,frames,title,views,labels,details,moments,rate=60):
    def panel(i,v,slow):
        img=Image.new('RGB',(1600,872),st.NAVY)
        d=ImageDraw.Draw(img)
        def cap(x,y,text,n=22,col=st.WHITE,anchor='lm'):
            st.caption(d,x,y,text,n,col,'Semibold',anchor)
        cap(28,38,title,27)
        cap(800,38,views[v],24,st.MUTED,'mm')
        cap(1572,38,'Fuori motore    /    '+('⅓×' if slow else '1×'),24,st.TEAL,'rm')
        for j,key in enumerate('AB'):
            x=j*800
            col=(st.GOLD,st.TEAL)[j]
            with Image.open(W/f'{key}{v}_{i}.png') as im:
                img.paste(im,(x,76))
            d.rounded_rectangle((x+18,95,x+332,142),7,fill=st.NAVY)
            cap(x+33,118,key+'    '+labels[j],22,col)
            cap(x+400,779,details(i,j),23,col,'mm')
        d.line((800,76,800,819),fill=st.NAVY,width=3)
        cap(26,828,f'F {i}',20)
        d.line((120,829,1560,829),fill='#415864',width=4)
        d.line((120,829,120+(i-frames[0])/(frames[-1]-frames[0])*1440,829),fill=st.TEAL,width=4)
        return img
    for v,name in enumerate(('game','close')):
        cmd=['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1600x872','-r',str(rate),'-i','-','-an','-c:v','libx264','-threads','2','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-movflags','+faststart',str(dest/(name+'.mp4'))]
        with subprocess.Popen(cmd,stdin=subprocess.PIPE) as pipe:
            for repeat in (1,3):
                for i in frames:
                    data=panel(i,v,repeat==3).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(data)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet=Image.new('RGB',(1600,872))
    for j,f in enumerate(moments):
        sheet.paste(panel(f,1,False).resize((800,436)),(800*(j%2),436*(j//2)))
    sheet.save(dest/'contact.jpg',quality=95)


if __name__=='__main__':
    p=dict(np.load(W/'pair.npz'))
    frames=range(24,85)
    if '--compose' not in sys.argv:
        studio=Studio(p['names'])
        studio.mesh(W.parent/'Kael.glb')
        studio.mesh(W/'Grate.glb',17)
        studio.mesh(W/'Shell.glb',18)
        for f in ([55,60,63] if '--sample' in sys.argv else frames):
            i=f-24
            y=-3.5+i*6.5/60
            cameras=[([.45,y-3.5,1.56],[.45,y,.84],9/16),([.64,-1.65,2.38],[-.15,.42,1.01],.48)]
            for key in 'AB':
                transforms=np.concatenate([p['K'][i],p[key][i][None],np.eye(4)[None]])
                for j,img in enumerate(studio.render(transforms,cameras,[0,y,.7],18)):
                    img.save(W/f'{key}{j}_{f}.png',compress_level=1)
            if f%10==0:
                print(f,flush=True)
    if '--sample' not in sys.argv:
        checks=json.loads((H/'proof/checks.json').read_text())
        def detail(f,j):
            key='AB'[j]
            mat=p[key][f-24]
            suffix='  ·  Incrocio con Kael' if any(t==f for t,_ in checks['mesh_hits'][key]) else ''
            return ('%.1f°'%np.degrees(np.arctan2(mat[1,0],mat[0,0]))).replace('.',',')+suffix
        publish(H/'proof',frames,'GRATA    /    Sprint a 650 cm/s',['Camera di studio   ·   3,50 m','Passaggio al centro'],['Apertura in 1 s','Battuta a 0,67 s'],detail,(42,55,60,64))
