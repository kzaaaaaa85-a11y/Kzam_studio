import bpy, math, random, sys, os, warnings
warnings.simplefilter('ignore'); HERE = os.path.dirname(os.path.abspath(__file__))
from math import sin, cos, pi, radians
from mathutils import Vector, Euler, Matrix, noise
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 480
R = random.uniform
bpy.context.preferences.edit.keyframe_new_interpolation_type = 'BEZIER'

# ---------- materials
def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c) + (1,)
def mat(name, col, rough=.5, metal=0, coat=0, bump=0, bscale=40, emit=0, trans=0, sheen=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF'] if 'Principled BSDF' in nt.nodes else None
    b.inputs['Base Color'].default_value = lin(col); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .15
    b.inputs['Transmission Weight'].default_value = trans
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if emit: b.inputs['Emission Color'].default_value = lin(col); b.inputs['Emission Strength'].default_value = emit
    if bump:
        n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bscale; n.inputs['Detail'].default_value = 3
        co = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(co.outputs['Object'], n.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .03
        nt.links.new(n.outputs['Fac'] if 'Fac' in n.outputs else n.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    return m
def beanmat(name, a, crease, rough, coat):
    m = mat(name, a, rough, coat=coat); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'v'      # r = crease, g = per-bean tone
    sp = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(at.outputs['Color'], sp.inputs[0])
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'crease'
    mx.inputs[6].default_value = lin(a); mx.inputs[7].default_value = lin(crease); nt.links.new(sp.outputs[0], mx.inputs[0])
    hs = nt.nodes.new('ShaderNodeHueSaturation'); mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs[3].default_value = .7; mr.inputs[4].default_value = 1.35
    nt.links.new(sp.outputs[1], mr.inputs[0]); nt.links.new(mr.outputs[0], hs.inputs['Value'])
    nt.links.new(mx.outputs[2], hs.inputs['Color']); nt.links.new(hs.outputs[0], b.inputs['Base Color'])
    return m
GREEN = mat('enamel', '#16463C', .32, coat=.6)
CREAM = mat('cream', '#F3E3C8', .4, coat=.3)
COPPER = mat('copper', '#D98452', .24, 1)
DARK = mat('dark', '#1E1A18', .55)
STEEL = mat('steel', '#C9C3BA', .3, 1)
RUBBER = mat('rubber', '#2B2725', .75, bump=.2)
WALL = mat('wall', '#E6C79C', .85, bump=.12, bscale=6)
PANEL = mat('panel', '#C4684A', .8)
FLOOR = mat('floor', '#B4613F', .55, bump=.08, bscale=5)
WOOD = mat('wood', '#9A5B34', .55, bump=.35, bscale=9)
JUTE = mat('jute', '#C49A62', .95, bump=.9, bscale=70, sheen=.4)
KRAFT = mat('kraft', '#C8935A', .8, bump=.25, bscale=25)
LEAF = mat('leaf', '#2F7A3D', .4, coat=.3)
CHERRY = mat('cherry', '#C4161C', .22, coat=.8)
POWDER = mat('powder', '#4A2714', .95, bump=1, bscale=90)
COFFEE = mat('coffee', '#2A1209', .08, coat=1)
CREMA = mat('crema', '#B9773C', .4, bump=.1)
PORC = mat('porcelain', '#F7EFE2', .15, coat=.8)
GLASS = mat('glass', '#FFFFFF', .02, trans=1); GLASS.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value = 1.2
FIRE = mat('fire', '#FF7A22', .5, emit=5)
LAMP = mat('lamp', '#FFD9A0', .5, emit=9)
BG = beanmat('bean_green', '#93A45E', '#5B6A35', .55, .1)
BB = beanmat('bean_brown', '#4B2411', '#1C0A04', .33, .45)
BR = beanmat('bean_roast', '#93A45E', '#5B6A35', .4, .35)
UG = mat('under_green', '#56632F', .9); UB = mat('under_brown', '#1D0C05', .9)

# ---------- mesh helpers
def add(name, verts, faces, m, smooth=True, loc=(0, 0, 0), rot=(0, 0, 0), col=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    if col:
        a = me.color_attributes.new('v', 'FLOAT_COLOR', 'POINT')
        a.data.foreach_set('color', [c for x in col for c in x])
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(me.polygons))
    if m: me.materials.append(m)
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    return o
def bevel(o, w, seg=3):
    b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.harden_normals = False; return o
def box(c, s, m, bv=.06, rot=(0, 0, 0)):
    x, y, z = (k/2 for k in s)
    v = [(a*x, b*y, d*z) for a in (-1, 1) for b in (-1, 1) for d in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    return bevel(add('box', v, f, m, True, c, rot), bv)
def lathe(prof, m, loc=(0, 0, 0), rot=(0, 0, 0), n=56, close=False):
    """Spin (r, z) points about z."""
    v = []; f = []; k = len(prof)
    for i in range(n):
        a = 2*pi*i/n; v += [(r*cos(a), r*sin(a), z) for r, z in prof]
    for i in range(n):
        j = (i+1) % n
        for p in range(k-1 if not close else k):
            q = (p+1) % k; f.append((i*k+p, j*k+p, j*k+q, i*k+q))
    o = add('lathe', v, f, m, True, loc, rot)
    e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = radians(38); return o
def cyl(c, r, h, m, rot=(0, 0, 0), bv=.03, n=48):
    bv = min(bv, r*.45, h*.45); s = bv*.3
    return lathe([(0, -h/2), (r-bv, -h/2), (r-s, -h/2+s), (r, -h/2+bv), (r, h/2-bv), (r-s, h/2-s), (r-bv, h/2), (0, h/2)], m, c, rot, n)
def torus(c, R_, r, m, rot=(0, 0, 0), sy=1):
    o = lathe([(R_+r*cos(2*pi*i/14), r*sin(2*pi*i/14)) for i in range(14)], m, c, rot, 64, True); o.scale.y = sy; return o
def tube(pts, r, m, res=12):
    cu = bpy.data.curves.new('tube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.use_fill_caps = True
    s = cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.resolution_u = res
    for p, q in zip(s.bezier_points, pts): p.co = q; p.handle_left_type = p.handle_right_type = 'AUTO'
    cu.materials.append(m); o = bpy.data.objects.new('tube', cu); sc.collection.objects.link(o); return o
def poly(pts, r, m):
    cu = bpy.data.curves.new('pipe', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 5; cu.use_fill_caps = True
    s = cu.splines.new('POLY'); s.points.add(len(pts)-1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    cu.materials.append(m); o = bpy.data.objects.new('pipe', cu); sc.collection.objects.link(o); return o

# ---------- animation helpers
def curves(id_):
    ad = id_.animation_data; bag = ad.action.layers[0].strips[0].channelbag(ad.action_slot); return bag.fcurves
def key(o, path, frames, interp='BEZIER', easing='AUTO', idx=-1, cyc=False):
    for f, v in frames:
        if idx >= 0: getattr(o, path)[idx] = v
        else: setattr(o, path, v)
        o.keyframe_insert(path, frame=f, index=idx)
    for fc in curves(o.id_data if not isinstance(o, bpy.types.ID) else o):
        if fc.data_path.endswith(path) and (idx < 0 or fc.array_index == idx):
            for k in fc.keyframe_points: k.interpolation = interp; k.easing = easing
            if cyc and not fc.modifiers: fc.modifiers.new('CYCLES')
def spin(o, axis, period, f0=1):
    b = o.rotation_euler[axis]; key(o, 'rotation_euler', [(f0, b), (f0+abs(period), b+2*pi*(1 if period > 0 else -1))], 'LINEAR', idx=axis, cyc=True)

# ---------- beans
def beangeo(nu=26, nv=13):
    V, C, F = [], [], []
    for j in range(nv+1):
        t = pi*j/nv
        for i in range(nu):
            a = 2*pi*i/nu; x = -cos(t); y = sin(t)*cos(a); z = sin(t)*sin(a); cr = 0
            if z > 0:
                g = math.exp(-((y-.07*sin(x*3))/.13)**2)*(1-abs(x)**6); z = z*.42-.2*g*max(0, 1-x*x*.5); cr = g
            else: z *= .62
            V.append(Vector((x, y*.72, z))); C.append(cr)
    for j in range(nv):
        for i in range(nu): k = (i+1) % nu; F.append((j*nu+i, j*nu+k, (j+1)*nu+k, (j+1)*nu+i))
    return V, C, F
BV, BC, BF = beangeo(); SV, SC, SF = beangeo(16, 8)
def clump(name, items, m, lo=False, loc=(0, 0, 0)):
    """items: (pos, euler, size). One mesh holding many beans."""
    bv, bc, bf = (SV, SC, SF) if lo else (BV, BC, BF); V, F, C = [], [], []
    for p, e, s in items:
        M = Matrix.Translation(p) @ Euler(e).to_matrix().to_4x4() @ Matrix.Scale(s, 4); n = len(V); tone = random.random()
        V += [tuple(M @ v) for v in bv]; F += [tuple(n+k for k in f) for f in bf]; C += [(c, tone, 0, 1) for c in bc]
    return add(name, V, F, m, True, loc, col=C)
def rr(flat=.6): return (R(-flat, flat)+(pi if random.random() < .45 else 0), R(-flat, flat), R(0, 2*pi))
one = {}
def bean(m, s, loc):
    k = (m.name, random.randrange(5))
    if k not in one:
        o = clump('bean_'+m.name, [((0, 0, 0), (0, 0, 0), 1)], m); one[k] = o.data; bpy.data.objects.remove(o)
    o = bpy.data.objects.new('b', one[k]); sc.collection.objects.link(o); o.scale = (s,)*3; o.location = loc; o.rotation_euler = rr(3); return o
def mound(cx, cy, z0, rad, h, m, um, s=.13, p=2, rim=0):
    """Beans over a dome; um is the filler below."""
    H = lambda r: h*(1-(min(r, rad)/rad)**p)
    prof = [(rad*i/14, H(rad*i/14)-s*.5) for i in range(15)]; u = lathe(prof[::-1], um, (cx, cy, z0))
    it = []; st = s*1.12; n = int(rad/st)+1
    for i in range(-n, n+1):
        for j in range(-n, n+1):
            x = (i+(j % 2)*.5)*st+R(-.3, .3)*st; y = j*st*.9+R(-.3, .3)*st; r = math.hypot(x, y)
            if r < rad-s*.35: it.append(((x, y, H(r)+R(-.25, .35)*s), rr(.7), s*R(.88, 1.1)))
    c = clump('mound', it, m, s < .12, (cx, cy, z0)); return c, u
def stream(x, y, z0, z1, m, n, per, s=.12, w=.12, dx=0, on=None):
    """Falling beans, looping."""
    for i in range(n):
        ox, oy = R(-w, w), R(-w, w)*.7; o = bean(m, s*R(.9, 1.1), (x+ox, y+oy, z0)); f = 1-per*i/n
        key(o, 'location', [(f, z0), (f+per, z1)], 'QUAD', 'EASE_IN', 2, True)
        if dx: key(o, 'location', [(f, x+ox), (f+per, x+ox+dx)], 'LINEAR', idx=0, cyc=True)
        a = o.rotation_euler.x; key(o, 'rotation_euler', [(f, a), (f+per, a+R(2, 6))], 'LINEAR', idx=0, cyc=True)

# ---------- set
def cove():
    v = []; f = []; prof = [(-9, 0), (2.2, 0)]+[(2.2+1.0*sin(a), 1-1.0*cos(a)) for a in [pi/2*i/10 for i in range(1, 11)]]+[(3.2, 14)]
    for x in (-14, 52): v += [(x, y, z) for y, z in prof]
    k = len(prof)
    for i in range(k-1): f.append((i, i+k, i+k+1, i+1))
    o = add('set', v, f, WALL); o.data.materials.append(FLOOR); o.data.polygons[0].material_index = 1
cove()
for x in [-6+6*i for i in range(10)]:                                    # wall arches
    v = [(-1.9, 0, 1.2), (1.9, 0, 1.2)]+[(1.9*cos(a), 0, 5.2+1.9*sin(a)) for a in [pi*i/28 for i in range(29)]]
    o = add('arch', v, [tuple(range(len(v)))], PANEL, False, (x, 3.17, 0))
    so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .08; so.offset = 0
poly([(-10, 2.75, 7.75), (44, 2.75, 7.75)], .09, COPPER); poly([(-10, 2.75, 7.45), (44, 2.75, 7.45)], .05, CREAM)
for x in [-3+6*i for i in range(8)]:                                       # pendant lamps between stations
    poly([(x, 1.2, 12), (x, 1.2, 6.9)], .02, DARK)
    lathe([(.08, .5), (.14, .42), (.2, .3), (.55, 0), (.52, 0), (.17, .27), (0, .32)], GREEN, (x, 1.2, 6.5)); lathe([(.13*sin(pi*i/12), -.13*cos(pi*i/12)) for i in range(13)], LAMP, (x, 1.2, 6.56))

def belt(x0, x1, z, w=1.1, move=True):
    L = x1-x0; c = (x0+x1)/2; r = .16
    pr = [(x1-r+r*sin(a), z-r+r*cos(a)) for a in [pi*i/10 for i in range(11)]]+[(x0+r-r*sin(a), z-r-r*cos(a)) for a in [pi*i/10 for i in range(11)]]
    k = len(pr); v = [(x, y, q) for y in (-w/2, w/2) for x, q in pr]; f = [(i, (i+1) % k, (i+1) % k+k, i+k) for i in range(k)]+[tuple(range(k))[::-1], tuple(range(k, 2*k))]
    e = add('belt', v, f, RUBBER, True); e.modifiers.new('e', 'EDGE_SPLIT').split_angle = radians(40)
    for s in (-1, 1): box((c, s*(w/2+.07), z-.12), (L+.1, .1, .26), GREEN, .04); poly([(x0, s*(w/2+.07), z+.05), (x1, s*(w/2+.07), z+.05)], .035, COPPER)
    n = max(2, round(L/1.7)+1)
    for i in range(n):
        x = x0+.35+(L-.7)*i/(n-1)
        for s in (-1, 1): cyl((x, s*(w/2-.05), (z-.2)/2), .06, z-.2, COPPER); cyl((x, s*(w/2-.05), .05), .14, .1, DARK)
    for i in range(int(L/.5)): cyl((x0+.25+i*.5, -(w/2+.13), z-.12), .05, .04, COPPER, (pi/2, 0, 0))
def beltbeans(x0, x1, z, m, um, speed, w=.42, hide=.55):
    """Periodic strip of beans that slides one period and repeats."""
    P = .6; base = []
    H = lambda y: .2*(1-(abs(y)/w)**2)
    for i in range(5):
        for j in range(8): y = -w+.11*(j+.5)+R(-.03, .03); base.append((i*.12+R(-.03, .03)+(j % 2)*.06, y, H(y)+.04+R(-.02, .04), rr(.7), .115*R(.9, 1.1)))
    it = [((x+k*P, y, q), e, s) for k in range(int((x1-x0+hide)/P)+1) for x, y, q, e, s in base]
    o = clump('beltbeans', it, m, True, (x0-hide, 0, z)); key(o, 'location', [(1, x0-hide), (1+P/speed*24, x0-hide+P)], 'LINEAR', idx=0, cyc=True)
    v = []; ys = [-w+.02+2*(w-.02)*i/8 for i in range(9)]
    for x in (x0, x1): v += [(x, y, z+H(y)) for y in ys]
    add('under', v, [(i, i+9, i+10, i+1) for i in range(8)], um)
def sack(x, y, s, m=None, um=None, rot=0):
    pr = [(0, 0), (.55, .02), (.72, .15), (.8, .45), (.76, .85), (.66, 1.12), (.6, 1.2), (.7, 1.28), (.76, 1.24), (.77, 1.16), (.71, 1.1)]
    o = lathe(pr, JUTE, (x, y, 0), (0, 0, rot), 48); o.scale = (s,)*3
    for v in o.data.vertices: v.co += Vector((noise.noise(v.co*2.2), noise.noise(v.co*2.2+Vector((9, 0, 0))), 0))*.09
    c, u = mound(x, y, 1.1*s, .62*s, .3*s, m, um, .115)
    return o

# ===== 1. green beans (x=0)
belt(-1.3, 4.6, 2.0)
beltbeans(-.55, 4.7, 2.0, BG, UG, 1.0, hide=.3)
mound(-.35, 0, 2.0, .52, .5, BG, UG, .115, 1.4)
lathe([(1.05, 1.5), (1.08, 1.53), (1.12, 1.5), (1.1, 1.4), (.3, .25), (.28, 0), (.24, 0), (.26, .27), (1.03, 1.42), (1.05, 1.5)], COPPER, (-.35, 0, 4.35))
torus((-.35, 0, 4.36), .3, .05, GREEN); torus((-.35, 0, 5.86), 1.1, .06, GREEN)
mound(-.35, 0, 5.82, .98, .42, BG, UG, .13)
for s in (-1, 1): tube([(-.35+s*1.1, 0, 5.75), (-.35+s*1.15, 1.6, 5.8), (-.35+s*1.15, 3.1, 5.8)], .06, GREEN)
stream(-.35, 0, 4.4, 2.35, BG, 46, 15, .12, .15)
stream(-.35, 0, 8.6, 5.9, BG, 34, 17, .13, .35)
sack(-1.35, -1.25, 1.0, BG, UG); sack(1.25, -1.5, .85, BG, UG, 1)
def plant(x, y, s=1, h=3.4):
    lathe([(0, 0), (.38, 0), (.5, .7), (.56, .72), (.56, .82), (.46, .82), (.44, .7), (0, .68)], CREAM, (x, y, 0))
    tube([(x, y, .6), (x+.05, y, h*.6), (x-.05, y, h)], .045, WOOD)
    for i in range(9):
        z = 1.2+(h-1.2)*i/8; a = i*2.4; L = (1.05-.55*i/8)*s; d = Vector((cos(a), sin(a), .25)); p0 = Vector((x, y, z)); p1 = p0+d*L
        tube([p0, p0+d*L*.5+Vector((0, 0, .08)), p1], .018, WOOD)
        for t in (.45, .75, 1):
            for sd in (-1, 1):
                q = p0+d*L*t; v = []; f = []; ll = R(.42, .58)*s; an = a+sd*R(.7, 1.1)
                for k in range(7):
                    u = k/6; w = .15*s*sin(pi*u**.8)
                    for c in (-1, 0, 1): v.append((u*ll, c*w, .1*u*(1-u)*4*.5-.18*u*u-abs(c)*-.03))
                for k in range(6): f += [(k*3, k*3+3, k*3+4, k*3+1), (k*3+1, k*3+4, k*3+5, k*3+2)]
                add('leaf', v, f, LEAF, True, q, (R(-.3, .3), R(-.3, .2), an))
            for c in range(3 if t < 1 else 1):
                q = p0+d*L*(t-.1)+Vector((R(-.09, .09), R(-.09, .09), R(-.12, .02))); cyl(q, .068, .136, CHERRY, bv=.068, n=16)
plant(1.75, 1.6, 1.1, 4.0)

# ===== 2. roaster (x=6)
X = 6
box((X, .35, .5), (2.9, 1.9, 1.0), GREEN, .1); box((X, .35, 1.08), (3.05, 2.05, .16), COPPER, .05)
box((X, .5, 1.4), (1.8, 1.4, .7), GREEN, .1)
lathe([(1.5, -1.0), (1.62, -.98), (1.66, -.9), (1.66, .9), (1.62, .98), (1.5, 1.0), (0, 1.0)], GREEN, (X, .45, 3.05), (-pi/2, 0, 0), 72)
D = lathe([(1.24, -1.0), (1.24, .75), (0, .8)], STEEL, (X, .45, 3.05), (-pi/2, 0, 0), 64)
lathe([(1.22, -1.0), (1.5, -1.0), (1.52, -1.05), (1.45, -1.12), (1.28, -1.12), (1.22, -1.06), (1.22, -1.0)], COPPER, (X, .45, 3.05), (-pi/2, 0, 0), 72)
for i in range(16): a = 2*pi*i/16; cyl((X+1.585*cos(a), -.57, 3.05+1.585*sin(a)), .045, .06, COPPER, (pi/2, 0, 0))
lathe([(0, .72), (1.2, .7)], FIRE, (X, .45, 3.05), (-pi/2, 0, 0), 48).data.materials[0] = mat('drumback', '#5B4A40', .45, .6)
E_ = bpy.data.objects.new('drum', None); sc.collection.objects.link(E_); E_.location = (X, .1, 3.05)
for i in range(4):
    a = pi/2*i; o = box((1.1*cos(a), 0, 1.1*sin(a)), (.3, 1.0, .06), STEEL, .02, (0, -a, 0)); o.parent = E_
spin(E_, 1, 40)
# beans: resting crescent plus tumbling loop
it = []
for i in range(330):
    a = R(-pi*.93, -pi*.16); r = 1.12-abs(R(0, 1))**1.4*(.62*sin(-a)**2); it.append(((r*cos(a), R(-.45, .35), r*sin(a)), rr(3), .125*R(.9, 1.1)))
c = clump('crescent', it, BR, True, (X, .1, 3.05)); key(c, 'rotation_euler', [(1, -.10), (9, .1), (18, -.10)], idx=1, cyc=True)
for i in range(70):
    o = bean(BR, .125*R(.9, 1.1), (X, R(-.5, .3), 3.05)); per = R(26, 36); f0 = -R(0, per); r = R(.85, 1.12); a1 = R(.15*pi, .42*pi)
    n = 6
    for k in range(n+1):                                                   # carried up the right-hand side
        a = -pi*.5+(a1+pi*.5)*k/n; o.location.x = X+r*cos(a); o.location.z = 3.05+r*sin(a); f = f0+per*.55*k/n
        o.keyframe_insert('location', frame=f, index=0); o.keyframe_insert('location', frame=f, index=2)
    x0, z0 = r*cos(a1), r*sin(a1); xe = -R(.2, .85); ze = -math.sqrt(max(.05, 1.0-xe*xe))
    for k in range(1, 6):                                                  # thrown across, falls
        u = k/5; o.location.x = X+x0+(xe-x0)*u; o.location.z = 3.05+z0+.25*4*u*(1-u)*.8+(ze-z0)*u*u; f = f0+per*(.55+.33*u)
        o.keyframe_insert('location', frame=f, index=0); o.keyframe_insert('location', frame=f, index=2)
    o.location.x = X+r*cos(-pi*.5); o.location.z = 3.05-r
    for ix in (0, 2): o.keyframe_insert('location', frame=f0+per, index=ix)
    for fc in curves(o):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
    o.rotation_euler.x = 0; key(o, 'rotation_euler', [(f0, 0), (f0+per, 2*pi*random.choice((1, 2)))], 'LINEAR', idx=0, cyc=True)
nt = BR.node_tree; mx = nt.nodes['crease']                                  # green turns brown while we watch
for ix, stops in ((6, ((94, '#93A45E'), (110, '#C08A3E'), (126, '#7A4218'), (144, '#4B2411'))), (7, ((94, '#5B6A35'), (110, '#7C5522'), (126, '#3B1C0A'), (144, '#1C0A04')))):
    for f, h in stops: mx.inputs[ix].default_value = lin(h); mx.inputs[ix].keyframe_insert('default_value', frame=f)
lathe([(1.2, -.02), (0, -.02)], GLASS, (X, -.6, 3.05), (-pi/2, 0, 0), 48)
box((X+1.36, -.72, 3.05), (.14, .14, .7), CREAM, .05)
lathe([(.75, 1.1), (.8, 1.12), (.82, 1.05), (.3, .2), (.3, 0), (.24, 0), (.24, .22), (.74, 1.02)], COPPER, (X-.35, .3, 4.6)); mound(X-.35, .3, 5.66, .7, .3, BG, UG, .12)
tube([(X+.95, .6, 4.3), (X+1.0, .7, 5.6), (X+1.05, 1.4, 6.6), (X+1.05, 3.1, 6.8)], .2, COPPER); torus((X+.95, .62, 4.55), .22, .05, GREEN)
cyl((X-.95, -.72, .62), .3, .1, COPPER, (pi/2, 0, 0)); cyl((X-.95, -.78, .62), .25, .04, PORC, (pi/2, 0, 0))
nd = box((X-.95, -.82, .62), (.03, .02, .34), CHERRY, .008); key(nd, 'rotation_euler', [(80, -1.9), (142, 1.3)], idx=1)
for i in range(3): cyl((X+.1+i*.42, -.65, .62), .11, .12, (CHERRY, CREAM, COPPER)[i], (pi/2, 0, 0), .04)
box((X-1.75, 0, 2.25), (.5, 1.35, 1.0), GREEN, .08); torus((X-2.0, 0, 2.3), .5, .05, COPPER, (0, pi/2, 0))

# ===== 3. cooling (x=12)
X = 12
tilt = bpy.data.objects.new('tilt', None); sc.collection.objects.link(tilt); tilt.location = (X, 0, 2.05); tilt.rotation_euler.x = radians(24)
def par(o, p): o.parent = p; return o
par(lathe([(0, -.3), (1.6, -.3), (1.72, -.2), (1.78, .22), (1.84, .26), (1.88, .2), (1.84, -.25), (1.65, -.42), (0, -.42)], COPPER, n=80), tilt)
rot = par(bpy.data.objects.new('rot', None), tilt); sc.collection.objects.link(rot); spin(rot, 2, 130)
it = []; s = .125
for i in range(-15, 16):
    for j in range(-15, 16):
        x = (i+(j % 2)*.5)*.135+R(-.04, .04); y = j*.122+R(-.04, .04); r = math.hypot(x, y)
        if r < 1.68: it.append(((x, y, .02+.05*sin(5*r+3*math.atan2(y, x))+R(-.03, .05)), rr(.6), s*R(.9, 1.1)))
par(clump('bed', it, BB), rot); par(lathe([(1.7, -.05), (0, -.05)], UB), rot)
arm = par(bpy.data.objects.new('arm', None), tilt); sc.collection.objects.link(arm); spin(arm, 2, -84)
for k in range(3):
    a = 2*pi*k/3; par(box((.8*cos(a), .8*sin(a), .36), (1.6, .09, .09), GREEN, .03, (0, 0, a)), arm)
    for q in (.5, .95, 1.4): par(box((q*cos(a), q*sin(a), .2), (.22, .04, .3), STEEL, .015, (0, 0, a+.6)), arm)
par(cyl((0, 0, .4), .2, .3, COPPER), arm); par(cyl((0, 0, .58), .1, .12, GREEN), arm)
cyl((X, .2, .8), .4, 1.6, GREEN); cyl((X, .2, .08), .95, .16, GREEN); torus((X, .2, .2), .9, .05, COPPER)
tube([(X-3.0, 1.2, 6.2), (X-1.6, 1.0, 6.1), (X-.75, .75, 5.6), (X-.6, .7, 4.9)], .3, GREEN); torus((X-.6, .7, 4.88), .3, .06, COPPER)
stream(X-.6, .7, 5.0, 2.35, BB, 44, 17, .125, .16)
for i, a in enumerate((-.9, 0, .9)): cyl((X+a*1.15, -1.55, .5), .3, 1.0, CREAM, bv=.05); cyl((X+a*1.15, -1.55, 1.04), .32, .12, COPPER, bv=.04)

# ===== 4. grinder (x=18)
X = 18
box((X, .3, .35), (2.6, 2.2, .7), GREEN, .12); box((X, .9, 2.0), (1.5, .9, 3.0), GREEN, .15); box((X, .1, 3.4), (1.7, 1.9, .9), GREEN, .2); box((X, .1, 2.98), (1.76, 1.96, .1), COPPER, .03)
lathe([(.5, 0), (.52, .1), (1.15, 1.5), (1.18, 1.75), (1.14, 1.75), (1.11, 1.5), (.48, .1), (.46, 0)], GLASS, (X, .1, 3.9)); torus((X, .1, 3.92), .55, .08, COPPER); torus((X, .1, 5.66), 1.17, .06, COPPER)
it = []
for i in range(520):
    z = R(.12, 1.35)**1.0; rmax = .43+.45*z; a = R(0, 2*pi); it.append(((rmax*cos(a)*R(.9, .97), rmax*sin(a)*R(.9, .97), z), rr(3), .125*R(.9, 1.1)))
g = clump('hop', it, BB, True, (X, .1, 3.9)); key(g, 'rotation_euler', [(1, 0), (480, 7)], 'LINEAR', idx=2)
lathe([(.38, .05), (.86, 1.3), (0, 1.3)], UB, (X, .1, 3.9)); mg, _ = mound(X, .1, 5.2, .95, .28, BB, UB, .125); key(mg, 'rotation_euler', [(1, 0), (480, 7)], 'LINEAR', idx=2)
stream(X, .1, 8.6, 5.5, BB, 26, 18, .13, .3)
lathe([(.3, .5), (.3, .1), (.2, 0), (.16, 0), (.24, .12), (.24, .5)], COPPER, (X, -.5, 2.45)); cyl((X, -.86, 3.45), .34, .1, COPPER, (pi/2, 0, 0)); kn = cyl((X, -.95, 3.45), .24, .14, CREAM, (pi/2, 0, 0)); box((X, -1.03, 3.55), (.05, .04, .16), CHERRY, .01)
def powder(x, y, z0, z1, n, per, w, on=None):
    ms = [add('gr', [(sin(i*2.1)*.5, cos(i*2.1)*.5, (i % 3-1)*.5) for i in range(7)], [(0, 1, 2), (0, 2, 3), (1, 4, 2), (3, 4, 5), (4, 5, 6), (0, 5, 6), (2, 6, 3)], POWDER, False)]
    dat = ms[0].data; bpy.data.objects.remove(ms[0]); out = []
    for i in range(n):
        o = bpy.data.objects.new('g', dat); sc.collection.objects.link(o); q = R(.02, .045); o.scale = (q,)*3; r = w*math.sqrt(random.random()); a = R(0, 6.28); o.location = (x+r*cos(a), y+r*sin(a), z0); o.rotation_euler = rr(3)
        f = 1-per*i/n; key(o, 'location', [(f, z0), (f+per, z1)], 'QUAD', 'EASE_IN', 2, True); out.append(o)
    co = lathe([(w*.75, 0), (w*.6, -.5*(z0-z1)), (w*.5, -(z0-z1))], POWDER, (x, y, z0), n=20); out.append(co); return out
powder(X, -.5, 2.5, 1.0, 170, 11, .17)
bw = lathe([(0, 0), (.6, 0), (.95, .3), (1.0, .55), (1.04, .57), (1.05, .5), (1.0, .27), (.65, -.06), (0, -.06)], PORC, (X, -.5, .78))
def pile(x, y, z, r, h):
    v = [(0, 0, h)]; f = []; n = 56; m_ = 12
    for j in range(1, m_+1):
        q = j/m_
        for i in range(n): a = 2*pi*i/n; hh = h*(1-q)**1.15+.035*noise.noise(Vector((cos(a)*q*5, sin(a)*q*5, 1))); v.append((r*q*cos(a), r*q*sin(a), hh))
    f += [(0, 1+i, 1+(i+1) % n) for i in range(n)]+[(1+(j-1)*n+i, 1+j*n+i, 1+j*n+(i+1) % n, 1+(j-1)*n+(i+1) % n) for j in range(1, m_) for i in range(n)]
    return add('pile', v, f, POWDER, True, (x, y, z))
p = pile(X, -.5, 1.18, .95, .75); key(p, 'scale', [(195, .35), (285, 1.0)], 'LINEAR', idx=2)

# ===== 5/6. filling and sealing (x=24, 26.4)
def bagpt(a, v, o, w=.62, h=1.75):
    c, s = cos(a), sin(a); e = .5; X_ = w*abs(c)**e*(1 if c > 0 else -1); d = .36*(1-.12*v) if o else .36*max(0, 1-v**2.6)+.012
    if o: X_ *= 1-.10*v
    Y_ = d*abs(s)**e*(1 if s > 0 else -1); wr = .022*noise.noise(Vector((X_*3, v*5, 3 if s > 0 else 8)))
    return (X_, Y_+wr*(1 if s > 0 else -1), v*h)
LAB = bpy.data.materials.new('label'); LAB.use_nodes = True
im = LAB.node_tree.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(HERE+'/label.png'); im.image.pack()
LAB.node_tree.links.new(im.outputs[0], LAB.node_tree.nodes['Principled BSDF'].inputs['Base Color']); LAB.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = .45
def bag(loc, s=1):
    n, m_ = 64, 26; pts = lambda o: [bagpt(2*pi*(i+.5)/n, j/m_, o) for j in range(m_+1) for i in range(n)]
    V = pts(True); F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m_) for i in range(n)]+[tuple(range(n))[::-1]]
    b = add('bag', V, F, KRAFT, True, loc); b.scale = (s,)*3
    # label: a grid pushed just off the front face
    G = 18; lx, z0, z1 = .44, .28, 1.22
    def lab(o):
        r = []
        for j in range(G+1):
            for i in range(G+1):
                x = -lx+2*lx*i/G; z = z0+(z1-z0)*j/G; v = z/1.75; w = .62*(1-.10*v if o else 1); c = min(1, abs(x)/w); si = math.sqrt(max(0, 1-c**4)); a = -math.atan2(si, (c*c)*(1 if x > 0 else -1))
                q = bagpt(a, v, o); r.append((x, q[1]-.012, z))
        return r
    l = add('label', lab(True), [(j*(G+1)+i, j*(G+1)+i+1, (j+1)*(G+1)+i+1, (j+1)*(G+1)+i) for j in range(G) for i in range(G)], LAB, True); l.parent = b
    uv = l.data.uv_layers.new()
    for lp in l.data.loops: k = lp.vertex_index; uv.data[lp.index].uv = ((k % (G+1))/G, (k//(G+1))/G)
    ks = []
    for o, fn in ((b, pts), (l, lab)):
        o.shape_key_add(name='Basis'); k = o.shape_key_add(name='sealed')
        for d, q in zip(k.data, fn(False)): d.co = q
        ks.append(k)
    so = b.modifiers.new('s', 'SOLIDIFY'); so.thickness = .018; so.offset = -1
    cl = box((0, 0, 1.6), (1.18, .07, .1), COPPER, .02); cl.parent = b
    return b, ks, cl
def seal(ks, cl, val):
    for k in ks: k.value = val
    cl.scale = (1, 1, 1) if val else (0, 0, 0)
Z = 1.6; belt(19.8, 31.6, Z, 1.2)
for x in (20.15, 31.0): box((x, 0, 2.55), (1.45, 1.75, 2.5), GREEN, .15); box((x, 0, 3.82), (1.55, 1.85, .12), COPPER, .04); cyl((x, -.9, 2.9), .3, .08, COPPER, (pi/2, 0, 0)); cyl((x, -.93, 2.9), .22, .08, CREAM, (pi/2, 0, 0))
steps = [(262, 280), (326, 344), (372, 390)]
for k in range(-2, 4):                                                     # k=0 is the bag we follow
    x0 = 24-2.4+2.4*k*1.0
    b, ks, cl = bag((x0, 0, Z)); fr = [(1, x0)]
    for i, (a, z) in enumerate(steps): fr += [(a, x0+2.4*i), (z, x0+2.4*(i+1))]
    fr = [(f, min(31.0, max(20.15, q))) for f, q in fr]
    key(b, 'location', fr, idx=0)
    lv = pile(0, 0, 0, .3, .2); lv.parent = b; lv.scale = (1.75, .98, 1)
    if k >= 2: seal(ks, cl, 1); lv.location.z = .3; lv.scale = (0, 0, 0); continue
    seal(ks, cl, 0); lv.location.z = 1.2 if k == 1 else .15
    if k in (0, -1):
        s0 = 284 if k == 0 else 348; key(lv, 'location', [(s0, .15), (s0+36, 1.2)], 'LINEAR', idx=2)
    if k in (0, 1):
        s0 = 352 if k == 0 else 288
        for q in ks: key(q, 'value', [(s0, 0), (s0+7, 1)])
        for f, v in ((1, 0), (s0+6, 0), (s0+7, 1)): cl.scale = (v, v, v); cl.keyframe_insert('scale', frame=f)
        key(lv, 'location', [(s0+3, 1.2), (s0+6, .3)], idx=2); key(lv, 'scale', [(s0+4, (1.75, .98, 1)), (s0+6, (0, 0, 0))])
# filler head
X = 24
box((X, 1.45, 2.9), (1.5, .8, 5.8), GREEN, .15); box((X, .55, 5.1), (1.7, 2.1, 1.3), GREEN, .2); box((X, .55, 4.44), (1.76, 2.16, .1), COPPER, .03)
cyl((X, -.52, 5.15), .42, .1, COPPER, (pi/2, 0, 0)); cyl((X, -.57, 5.15), .35, .06, PORC, (pi/2, 0, 0)); nd = box((X, -.62, 5.15), (.035, .02, .46), CHERRY, .01); key(nd, 'rotation_euler', [(284, -1.8), (320, 1.8), (336, -1.8)], idx=1)
lathe([(.42, .75), (.42, .5), (.2, .1), (.2, 0), (.15, 0), (.15, .1), (.36, .5)], COPPER, (X, 0, 3.68))
lathe([(.75, 1.0), (.8, 1.03), (.83, .98), (.4, .1), (.4, 0), (.34, 0), (.34, .1)], COPPER, (X, .5, 5.7)); pile(X, .5, 6.5, .72, .4)
for o in powder(X, 0, 3.72, 2.0, 150, 11, .1):                             # only pours while a bag waits
    s = tuple(o.scale)
    for f, v in ((1, 0), (283, 0), (285, 1), (320, 1), (322, 0), (347, 0), (349, 1), (384, 1), (386, 0)): o.scale = [q*v for q in s]; o.keyframe_insert('scale', frame=f)
# sealer
X = 26.4
for s in (-1, 1): cyl((X+s*.95, .95, 2.6), .09, 5.2, COPPER)
box((X, .95, 5.1), (2.4, .8, .8), GREEN, .15); box((X, .95, .3), (2.3, .7, .6), GREEN, .12)
pr = bpy.data.objects.new('press', None); sc.collection.objects.link(pr); pr.location = (X, 0, 1.15)
for s in (-1, 1):
    j = par(box((0, s*.55, Z+1.6), (1.4, .16, .3), STEEL, .04), pr); par(box((0, s*.62, Z+1.6), (1.46, .1, .16), CHERRY, .03), pr); fr = []
    for a in (288, 352): fr += [(a-3, s*.55), (a+5, s*.12), (a+10, s*.12), (a+17, s*.55)]
    key(j, 'location', fr, idx=1)
par(box((0, .75, Z+2.0), (1.3, .5, .18), GREEN, .05), pr); par(cyl((0, .75, Z+2.5), .12, 1.4, COPPER), pr); par(box((0, -.0, Z+2.0), (.16, 1.5, .12), COPPER, .03), pr)
key(pr, 'location', [(272, 1.15), (285, 0), (299, 0), (312, 1.15), (336, 1.15), (349, 0), (363, 0), (374, 1.15)], idx=2)
bl = cyl((X, .5, 5.1), .16, .12, mat('ledg', '#7CFF9A', .4, emit=0), (pi/2, 0, 0)); e = bl.data.materials[0].node_tree.nodes['Principled BSDF']; e.inputs['Emission Color'].default_value = lin('#7CFF9A')
for f, v in ((1, 0), (358, 0), (360, 8), (376, 8), (384, 0)): e.inputs['Emission Strength'].default_value = v; e.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)

# ===== 7. hero (x=34)
X = 36
cyl((X, .2, .3), 2.5, .6, GREEN, bv=.08, n=96); cyl((X, .2, .64), 2.35, .1, COPPER, bv=.03, n=96); cyl((X-.25, .5, 1.0), 1.25, .7, CREAM, bv=.08, n=80)
b, ks, cl = bag((X-.25, .5, 1.35), 1.75); seal(ks, cl, 1); key(b, 'rotation_euler', [(392, -.5), (440, .12), (480, .2)], idx=2)
cx, cy = X+1.12, -1.0; z = .69
lathe([(0, .02), (.35, .02), (.62, .1), (.64, .14), (.6, .14), (.36, .07), (0, .07)], PORC, (cx, cy, z)); lathe([(0, .08), (.24, .08), (.28, .12), (.42, .4), (.46, .66), (.44, .67), (.41, .63), (.36, .4), (.2, .16), (0, .14)], PORC, (cx, cy, z))
torus((cx+.52, cy, z+.4), .15, .04, PORC, (pi/2, 0, 0)); lathe([(.4, .6), (.3, .602), (0, .603)], COFFEE, (cx, cy, z)); lathe([(.4, .603), (.33, .606), (.27, .604)], CREMA, (cx, cy, z))
ST = bpy.data.materials.new('steam'); ST.use_nodes = True; nt = ST.node_tree; nt.nodes.clear()
o_ = nt.nodes.new('ShaderNodeOutputMaterial'); mxs = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = lin('#FFF1E0'); em.inputs[1].default_value = 1.0
at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'v'; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.2; tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; rp = nt.nodes.new('ShaderNodeMapRange'); rp.inputs[1].default_value = .42; rp.inputs[2].default_value = .72; rp.inputs[4].default_value = .5
L = nt.links.new; L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], nz.inputs['Vector']); L(nz.outputs[0], rp.inputs[0]); L(rp.outputs[0], mu.inputs[0]); L(at.outputs['Fac'], mu.inputs[1]); L(mu.outputs[0], mxs.inputs[0]); L(tr.outputs[0], mxs.inputs[1]); L(em.outputs[0], mxs.inputs[2]); L(mxs.outputs[0], o_.inputs[0])
for f, v in ((392, 0), (480, -2.6)): mp.inputs[1].default_value = (0, 0, v); mp.inputs[1].keyframe_insert('default_value', frame=f)
v = []; f = []; c = []
for j in range(21):
    for i in range(9):
        u = i/8*2-1; q = j/20; v.append((u*(.3+.2*q)+.12*sin(q*5), .05*sin(q*7), q*1.7)); w = (1-u*u)**1.5*min(1, q*6)*(1-q)**1.2; c.append((w, w, w, 1))
for j in range(20):
    for i in range(8): k = j*9+i; f.append((k, k+1, k+10, k+9))
s = add('steam', v, f, ST, True, (cx, cy, z+.66), col=c); s.visible_shadow = False
mound(X-1.45, -1.05, .69, .75, .42, BB, UB, .13, 1.3)
for i in range(26): a = R(0, 2*pi); q = R(1.5, 2.25); bean(BB, .13, (X+q*cos(a), .2+q*sin(a), .76)).rotation_euler = rr(.2)
box((X+1.75, 1.6, 1.0), (1.3, 1.1, 2.0), KRAFT, .05); box((X-2.0, 1.75, .8), (1.3, 1.1, 1.6), KRAFT, .05); box((X-1.95, 1.8, 2.05), (1.0, .9, .9), KRAFT, .05)
for (x, y, z, w) in ((X+1.75, 1.6, 1.0, 1.1), (X-2.0, 1.75, .8, 1.1)): box((x, y-.555, z), (.22, .02, 1.6 if x < X else 2.0), CREAM, .005)
for i in range(30):                                                        # beans drifting down round the bag
    a = R(0, 2*pi); q = R(1.1, 2.4); o = bean(BB, R(.11, .17), (X+q*cos(a), .2+q*sin(a)*.9, 0)); per = R(110, 170); f0 = 392-R(0, per)
    key(o, 'location', [(f0, 8.6), (f0+per, .8)], 'LINEAR', idx=2, cyc=True); a = o.rotation_euler.x; key(o, 'rotation_euler', [(f0, a), (f0+per, a+R(5, 10))], 'LINEAR', idx=0, cyc=True)

# ---------- light
W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bgd = W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground')
bgd.inputs[0].default_value = lin('#FFE3C8'); bgd.inputs[1].default_value = .45
tgt = bpy.data.objects.new('tgt', None); sc.collection.objects.link(tgt)
rig = bpy.data.objects.new('rig', None); sc.collection.objects.link(rig)
def area(loc, size, e, col, look=(0, 0, 2.6)):
    l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = e; l.color = lin(col)[:3]; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.parent = rig; o.location = loc
    o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
area((-4.5, -5, 8.5), 3, 900, '#FFE2BC'); area((5, -5.5, 4), 4, 260, '#FFC7A0'); area((3, 1.8, 9), 2, 420, '#FFF0DC')
fl = bpy.data.lights.new('f', 'POINT'); fl.energy = 130; fl.color = lin('#FF8A3C')[:3]; fl.shadow_soft_size = .3; fo = bpy.data.objects.new('f', fl); sc.collection.objects.link(fo); fo.location = (6, .1, 3.0); fo.visible_camera = fo.visible_transmission = fo.visible_glossy = False

# ---------- camera
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.lens = 42
t = cam.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = .9
P = [  # frame, target, camera offset from target
 (1,   (-.35, 0, 4.5), (.5, -4.2, 1.7)), (30, (-.2, 0, 3.7), (.6, -8.2, 1.7)), (64, (.1, 0, 3.4), (1.0, -9.6, 1.7)),
 (88,  (5.9, 0, 3.7), (-.9, -9.0, 1.0)), (140, (6.0, 0, 3.6), (.5, -7.4, .8)),
 (160, (11.9, 0, 3.4), (-.7, -8.6, 3.3)), (198, (12.0, 0, 3.3), (.7, -8.2, 3.7)),
 (218, (18, 0, 3.8), (-.8, -9.2, 1.6)), (262, (18, -.2, 3.5), (.6, -8.0, 1.6)),
 (284, (24, 0, 3.8), (-.6, -8.8, 2.3)), (324, (24, 0, 3.6), (.2, -7.8, 2.5)),
 (346, (26.4, 0, 3.5), (.2, -8.0, 1.9)), (374, (26.5, 0, 3.4), (.7, -7.6, 1.7)),
 (408, (36, 0, 3.2), (-1.0, -9.8, 1.4)), (480, (36, 0, 3.1), (.7, -9.0, 1.2))]
for f, a, o in P:
    tgt.location = a; tgt.keyframe_insert('location', frame=f); cam.location = Vector(a)+Vector(o); cam.keyframe_insert('location', frame=f); rig.location = (a[0], 0, 0); rig.keyframe_insert('location', frame=f)
for o in (tgt, cam, rig):
    for fc in curves(o):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

# ---------- render
r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1080, 1920; r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = .35
c = sc.cycles; c.samples = 24; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 5; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .15
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/coffee.blend', compress=True)
print('OBJ', len(bpy.data.objects))
