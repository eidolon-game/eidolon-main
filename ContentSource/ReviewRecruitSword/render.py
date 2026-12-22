"""Fixed studio cameras for two independently imported GLBs. Blender 4.3.2."""
from math import sin, pi, radians
from pathlib import Path
import sys
import subprocess
import bpy
from mathutils import Matrix, Vector

GRIP = Vector((0, 0, .012))  # Study datum only. No socket in either file.
SHOTS = {
    # distance, height of target along sword, lens, resolution
    'near': (.74, .024, 68, 1500, 1200),
    'full': (1.84, .399, 53, 980, 1680),
    'game': (3.5, .399, 18, 1920, 1080),
}


def motion(t):
    """Two seconds, in phase on both panels, endpoints meet with zero velocity."""
    wave = sin(2*pi*t) * sin(pi*t)**2
    lean = radians(23 + 9*sin(pi*t)**2)
    turn = radians(-15 + 63*wave)
    return (Matrix.Translation(GRIP) @ Matrix.Rotation(lean, 4, 'Y')
            @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Translation(-GRIP))


def point(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()


def setup(source):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(source))
    sc = bpy.context.scene
    bpy.context.view_layer.update()
    props = [(obj, obj.matrix_world.copy()) for obj in sc.objects]
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.use_denoising = False
    sc.cycles.max_bounces = 3
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = .022
    sc.cycles.adaptive_min_samples = 4
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGB'
    sc.render.resolution_percentage = 100
    sc.render.fps = 24
    sc.view_settings.view_transform = 'AgX'
    sc.view_settings.look = 'AgX - Medium High Contrast'
    sc.view_settings.exposure = 0
    sc.world = bpy.data.worlds.new('Slate fill')
    sc.world.color = (.19, .23, .29)
    bpy.ops.object.camera_add()
    sc.camera = bpy.context.object
    sc.camera.data.sensor_width = 36
    sc.camera.data.sensor_height = 36
    sc.camera.data.clip_start = .01

    # A distant studio flat. Nothing here is exported.
    bpy.ops.mesh.primitive_plane_add(size=16, location=(0, 1.0, .35), rotation=(pi/2, 0, 0))
    mat = bpy.data.materials.new('Graphite')
    mat.use_nodes = True
    nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
    uv = nodes.new('ShaderNodeTexCoord')
    dist = nodes.new('ShaderNodeVectorMath')
    dist.operation = 'DISTANCE'
    dist.inputs[1].default_value = (.46, .66, 0)
    ramp = nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].color = (.066, .098, .138, 1)
    ramp.color_ramp.elements[1].color = (.006, .010, .019, 1)
    ramp.color_ramp.elements[1].position = .77
    ramp.color_ramp.interpolation = 'EASE'
    back = nodes.new('ShaderNodeEmission')
    link(uv.outputs['Window'], dist.inputs[0])
    link(dist.outputs['Value'], ramp.inputs[0])
    link(ramp.outputs[0], back.inputs[0])
    link(back.outputs[0], nodes['Material Output'].inputs[0])
    mat.cycles.emission_sampling = 'NONE'
    bpy.context.object.visible_glossy = False
    bpy.context.object.visible_diffuse = False
    bpy.context.object.data.materials.append(mat)
    for xyz, target, wh, power, rgb in (
        ((-.67, -.65, .56), (0, 0, .07), (.44, 1.23), 32, (1, .84, .65)),
        ((.52, -.65, .16), (.05, 0, .25), (.25, 1.12), 17, (.60, .80, 1)),
        ((-.12, .43, .47), (0, 0, .2), (.33, 1.1), 35, (.56, .80, 1)),
        ((.4, -.16, 1.22), (0, 0, .5), (.75, .19), 26, (1, .92, .74)),
    ):
        bpy.ops.object.light_add(type='AREA', location=xyz)
        lamp = bpy.context.object
        lamp.data.shape = 'RECTANGLE'
        lamp.data.size, lamp.data.size_y = wh
        lamp.data.energy = power
        lamp.data.color = rgb
        point(lamp, target)
    return sc, props


def encode(frames, output):
    """Two equal panels. Only labels and a divider are added."""
    for name in ('near', 'game'):
        label = 'PRESA    /    68 mm' if name == 'near' else '3,50 m    /    RITAGLIO 1 A 1'
        font = 'fontfile=/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
        edit = (
            'hstack,pad=iw:ih+84:0:50:color=0x101923,'
            f"drawtext={font}:text='MASTER    /    PRIMA':fontcolor=0xEAC393:fontsize=19:x=24:y=16,"
            f"drawtext={font}:text='REVISIONE 02    /    DOPO':fontcolor=0x99DBC9:fontsize=19:x=w/2+24:y=16,"
            f"drawtext={font}:text='VALDRIS    ·    SPADA DA RECLUTA     /     {label}':"
            'fontcolor=0xCAD4D8:fontsize=13:x=24:y=h-24,'
            f"drawtext={font}:text='BLENDER    ·    24 FPS':fontcolor=0xCAD4D8:fontsize=13:x=w-tw-24:y=h-24,"
            'drawbox=x=iw/2-1:y=50:w=2:h=ih-84:color=0x101923:t=fill'
        )
        subprocess.run(['ffmpeg', '-v', 'error', '-n', '-framerate', '24', '-i',
                        str(frames / f'{name}_before_%03d.png'), '-framerate', '24', '-i',
                        str(frames / f'{name}_after_%03d.png'), '-filter_complex', edit,
                        '-frames:v', '48', '-c:v', 'libx264', '-crf', '13', '-pix_fmt', 'yuv420p',
                        '-movflags', '+faststart', str(output / f'{name}.mp4')], check=True)


def main():
    args = sys.argv[sys.argv.index('--')+1:]
    if args[0] == 'encode':
        return encode(Path(args[1]), Path(args[2]))
    source, dest, label, mode, *shots = args
    assert mode in ('test', 'still', 'film') and label in ('before', 'after')
    out = Path(dest).resolve()
    out.mkdir(exist_ok=True, parents=True)
    scene, props = setup(Path(source).resolve())
    film = mode == 'film'
    for name in shots or SHOTS:
        distance, z, lens, width, height = SHOTS[name]
        camera = scene.camera
        target = motion(0) @ Vector((0, 0, z))
        camera.data.lens = lens
        camera.location = target + Vector((0, -distance, 0))
        point(camera, target)
        scene.render.resolution_x = width
        scene.render.resolution_y = height
        scene.render.resolution_percentage = 50 if (film and name == 'near') or mode == 'test' else 100
        # The game movie uses an unscaled crop of the 1080p camera.
        scene.render.use_border = film and name == 'game'
        if scene.render.use_border:
            scene.render.use_crop_to_border = True
            scene.render.border_min_x, scene.render.border_max_x = .34375, .65625
            scene.render.border_min_y, scene.render.border_max_y = .25, .75
        scene.cycles.samples = 12 if film or mode == 'test' else 96
        for i in range(48 if film else 1):
            for obj, original in props:
                obj.matrix_world = motion(i / 48) @ original
            suffix = f'_{i:03d}' if film else ''
            scene.render.filepath = str(out / f'{name}_{label}{suffix}.png')
            bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    main()
