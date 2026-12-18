import bpy, math, sys, mathutils
V=mathutils.Vector
def setup_render(path, res=(900,900)):
    sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'
    sc.display.shading.show_cavity=True; sc.display.shading.cavity_type='BOTH'; sc.display.shading.show_shadows=True
    sc.render.resolution_x,sc.render.resolution_y=res; sc.render.filepath=path
    sc.render.film_transparent=False
    w=bpy.data.worlds.new("w") if not sc.world else sc.world; sc.world=w
def cam(loc, target, lens=50, ortho=None):
    c=bpy.data.cameras.new("c"); 
    if ortho: c.type='ORTHO'; c.ortho_scale=ortho
    c.lens=lens; o=bpy.data.objects.new("cam",c); bpy.context.collection.objects.link(o); o.location=loc
    d=V(target)-V(loc); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o; return o
def shot(path, loc, target, ortho=None, res=(900,900)):
    setup_render(path,res); cam(loc,target,ortho=ortho); bpy.ops.render.render(write_still=True)
