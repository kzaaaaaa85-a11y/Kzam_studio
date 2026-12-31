"""Opening shot (56 frames): a brown bean snaps to green, then green beans flood the lens. Needs coffee.blend."""
import bpy, os, random
from math import pi
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); random.seed(4); R = random.uniform
bpy.ops.wm.open_mainfile(filepath=HERE+'/coffee.blend'); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 56
def curves(o): ad = o.animation_data; return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
for o in list(bpy.data.objects):                                           # only the hero corner is in shot
    if o.type in ('MESH', 'CURVE') and not o.parent and o.location.x and o.location.x < 30: bpy.data.objects.remove(o)
    elif o.type == 'MESH' and o.data.name.startswith('bean_') and o.animation_data: bpy.data.objects.remove(o)
data = [m for m in bpy.data.meshes if m.name.startswith('bean_bean_green')] or [m for m in bpy.data.meshes if m.name.startswith('bean_bean')]
C = Vector((37.12, -1.0, 2.2))
M = bpy.data.materials['bean_roast'].copy(); M.animation_data_clear(); M.node_tree.animation_data_clear(); mx = M.node_tree.nodes['crease']
lin = lambda h: tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (1, 3, 5))+(1,)
for ix, a, b in ((6, '#4B2411', '#93A45E'), (7, '#1C0A04', '#5B6A35')):
    for f, h in ((1, a), (24, a), (28, b)): mx.inputs[ix].default_value = lin(h); mx.inputs[ix].keyframe_insert('default_value', frame=f)
me = data[0].copy(); me.materials.clear(); me.materials.append(M)
o = bpy.data.objects.new('star', me); sc.collection.objects.link(o); o.location = C
s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 2
for f, z, k in ((1, -.75, .50), (21, -.15, .53), (29, 2*pi+.3, .66), (34, 2*pi+.35, .6), (56, 2*pi+.7, .6)):
    o.rotation_euler = (pi/2, .5, z); o.scale = (k,)*3; o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)
G = bpy.data.materials['bean_green']; gm = data[0].copy(); gm.materials.clear(); gm.materials.append(G)
def drop(x, y, k, f0, f1, z0, z1):
    b = bpy.data.objects.new('d', gm); sc.collection.objects.link(b); b.scale = (k,)*3; b.location = (x, y, z0); e = [R(0, 6.28) for _ in range(3)]
    for f, z, t in ((f0, z0, 0), (f1, z1, R(1, 3))): b.location.z = z; b.rotation_euler = (e[0]+t, e[1], e[2]); b.keyframe_insert('location', frame=f); b.keyframe_insert('rotation_euler', frame=f)
    for c in curves(b):
        for p in c.keyframe_points: p.interpolation = 'LINEAR'
for i in range(190):                                                       # rain, thickening
    f = 26+28*(i/190)**.6+R(-1, 1); y = R(-2.7, -.2); drop(C.x+R(-1.1, 1.1), y, R(.1, .17), f, f+R(11, 15), 4.6, -.2)
for l, y in enumerate((-2.75, -2.6, -2.45)):                                # the wall that closes the shot
    for i in range(9):
        for j in range(17):
            zz = C.z+.05+(j-8)*.125+R(-.03, .03); drop(C.x+(i-4)*.13+(j % 2)*.06+R(-.03, .03), y, R(.095, .12), 46+R(0, 1), 56, zz+2.4, zz)
cam, tgt = bpy.data.objects['cam'], bpy.data.objects['tgt']; rig = bpy.data.objects['rig']
for q in (cam, tgt, rig): q.animation_data_clear()
rig.location = (36.3, 0, 0); tgt.location = C+Vector((0, 0, -.12)); cam.data.dof.aperture_fstop = 2.2
for f, d, dx, dz in ((1, 4.4, -.3, .35), (24, 3.9, -.1, .35), (26, 3.45, .05, .42), (28, 3.7, -.04, .32), (30, 3.6, 0, .36), (56, 3.5, .1, .35)):
    cam.location = tgt.location+Vector((dx, -d, dz)); cam.keyframe_insert('location', frame=f)
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/hook.blend', compress=True)
