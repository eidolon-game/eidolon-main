"""Off-engine review. Draw the original R02 triangles using Blender's evaluated matrices."""

import hashlib
import io
import json
import math
import struct
import subprocess
import sys
from pathlib import Path

import moderngl as gl
import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
W, H = 800, 664
SS = 1.5
SIZE = (int(W * SS), int(H * SS))
LIGHT = np.array([-0.62, -0.52, 1.0])
VERT = """#version 330
uniform mat4 m[17],vp;
uniform float z;
in vec3 pos,n;
in vec2 uv;
in vec4 j,w;
out vec3 P,N;
out vec2 tex;
void main(){
    mat4 b = w.x*m[int(j.x)]+w.y*m[int(j.y)]+w.z*m[int(j.z)]+w.w*m[int(j.w)];
    P=(b*vec4(pos,1)).xyz+vec3(0,0,z);
    N=mat3(b)*n;tex=uv;
    gl_Position=vp*vec4(P,1);
}"""
LIT = """
uniform mat4 sun;
uniform sampler2DShadow depthmap;
uniform vec3 eye;
float visibility(vec3 p,float spread){
    vec3 v=(sun*vec4(p,1)).xyz*.5+.5;
    if(min(v.x,v.y)<.015||max(v.x,v.y)>.985)return 1.;
    float sum=0.;
    for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
        sum+=texture(depthmap,v+vec3(vec2(i,j)*spread,-.00145));
    return sum/9.;
}
"""
FRAG = (
    """#version 330
in vec3 P,N;
in vec2 tex;
uniform vec3 color;
uniform sampler2D albedo;
uniform float shine;
out vec4 outColor;
"""
    + LIT
    + """
void main(){
    vec3 n=normalize(N),v=normalize(eye-P),l=normalize(vec3(-.62,-.52,1.));
    vec3 base=pow(texture(albedo,tex).rgb,vec3(2.2))*color;
    float diff=max(0.,dot(n,l))*visibility(P+n*.003,.0013);
    float rim=max(0.,dot(n,normalize(vec3(.9,.35,.57))));
    float edge=pow(1.-clamp(dot(n,v),0.,1.),3.);
    vec3 ambient=vec3(.39,.46,.57)*(.91+.25*n.z);
    vec3 sunColor=vec3(1.,.84,.68);
    vec3 radiance=base*(ambient+sunColor*diff*2.35+vec3(.38,.56,.67)*rim);
    radiance+=vec3(.34,.61,.8)*rim*(edge*.63+.05)+sunColor*diff*
        (shine*pow(max(0.,dot(n,normalize(l+v))),24.)+.085*edge);
    radiance+=.014*vec3(.76,.88,1.)*max(0.,dot(v,n));
    radiance*=1.-.27*exp(-P.z*9.);
    outColor=vec4(pow(1.-exp(-1.63*radiance),vec3(.4545)),1);
}"""
)
FLOOR = (
    """#version 330
out vec4 frag;
uniform mat4 inv;
uniform vec2 size;
uniform float distanceM;
uniform vec3 feet[2],marks[2];
"""
    + LIT
    + """
void main(){
    vec2 uv=gl_FragCoord.xy/size;
    vec4 far=inv*vec4(uv*2.-1.,1.,1.);
    vec3 r=normalize(far.xyz/far.w-eye);
    vec3 p=eye+r*(-eye.z/min(r.z,-.00001));
    vec2 q=p.xy-vec2(0,distanceM);
    vec3 sky=mix(vec3(.13,.185,.217),vec3(.42,.484,.485),clamp(.65-r.z*2.,0.,1.));
    vec2 g=abs(fract(q+vec2(.5,0))-.5)/max(fwidth(q),vec2(.0001));
    float line=1.-smoothstep(.2,1.25,min(g.x,g.y));
    float light=exp(-dot(p.xy,p.xy)*.09);
    vec3 col=mix(vec3(.25,.312,.35),vec3(.546,.573,.57),light);
    col+=.014*mod(floor(q.x+.5)+floor(q.y),2.);
    col-=.097*line;
    col*=.63+.37*visibility(p,.003);
    for(int i=0;i<2;i++){
        vec2 delta=p.xy-feet[i].xy;
        col*=1.-.68*exp(-dot(delta*vec2(9.,5.),delta*vec2(9.,5.))-feet[i].z*10.);
        vec2 a=(p.xy-marks[i].xy)/vec2(.119,.188);
        float ring=abs(length(a)-1.);
        vec3 ink=(i==0)?vec3(.17,.99,.83):vec3(1.,.72,.31);
        col=mix(col,ink,marks[i].z*(1.-smoothstep(.028,.12,ring))*.94);
    }
    col=mix(col,sky,smoothstep(3.,16.,length(p.xy)));
    col*=1.-.2*dot(uv-.5,uv-.5);
    frag=vec4(col,1);
}"""
)


def unit(v):
    return v / np.linalg.norm(v)


def look(eye, focus):
    back = unit(eye - focus)
    right = unit(np.cross([0, 0, 1.0], back))
    view = np.eye(4)
    view[:3, :3] = [right, np.cross(back, right), back]
    view[:3, 3] = -view[:3, :3] @ eye
    return view


def camera(close):
    eye, focus, tan = (
        ([-3.1, -0.94, 1.00], [0.0, 0.0, 0.86], 0.34)
        if close
        else ([-0.45, 3.5, 1.56], [-0.45, 0.0, 0.84], 9 / 16)
    )
    proj = np.array(
        [
            [H / W / tan, 0, 0, 0],
            [0, 1 / tan, 0, 0],
            [0, 0, -1.002, -0.1001],
            [0, 0, -1, 0],
        ]
    )
    return np.array(eye), proj @ look(np.array(eye), np.array(focus))


def mat(a):
    return np.swapaxes(a, -1, -2).astype("f").tobytes()


def setup(source, poses):
    glb = source.read_bytes()
    assert (
        hashlib.sha256(glb).hexdigest()
        == "0e4b21da427bc4f4137c58048199395abbfe6886e5ba7f7bec4befee2c72730f"
    )
    n = struct.unpack_from("<I", glb, 12)[0]
    doc = json.loads(glb[20 : 20 + n])
    buf = memoryview(glb)[28 + n :]

    def view(k):
        v = doc["bufferViews"][k]
        i = v.get("byteOffset", 0)
        return buf[i : i + v["byteLength"]]

    def data(k):
        a = doc["accessors"][k]
        return np.frombuffer(
            view(a["bufferView"]),
            {5126: "f", 5121: "B", 5123: "H", 5125: "I"}[a["componentType"]],
        ).reshape(a["count"], -1)

    order = [
        list(poses["names"]).index(doc["nodes"][i]["name"])
        for i in doc["skins"][0]["joints"]
    ]
    ctx = gl.create_standalone_context(backend="egl")
    ctx.enable(gl.DEPTH_TEST)
    shader = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
    shadow = ctx.program(
        vertex_shader=VERT, fragment_shader="#version 330\nvoid main(){}"
    )
    floor = ctx.program(
        vertex_shader="""#version 330
        void main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); gl_Position=vec4(p*2.-1.,.99999,1);}
    """,
        fragment_shader=FLOOR,
    )
    plane = ctx.vertex_array(floor, [])
    floor["size"].value = SIZE
    sun = np.diag([0.43, 0.43, -0.25, 1.0]) @ look(
        LIGHT * 2.2 + [0, 0, 0.7], np.array([0, 0, 0.7])
    )
    sun[2, 3] -= 0.76
    depth = ctx.depth_texture((1024, 1024))
    depth.repeat_x = depth.repeat_y = False
    shbuf = ctx.framebuffer(depth_attachment=depth)
    target = ctx.simple_framebuffer(SIZE)
    shadow["vp"].write(mat(sun))
    for p in (shader, floor):
        p["sun"].write(mat(sun))
        p["depthmap"].value = 1
    meshes = []
    white = ctx.texture((1, 1), 3, b"\xff" * 3)
    for mesh in doc["meshes"]:
        for pr in mesh["primitives"]:
            attrs = pr["attributes"]
            verts = np.column_stack(
                [
                    data(attrs[k])
                    for k in (
                        "POSITION",
                        "NORMAL",
                        "TEXCOORD_0",
                        "JOINTS_0",
                        "WEIGHTS_0",
                    )
                ]
            ).astype("f")
            v = ctx.buffer(verts)
            ix = ctx.buffer(data(pr["indices"]).astype("i"))
            normal = ctx.vertex_array(
                shader, [(v, "3f 3f 2f 4f 4f", "pos", "n", "uv", "j", "w")], ix
            )
            cast = ctx.vertex_array(shadow, [(v, "3f 20x 4f 4f", "pos", "j", "w")], ix)
            pbr = doc["materials"][pr["material"]]["pbrMetallicRoughness"]
            color = pbr.get("baseColorFactor", [1, 1, 1])[:3]
            tex = white
            if "baseColorTexture" in pbr:
                image = doc["textures"][pbr["baseColorTexture"]["index"]]["source"]
                pixels = Image.open(
                    io.BytesIO(view(doc["images"][image]["bufferView"]))
                ).convert("RGB")
                tex = ctx.texture(pixels.size, 3, pixels.tobytes())
                tex.build_mipmaps()
            meshes.append(
                (normal, cast, color, tex, 0.32 if pr["material"] == 13 else 0.056)
            )
    conversion = np.array([[1, 0, 0, 0], [0, 0, -1, 0], [0, 1, 0, 0], [0, 0, 0, 1]])
    samples = json.loads((HERE / "proof/checks.json").read_text())

    def render(mode, f):
        d, z, _ = poses["track"][f]
        feet = poses[mode + "feet"][f]
        skin = mat(poses[mode][f, order] @ conversion)
        for prog in (shader, shadow):
            prog["m"].write(skin)
            prog["z"].value = z
        shbuf.use()
        shbuf.clear(depth=1.0)
        for _, cast, *_ in meshes:
            cast.render()
        depth.use(1)
        floor["distanceM"].value = d
        marks, points = [], []
        for side, pts in zip("LR", feet):
            x, y, _ = pts.mean(axis=0)
            points.append((x, y + d, max(0, pts[:, 2].min())))
            first = next(
                (
                    math.ceil(a)
                    for s, a, b, _ in samples[mode]["detected_contacts"]
                    if s == side and a <= f <= b
                ),
                None,
            )
            if first is None:
                marks.append((0, 0, 0))
            else:
                x, y, _ = poses[mode + "feet"][first, int(side == "R")].mean(axis=0)
                marks.append((x, y + d, 1))
        floor["feet"].value = points
        floor["marks"].value = marks
        result = []
        for close in (False, True):
            eye, vp = camera(close)
            target.use()
            target.clear(depth=1.0)
            shader["vp"].write(mat(vp))
            floor["inv"].write(mat(np.linalg.inv(vp)))
            floor["eye"].value = shader["eye"].value = tuple(eye)
            plane.render(vertices=3)
            for normal, _, color, tex, shine in meshes:
                shader["color"].value = color
                shader["shine"].value = shine
                tex.use(0)
                normal.render()
            result.append(
                Image.frombytes("RGB", SIZE, target.read(components=3))
                .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                .resize((W, H), Image.Resampling.LANCZOS)
            )
        return result

    return render


def frames(source, work, selection):
    render = setup(source, dict(np.load(work / "poses.npz")))
    for f in selection:
        for mode in "BA":
            for k, im in enumerate(render(mode, f)):
                im.save(work / f"{mode}{k}_{f:03}.png", compress_level=1)
        if f % 10 == 0:
            print(f, flush=True)


NAVY, WHITE, MUTED, TEAL, GOLD = "#101b22", "#f3f5ef", "#b1c2c7", "#5ef1d4", "#ffbe71"
FONT = Path("/usr/share/fonts/truetype/open-sans")
fonts = {}


def caption(d, x, y, s, size=21, ink=WHITE, weight="Semibold", anchor="lm"):
    if (weight, size) not in fonts:
        fonts[weight, size] = ImageFont.truetype(
            str(FONT / f"OpenSans-{weight}.ttf"), size
        )
    d.text((x, y), s, font=fonts[weight, size], anchor=anchor, fill=ink)


def panel(work, poses, view, f, slow):
    img = Image.new("RGB", (2 * W, 960), NAVY)
    d = ImageDraw.Draw(img)
    for k, mode in enumerate("AB"):
        x = k * W
        with Image.open(work / f"{mode}{view}_{f:03}.png") as im:
            img.paste(im, (x, 84))
        ink = (GOLD, TEAL)[k]
        d.rounded_rectangle((x + 25, 106, x + 70, 151), radius=6, fill=ink)
        caption(d, x + 47, 128, mode, 28, NAVY, "Bold", "mm")
        caption(
            d, x + 84, 128, ("Walk / Idle  ·  R02", "Sequenza rivista  ·  R02")[k], 23
        )
        h = poses[mode + "z"][f]
        caption(
            d,
            x + W - 25,
            127,
            f"Bacino   {100 * h:.1f} cm".replace(".", ","),
            21,
            WHITE,
            "Semibold",
            "rm",
        )
        caption(
            d,
            x + W - 25,
            161,
            f"Deriva max   {poses[mode + 'peak'][f]:.3f} mm".replace(".", ","),
            20,
            ink,
            "Semibold",
            "rm",
        )
    d.line((W - 1, 84, W - 1, 748), fill=NAVY, width=3)
    caption(d, 28, 40, "EIDOLON", 31, WHITE, "Bold")
    caption(d, 198, 41, "/    PRIMA DISCESA     •     KAEL", 20, MUTED)
    caption(
        d,
        798,
        41,
        ("Camera a 3,50 m", "Vista ravvicinata")[view],
        24,
        WHITE,
        "Semibold",
        "mm",
    )
    caption(
        d,
        1570,
        41,
        ("1×" if not slow else "1/3×")
        + f"       F {f:03d}      {f / 60:4.2f} s".replace(".", ","),
        24,
        TEAL,
        "Bold",
        "rm",
    )
    phase = [(0, "Corsa"), (72, "Arresto"), (102, "Schivata"), (115, "Recupero")]
    for k, (begin, label) in enumerate(phase):
        active = begin <= f and (k == 3 or f < phase[k + 1][0])
        x = 28 + 390 * k
        d.rectangle((x, 766, x + 373, 770), fill="#354852")
        if begin <= f:
            duration = (phase[k + 1][0] if k < 3 else 168) - begin
            d.rectangle(
                (x, 766, x + 373 * min(1, (f - begin + 1) / duration), 770),
                fill=TEAL if active else "#428579",
            )
        caption(d, x, 794, label, 23, TEAL if active else MUTED, "Bold")
    event = next(
        msg
        for at, msg in reversed(
            [
                (0, "Due cicli a 4 m/s"),
                (72, "Frena sul sinistro"),
                (85, "Trasferisce il peso a destra"),
                (102, "Q   /   impulso immediato"),
                (115, "Contatto a sinistra"),
                (120, "Nuova Q possibile*"),
                (142, "Rientro in appoggio"),
                (162, "Raccordo con Idle"),
            ]
        )
        if f >= at
    )
    caption(d, 28, 849, event, 28, WHITE, "Bold")
    caption(
        d,
        28,
        896,
        "* Soglia teorica a 60 Hz. A terra, vivo, ≥25 stamina, fuori parata.",
        19,
        MUTED,
    )
    caption(
        d,
        28,
        928,
        "Simulazione fuori motore    /    60 fps    •    Suole a 480 Hz",
        18,
        MUTED,
    )
    caption(d, 664, 846, "Quota del bacino B", 19, MUTED)
    z = poses["Bz"]

    def point(i):
        return (665 + i * 2.7, 924 - (z[i] - 0.6) * 186)

    d.line([point(i) for i in range(len(z))], fill="#49616b", width=3)
    if f:
        d.line([point(i) for i in range(f + 1)], fill=TEAL, width=3)
    x, y = point(f)
    d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=WHITE)
    caption(d, 1192, 846, "Appoggi B   /   cerchio pieno a terra", 19, MUTED)
    for j, (label, ink) in enumerate([("Sinistro", TEAL), ("Destro", GOLD)]):
        x = 1194 + j * 188
        down = poses["Bfeet"][f, j, :, 2].min() < 0.002
        d.ellipse(
            (x, 884, x + 23, 907), fill=ink if down else None, outline=ink, width=4
        )
        caption(d, x + 36, 895, label, 22, WHITE)
    return img


def compose(work):
    poses = dict(np.load(work / "poses.npz"))
    for v, name in enumerate(("game", "close")):
        path = HERE / "proof" / (name + ".mp4")
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-y",
            "-f",
            "rawvideo",
            "-pix_fmt",
            "rgb24",
            "-s",
            "1600x960",
            "-r",
            "60",
            "-i",
            "-",
            "-an",
            "-c:v",
            "libx264",
            "-threads",
            "3",
            "-preset",
            "fast",
            "-pix_fmt",
            "yuv420p",
            "-crf",
            "16",
            "-movflags",
            "+faststart",
            str(path),
        ]
        with subprocess.Popen(cmd, stdin=subprocess.PIPE) as pipe:
            for repeat in (1, 3):
                for f in range(169):
                    frame = panel(work, poses, v, f, repeat > 1).tobytes()
                    for _ in range(repeat):
                        pipe.stdin.write(frame)
        if pipe.returncode:
            raise RuntimeError(cmd)
    sheet = Image.new("RGB", (1600, 812), NAVY)
    draw = ImageDraw.Draw(sheet)
    caption(draw, 25, 40, "KAEL   /   R02", 29, WHITE, "Bold")
    caption(
        draw,
        1570,
        40,
        "Proposta B    •    Studio fuori motore",
        24,
        MUTED,
        "Semibold",
        "rm",
    )
    for j, (f, text) in enumerate(
        [
            (4, "Appoggio"),
            (81, "Frenata"),
            (102, "Impulso"),
            (109, "Volo"),
            (118, "Carico"),
            (120, "Nuova Q*"),
        ]
    ):
        x, y = (j % 3) * 534, 80 + (j // 3) * 336
        im = (
            Image.open(work / f"B1_{f:03}.png")
            .crop((0, 35, 800, 643))
            .resize((414, 314), Image.Resampling.LANCZOS)
        )
        sheet.paste(im, (x + 100, y))
        caption(draw, x + 14, y + 35, f"F{f:03}", 21, TEAL, "Bold")
        caption(
            draw,
            x + 14,
            y + 76,
            f"{poses['Bz'][f] * 100:.1f}".replace(".", ","),
            24,
            WHITE,
        )
        caption(draw, x + 14, y + 104, "cm", 18, MUTED)
        caption(draw, x + 110, y + 25, text, 20, WHITE, "Bold")
    caption(
        draw,
        24,
        773,
        "Quote del bacino in cm.   * Solo a terra con stamina sufficiente, fuori parata e invulnerabilità.",
        21,
        MUTED,
    )
    sheet.save(HERE / "proof/contact.jpg", quality=94)


if __name__ == "__main__":
    source, work = map(Path, sys.argv[1:3])
    if "--compose" not in sys.argv:
        frames(source, work, range(169))
    compose(work)
