"""Burger reel: one burger rides the belt and is built layer by layer. Shares helpers and set with ../coffee-journey/scene.py."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))
KIT = open(HERE+'/../coffee-journey/scene.py').read().split('# ===== 1. green beans')[0]
exec(compile(KIT, 'kit', 'exec'))
HERE = os.path.dirname(os.path.abspath(__file__)); random.seed(11)
def recol(m, h, **k):
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = lin(h)
    for n, v in k.items(): b.inputs[n].default_value = v
recol(WALL, '#4FA39B'); recol(PANEL, '#2F7F7C'); recol(FLOOR, '#EAD3AC', Roughness=.35); recol(GREEN, '#B3201A'); recol(COPPER, '#DAD6CF', Roughness=.16); recol(JUTE, '#C49A62')
RED = GREEN; CHROME = COPPER

# ---------- food materials
def ramp(m, stops, axis=2, lo=0, hi=1, nscale=6, namt=.25):
    """Colour by object height plus noise."""
    nt = m.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links.new; N = nt.nodes.new
    tc = N('ShaderNodeTexCoord'); sx = N('ShaderNodeSeparateXYZ'); mr = N('ShaderNodeMapRange'); nz = N('ShaderNodeTexNoise'); ad = N('ShaderNodeMath'); cr = N('ShaderNodeValToRGB')
    L(tc.outputs['Object'], sx.inputs[0]); L(sx.outputs[axis], mr.inputs[0]); mr.inputs[1].default_value = lo; mr.inputs[2].default_value = hi; mr.clamp = False
    nz.inputs['Scale'].default_value = nscale; L(tc.outputs['Object'], nz.inputs['Vector']); ad.operation = 'MULTIPLY_ADD'; L(nz.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = namt; L(mr.outputs[0], ad.inputs[2])
    e = cr.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, h) in zip(e, stops): q.position = p; q.color = lin(h)
    L(ad.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs['Base Color']); return m
def vcol(name, rough, coat=0, bump=0, bs=40, sss=0):
    m = mat(name, '#FFFFFF', rough, coat=coat, bump=bump, bscale=bs); nt = m.node_tree; a = nt.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'v'
    b = nt.nodes['Principled BSDF']; nt.links.new(a.outputs['Color'], b.inputs['Base Color'])
    if sss: b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (.12, .05, .03); b.inputs['Subsurface Scale'].default_value = .5
    return m
BUNT = ramp(mat('bun_top', '#C97A2B', .32, coat=.45, bump=.08, bscale=14), [(.0, '#EBC07A'), (.3, '#D98F3C'), (.75, '#B25F1E'), (1, '#8E4414')], lo=-.02, hi=.62)
BUNB = ramp(mat('bun_bot', '#D9943F', .5, coat=.1, bump=.1, bscale=14), [(0, '#B8692A'), (.45, '#E0A552'), (.85, '#F0D09A')], lo=0, hi=.34)
CRUMB = ramp(mat('crumb', '#F3DDB0', .85, bump=.7, bscale=26), [(.25, '#F6E3BC'), (.6, '#EBC588'), (.85, '#B87434')], axis=2, lo=-.2, hi=1, nscale=5, namt=.55)
SEED = mat('seed', '#F7E8C4', .45, coat=.2)
def pattymat(n): return mat(n, '#4A2010', .42, coat=.5, bump=1, bscale=17)
PAT = pattymat('patty'); PATF = pattymat('patty_done'); CHEESE = mat('cheese', '#FFB21E', .28, coat=.5)
CHEESE.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .25; CHEESE.node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value = .08
VEG = vcol('veg', .35, .4, .15, 30, .15); WET = vcol('wet', .18, .8, .1, 20, .2); KETCH = mat('ketchup', '#C1140C', .12, coat=1); MUST = mat('mustard', '#F2B10E', .2, coat=.8)
FRY = ramp(mat('fry', '#F0B848', .5, bump=.2, bscale=20), [(.2, '#F7D47C'), (.7, '#E2A038')], lo=-.6, hi=.6, nscale=4, namt=.6)
rgb = lambda h: lin(h)
def mixc(a, b, t): return tuple(p+(q-p)*max(0, min(1, t)) for p, q in zip(lin(a), lin(b)))

# ---------- layers (radius about .9, origin at the layer's underside)
def group(name, parts, loc=(0, 0, 0)):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    for p in parts: p.parent = e
    return e
def bun_bottom():
    pr = [(0, 0), (.72, 0), (.84, .04), (.91, .13), (.93, .22), (.9, .3), (.87, .325)]
    return group('bun_b', [lathe(pr, BUNB, n=64), lathe([(.87, .325), (.5, .34), (0, .345)], CRUMB, n=64)])
def bun_top():
    H = .66; pr = [(.86, 0), (.93, .05), (.95, .13)]+[(.95*cos(a)**.72, .13+(H-.13)*sin(a)**.95) for a in [pi/2*i/16 for i in range(1, 17)]]; pr[-1] = (0, H)
    dome = lathe(pr, BUNT, n=72); under = lathe([(0, 0), (.86, 0)], CRUMB, n=48); V, F, k = [], [], 0; sd = random.Random(3); pts = []
    while len(pts) < 95:
        a = sd.uniform(0, 2*pi); t = sd.uniform(.32, 1.0)**.8*pi/2; p = Vector((.95*cos(t)**.72*cos(a), .95*cos(t)**.72*sin(a), .13+(H-.13)*sin(t)**.95))
        if all((p-q).length > .085 for q in pts): pts.append(p)
    for p in pts:
        n = Vector((p.x*.75, p.y*.75, max(.05, p.z-.02)*1.1)).normalized(); q = n.to_track_quat('Z', 'Y').to_matrix().to_4x4(); M_ = Matrix.Translation(p+n*.008) @ q @ Matrix.Rotation(sd.uniform(0, 6.3), 4, 'Z')
        b = len(V)
        for j in range(7):
            th = pi*j/6
            for i in range(10): ph = 2*pi*i/10; x = -cos(th); w = sin(th)*(1-.35*x); V.append(tuple(M_ @ Vector((x*.052, w*cos(ph)*.03, w*sin(ph)*.018))))
        F += [(b+j*10+i, b+j*10+(i+1) % 10, b+(j+1)*10+(i+1) % 10, b+(j+1)*10+i) for j in range(6) for i in range(10)]
    return group('bun_t', [dome, under, add('seeds', V, F, SEED)])
def rough_disc(r, h, m, amp, seed, n=90):
    pr = [(0, 0), (r*.5, 0), (r*.86, .0), (r*.96, h*.2), (r, h*.5), (r*.97, h*.8), (r*.88, h), (r*.6, h*1.03), (r*.3, h*1.03), (0, h*1.03)]
    pp = []                                                               # densify
    for a, b in zip(pr, pr[1:]): pp += [(a[0]+(b[0]-a[0])*t/3, a[1]+(b[1]-a[1])*t/3) for t in range(3)]
    o = lathe(pp+[pr[-1]], m, n=n); o.modifiers.clear()
    for v in o.data.vertices:
        c = v.co; k = min(1, math.hypot(c.x, c.y)/(r*.4)); q = Vector((c.x*4+seed, c.y*4, c.z*4)); d = noise.noise(q)*.6+noise.noise(q*2.7)*.4; e = Vector((c.x, c.y, 0)).normalized() if k else Vector()
        v.co = c+e*d*amp*k+Vector((0, 0, noise.noise(q*1.9+Vector((5, 5, 5)))*amp*.45*(1 if c.z > h*.4 else 0)))
    return o
def patty(m=None): return group('patty', [rough_disc(.92, .25, m or PATF, .085, R(0, 50))])
def cheese(melt=1):
    n = 44; S = .86; co = []; ml = []
    for j in range(n+1):
        for i in range(n+1):
            x, y = -S+2*S*i/n, -S+2*S*j/n; x *= 1-.02*(abs(y)/S)**6; y *= 1-.02*(abs(x)/S)**6; r = math.hypot(x, y); a = math.atan2(y, x); co.append((x, y, 0))
            R0 = .86; o = max(0, r-R0); dr = o*(1.1+.35*sin(a*9)+.25*sin(a*5+1)); rr_ = (min(r, R0)+.075*(1-math.exp(-o*14))) if r > 0 else 0
            ml.append((rr_*cos(a), rr_*sin(a), -dr-.02*max(0, r-.6)))
    F = [(j*(n+1)+i, j*(n+1)+i+1, (j+1)*(n+1)+i+1, (j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    o = add('cheese', co, F, CHEESE); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='melt')
    for d, q in zip(k.data, ml): d.co = q
    k.value = melt; s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .055; s.offset = 1; b = o.modifiers.new('b', 'SUBSURF'); b.levels = b.render_levels = 1
    g = group('cheese', [o]); g.rotation_euler.z = pi/4+.12; return g, k
def lettuce(seed=0, r=1.08):
    n, m_ = 150, 16; V, F, C = [], [], []
    for j in range(m_+1):
        q = j/m_
        for i in range(n):
            a = 2*pi*i/n; fr = q**3.2; z = fr*(.085*sin(a*17+seed+3*sin(a*3))+.05*sin(a*31+seed*2))-.10*q**4; rr_ = r*q*(1+.05*sin(a*5+seed)*q)+.03*fr*cos(a*17+seed)
            V.append((rr_*cos(a), rr_*sin(a), z+.05)); vein = max(0, 1-abs(math.sin(a*6+seed))*5)*(1-q)*.6; c = mixc('#CFE58A', '#3F9A2B', q**1.7-vein); C.append(c)
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(m_) for i in range(n)]
    o = add('lettuce', V, F, VEG, True, col=C); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .018; return o
def disc_slice(r, h, cf, m, n=60, wob=0):
    """Flat slice; cf(q, a) gives the face colour, q in 0..1 from centre to rim."""
    V, C, F = [], [], []; k = 13; rows = [(j/k, h/2) for j in range(k+1)]+[(1.03, 0)]+[(1-j/k, -h/2) for j in range(k+1)]
    for q, z in rows:
        for i in range(n): a = 2*pi*i/n; rr_ = r*q*(1+wob*sin(a*9)); V.append((rr_*cos(a), rr_*sin(a), z+h/2-(.012 if .4 < q < .78 and abs(sin(a*2.5)) > .35 else 0)*(1 if z > 0 else 0))); C.append(cf(min(q, 1), a))
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(len(rows)-1) for i in range(n)]
    return add('slice', V, F, m, True, col=C)
def tom(q, a):
    if q > .93: return lin('#B5120B')
    if .38 < q < .8 and abs(sin(a*2.5)) > .33: return mixc('#E8662A', '#D9431C', abs(sin(a*20)))
    return lin('#DB2F1B')
def tomatoes():
    g = []
    for a in (.3, 1.9, 3.45, 5.0): o = disc_slice(.44, .075, tom, WET); o.location = (.47*cos(a), .47*sin(a), .012*(a % 2)); o.rotation_euler = (R(-.04, .04), R(-.04, .04), a); g.append(o)
    return group('tomatoes', g)
def onion_ring(r, w=.05):
    pr = [(r-w/2, 0), (r+w/2, 0), (r+w/2, .055), (r-w/2, .055)]; n = 48; V, C, F = [], [], []
    for i in range(n):
        a = 2*pi*i/n
        for k, (x, z) in enumerate(pr): V.append((x*cos(a), x*sin(a)*.93, z)); C.append(lin('#8E2A66') if k in (1, 2) else lin('#F3E1EC'))
    F = [(i*4+k, ((i+1) % n)*4+k, ((i+1) % n)*4+(k+1) % 4, i*4+(k+1) % 4) for i in range(n) for k in range(4)]
    return bevel(add('ring', V, F, WET, True, col=C), .012, 2)
def onions():
    g = []
    for (x, y) in ((-.42, -.35), (.45, -.38), (.05, .45), (-.5, .3)):
        for r in (.33, .25, .17): o = onion_ring(r*R(.92, 1.08)); o.location = (x+R(-.02, .02), y+R(-.02, .02), R(0, .012)); o.rotation_euler = (R(-.05, .05), R(-.05, .05), R(0, 6)); g.append(o)
    return group('onions', g)
def pickles():
    g = []; cf = lambda q, a: lin('#2F5A1C') if q > .9 else mixc('#B7C65A', '#8DA63C', abs(sin(a*3))*q)
    for a in (-2.3, -1.45, -.65, .6, 2.2): o = disc_slice(.21, .05, cf, WET, 40, .035); o.location = (.62*cos(a), .62*sin(a), 0); o.rotation_euler = (R(-.09, .09), R(-.09, .09), R(0, 6)); g.append(o)
    return group('pickles', g)
SP = [((.10+.62*t)*cos(t*7*pi), (.10+.62*t)*sin(t*7*pi)) for t in [i/140 for i in range(141)]]
def sauce(m, k=1.0, drips=True):
    o = poly([(x*k, y*k, .04) for x, y in SP], .05, m); g = [o]
    return group('sauce', g), o
Zs = dict(bun_b=0, patty=.335, cheese=.60, lettuce=.65, tomato=.71, onion=.79, pickle=.84, sauce=.855, bun_t=.90)
def full(z0=0, spread=0):
    """Finished burger; returns the parent and its layers in order."""
    c, k = cheese(1); ls = [bun_bottom(), patty(), c, lettuce(1), tomatoes(), onions(), pickles(), sauce(KETCH)[0], bun_top()]
    for l, z in zip(ls, Zs.values()): l.location.z = z
    e = group('burger', ls); return e, ls
if not globals().get('KIT_ONLY'):
    # ---------- props
    def flames(x, y, z, w, h, n):
        out = []
        for i in range(n):
            v, f, c = [], [], []; W_ = R(.16, .3); ph = R(0, 9)
            for j in range(13):
                for k in range(7): u = k/6*2-1; q = j/12; v.append((u*W_*(1-q)**.6*(1+.4*q)+.07*sin(q*6+ph), 0, q*h*1)); e = (1-u*u)*min(1, q*8+.3)*(1-q)**.7; c.append((e,)*3+(1,))
            for j in range(12):
                for k in range(6): a = j*7+k; f.append((a, a+1, a+8, a+7))
            o = add('flame', v, f, FLAME, True, (x-w/2+w*(i+.5)/n+R(-.1, .1), y+R(-.35, .35), z), col=c); o.visible_shadow = False; p = R(6, 11); q0 = R(0, p)
            key(o, 'scale', [(1-q0, R(.55, .8)), (1-q0+p*.5, R(1.0, 1.35)), (1-q0+p, .7)], idx=2, cyc=True); key(o, 'rotation_euler', [(1-q0, -.12), (1-q0+p*.7, .12), (1-q0+p*1.4, -.12)], idx=1, cyc=True); out.append(o)
        return out
    def vapor(name, col, strength, lo, hi, mx, speed, scale):
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        o_ = N('ShaderNodeOutputMaterial'); mxs = N('ShaderNodeMixShader'); tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission'); at = N('ShaderNodeAttribute'); at.attribute_name = 'v'
        nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; rp = N('ShaderNodeMapRange')
        rp.inputs[1].default_value = lo; rp.inputs[2].default_value = hi; rp.inputs[4].default_value = mx; em.inputs[1].default_value = strength
        if isinstance(col, str): em.inputs[0].default_value = lin(col)
        else:
            cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].color = lin(col[0]); e[1].color = lin(col[1]); e[0].position = .1; e[1].position = .75; L(mu.outputs[0], cr.inputs[0]); L(cr.outputs[0], em.inputs[0])
        L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], nz.inputs['Vector']); L(nz.outputs[0], rp.inputs[0]); L(rp.outputs[0], mu.inputs[0]); L(at.outputs['Fac'], mu.inputs[1]); L(mu.outputs[0], mxs.inputs[0]); L(tr.outputs[0], mxs.inputs[1]); L(em.outputs[0], mxs.inputs[2]); L(mxs.outputs[0], o_.inputs[0])
        s = mp.inputs[1]
        for f, v in ((1, 0), (481, -speed)): s.default_value = (0, 0, v); s.keyframe_insert('default_value', frame=f)
        for fc in curves(nt):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        return m
    FLAME = vapor('flame', ('#FF3B00', '#FFC23A'), 5, .25, .6, 1, 60, 2.4); SMOKE = vapor('smoke', '#FFF3E6', .9, .42, .75, .4, 14, 1.9)
    def steam(x, y, z, w=.35, h=1.7, par_=None):
        v, f, c = [], [], []; ph = R(0, 6)
        for j in range(21):
            for i in range(9): u = i/8*2-1; q = j/20; v.append((u*(w+.6*w*q)+.12*sin(q*5+ph), .05*sin(q*7), q*h)); e = (1-u*u)**1.5*min(1, q*6)*(1-q)**1.2; c.append((e, e, e, 1))
        for j in range(20):
            for i in range(8): k = j*9+i; f.append((k, k+1, k+10, k+9))
        o = add('steam', v, f, SMOKE, True, (x, y, z), col=c); o.visible_shadow = False
        if par_: o.parent = par_
        return o
    Z = 1.5; YB = -.3
    # belt (moved toward the camera a little so machines sit behind it)
    n0 = set(bpy.data.objects); belt(-3.2, 32.8, Z, 2.1)
    for o in set(bpy.data.objects)-n0: o.location.y += YB
    B = bpy.data.objects.new('B', None); sc.collection.objects.link(B); ZB = Z+.13
    B.location = (0, YB, ZB); ST = [0, 6, 12, 18, 24, 30]; MV = [(64, 84), (148, 166), (216, 234), (282, 300), (336, 354)]
    fr = [(1, 0)]
    for i, (a, b) in enumerate(MV): fr += [(a, ST[i]), (b, ST[i+1])]
    key(B, 'location', fr, idx=0)
    bd = lathe([(0, 0), (1.12, 0), (1.18, .04), (1.18, .09), (1.13, .12), (0, .12)], WOOD, (0, 0, -.125), n=72); bd.parent = B
    for k in range(-1, 6):                                                # empty boards ahead of and behind ours
        for s in (-3,):
            q = lathe([(0, 0), (1.12, 0), (1.18, .04), (1.18, .09), (1.13, .12), (0, .12)], WOOD, (0, YB, Z+.005), n=72); key(q, 'location', [(f, min(31.6, max(-3, x+s))) for f, x in fr], idx=0) if k == 0 else bpy.data.objects.remove(q)
    def drop(o, f, z, h=5, t=9, hit=.16):
        o.parent = B; s = tuple(o.scale)
        key(o, 'location', [(1, z+20), (f-t, z+h), (f, z)], 'QUAD', 'EASE_IN', 2)
        for fc in curves(o):
            if fc.data_path == 'location': fc.keyframe_points[0].interpolation = 'CONSTANT'
        for q, a, b in ((f, 1, 1), (f+2, 1+hit*.5, 1-hit), (f+5, 1-hit*.15, 1+hit*.35), (f+9, 1, 1)): o.scale = (s[0]*a, s[1]*a, s[2]*b); o.keyframe_insert('scale', frame=q)
    def squash(o, f, a):                                                   # lower layers give a little on each hit
        for q, k in ((f, 0), (f+2, a), (f+6, -a*.3), (f+10, 0)): o.scale = (1+k*.4, 1+k*.4, 1-k); o.keyframe_insert('scale', frame=q)

    # ===== 1. toaster (x=0)
    box((0, 1.75, .75), (3.0, 1.5, 1.5), CREAM, .12); box((0, 1.75, 1.54), (3.1, 1.6, .1), CHROME, .03)
    box((0, 1.7, 2.65), (2.7, 1.35, 1.9), RED, .38); box((0, 1.7, 1.72), (2.76, 1.42, .16), CHROME, .05); box((0, 1.7, 3.6), (2.2, 1.0, .06), CHROME, .02)
    for s in (-1, 1): box((s*.0, 1.7+s*.25, 3.635), (1.98, .26, .02), DARK, .005)
    box((1.4, 1.5, 3.0), (.12, .08, .7), DARK, .02); lv = box((1.5, 1.5, 2.6), (.3, .3, .12), CREAM, .04); key(lv, 'location', [(10, 2.6), (13, 3.2)], idx=2)
    for i in range(3): cyl((-.6+i*.6, 1.0, 2.2), .16, .1, CHROME if i != 1 else CREAM, (pi/2, 0, 0))
    gl = box((0, 1.7, 3.55), (1.9, .7, .05), FIRE, .01); e = FIRE.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in ((1, 7), (12, 7), (22, .3)): e.default_value = v; e.keyframe_insert('default_value', frame=f)
    bb = bun_bottom(); bb.parent = B; Y0 = 1.45-YB; z0 = 3.45-ZB
    for f, p, r_ in ((1, (0, Y0, z0), (pi/2, 0, 0)), (11, (0, Y0, z0), (pi/2, 0, 0)), (19, (0, Y0*.8, z0+1.35), (pi/2-1.4, .1, .5)), (24, (0, Y0*.55, z0+1.5), (pi/2-3.0, .1, .9)), (34, (0, 0, 0), (-2*pi, 0, 1.4))): bb.location = p; bb.rotation_euler = r_; bb.keyframe_insert('location', frame=f); bb.keyframe_insert('rotation_euler', frame=f)
    squash(bb, 34, .2); tt = bun_top(); tt.rotation_euler = (-pi/2, 0, pi)
    tt.rotation_euler = (pi/2, 0, 0); tt.location = (0, 1.95, 3.6)
    key(tt, 'location', [(11, 3.6), (19, 4.75), (30, 3.95), (35, 4.05), (39, 3.95)], idx=2)
    for i in range(26):                                                    # crumbs
        c = bpy.data.objects.new('cr', bpy.data.meshes['ring'] if False else None) if False else cyl((0, 0, 0), R(.015, .035), .03, CRUMB, bv=.01, n=8); a = R(-1.2, 1.2); vx = R(-.06, .06); vz = R(.1, .2); x, y, z = R(-.7, .7), 1.4, 3.6
        for f in range(12, 40, 3): t_ = f-12; c.location = (x+vx*t_, y-.045*t_, max(Z+.02, z+vz*t_-.0105*t_*t_)); c.rotation_euler = (t_*.3, t_*.2, 0); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
        for f, v in ((1, 0), (12, 1)): c.scale = (v,)*3; c.keyframe_insert('scale', frame=f)
        for fc in curves(c):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if fc.data_path == 'scale' else 'LINEAR'
    steam(0, 1.4, 3.7, .5, 1.6)

    # ===== 2. grill (x=6)
    X = 6; GZ = 2.75
    box((X, 1.95, 1.3), (3.9, 1.9, 2.0), RED, .15); box((X, 1.95, .2), (3.7, 1.7, .4), DARK, .05); box((X, .98, 1.5), (3.95, .08, .1), CHROME, .03)
    for s in (-1, 1): box((X+s*1.92, 1.95, 2.5), (.1, 1.95, .5), CHROME, .03)
    box((X, .98, 2.42), (3.94, .08, .3), CHROME, .03); box((X, 2.95, 3.0), (3.94, .1, 1.5), CHROME, .03)
    for i in range(5): cyl((X-1.4+i*.7, .93, 1.95), .17, .16, CREAM if i % 2 else CHROME, (pi/2, 0, 0)); box((X-1.4+i*.7, .84, 2.03), (.04, .04, .14), DARK, .01)
    for i in range(19): poly([(X-1.8+i*.2, 1.02, GZ), (X-1.8+i*.2, 2.88, GZ)], .035, DARK)
    COAL = mat('coal', '#FF4A10', .8, emit=3.2, bump=1, bscale=5); box((X, 1.95, 2.3), (3.7, 1.75, .1), COAL, .01)
    flames(X, 1.9, 2.32, 3.6, 1.15, 17); 
    for i in range(90):
        a = R(-1.75, 1.75); q = R(1.15, 2.75); o = cyl((X+a, q, 2.38), R(.08, .15), R(.1, .18), DARK, (R(0, 3), R(0, 3), 0), .04, 8)
    side = [patty(PAT) for _ in range(2)]; side[0].location = (X-1.28, 2.1, GZ+.03); side[1].location = (X+1.28, 2.1, GZ+.03)
    for s in side: s.scale = (.68,)*3
    gp = patty(PAT); gp.location = (X, 1.75, GZ+.03); yb, zb = YB, ZB+Zs['patty']
    for f, p, r_ in ((94, (X, 1.75, GZ+.03), 0), (100, (X, 1.6, GZ+1.25), -pi*.55), (104, (X, 1.6, GZ+1.4), -pi*.95), (111, (X, 1.75, GZ+.28), -pi), (124, (X, 1.75, GZ+.28), -pi), (131, (X, .8, GZ+1.3), -pi*1.6), (140, (X, yb, zb), -2*pi)): gp.location = p; gp.rotation_euler.x = r_; gp.keyframe_insert('location', frame=f); gp.keyframe_insert('rotation_euler', frame=f)
    pa = patty(PATF); pa.location.z = Zs['patty']; pa.parent = B
    for ob, vs in ((gp, ((1, 1), (140, 0))), (pa, ((1, 0), (140, 1)))):
        for f, v in vs: ob.scale = (v,)*3; ob.keyframe_insert('scale', frame=f)
        for fc in curves(ob):
            if fc.data_path == 'scale':
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    for f, k in ((140, 0), (142, .16), (146, -.05), (150, 0)): pa.scale = (1+k*.4, 1+k*.4, 1-k); pa.keyframe_insert('scale', frame=f)
    squash(bb, 140, .16); pb = PAT.node_tree.nodes['Principled BSDF'].inputs['Base Color']
    for f, h in ((84, '#B4483A'), (100, '#8A3E26'), (122, '#4A2010')): pb.default_value = lin(h); pb.keyframe_insert('default_value', frame=f)
    for dx in (-1.1, 0, 1.0): steam(X+dx, 1.5, 3.1, .45, 2.4)
    box((X, 2.3, 6.3), (3.6, 1.7, .5), CHROME, .1); box((X, 2.4, 7.5), (1.6, 1.2, 2.2), CHROME, .1)

    # ===== 3. cheese (x=12)
    X = 12
    ch, mk = cheese(0); drop(ch, 178, Zs['cheese'], 5, 9, 0); key(mk, 'value', [(184, 0), (214, 1)]); squash(pa, 178, .07)
    st = bpy.data.objects.new('lampS', None); sc.collection.objects.link(st); st.location = (X, YB, 0); HL = mat('heat', '#FF9A3C', .5, emit=0)
    hp = [lathe([(.12, 1.0), (.2, .95), (.3, .75), (1.0, .12), (1.12, 0), (1.06, 0), (.95, .12), (.25, .7), (0, .75)], RED, n=64), torus((0, 0, 0), 1.09, .045, CHROME), poly([(0, 0, .9), (0, 0, 7)], .07, CHROME)]+[torus((0, 0, .14), r, .035, HL) for r in (.35, .6, .85)]
    for o in hp: o.parent = st
    key(st, 'location', [(178, 5.3), (188, 3.75), (212, 3.75), (222, 5.6)], idx=2); he = HL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in ((182, .4), (190, 9), (210, 9), (218, .4)): he.default_value = v; he.keyframe_insert('default_value', frame=f)
    box((X, 2.0, .9), (3.6, 1.4, 1.8), CREAM, .12); box((X, 2.0, 1.85), (3.7, 1.5, .1), CHROME, .03)
    def wedge(x, y, z, r, h, rot, big=0):
        n = 20; an = 1.0; v = [(0, 0, 0)]+[(r*cos(an*i/n), r*sin(an*i/n), 0) for i in range(n+1)]; m_ = len(v); v += [(a, b, h) for a, b, _ in v]; f = [tuple(range(m_))[::-1], tuple(range(m_, 2*m_))]+[(i, (i+1) % m_, (i+1) % m_+m_, i+m_) for i in range(m_)]
        o = add('wedge', v, f, CHEESE, True, (x, y, z), (0, 0, rot)); hs = []
        for (u, w, q) in ((.45, 0, .5), (.8, 0, .25), (.7, 0, .78), (.25, 0, .28), (.95, .0, .6)): s_ = cyl((u*r, -.02, q*h), R(.12, .2)*1.0, .3, CHEESE, bv=.14, n=24); s_.parent = o; hs.append(s_)
        for s_ in hs: b = o.modifiers.new('h', 'BOOLEAN'); b.operation = 'DIFFERENCE'; b.object = s_; b.solver = 'EXACT'; s_.hide_render = True
        bevel(o, .03, 2); return o
    wedge(X-1.55, 1.75, 1.9, 1.9, 1.0, -.12); wedge(X+.3, 2.2, 1.9, 1.5, 1.4, -.25)
    for i in range(6): o = cheese(0)[0]; o.scale = (.62,)*3; o.location = (X+1.25, 1.75, 1.93+i*.045); o.rotation_euler.z = R(-.2, .2)

    # ===== 4. vegetables (x=18)
    X = 18
    l1 = lettuce(1); g1 = group('let', [l1]); drop(g1, 242, Zs['lettuce'], 5, 10, .3)
    t1 = tomatoes(); drop(t1, 252, Zs['tomato'], 5, 9, .1); o1 = onions(); drop(o1, 261, Zs['onion'], 5, 9, .1); p1 = pickles(); drop(p1, 269, Zs['pickle'], 5, 9, .1)
    for f in (242, 252, 261, 269): squash(bb, f, .05)
    def crate(x, y, z, w, d, h, tilt=0):
        e = bpy.data.objects.new('crate', None); sc.collection.objects.link(e); e.location = (x, y, z); e.rotation_euler.x = tilt; ps = []
        for k in range(3): q = h*(k+.5)/3; ps += [box((0, -d/2, q), (w, .06, h/3-.05), WOOD, .015), box((0, d/2, q), (w, .06, h/3-.05), WOOD, .015), box((-w/2, 0, q), (.06, d, h/3-.05), WOOD, .015), box((w/2, 0, q), (.06, d, h/3-.05), WOOD, .015)]
        ps.append(box((0, 0, h*.35), (w, d, .05), DARK, .01))
        for o in ps: o.parent = e
        return e
    TSK = mat('tom_skin', '#CF1B10', .15, coat=1); OSK = mat('on_skin', '#8E2A66', .3, coat=.5)
    def ball(p, r, m, sq=.86):
        return lathe([(max(0, r*sin(pi*i/20)), -r*sq*cos(pi*i/20)+(-.12*r*math.exp(-(sin(pi*i/20)/.25)**2) if i > 10 else 0)) for i in range(21)], m, p, (R(-.5, .5), R(-.5, .5), 0), 32)
    for zc, yc in ((.9, 1.5), (2.35, 2.2)): box((X, yc+.1, zc-.12-.35), (4.4, 1.2, .1), WOOD, .02)
    for sx in (-2.1, 2.1): box((X+sx, 2.2, 1.4), (.14, 1.2, 2.8), WOOD, .03)
    def fill(x, y, z, w, d, fn, st_, h=.3, tilt=.45):
        c = crate(x, y, z, w, d, .5, tilt)
        for lay in range(2):
            for i in range(int(w/st_)):
                for j in range(int(d/st_)):
                    o = fn(); o.parent = c; o.location = (-w/2+st_*(i+.5)+(lay*.4)*st_*.5+R(-.03, .03), -d/2+st_*(j+.5)+R(-.03, .03), .42+lay*st_*.45)
    Tm = lambda: ball((0, 0, 0), .24, TSK); On = lambda: ball((0, 0, 0), .24, OSK, 1.0)
    def head():
        g = [lettuce(k*2, .62-.07*k) for k in range(5)]
        for k, o in enumerate(g): o.location.z = .1*k; o.scale.z = 2.6; o.rotation_euler = (R(-.15, .15), R(-.15, .15), k)
        return group('head', g)
    fill(X-1.05, 2.05, 2.05, 1.9, 1.0, Tm, .46); fill(X+1.05, 2.05, 2.05, 1.9, 1.0, On, .46)
    c = crate(X-1.05, 1.75, .85, 1.9, .9, .5, .3)
    for i in range(2): h_ = head(); h_.parent = c; h_.location = (-.45+.9*i, 0, .45)
    c = crate(X+1.05, 1.75, .85, 1.9, .9, .5, .3)
    for i in range(2): h_ = head(); h_.parent = c; h_.location = (-.45+.9*i, 0, .45)
    # striped awning
    for i in range(12):
        w = 4.8/12; v = [(-w/2, 0, 0), (w/2, 0, 0), (w/2, -1.5, -.7), (-w/2, -1.5, -.7), (-w/2, -1.5, -.95), (0, -1.5, -1.05), (w/2, -1.5, -.95)]; o = add('awn', v, [(0, 1, 2, 3), (3, 2, 6, 5, 4)], (RED if i % 2 else CREAM), False, (X-2.4+w*(i+.5), 2.7, 5.5)); o.modifiers.new('s', 'SOLIDIFY').thickness = .04
    for sx in (-2.3, 2.3): cyl((X+sx, 1.35, 2.45), .05, 4.9, CHROME)

    # ===== 5. sauce (x=24)
    X = 24
    sg, sc_ = sauce(KETCH); sg.parent = B; sg.location.z = Zs['sauce']; cu = sc_.data; cu.bevel_factor_mapping_end = 'SPLINE'
    for f, v in ((304, 0), (332, 1)): cu.bevel_factor_end = v; cu.keyframe_insert('bevel_factor_end', frame=f)
    for fc in curves(cu):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    for f, v in ((1, 0), (304, 1)): sg.scale = (v,)*3; sg.keyframe_insert('scale', frame=f)
    for fc in curves(sg):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    nz = bpy.data.objects.new('noz', None); sc.collection.objects.link(nz); NZ = ZB+1.75
    ps = [lathe([(.0, 0), (.055, 0), (.07, .02), (.2, .55), (.34, .62), (.34, 1.5), (.3, 1.6), (0, 1.6)], RED, n=40), torus((0, 0, .62), .34, .04, CHROME), torus((0, 0, 1.45), .345, .04, CHROME), poly([(0, 0, 1.5), (0, 0, 6)], .11, CHROME)]
    for o in ps: o.parent = nz
    sm = cyl((0, 0, -.42), .045, .9, KETCH, bv=.01, n=16); sm.parent = nz
    for f, v in ((1, 0), (303, 0), (304, 1), (332, 1), (334, 0)): sm.scale = (v, v, 1 if v else 0); sm.keyframe_insert('scale', frame=f)
    nz.location = (X, YB, NZ+2); nz.keyframe_insert('location', frame=292)
    for f in range(304, 333): x, y = SP[round((f-304)/28*140)]; nz.location = (X+x, YB+y, NZ); nz.keyframe_insert('location', frame=f)
    nz.location = (X, YB, NZ+2.6); nz.keyframe_insert('location', frame=342)
    box((X, 2.1, .6), (4.2, 1.5, 1.2), RED, .12); box((X, 2.1, 1.25), (4.3, 1.6, .1), CHROME, .03)
    for dx, m_, s in ((-1.25, KETCH, 1.05), (0.05, MUST, 1.2), (1.3, mat('mayo', '#F8EFD8', .2, coat=.8), 1.0)):
        o = lathe([(0, 0), (.5, 0), (.56, .06), (.56, 1.7), (.5, 1.95), (.33, 2.1), (.3, 2.2), (0, 2.2)], m_, (X+dx, 2.0, 1.3), n=48); o.scale = (s,)*3
        o = lathe([(.36, 2.12), (.38, 2.16), (.38, 2.36), (.3, 2.42), (.07, 3.05), (.04, 3.08), (0, 3.08)], CREAM if m_ != CREAM else RED, (X+dx, 2.0, 1.3), n=40); o.scale = (s,)*3
        o = lathe([(.572, .5), (.572, 1.35)], CREAM, (X+dx, 2.0, 1.3), n=48); o.scale = (s,)*3

    # ===== 6. closing (x=30)
    X = 30
    bt = bun_top(); bt.parent = B; PZ = Zs['bun_t']; pk = []
    fr = [(1, 25), (344, 25), (346, PZ+2.4), (356, PZ+2.4), (364, PZ), (367, PZ-.13), (374, PZ-.13), (380, PZ)]
    key(bt, 'location', fr, idx=2)
    for fc in curves(bt):
        for k in fc.keyframe_points[:2]: k.interpolation = 'CONSTANT'
    for ob in (bb, pa):
        for f, k in ((364, 0), (367, .16), (374, .16), (380, 0)): ob.scale = (1+k*.35, 1+k*.35, 1-k); ob.keyframe_insert('scale', frame=f)
    for f, k in ((364, 0), (367, .1), (374, .1), (380, -.03), (385, 0)): bt.scale = (1+k*.4, 1+k*.4, 1-k); bt.keyframe_insert('scale', frame=f)
    pr = bpy.data.objects.new('press', None); sc.collection.objects.link(pr); pr.location = (X, YB, 0)
    ps = [lathe([(0, .5), (.55, .42), (.86, .2), (.98, 0), (1.04, .02), (.94, .26), (.6, .52), (.25, .62), (0, .64)], CHROME, (0, 0, .3), n=64), cyl((0, 0, 1.12), .3, .5, RED), poly([(0, 0, 1.2), (0, 0, 7)], .13, CHROME)]
    for o in ps: o.parent = pr
    ps[0].scale = (1.1, 1.1, 1.2)
    top = ZB; key(pr, 'location', [(1, top+PZ+2.4), (356, top+PZ+2.4), (364, top+PZ), (367, top+PZ-.13), (374, top+PZ-.13), (384, top+PZ+2.6)], idx=2)
    for s in (-1, 1): box((X+s*1.75, 1.3, 2.9), (.4, .6, 5.8), RED, .1); box((X+s*1.75, 1.3, .1), (.7, .9, .2), CHROME, .04)
    box((X, 1.0, 5.6), (4.1, 1.5, .9), RED, .15); box((X, 1.0, 5.13), (4.15, 1.55, .08), CHROME, .02)
    BU = [mat('bulb%d' % i, '#FFD98A', .4, emit=1) for i in range(2)]
    for i, m_ in enumerate(BU):
        s_ = m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        for f in range(330, 400, 6): s_.default_value = 10 if (f//6+i) % 2 else .5; s_.keyframe_insert('default_value', frame=f)
    for i in range(13): ball((X-1.8+.3*i, .2, 5.6), .09, BU[i % 2], 1)
    for s in (-1, 1):
        for i in range(12): ball((X+s*1.75, .97, .7+.38*i), .08, BU[i % 2], 1)
    for i in range(40):                                                    # sesame burst when it closes
        a = R(0, 2*pi); v_ = R(.05, .11); vz = R(.08, .2); q = cyl((0, 0, 0), .03, .03, SEED, bv=.012, n=8); q.scale.x = 1.7; q.location = (X, YB, ZB+PZ+.3)
        for f in range(365, 395, 3): t_ = f-365; q.location = (X+(.9+v_*t_)*cos(a), YB+(.9+v_*t_)*sin(a), max(Z+.03, ZB+PZ+.25+vz*t_-.0105*t_*t_)); q.rotation_euler = (t_*.4, t_*.3, a); q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_euler', frame=f)
        for f, v in ((1, 0), (365, 1)): q.scale = (1.7*v, v, v); q.keyframe_insert('scale', frame=f)
        for fc in curves(q):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if fc.data_path == 'scale' else 'LINEAR'

    poly([(43.9, 2.75, 7.75), (52, 2.75, 7.75)], .09, CHROME); poly([(43.9, 2.75, 7.45), (52, 2.75, 7.45)], .05, CREAM)
    # ===== 7. hero (x=38)
    X = 36+6
    cyl((X, .2, .3), 2.5, .6, RED, bv=.08, n=96); cyl((X, .2, .64), 2.35, .1, CHROME, bv=.03, n=96); lathe([(0, 0), (1.5, 0), (1.62, .06), (1.62, .14), (1.5, .2), (0, .2)], WOOD, (X-.05, 0, .69), n=80)
    hb, _ = full(); hb.scale = (1.35,)*3; hb.location = (X-.15, .1, .89); hb.name = 'hero'; key(hb, 'rotation_euler', [(395, -.8), (480, .5)], 'LINEAR', idx=2)
    steam(X-.3, -.4, 2.6, .4, 2.2); steam(X+.4, .1, 2.9, .4, 2.0)
    # fries
    fx_, fy = X+1.22, -1.35
    def tray(x, y, z, s=1):
        n = 24; V, F = [], []; k = 7
        for j in range(k+1):
            q = j/k
            for i in range(n): a = 2*pi*(i+.5)/n; c_, s_ = cos(a), sin(a); w, d = .34+.1*q, .17+.06*q; hh = .85+(.32 if s_ > .1 else -.12*max(0, 1-(c_*1.2)**2)); V.append((w*abs(c_)**.5*(1 if c_ > 0 else -1), d*abs(s_)**.5*(1 if s_ > 0 else -1), q*hh))
        F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(k) for i in range(n)]+[tuple(range(n))[::-1]]
        o = add('tray', V, F, RED, True, (x, y, z)); o.modifiers.new('s', 'SOLIDIFY').thickness = .02; o.scale = (s,)*3
        for i in range(34): q = box((x+R(-.33, .33)*s, y+R(-.12, .16)*s, z+R(.75, 1.05)*s), (.085*s, .085*s, R(.8, 1.1)*s), FRY, .012, (R(-.12, .12), R(-.28, .28), R(0, 1)))
        return o
    tray(fx_, fy, .7, 1.05)
    for i in range(5): box((fx_-1.1+R(-.6, .5), -1.75+R(-.15, .15), .75), (.09, .09, R(.7, .95)), FRY, .012, (pi/2+R(-.04, .04), 0, R(-1.2, 1.2)))
    cx_, cy_ = X-1.45, 1.15
    lathe([(0, 0), (.42, 0), (.45, .03), (.6, 1.75), (.6, 1.8)], RED, (cx_, cy_, .7), n=56); lathe([(.535, .75), (.578, 1.3)], CREAM, (cx_, cy_, .702), n=56).scale = (1.012, 1.012, 1); lathe([(.63, 1.76), (.65, 1.8), (.65, 1.86), (.58, 1.9), (.56, 1.98), (0, 1.99)], CREAM, (cx_, cy_, .7), n=56); poly([(cx_+.08, cy_, 2.5), (cx_+.2, cy_-.05, 3.35), (cx_+.5, cy_-.1, 3.6)], .05, CHERRY)
    for i in range(22):
        a = R(0, 2*pi); q = R(1.5, 2.4); m_ = random.choice((0, 0, 1, 2)); o = disc_slice(.2, .05, tom, WET, 32) if m_ == 1 else (onion_ring(.2) if m_ == 2 else cyl((0, 0, 0), .035, .035, SEED, bv=.014, n=8)); per = R(120, 180); f0 = 395-R(0, per)
        o.location = (X+q*cos(a), .3+abs(q*sin(a))*.9, 0); key(o, 'location', [(f0, 8.6), (f0+per, .8)], 'LINEAR', idx=2, cyc=True); key(o, 'rotation_euler', [(f0, 0), (f0+per, R(5, 9))], 'LINEAR', idx=0, cyc=True)

    # drinks fridge that fills the wall during the last camera move
    X = 35.9; GLOW = mat('fridge', '#FFF1D2', .5, emit=.9)
    box((X, 1.7, 2.9), (3.3, 1.5, 5.6), RED, .25); box((X, .93, 2.75), (2.8, .06, 4.3), GLOW, .02); box((X, .93, 5.3), (2.8, .08, .5), CREAM, .03)
    for s in (-1, 1): box((X+s*1.45, .9, 2.75), (.1, .14, 4.5), CHROME, .02)
    for j in range(4):
        z = .72+j*1.08; box((X, .7, z-.04), (2.8, .5, .07), CHROME, .02)
        for i in range(5):
            m_ = (RED, MUST, CHERRY, CREAM)[(i+j) % 4]; x = X-1.12+.56*i; cyl((x, .68, z+.4), .2, .72, m_, bv=.04, n=28); cyl((x, .68, z+.77), .165, .05, CHROME, bv=.01, n=28)

    # ---------- light and camera
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bgd = W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground'); bgd.inputs[0].default_value = lin('#FFF0DD'); bgd.inputs[1].default_value = .5
    tgt = bpy.data.objects.new('tgt', None); rig = bpy.data.objects.new('rig', None); [sc.collection.objects.link(o) for o in (tgt, rig)]
    def area(loc, size, e, col, look=(0, 0, 2.4)):
        l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = e; l.color = lin(col)[:3]; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.parent = rig; o.location = loc; o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-4.5, -5, 8), 2.6, 850, '#FFE9CC'); area((5, -5.5, 3.6), 4, 300, '#FFD9B8'); area((3, 2.0, 8.5), 2, 420, '#FFF6EA')
    fl = bpy.data.lights.new('f', 'POINT'); fl.energy = 110; fl.color = lin('#FF7A2C')[:3]; fl.shadow_soft_size = .5; fo = bpy.data.objects.new('f', fl); sc.collection.objects.link(fo); fo.location = (6, 1.6, 3.0); fo.visible_camera = fo.visible_transmission = fo.visible_glossy = False
    hl = bpy.data.lights.new('h', 'POINT'); hl.color = lin('#FFA04A')[:3]; hl.shadow_soft_size = .4; ho = bpy.data.objects.new('h', hl); sc.collection.objects.link(ho); ho.location = (12, YB, 3.6); ho.visible_camera = ho.visible_glossy = False
    for f, v in ((182, 0), (190, 90), (210, 90), (218, 0)): hl.energy = v; hl.keyframe_insert('energy', frame=f)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.lens = 42
    t = cam.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = 1.2
    P = [(1, (0, 1.2, 3.7), (.3, -4.2, 1.0)), (14, (0, .8, 3.9), (.4, -6.6, 1.2)), (36, (0, 0, 2.7), (.4, -7.0, 1.7)), (62, (.1, 0, 2.8), (.6, -6.4, 1.9)),
     (86, (6, .5, 3.1), (-.6, -7.4, 1.9)), (122, (6, .5, 3.2), (.3, -7.0, 2.0)), (146, (6, 0, 2.8), (.5, -6.0, 1.8)),
     (168, (12, 0, 2.9), (-.5, -6.4, 1.5)), (212, (12, -.1, 2.6), (.4, -4.9, 1.0)),
     (236, (18, 0, 3.0), (-.6, -7.0, 1.8)), (280, (18, -.1, 2.8), (.4, -6.0, 1.9)),
     (302, (24, 0, 2.9), (-.4, -6.6, 2.4)), (334, (24, -.1, 2.7), (.4, -5.5, 2.6)),
     (356, (30, 0, 3.1), (.1, -7.2, 1.4)), (384, (30, 0, 2.8), (.5, -6.2, 1.2)), (412, (42, 0, 2.75), (-.9, -8.6, 1.5)), (480, (42, 0, 2.65), (.7, -7.8, 1.2))]
    for f, a, o in P:
        tgt.location = a; cam.location = Vector(a)+Vector(o); rig.location = (a[0], 0, 0); [q.keyframe_insert('location', frame=f) for q in (tgt, cam, rig)]
    for o in (tgt, cam, rig):
        for fc in curves(o):
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1080, 1920; r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .35
    c = sc.cycles; c.samples = 24; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .4
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/burger.blend', compress=True); print('OBJ', len(bpy.data.objects))
