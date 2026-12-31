"""Candy shop on a cake, 360 orbit. Front of the shop faces -Y."""
import bpy, json, math, random, os, sys
from math import sin, cos, pi, tau
from mathutils import Vector, Matrix
HERE = os.path.dirname(os.path.abspath(__file__))
FPS, N = 30, 330
random.seed(7)
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene

# ---------- materials
def lin(h):
    c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return tuple(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4 for x in c)+(1,)
M = {}
def mat(name, h, rough=.38, emit=0, metal=0, coat=.25):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = lin(h); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat
    b.inputs['Coat Roughness'].default_value = .15
    if emit:
        b.inputs['Emission Color'].default_value = lin(h); b.inputs['Emission Strength'].default_value = emit
    M[name] = m; return m
for n, h in dict(pink='FF6FA5', blush='FFB3CF', hot='F2377F', mint='6FDCC0', teal='1FB5A8', butter='FFD45C', orange='FF9A3D',
                 lav='B08CF0', grape='7B4FD6', sky='5CC3F5', red='EE2F45', white='FFF8F0', cream='FFE9C9', lime='A8DB4A').items(): mat(n, h)
mat('choc', '6B3520', .3); mat('wafer', 'E0A050', .6, coat=0); mat('sponge', 'F4C57A', .85, coat=0); mat('wood', 'C98552', .55, coat=0)
mat('steel', 'E8E8F0', .2, metal=1); mat('inner', 'FFD9B8', .7, emit=.35, coat=0); mat('lamp', 'FFE2A8', .5, emit=6)
for i in range(3): mat(f'bulb{i}', 'FFD98A', .4, emit=4)
g = bpy.data.materials.new('glass'); g.use_nodes = True; nt = g.node_tree; nt.nodes.clear()
o = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); tr = nt.nodes.new('ShaderNodeBsdfTransparent')
gl = nt.nodes.new('ShaderNodeBsdfGlossy'); fr = nt.nodes.new('ShaderNodeFresnel'); gl.inputs['Roughness'].default_value = .03
tr.inputs[0].default_value = (.93, .98, 1, 1)
nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0])
M['glass'] = g
CANDY = ['pink', 'mint', 'butter', 'lav', 'sky', 'orange', 'red', 'lime']

# ---------- mesh helpers
def obj(name, data, loc=(0, 0, 0), rot=(0, 0, 0), sc=(1, 1, 1), parent=None):
    ob = bpy.data.objects.new(name, data); S.collection.objects.link(ob)
    ob.location = loc; ob.rotation_euler = rot; ob.scale = (sc,)*3 if isinstance(sc, (int, float)) else sc
    ob.parent = parent; return ob
def mesh(name, v, f, mats, mi=None, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f)
    for m in mats: me.materials.append(M[m])
    if mi: me.polygons.foreach_set('material_index', mi)
    if smooth: me.polygons.foreach_set('use_smooth', [True]*len(f))
    me.update(); return me
def grid(name, rows, mats, matfn=None, close=True, caps=True, smooth=True):
    """rows: list of rings of points"""
    n = len(rows[0]); v = [p for r in rows for p in r]; f = []; mi = []
    for i in range(len(rows)-1):
        for j in range(n if close else n-1):
            k = (j+1) % n; f.append((i*n+j, i*n+k, (i+1)*n+k, (i+1)*n+j)); mi.append(matfn(i, j) if matfn else 0)
    if caps and close:
        f.append(tuple(range(n-1, -1, -1))); mi.append(matfn(0, 0) if matfn else 0)
        b = (len(rows)-1)*n; f.append(tuple(range(b, b+n))); mi.append(matfn(len(rows)-2, 0) if matfn else 0)
    return mesh(name, v, f, mats, mi, smooth)
def lathe(name, prof, mats, n=32, lobes=0, amp=0, twist=0, matfn=None, smooth=True):
    rows = []
    for r, z in prof:
        rows.append([((R := r*(1+amp*cos(lobes*tau*j/n)))*cos(a := tau*j/n+twist*z), R*sin(a), z) for j in range(n)])
    return grid(name, rows, mats, matfn, smooth=smooth)
def rbox(name, x, y, z, m, bev=.05, seg=3):
    v = [(a*x/2, b*y/2, c*z/2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    me = mesh(name, v, f, [m]); me['bev'] = bev; return me
def box(name, x, y, z, m, loc, rot=(0, 0, 0), bev=.05, parent=None):
    ob = obj(name, rbox(name, x, y, z, m), loc, rot, parent=parent)
    if bev:
        b = ob.modifiers.new('bev', 'BEVEL'); b.width = bev; b.segments = 3; b.limit_method = 'NONE'
        ob.modifiers.new('wn', 'WEIGHTED_NORMAL')
    return ob
def tube(name, pts, r, mats, n=16, stripes=0, twist=0.):
    pts = [Vector(p) for p in pts]; rows = []; L = 0; ref = None
    for i, p in enumerate(pts):
        t = (pts[min(i+1, len(pts)-1)]-pts[max(i-1, 0)]).normalized()
        if ref is None: ref = t.orthogonal().normalized()
        ref = (ref-t*ref.dot(t)).normalized(); b = t.cross(ref)
        if i: L += (p-pts[i-1]).length
        rows.append([tuple(p+(ref*cos(a := tau*j/n+twist*L)+b*sin(a))*r) for j in range(n)])
    return grid(name, rows, mats, (lambda i, j: (j*stripes*2//n) % 2) if stripes else None)
def ball_prof(r, k=10): return [(max(r*sin(pi*i/k), 1e-4), -r*cos(pi*i/k)) for i in range(k+1)]
SPH = {}
def sphere(m, loc, r, sc=(1, 1, 1), parent=None, name='ball'):
    if m not in SPH: SPH[m] = lathe('sph_'+m, ball_prof(1, 14), [m], 24)
    return obj(name, SPH[m], loc, sc=tuple(r*s for s in sc), parent=parent)
def curtain(name, outline, top, base, amp, drips, m, dome=.0, seed=1, n=None):
    """icing slab whose rim drips down. outline(a, inset)->(x,y)"""
    rnd = random.Random(seed); A = [rnd.uniform(.25, 1) for _ in range(drips)]; n = n or drips*14
    rows = []
    def zb(j):
        u = j/n*drips; k = int(u) % drips; return base+amp*A[k]*sin(pi*(u % 1))**1.6
    prof = [(1.0, 0, 0), (.5, .0, 0), (.22, 0, 0), (.1, .03, 0), (.03, .1, 0), (0, .2, 0), (0, .5, 1), (0, .8, 1), (.02, .93, 1), (.08, 1, 1), (.2, .98, 1)]
    for ins, d, mode in prof:
        row = []
        for j in range(n):
            x, y = outline(tau*j/n, ins); z = top-d if not mode else top-.2-(zb(j)-.2)*((d-.2)/.8 if d > .2 else 0)
            row.append((x, y, z+(dome if ins >= .5 else 0)))
        rows.append(row)
    rows.reverse()
    return obj(name, grid(name, rows, [m]))
def circ(R): return lambda a, i: ((R-i if i < .5 else R*(1-i))*cos(a), (R-i if i < .5 else R*(1-i))*sin(a))
def rrect(cx, cy, hx, hy, p=.16):
    def f(a, i):
        k = 1-i if i >= .5 else 1; q = i if i < .5 else 0
        c, s = cos(a), sin(a); return (cx+(hx-q)*k*math.copysign(abs(c)**p, c), cy+(hy-q)*k*math.copysign(abs(s)**p, s))
    return f

# ---------- cake island
R = 7.3
obj('CAKE_layer1', lathe('l1', [(R-.35, -2.9), (R-.25, -2.85), (R-.22, -2.0), (R-.25, -1.95)], ['sponge'], 96))
obj('CAKE_cream', lathe('l2', [(R-.25, -2.0), (R-.1, -1.93), (R-.1, -1.7), (R-.25, -1.62)], ['blush'], 96))
obj('CAKE_layer2', lathe('l3', [(R-.25, -1.66), (R-.22, -1.6), (R-.22, -.3), (R-.3, -.2)], ['sponge'], 96))
curtain('CAKE_icing', circ(R), 0, .42, .85, 34, 'white', seed=3)
obj('CAKE_plate', lathe('pl', [(4.5, -3.35), (R+.7, -3.12), (R+1.0, -2.98), (R+1.0, -2.92), (R+.6, -2.95), (4, -2.93)], ['lav'], 96))
sw = lathe('dollop', [(.001+.34*(1-t)**.8*(1 if t else .8), .52*t) for t in [i/12 for i in range(13)]], ['pink'], 48, 6, .13, 5)
sw2 = sw.copy(); sw2.materials[0] = M['mint']
K = 36
for i in range(K):
    a = tau*i/K
    if abs(((a+pi/2+pi) % tau)-pi) < .26: continue          # leave the entrance open
    obj('CAKE_dollop', sw if i % 2 else sw2, ((R-.42)*cos(a), (R-.42)*sin(a), 0), (0, 0, a))
    if i % 2: sphere('red', ((R-.42)*cos(a), (R-.42)*sin(a), .53), .1)
# lawn + patio
obj('ENV_lawn', lathe('lawn', [(R-.95, 0), (R-.9, .03), (R-.95, .06), (.01, .06)], ['mint'], 96))
T = .62; v = []; f = []; mi = []
for i in range(-9, 9):
    for j in range(-12, 0):
        x0, y0 = i*T, j*T-.4; cx, cy = x0+T/2, y0+T/2
        if math.hypot(cx, cy) > R-1.15: continue
        b = len(v); e = .015
        v += [(x0+e, y0+e, .1), (x0+T-e, y0+e, .1), (x0+T-e, y0+T-e, .1), (x0+e, y0+T-e, .1)]; v += [(p[0], p[1], .02) for p in v[-4:]]
        f += [(b, b+1, b+2, b+3)]+[(b+k, b+4+k, b+4+(k+1) % 4, b+(k+1) % 4) for k in range(4)]; mi += [(i+j) % 2]*5
obj('ENV_patio', mesh('patio', v, f, ['blush', 'white'], mi, False))
spr = lathe('sprk', [(.001, -.13), (.03, -.12), (.04, -.09), (.04, .09), (.03, .12), (.001, .13)], ['pink'], 10)
SPK = []
for c in CANDY: q = spr.copy(); q.materials[0] = M[c]; SPK.append(q)
for _ in range(330):                                        # sprinkles: rim and cake wall
    a = random.random()*tau
    if random.random() < .45: z = random.uniform(-1.45, -1.2) if random.random() < .3 else random.uniform(-2.75, -2.15); r = R-.2; ro = (random.random()*3, pi/2, 0); obj('sprinkle', random.choice(SPK), (r*cos(a), r*sin(a), z), (random.random()*3, 0, a))
    else: r = R-random.uniform(.12, .85); obj('sprinkle', random.choice(SPK), (r*cos(a), r*sin(a), .03), (pi/2, 0, random.random()*3))

# ---------- shop
W, D, H = 6.2, 4.4, 3.5; CY = 1.9; Y0 = CY-D/2; Y1 = CY+D/2; Z0 = .1
def cutter(x, y, z, sx, sy, sz):
    me = rbox('cut', sx, sy, sz, 'inner'); return obj('cut', me, (x, y, z))
shell = obj('SHOP_walls', rbox('walls', W, D, H, 'pink'), (0, CY, Z0+H/2))
shell.data.materials.append(M['inner'])
WIN = dict(z=1.95, h=1.7)
cuts = [cutter(0, CY, Z0+H/2, W-.36, D-.36, H-.3)]
cuts += [cutter(s*1.95, Y0, WIN['z'], 1.75, 1, WIN['h']) for s in (-1, 1)] + [cutter(0, Y0, Z0+1.22, 1.2, 1, 2.45)]
cuts += [cutter(s*W/2, CY, WIN['z'], 1, 2.5, WIN['h']) for s in (-1, 1)]
for c in cuts:
    md = shell.modifiers.new('b', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = c; md.solver = 'EXACT'
dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(shell.evaluated_get(dg)); shell.modifiers.clear(); shell.data = me
for c in cuts: bpy.data.objects.remove(c)
me.materials.clear(); me.materials.append(M['pink']); me.materials.append(M['inner'])
for p in me.polygons:
    c = p.center; inside = abs(c.x) < W/2-.17 and abs(c.y) < D/2-.17 and abs(c.z) < H/2-.1
    p.material_index = int(inside); p.use_smooth = False
# wainscot stripes + plinth + pilasters
box('SHOP_plinth', W+.24, D+.24, .3, 'grape', (0, CY, Z0+.1), bev=.06)
def slats(n, L, place):
    for i in range(n):
        u = -L/2+(i+.5)*L/n; place(u, L/n*.94, ['white', 'mint'][i % 2])
def fr_(u, w, m):
    if abs(u) > .75: box('SHOP_slat', w, .1, .72, m, (u, Y0-.03, .72), bev=.03)
slats(20, W, fr_)
slats(20, W, lambda u, w, m: box('SHOP_slat', w, .1, .72, m, (u, Y1+.03, .72), bev=.03))
for s in (-1, 1): slats(14, D, lambda u, w, m: box('SHOP_slat', .1, w, .72, m, (s*(W/2+.03), CY+u, .72), bev=.03))
def frame(cx, cy, cz, w, h, ax, m='white', bars=1):
    t = .13; R_ = 0 if ax == 'y' else pi/2
    e = obj('SHOP_window', None, (cx, cy, cz), (0, 0, R_))
    for s in (-1, 1):
        box('f', w+t*2, .28, t, m, (0, 0, s*(h/2+t/2-.02)), bev=.035, parent=e); box('f', t, .28, h+t, m, (s*(w/2+t/2-.02), 0, 0), bev=.035, parent=e)
    for i in range(bars): box('f', .06, .1, h, m, (-w/2+w*(i+1)/(bars+1), 0, 0), bev=.015, parent=e)
    box('f', w, .1, .06, m, (0, 0, h*.22), bev=.015, parent=e)
    obj('glass', mesh('gl', [(-w/2, 0, -h/2), (w/2, 0, -h/2), (w/2, 0, h/2), (-w/2, 0, h/2)], [(0, 1, 2, 3)], ['glass'], None, False), parent=e)
    box('sill', w+.45, .42, .1, 'butter', (0, -.08 if ax == 'y' else 0, -h/2-.16), bev=.04, parent=e)
for s in (-1, 1):
    frame(s*1.95, Y0-.02, WIN['z'], 1.75, WIN['h'], 'y'); frame(s*(W/2+.0), CY, WIN['z'], 2.5, WIN['h'], 'x', bars=2)
# door (ajar feel: heart window)
box('DOOR', 1.14, .12, 2.38, 'teal', (0, Y0+.03, Z0+1.2), bev=.05)
for s in (-1, 1): box('DOOR_jamb', .16, .32, 2.6, 'white', (s*.66, Y0-.02, Z0+1.3), bev=.04)
box('DOOR_head', 1.5, .34, .18, 'white', (0, Y0-.02, Z0+2.55), bev=.05)
obj('DOOR_glass', lathe('dg', [(.36, 0), (.36, .06), (.001, .06)], ['cream'], 40), (0, Y0-.02, 1.75), (pi/2, 0, 0))
tor = lambda n, R_, r, m, a=40, b=14, **k: grid(n, [[((R_+r*cos(tau*i/b))*cos(tau*j/a), (R_+r*cos(tau*i/b))*sin(tau*j/a), r*sin(tau*i/b)) for j in range(a)] for i in range(b+1)], [m] if isinstance(m, str) else m, k.get('fn'), caps=False)
obj('DOOR_ring', tor('dr', .37, .05, 'butter'), (0, Y0-.07, 1.75), (pi/2, 0, 0))
sphere('butter', (.43, Y0-.1, 1.15), .07)
box('DOOR_mat', 1.3, .6, .05, 'hot', (0, Y0-.55, .13), bev=.02)
# interior: counter, shelves, jars
box('INT_floor', W-.4, D-.4, .06, 'cream', (0, CY, .16), bev=0)
box('INT_counter', 3.8, .7, .95, 'mint', (0, CY+.5, .66), bev=.06); box('INT_top', 4.0, .85, .09, 'white', (0, CY+.5, 1.17), bev=.03)
jar = lathe('jar', [(.13, 0), (.17, .03), (.17, .3), (.12, .36)], ['glass'], 20)
lid = lathe('lid', [(.13, .36), (.14, .37), (.14, .43), (.03, .45), (.03, .5), (.001, .51)], ['hot'], 20)
def jarat(x, y, z, k=1.):
    c = random.choice(CANDY); obj('jar', lathe('fill', [(.145, .02), (.15, .05), (.15, .24), (.1, .3), (.001, .32)], [c], 16, 5, .06), (x, y, z), sc=k); obj('lid', lid, (x, y, z-.03*k), sc=k)
for z in (1.35, 2.05, 2.75):
    box('INT_shelf', W-.6, .4, .06, 'white', (0, Y1-.42, z), bev=.015)
    for i in range(13): jarat(-2.6+i*.433, Y1-.42, z+.03, random.uniform(.95, 1.2))
for s in (-1, 1):
    box('INT_display', 1.7, .42, .07, 'white', (s*1.95, Y0+.42, 1.12), bev=.02)
    for i in range(4): jarat(s*1.95-.6+i*.4, Y0+.42, 1.16, 1.15)
    for z in (1.12,):
        box('INT_side', .4, 2.4, .07, 'white', (s*(W/2-.45), CY, z), bev=.02)
        for i in range(6): jarat(s*(W/2-.45), CY-1+i*.4, z+.04, 1.2)
for x in (-1.7, 0, 1.7): sphere('lamp', (x, CY-.6, 2.75), .17); obj('cord', tube('cd', [(0, 0, 0), (0, 0, .6)], .015, ['choc'], 6), (x, CY-.6, 2.85))
# awnings
def awning(name, w, d, h, n, loc, rz, cols=('hot', 'white')):
    v = []; f = []; mi = []; seg = 10
    for i in range(n):
        x0, x1 = -w/2+w*i/n, -w/2+w*(i+1)/n; b = len(v)
        for k in range(seg+1):
            a = pi/2*k/seg; v += [(x0, -d*sin(a), -h*(1-cos(a))), (x1, -d*sin(a), -h*(1-cos(a)))]
        for k in range(seg): f.append((b+2*k, b+2*k+1, b+2*k+3, b+2*k+2)); mi.append(i % 2)
        c = len(v); xm = (x0+x1)/2; r = (x1-x0)/2
        v += [(x0, -d, -h), (x1, -d, -h)]; arc = [(xm+r*cos(-pi*q/12), -d, -h-.12+r*1.0*sin(-pi*q/12)) for q in range(13)]; v += arc
        f.append((c, c+1)+tuple(range(c+2, c+15))); mi.append(i % 2)
    ob = obj(name, mesh(name, v, f, cols, mi), loc, (0, 0, rz)); q = ob.modifiers.new('s', 'SOLIDIFY'); q.thickness = .05; q.offset = 0; return ob
awning('SHOP_awning_front', W+.5, 1.25, .75, 15, (0, Y0, 3.72), 0)
awning('SHOP_awning_L', 3.1, .8, .55, 9, (-W/2, CY, 3.55), -pi/2, ('lav', 'white')); awning('SHOP_awning_R', 3.1, .8, .55, 9, (W/2, CY, 3.55), pi/2, ('sky', 'white'))
# roof
box('ROOF_slab', W+.5, D+.5, .35, 'white', (0, CY, Z0+H+.2), bev=.1)
curtain('ROOF_icing', rrect(0, CY, W/2+.36, D/2+.36), Z0+H+.62, .25, .42, 40, 'butter', seed=5, n=800)
# candy cane corner columns
for sx in (-1, 1):
    for y in (Y0-.05, Y1+.05): obj('SHOP_cane', tube('col', [(0, 0, .02*i*(H/ .02)/60) for i in range(61)], .16, ['white', 'red'], 24, 3, 2.6), (sx*(W/2+.05), y, Z0))
# roof hero cupcake
ZR = Z0+H+.6; HX, HY = 0, CY+.35
hero = obj('HERO_cupcake', None, (HX, HY, ZR))
obj('HERO_wrap', lathe('wr', [(1.05, 0), (1.1, .02), (1.5, 1.25), (1.42, 1.27)], ['sky', 'white'], 96, 24, .035, matfn=lambda i, j: (j//4) % 2), parent=hero)
fp = []
for i in range(61):
    t = i/60; r = 1.7*(1-t)**.8; fp.append((max(r, .02), 1.2+2.35*t))
obj('HERO_frost', lathe('fr', [(1.3, 1.15)]+fp, ['pink'], 160, 8, .12, 2.1), parent=hero)
for i in range(60):
    t = random.uniform(.05, .8); r = 1.7*(1-t)**.8*1.05; a = random.random()*tau
    obj('sprinkle', random.choice(SPK), (r*cos(a), r*sin(a), 1.2+2.35*t), (random.random()*3, .5, a), 1.25, hero)
sphere('red', (0, 0, 3.72), .36, parent=hero, name='HERO_cherry')
obj('HERO_stem', tube('stem', [(0, 0, 4.0), (.03, 0, 4.2), (.12, 0, 4.38), (.25, 0, 4.5)], .035, ['lime'], 8), parent=hero)
# lollipops
def lolly(R_, cols, th=.16):
    n = 48; pr = [(max(R_*k/14, 1e-3), th*math.sqrt(max(0, 1-(k/14)**3.2))+.02) for k in range(15)]
    prof = [(r, -z) for r, z in pr]+[(r, z) for r, z in reversed(pr)]
    rows = [[(r*cos(a := tau*j/n+3.2*r/R_), r*sin(a), z) for j in range(n)] for r, z in prof]
    return grid('lolly', rows, cols, lambda i, j: (j*2*len(cols)//n) % len(cols) if len(cols) > 2 else (j*8//n) % 2)
SPIN = []
def lollipop(loc, R_, h, cols, rz=0, lean=0, spin=True, dirn=1):
    e = obj('LOLLIPOP', None, loc, (0, lean, rz)); obj('stick', tube('st', [(0, 0, 0), (0, 0, h)], .06*R_/.6+.02, ['white'], 12), parent=e)
    d = obj('LOLLIPOP_disc', lolly(R_, cols), (0, 0, h+R_*.85), (pi/2, 0, 0), parent=e)
    if spin: SPIN.append((d, dirn))
    return e
lollipop((-2.35, CY-.3, ZR-.1), .82, 1.15, ['hot', 'white'], lean=-.12); lollipop((2.35, CY-.3, ZR-.1), .82, 1.15, ['teal', 'butter'], lean=.12, dirn=-1)
lollipop((-2.3, CY+1.5, ZR-.1), .5, .7, ['lav', 'white'], lean=-.1); lollipop((2.3, CY+1.5, ZR-.1), .5, .7, ['orange', 'white'], lean=.1)
# signs
TX = json.load(open(os.path.join(HERE, 'text.json')))
def sign_text(k, width, loc, rz, m, depth=.09):
    cu = bpy.data.curves.new('txt', 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth; cu.bevel_depth = .008; cu.bevel_resolution = 1
    C = [r for g in TX[k]['p'] for r in g]; P = [p for c in C for p in c]; x0 = min(p[0] for p in P); x1 = max(p[0] for p in P); y0 = min(p[1] for p in P); y1 = max(p[1] for p in P); s = width/(x1-x0)
    for c in C:
        sp = cu.splines.new('POLY'); sp.points.add(len(c)-1); sp.use_cyclic_u = True
        for q, p in zip(sp.points, c): q.co = ((p[0]-(x0+x1)/2)*s, (p[1]-(y0+y1)/2)*s, 0, 1)
    cu.materials.append(M[m]); return obj('SIGN_text', cu, loc, (pi/2, 0, rz))
def sign(k, w, h, tw, loc, rz, back, txt, rim):
    e = obj('SIGN', None, loc, (0, 0, rz))
    box('SIGN_rim', w+.3, .2, h+.3, rim, (0, 0, 0), bev=.09, parent=e); box('SIGN_board', w, .2, h, back, (0, -.06, 0), bev=.06, parent=e)
    t = sign_text(k, tw, (0, -.2, 0), 0, txt); t.parent = e
    per = 2*(w+h)+.6; nb = int(per/.27); nb -= nb % 3; X, Z = w/2+.075, h/2+.075
    for i in range(nb):
        u = i/nb*4*(X+Z)
        if u < 2*X: p = (-X+u, Z)
        elif u < 2*X+2*Z: p = (X, Z-(u-2*X))
        elif u < 4*X+2*Z: p = (X-(u-2*X-2*Z), -Z)
        else: p = (-X, -Z+(u-4*X-2*Z))
        sphere(f'bulb{i%3}', (p[0], -.12, p[1]), .06, parent=e)
sign('full', 4.7, 1.25, 4.25, (0, Y0-.42, 4.72), 0, 'white', 'hot', 'grape')
for s in (-1, 1): box('SIGN_leg', .14, .14, .8, 'grape', (s*1.7, Y0-.3, 4.1), bev=.03)
sign('short', 2.9, 1.05, 2.3, (0, Y1+.2, 2.75), pi, 'butter', 'hot', 'teal')

# ---------- back side: donuts, candy wall, bench of treats
def donut(loc, rot, R_, m, base='sponge', parent=None):
    e = obj('DONUT', None, loc, rot, parent=parent); obj('dough', tor('dg', R_, R_*.42, base, 40, 16), parent=e)
    rows = []
    for i in range(9):
        t = -.25+i/8*(pi+.5); rows.append([((R_+R_*.45*cos(t))*cos(tau*j/64), (R_+R_*.45*cos(t))*sin(tau*j/64), R_*.45*sin(t)-(.05*R_*(1+sin(tau*j/64*9)) if i in (0, 8) else 0)) for j in range(64)])
    obj('glaze', grid('gz', rows, [m], caps=False), parent=e)
    for _ in range(26):
        a = random.random()*tau; t = random.uniform(.5, pi-.5); q = R_*.46
        obj('sprinkle', random.choice(SPK), ((R_+q*cos(t))*cos(a), (R_+q*cos(t))*sin(a), q*sin(t)), (pi/2, 0, random.random()*3), R_*.75, e)
    return e
donut((-2.15, Y1+.62, .98), (-pi/2+.22, 0, 0), .62, 'hot'); donut((2.2, Y1+.6, .8), (-pi/2+.25, 0, 0), .5, 'choc'); donut((1.1, Y1+.75, .3), (0, 0, 0), .42, 'lav')
def wrapped(loc, r, c1, c2, rot=(0, 0, 0)):
    e = obj('CANDY_wrapped', None, loc, rot)
    obj('core', lathe('core', ball_prof(r, 18), [c1, c2], 48, 0, 0, 1.1/r, lambda i, j: (j*12//48) % 2), rot=(0, pi/2, 0), parent=e)
    for s in (-1, 1): obj('fan', lathe('fan', [(.1*r, 0), (.35*r, .25*r), (.75*r, .75*r), (.7*r, .76*r), (.05*r, .2*r)], [c1], 48, 12, .12), (s*r*.93, 0, 0), (0, s*pi/2, 0), parent=e)
wrapped((-.35, Y1+.85, .52), .42, 'sky', 'white', (0, 0, .3)); wrapped((-5.2, 3.0, .5), .44, 'orange', 'white', (0, 0, 1.1)); wrapped((4.6, 4.0, .45), .38, 'grape', 'butter', (0, 0, -.7))
# ---------- trees, gumdrops, canes
def cotton(loc, k, c):
    obj('TREE_stick', tube('ts', [(0, 0, 0), (0, 0, 1.5)], .09, ['white', 'red'], 16, 2, 4), loc, sc=k)
    for x, y, z, r in [(0, 0, 1.9, .62), (.42, .1, 1.7, .42), (-.4, .15, 1.75, .45), (.1, -.38, 1.72, .43), (-.05, .4, 1.8, .42), (.12, .05, 2.38, .45), (-.15, -.1, 2.7, .28)]:
        sphere(c, (loc[0]+x*k, loc[1]+y*k, loc[2]+z*k), r*k, name='TREE_puff')
cotton((-4.75, 1.4, .05), 1.15, 'blush'); cotton((4.9, 1.1, .05), 1.05, 'sky'); cotton((-3.4, 5.0, .05), 1.0, 'lav'); cotton((3.3, 5.1, .05), 1.15, 'blush'); cotton((5.2, 2.9, .05), .8, 'butter')
gd = lathe('gumdrop', [(.36, 0), (.4, .05), (.37, .25), (.27, .5), (.14, .62), (.001, .65)], ['pink'], 28)
for i, (x, y, k) in enumerate([(-4.3, .1, 1), (-5.5, .5, .8), (-4.0, 3.9, 1), (-5.3, 2.2, .7), (4.1, -.1, .9), (5.6, .2, .8), (4.2, 3.3, 1), (.3, 5.5, 1.1), (-1.6, 5.7, .8), (1.7, 5.4, .8), (5.6, 1.9, .6), (-4.6, 4.2, .7)]):
    q = gd.copy(); q.materials[0] = M[CANDY[(i*3) % 8]]; obj('GUMDROP', q, (x, y, .05), sc=k)
def cane(loc, h, rz, c=('white', 'red'), r=.11, hook=.42):
    p = [(0, 0, h*i/40) for i in range(41)]+[(hook-hook*cos(a := pi*i/16), 0, h+hook*sin(a)) for i in range(1, 17)]+[(2*hook, 0, h-.08*i) for i in range(1, 4)]
    return obj('CANE_lamp', tube('cane', p, r, c, 20, 2, 3.2), loc, (0, 0, rz))
for x, y, rz in [(-5.6, -2.4, 0), (5.6, -2.4, pi)]:
    cane((x, y, .05), 3.0, rz); s = 1 if x < 0 else -1; sphere('lamp', (x+s*.84, y, 2.55), .2); obj('shade', lathe('sh', [(.3, 0), (.26, .12), (.08, .22), (.03, .25)], ['teal'], 24), (x+s*.84, y, 2.62))
for x, y, c in [(-2.4, 5.9, 'hot'), (2.6, 6.0, 'teal'), (-5.9, 1.3, 'orange'), (6.0, 1.0, 'lav')]: lollipop((x, y, .05), .42, .9, [c, 'white'], rz=math.atan2(y, x)+pi/2, spin=False)
# string flags + bulbs from roof to lamps
for s in (-1, 1):
    A = Vector((s*3.2, Y0-.25, 4.0)); B = Vector((s*5.6, -2.4, 3.5)); P = [A.lerp(B, t/24)+Vector((0, 0, -.5*sin(pi*t/24))) for t in range(25)]
    obj('STRING', tube('strg', P, .015, ['white'], 6))
    for k in range(2, 23, 3): sphere(f'bulb{k//3%3}', P[k]-Vector((0, 0, .08)), .075)
C1, C2 = Vector((-4.76, -2.4, 3.4)), Vector((4.76, -2.4, 3.4)); P = [C1.lerp(C2, t/48)+Vector((0, 0, -.55*sin(pi*t/48))) for t in range(49)]

# ---------- patio furniture
def cup(loc, k=1., f='pink', w='sky', parent=None):
    e = obj('TREAT_cupcake', None, loc, sc=k, parent=parent)
    obj('w', lathe('cw', [(.09, 0), (.13, .14), (.12, .15)], [w, 'white'], 32, 8, .04, matfn=lambda i, j: (j//2) % 2), parent=e)
    obj('f', lathe('cf', [(.1, .13)]+[(max(.15*(1-t)**.75*(1+.1*sin(t*tau*2.5)), .004), .14+.21*t) for t in [i/16 for i in range(17)]], [f], 42, 7, .08, 11), parent=e); sphere('red', (0, 0, .36), .035, parent=e)
def sundae(loc, cs, parent=None):
    e = obj('TREAT_sundae', None, loc, parent=parent)
    obj('g', lathe('gg', [(.1, 0), (.1, .02), (.025, .04), (.025, .12), (.1, .18), (.15, .36), (.14, .36), (.08, .19), (.001, .17)], ['sky'], 28), parent=e)
    for (x, y, z), c in zip([(-.06, 0, .4), (.07, .02, .4), (0, -.02, .5)], cs): sphere(c, (x, y, z), .095, parent=e)
    obj('waf', tube('wf', [(0, 0, 0), (0, 0, .3)], .022, ['wafer', 'choc'], 12, 2, 20), (.05, .04, .45), (0, .35, .4), parent=e)
def macaron(loc, c, k=1., parent=None, rot=(0, 0, 0)):
    e = obj('MACARON', None, loc, rot, k, parent)
    obj('a', lathe('ma', [(.001, 0), (.9, 0), (1, .06), (1, .14), (.95, .2)], [c], 40, 20, .012), parent=e); obj('b', lathe('mb', [(.85, .2), (.92, .24), (.92, .3), (.85, .34)], ['white'], 40), parent=e)
    obj('c', lathe('mc', [(.95, .34), (1, .38), (1, .46), (.9, .58), (.6, .68), (.001, .72)], [c], 40, 20, .006), parent=e); return e
def umbrella(loc, c, r=1.45, h=2.75, parent=None):
    obj('pole', tube('po', [(0, 0, 0), (0, 0, h)], .045, ['white'], 12), loc, parent=parent)
    n = 96; rows = []
    for k in range(13):
        t = k/12; row = []
        for j in range(n):
            a = tau*j/n; u = (j % 12)/12; rr = r*t*(1-.05*sin(pi*u)*t); z = h+.55*(1-t**1.7)-.0*t; row.append((rr*cos(a) if k else .001*cos(a), rr*sin(a) if k else .001*sin(a), z))
        rows.append(row)
    rows.append([(p[0]*1.0, p[1]*1.0, p[2]-.07-.17*sin(pi*((j % 12)/12))) for j, p in enumerate(rows[-1])])
    o_ = obj('UMBRELLA', grid('um', rows, [c, 'white'], lambda i, j: (j//12) % 2, caps=False), loc, parent=parent); q = o_.modifiers.new('s', 'SOLIDIFY'); q.thickness = .03
    sphere('butter', (loc[0], loc[1], loc[2]+h+.6), .1, parent=parent)
def chair(loc, a, c, parent):
    """seat faces table: a = direction from table"""
    e = obj('CHAIR', None, loc, (0, 0, a), parent=parent)
    macaron((0, 0, .5), c, .29, e)
    for x, y in [(-.18, -.18), (.18, -.18), (.18, .18), (-.18, .18)]: obj('leg', tube('lg', [(x*1.25, y*1.25, 0), (x, y, .52)], .028, ['white'], 10), parent=e)
    obj('back', tube('bk', [(.24+.14*sin(pi*i/24)**.8, -.27*cos(pi*i/24)*(1+.12*sin(pi*i/12)**2), .55+.68*sin(pi*i/24)**.75) for i in range(25)], .032, ['white'], 10), parent=e)
    heart = [(16*sin(t)**3, 13*cos(t)-5*cos(2*t)-2*cos(3*t)-cos(4*t)) for t in [tau*i/40 for i in range(40)]]
    obj('heart', grid('ht', [[(x*k*.0105, y*k*.0105, z) for x, y in heart] for k, z in [(.8, -.035), (1, -.015), (1, .015), (.8, .035)]], [c]), (.36, 0, .95), (pi/2, 0, pi/2), parent=e)
def table(x, y, c, n, a0, umb=None, items=0):
    e = obj('TABLE', None, (x, y, .1))
    obj('ped', lathe('pd', [(.36, 0), (.36, .04), (.12, .09), (.06, .2), (.06, .68), (.2, .76)], ['white'], 28), parent=e)
    obj('top', lathe('tt', [(.6, .74), (.7, .76), (.72, .8), (.7, .84), (.62, .85), (.001, .85)], [c], 48), parent=e)
    obj('rim', tor('tr', .71, .035, 'white', 48, 10), (0, 0, .8), parent=e)
    for i in range(n): a = a0+tau*i/n; chair((1.08*cos(a), 1.08*sin(a), 0), a, CANDY[(i*2+items) % 8], e)
    z = .855
    if umb: umbrella((0, 0, .1), umb, parent=e)
    cup((.36, -.22, z), 1.15, CANDY[items % 5], 'sky', e); sundae((-.32, -.24, z), [('pink', 'white', 'mint'), ('butter', 'choc', 'pink'), ('lav', 'mint', 'white'), ('choc', 'pink', 'butter')][items % 4], e)
    for i, q in enumerate(['mint', 'pink', 'lav']): macaron((-.18+.0*i, .34, z+.095*i), q, .125, e)
    donut((.3, .28, z+.05), (0, 0, 0), .11, ['hot', 'choc'][items % 2], parent=e)
table(-3.75, -2.75, 'butter', 3, .4, 'hot', 0); table(3.75, -2.75, 'mint', 3, .9, 'teal', 1)
table(-1.75, -4.75, 'sky', 3, 1.0, None, 2); table(1.85, -4.75, 'blush', 3, .2, None, 3)
# gumball machine by the door
e = obj('GUMBALL', None, (1.0, Y0-.55, .1), sc=.95)
obj('base', lathe('gb', [(.3, 0), (.3, .06), (.14, .14), (.12, .6), (.26, .72), (.28, 1.0), (.22, 1.05)], ['red'], 32), parent=e)
obj('globe', lathe('gg', [(r, z+1.36) for r, z in ball_prof(.37, 18)], ['glass'], 32), parent=e); obj('cap', lathe('gc', [(.22, 1.66), (.22, 1.72), (.1, 1.8), (.001, 1.81)], ['red'], 32), parent=e)
for _ in range(110):
    while True:
        p = Vector([random.uniform(-.31, .31) for _ in range(3)])
        if p.length < .31 and p.z < .12: break
    sphere(random.choice(CANDY), (p.x, p.y, p.z+1.36), .055, parent=e)
sphere('butter', (0, -.27, .86), .07, parent=e)
# ice cream cart on the right side
e = obj('CART', None, (-4.9, -.95, .06), (0, 0, -.5), .92)
box('c', 1.5, .8, .8, 'sky', (0, 0, .85), bev=.1, parent=e); box('c', 1.62, .92, .1, 'white', (0, 0, 1.28), bev=.04, parent=e)
for i in range(5): box('c', .13, .84, .5, 'white', (-.56+i*.28, 0, .85), bev=.02, parent=e)
for s in (-1, 1): obj('wheel', tor('wh', .33, .05, 'hot'), (-.35, s*.47, .36), (pi/2, 0, 0), parent=e); [box('c', .6, .03, .04, 'butter', (-.35, s*.47, .36), (0, pi*k/4, 0), bev=0, parent=e) for k in range(4)]
obj('leg', tube('lg', [(.55, 0, 0), (.55, 0, .5)], .05, ['white'], 10), parent=e)
for i, c in enumerate(['pink', 'white', 'mint', 'butter', 'choc']): sphere(c, (-.52+i*.26, 0, 1.38), .15, parent=e)
# balloons
BAL = []
for bx, by, z0, cs in [(5.35, -1.0, .1, ['hot', 'butter', 'lav', 'sky']), (-3.0, -1.15, .1, [])]:
    for i, c in enumerate(cs):
        a = tau*i/len(cs); p = (bx+.4*cos(a), by+.4*sin(a), 3.4+.35*(i % 2)+.1*i)
        h = obj('BALLOON', None, p); obj('b', lathe('bl', [(.001, -.5), (.05, -.5), (.02, -.45), (.12, -.38), (.28, -.18), (.36, .06), (.33, .25), (.2, .38), (.001, .43)], [c], 32), parent=h)
        obj('s', tube('bs', [(0, 0, -.48), ((bx-p[0])*.4, (by-p[1])*.4, -1.5), (bx-p[0], by-p[1], .5-p[2])], .01, ['white'], 6), parent=h); BAL.append((h, i))
    if cs: box('weight', .4, .4, .4, 'hot', (bx, by, .28), bev=.08)

# ---------- light, world
def light(n, t, e, rot=None, col=(1, 1, 1), ang=.1):
    l = bpy.data.lights.new(n, t); l.energy = e; l.color = col; rot = rot or (0, 0, 0)
    if t == 'SUN': l.angle = ang
    return obj(n, l, rot=rot)
light('LGT_key', 'SUN', 3.2, (math.radians(48), 0, math.radians(-38)), (1, .93, .82), .12)
light('LGT_back', 'SUN', 1.5, (math.radians(55), 0, math.radians(150)), (1, .85, .92), .5)
p = light('LGT_shop', 'POINT', 160, col=(1, .82, .6)); p.location = (0, CY-.5, 2.5); p.data.shadow_soft_size = .4
w = bpy.data.worlds.new('W'); S.world = w; w.use_nodes = True; nt = w.node_tree; nt.nodes.clear(); L = nt.links.new
out = nt.nodes.new('ShaderNodeOutputWorld'); mix = nt.nodes.new('ShaderNodeMixShader'); lp = nt.nodes.new('ShaderNodeLightPath')
amb = nt.nodes.new('ShaderNodeBackground'); amb.inputs[0].default_value = (.72, .82, 1, 1); amb.inputs[1].default_value = .75
bg = nt.nodes.new('ShaderNodeBackground'); ramp = nt.nodes.new('ShaderNodeValToRGB'); tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ')
L(tc.outputs['Window'], sx.inputs[0]); L(sx.outputs['Y'], ramp.inputs[0]); L(ramp.outputs[0], bg.inputs[0]); L(lp.outputs['Is Camera Ray'], mix.inputs[0]); L(amb.outputs[0], mix.inputs[1]); L(bg.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0])
e0, e1 = ramp.color_ramp.elements; e0.position = 0; e0.color = lin('FFC9A8'); e1.position = 1; e1.color = lin('6CC5F2'); m_ = ramp.color_ramp.elements.new(.45); m_.color = lin('FFD9E6')

# ---------- camera + animation (loops: frame N+1 == frame 1)
cam = bpy.data.cameras.new('CAM_main'); co = obj('CAM_main', cam); S.camera = co; cam.sensor_fit = 'VERTICAL'; cam.angle = math.radians(41)
co.rotation_mode = 'QUATERNION'; prev = None
for f in range(1, N+2):
    t = (f-1)/N; az = tau*t-.38*sin(tau*t); back = (1-cos(az))/2
    d = 24.6+1.2*back+1.0*sin(az)**2; el = math.radians(13+13*back); tgt = Vector((0, .2*back, 2.55))
    p = tgt+Vector((sin(az)*cos(el), -cos(az)*cos(el), sin(el)))*d; q = (tgt-p).to_track_quat('-Z', 'Y')
    if prev and q.dot(prev) < 0: q.negate()
    prev = q; co.location = p; co.rotation_quaternion = q; co.keyframe_insert('location', frame=f); co.keyframe_insert('rotation_quaternion', frame=f)
    if (f-1) % 5 == 0 or f == N+1:
        for b, i in BAL: b.location.z += 0; b.delta_location = (.05*sin(tau*(2*t)+i), 0, .09*sin(tau*(3*t)+i*1.7)); b.keyframe_insert('delta_location', frame=f)
        for i in range(3):
            s = M[f'bulb{i}'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; s.default_value = 1.2+5*max(0, cos(tau*(13*t-i/3)))**2; s.keyframe_insert('default_value', frame=f)
def spin(ob, idx, turns, base):
    for f, k in ((1, 0), (N+1, 1)): ob.rotation_euler[idx] = base+tau*turns*k; ob.keyframe_insert('rotation_euler', index=idx, frame=f)
    act = ob.animation_data.action
    for fc in act.layers[0].strips[0].channelbags[0].fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for d, s in SPIN: d.rotation_mode = 'XYZ'; d.rotation_euler = (pi/2, 0, 0); spin(d, 1, 0, 0); d.animation_data_clear()
for d, s in SPIN:                                           # spin in the disc plane: swap to ZXZ-like order via parent empty
    h = obj('SPIN_mount', None, d.location, (pi/2, 0, 0), parent=d.parent); d.parent = h; d.location = (0, 0, 0); d.rotation_euler = (0, 0, 0); spin(d, 2, 3*s, 0)
spin(hero, 2, -1, 0)

S.frame_start, S.frame_end = 1, N; S.render.fps = FPS
r = S.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1080, 1920; r.use_persistent_data = True
c = S.cycles; c.samples = 8; c.use_adaptive_sampling = False; c.denoising_prefilter = 'FAST'; c.denoising_quality = 'BALANCED'; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transparent_max_bounces = 8; c.caustics_reflective = c.caustics_refractive = False
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.sample_clamp_indirect = 3
S.view_settings.view_transform = 'Khronos PBR Neutral'; S.view_settings.exposure = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'candy-shop.blend'), compress=True)
print('objects', len(S.objects))
