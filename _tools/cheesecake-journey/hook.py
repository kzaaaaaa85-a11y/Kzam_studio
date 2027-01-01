"""Opening shot (60 frames): the cheesecake bursts into floating layers under a Greek flag. Needs cake.blend."""
import bpy, os, random
from math import pi, sin, cos
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); random.seed(4); R = random.uniform
bpy.ops.wm.open_mainfile(filepath=HERE+'/cake.blend'); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, 60
hb = bpy.data.objects['hookcake']; keep = set([hb]+list(hb.children_recursive))
for q in hb.children_recursive: q.hide_render = False
old = bpy.data.objects['hero']; [bpy.data.objects.remove(q) for q in list(old.children_recursive)+[old]]
for o in list(bpy.data.objects):
    root = o
    while root.parent: root = root.parent
    if o in keep or o.type in ('CAMERA', 'LIGHT') or o.name in ('tgt', 'rig'): continue
    if root.location.x < 36 and root.location.length > .01 or root.name.startswith('fall'): bpy.data.objects.remove(o)
def curves(o): ad = o.animation_data; return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves
def link(name, me, par=None): o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = par; return o
lin = lambda h: tuple(((int(h[i:i+2], 16)/255+.055)/1.055)**2.4 for i in (1, 3, 5))+(1,)
def mat(n, h): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = lin(h); b.inputs['Roughness'].default_value = .6; return m
L = sorted([c for c in hb.children], key=lambda c: c.location.z); print([c.name for c in L]); top = L[-1]
# flag on a stick, waving
V = [(.018*cos(a), .018*sin(a), z) for z in (.4, 1.5) for a in [2*pi*i/8 for i in range(8)]]; me = bpy.data.meshes.new('st'); me.from_pydata(V, [], [(i, (i+1) % 8, (i+1) % 8+8, i+8) for i in range(8)]); me.materials.append(mat('stick', '#C99A5A')); link('stick', me, top)
nx, nz = 27, 18; V = [(.018+.82*i/nx, .05*sin(i/nx*7)*(i/nx), .92+.547*j/nz) for j in range(nz+1) for i in range(nx+1)]; F = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(nz) for i in range(nx)]
me = bpy.data.meshes.new('flag'); me.from_pydata(V, [], F); [me.materials.append(mat(n, h)) for n, h in (('blue_f', '#0D5EAF'), ('white_f', '#FFFFFF'))]
for k, p in enumerate(me.polygons):                                        # nine stripes, cross in the upper hoist corner
    i, j = k % nx, k//nx; p.use_smooth = True; p.material_index = (1 if i in (4, 5) or j in (12, 13) else 0) if i < 10 and j >= 8 else (j//2) % 2
fl = link('flag', me, top); fl.shape_key_add(name='Basis'); w = fl.shape_key_add(name='w')
for d, v in zip(w.data, V): d.co = (v[0], .05*sin(v[0]/.82*7+pi)*(v[0]/.82), v[2])
for f in range(1, 62, 6): w.value = (f//6) % 2; w.keyframe_insert('value', frame=f)
# burst
hb.animation_data_clear()
for f, a in ((1, -.55), (22, -.3), (30, .25), (48, .4), (60, .4)): hb.rotation_euler.z = a; hb.keyframe_insert('rotation_euler', frame=f)
up = [0, .5, 1.5, 1.68, 1.95, 2.5, 2.8]
for i, (c, u) in enumerate(zip(L, up)):
    z0 = c.location.z; r0 = c.rotation_euler.copy(); tx, ty = (R(-.16, .16), R(-.13, .13)) if 0 < i < 6 else (0, .05)
    for f, z, k in ((1, z0, 0), (21, z0, 0), (24, z0*.93, 0), (29, u*1.12, 1), (34, u*.97, .7), (40, u*1.01, .85), (60, u*1.03, .7)):
        c.location.z = z; c.rotation_euler = (r0.x+tx*k, r0.y+ty*k, r0.z+(.25*k if i % 2 else -.25*k)); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
C0 = Vector((41.9, 0, 2.55)); C1 = Vector((41.95, 0, 4.1))
cam, tgt, rig = (bpy.data.objects[n] for n in ('cam', 'tgt', 'rig'))
for q in (cam, tgt, rig): q.animation_data_clear()
rig.location = (42, 0, 0); [setattr(o, 'location', o.location+Vector((0, -.6, 1.5))) for o in rig.children if o.location.y > 0]; cam.data.dof.aperture_fstop = 3
for f, c, d, dx, dz in ((1, C0, 6.6, -.5, .5), (22, C0, 5.9, -.2, .45), (25, C0, 5.7, .06, .5), (30, C1, 10.2, 0, .3), (32, C1, 9.8, .05, .36), (48, C1, 9.5, .15, .3), (60, C1, 9.4, .15, .3)):
    tgt.location = c; cam.location = c+Vector((dx, -d, dz)); tgt.keyframe_insert('location', frame=f); cam.keyframe_insert('location', frame=f)
# the top bun flies into the lens, cut face first
for q in (fl, bpy.data.objects['stick']):
    for f, v in ((1, 0), (24, 0), (29, 1.25), (32, 1), (48, 1), (53, 0)): q.scale = (v,)*3; q.keyframe_insert('scale', frame=f)
from mathutils import Matrix
sc.frame_set(60); end = hb.matrix_world.inverted() @ (cam.matrix_world @ Vector((0, 0, -3.1))); d = (cam.matrix_world.to_quaternion() @ Vector((0, 0, 1))); q_ = hb.matrix_world.to_quaternion().inverted() @ d.to_track_quat('Z', 'Y')
for fc in curves(top):
    for k in [k for k in fc.keyframe_points if k.co.x > 41]: fc.keyframe_points.remove(k)
sc.frame_set(48); top.keyframe_insert('location', frame=47); top.keyframe_insert('rotation_euler', frame=47); top.keyframe_insert('scale', frame=47)
top.location = end; top.rotation_euler = q_.to_euler('XYZ', top.rotation_euler); top.scale = (3.6,)*3
for p in ('location', 'rotation_euler', 'scale'): top.keyframe_insert(p, frame=59)
for fc in curves(top):
    for k in fc.keyframe_points:
        if 46 < k.co.x < 48: k.interpolation = 'QUAD'; k.easing = 'EASE_IN'
# seeds and crumbs
sm = bpy.data.materials['biscuit']; V = [(.05, 0, 0), (-.04, 0, 0), (0, .03, 0), (0, -.03, 0), (0, 0, .018), (0, 0, -.018)]; F = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
me = bpy.data.meshes.new('sd'); me.from_pydata(V, [], F); me.materials.append(sm); me.polygons.foreach_set('use_smooth', [True]*8)
for i in range(90):
    o = link('sd', me); a = R(0, 2*pi); v = R(.05, .16); vz = R(.05, .24); z = R(1.4, 3); s = R(.8, 1.5)
    for f in range(24, 63, 3): t = f-24; o.location = (41.9+(.8+v*t)*cos(a), (.8+v*t)*sin(a), z+vz*t-.004*t*t); o.rotation_euler = (t*.3, t*.2, a); o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
    for f, k in ((1, 0), (24, s)): o.scale = (k,)*3; o.keyframe_insert('scale', frame=f)
    for fc in curves(o):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if fc.data_path == 'scale' else 'LINEAR'
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/hook.blend', compress=True)
