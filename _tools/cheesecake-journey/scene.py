"""Cheesecake reel: one cheesecake rides the belt and is built layer by layer. Set and helpers come from ../burger-journey and ../coffee-journey."""
import os
ME = os.path.dirname(os.path.abspath(__file__)); KIT_ONLY = True; __file__ = ME+'/../burger-journey/scene.py'
exec(compile(open(__file__).read(), 'burger', 'exec')); HERE = ME; random.seed(21)
recol(WALL, '#F0B3BC'); recol(PANEL, '#DC7F92'); recol(FLOOR, '#F3DEC0', Roughness=.35); recol(GREEN, '#B21F45'); recol(WOOD, '#A8683F')
GOLDM = mat('gold', '#E3B266', .2, 1)

# ---------- food materials
def cakemat(name, top):
    return ramp(mat(name, '#FFF1CF', .42, coat=.15, bump=.05, bscale=20), [(0, '#F6DDA4'), (.5, '#FFF0CB'), (.86, '#FFF0CB'), (1, top)], lo=-.05, hi=.74, nscale=4, namt=.1)
CAKE = cakemat('cake', '#FFF4DC'); CAKEF = cakemat('cake_done', '#D98C3A')
INNER = mat('inner', '#FFF3D3', .6, bump=.35, bscale=22)
for m in (CAKE, CAKEF, INNER): b_ = m.node_tree.nodes['Principled BSDF']; b_.inputs['Subsurface Weight'].default_value = .2; b_.inputs['Subsurface Scale'].default_value = .06
BISC = ramp(mat('biscuit', '#C98A45', .75, bump=1, bscale=42), [(.45, '#7A431A'), (.6, '#B87434'), (.78, '#DCA662')], lo=-1, hi=1.6, nscale=30, namt=.55)
COOK = ramp(mat('cookie', '#D79A52', .6, bump=.3, bscale=18), [(0, '#B87434'), (.6, '#DFA65E'), (1, '#E9BC7C')], lo=-.05, hi=.12, nscale=5, namt=.5)
JAM = mat('jam', '#B00A1E', .06, coat=1); JAM.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .15; JAM.node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value = .08
CRM = mat('whip', '#FFF8EC', .35, coat=.2); CRM.node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value = .3; CRM.node_tree.nodes['Principled BSDF'].inputs['Subsurface Scale'].default_value = .08
BER = mat('berry', '#D3121E', .2, coat=.9, bump=.15, bscale=14); BSD = mat('berry_seed', '#F2C14E', .4); LF = mat('berry_leaf', '#3E8E2E', .45, coat=.2); BLU = mat('blue', '#2F3F86', .45, coat=.2); LEM = mat('lemon', '#F7CF2E', .35, coat=.5, bump=.25, bscale=22)

# ---------- layers (radius 1, origin at the underside)
A0, A1 = -pi/2-pi/8, -pi/2+pi/8                                       # the slice faces the camera
def sect(pr, m, cap, a0=0, a1=2*pi, n=96):
    """Spin a profile between two angles; closed with flat caps when it is not a full turn."""
    whole = a1-a0 > 2*pi-.001; n = max(8, round(n*(a1-a0)/(2*pi))); k = len(pr); rows = n if whole else n+1
    V = [(r*cos(a0+(a1-a0)*i/n), r*sin(a0+(a1-a0)*i/n), z) for i in range(rows) for r, z in pr]
    F = [(i*k+p, ((i+1) % rows)*k+p, ((i+1) % rows)*k+p+1, i*k+p+1) for i in range(n) for p in range(k-1)]; nf = len(F)
    if not whole: F += [tuple(range(k)), tuple(range(n*k, n*k+k))[::-1]]
    o = add('sect', V, F, m); o.data.materials.append(cap)
    for q in o.data.polygons[nf:]: q.material_index = 1; q.use_smooth = False
    o.modifiers.new('e', 'EDGE_SPLIT').split_angle = radians(38); return o
def base(*a): return group('base', [sect([(0, 0), (.97, 0), (1.0, .03), (1.0, .19), (.97, .22), (0, .22)], BISC, BISC, *a)])
def cake(m=None, *a): return group('cake', [sect([(0, 0), (.96, 0), (.97, .03), (.97, .62), (.955, .68), (.91, .72), (.8, .735), (.4, .735), (0, .735)], m or CAKEF, INNER, *a)])
def glaze(a0=0, a1=2*pi):
    """Jam that covers the top and runs down the side; the 'flow' key goes from a puddle to full."""
    whole = a1-a0 > 2*pi-.001; n = max(20, round(220*(a1-a0)/(2*pi))); rows = n if whole else n+1; J = 26; C0, C1 = [], []
    for i in range(rows):
        a = a0+(a1-a0)*i/n; dr = .10+.34*max(0, sin(a*9+1.3*sin(a*2)))**3*(.55+.45*sin(a*4+1))+.05*sin(a*5)
        for j in range(J+1):
            q = j/J; s = q*(.93+.09+dr)
            if s < .9: r, z = s, .03-.01*q
            elif s < 1.02: t = (s-.9)/.12*pi/2; r, z = .9+.098*sin(t), .02-.07*(1-cos(t))
            else: r, z = .998+.012*sin(min(1, (s-1.02)/max(.01, dr))*pi), -.05-(s-1.02)
            C1.append((r*cos(a), r*sin(a), z)); w = .16*(1+.15*sin(a*3)); C0.append((q*w*cos(a), q*w*sin(a), .02*(1-q)))
    F = [(i*(J+1)+j, ((i+1) % rows)*(J+1)+j, ((i+1) % rows)*(J+1)+j+1, i*(J+1)+j+1) for i in range(n) for j in range(J)]
    o = add('glaze', C0, F, JAM); o.shape_key_add(name='Basis'); k = o.shape_key_add(name='flow')
    for d, q in zip(k.data, C1): d.co = q
    k.value = 1; s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .035; s.offset = 1; return group('glaze', [o]), k
def whip_mesh():
    V, F = [], []; n, J = 48, 22
    for j in range(J+1):
        q = j/J; r = .2*(1-q)**.62*(1+.35*max(0, sin(q*pi*3.2))*(1-q)); z = .3*q**.9
        for i in range(n): a = 2*pi*i/n; w = 1+.16*cos(6*(a+q*2.4))*(1-q**4); V.append((r*w*cos(a), r*w*sin(a), z))
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(J) for i in range(n)]+[tuple(range(n))[::-1]]
    o = add('whip', V, F, CRM); me = o.data; bpy.data.objects.remove(o); return me
def berry_mesh():
    """Strawberry, tip up, 0.3 wide; seeds and leaves are part of the mesh."""
    prof = lambda t: (.155*sin(pi*t)**.62*(1.18-.5*t), .36*t)          # t 0 stem .. 1 tip
    V, F, MI = [], [], []; n, J = 36, 22
    for j in range(J+1):
        r, z = prof(j/J)
        for i in range(n): a = 2*pi*i/n; V.append((r*cos(a), r*sin(a), z))
    F = [(j*n+i, j*n+(i+1) % n, (j+1)*n+(i+1) % n, (j+1)*n+i) for j in range(J) for i in range(n)]; MI = [0]*len(F)
    for ring in range(1, 10):
        t = .07+ring*.088; r, z = prof(t); r2, z2 = prof(t+.02); cnt = max(4, round(r*75))
        for i in range(cnt):
            a = 2*pi*(i+.5*(ring % 2))/cnt; nrm = Vector((cos(a)*(z2-z), sin(a)*(z2-z), r-r2)).normalized(); M_ = Matrix.Translation(Vector((r*cos(a), r*sin(a), z))+nrm*.001) @ nrm.to_track_quat('Z', 'Y').to_matrix().to_4x4(); b = len(V)
            V += [tuple(M_ @ Vector(p)) for p in ((.008, 0, 0), (-.008, 0, 0), (0, .014, 0), (0, -.014, 0), (0, 0, .006))]; F += [(b, b+2, b+4), (b+2, b+1, b+4), (b+1, b+3, b+4), (b+3, b, b+4)]; MI += [1]*4
    for i in range(9):
        a = 2*pi*i/9; d = Vector((cos(a), sin(a), 0)); s = Vector((-sin(a), cos(a), 0)); b = len(V); V += [tuple(p) for p in (Vector((0, 0, -.005)), d*.09+s*.035+Vector((0, 0, -.015)), d*.09-s*.035+Vector((0, 0, -.015)), d*.2+Vector((0, 0, -.045+.02*(i % 2))))]; F += [(b, b+2, b+3, b+1)]; MI += [2]
    o = add('berry', V, F, BER); me = o.data; me.materials.append(BSD); me.materials.append(LF)
    for p, k in zip(me.polygons, MI): p.material_index = k
    bpy.data.objects.remove(o); return me
WM, BM = whip_mesh(), berry_mesh()
def inst(me, loc, s=1, rot=(0, 0, 0)): o = bpy.data.objects.new(me.name, me); sc.collection.objects.link(o); o.location = loc; o.scale = (s,)*3; o.rotation_euler = rot; return o
RA = [-pi/2+2*pi*i/8 for i in range(8)]                                # eight portions, one of them centred on the slice
def whips(idx=range(8)): return group('whips', [inst(WM, (.72*cos(RA[i]), .72*sin(RA[i]), 0), 1.05, (0, 0, i)) for i in idx])
def berries(idx=range(8)): return group('berries', [inst(BM, (.72*cos(RA[i]), .72*sin(RA[i]), .2), .95, (.12*sin(i*2), .12*cos(i*3), i)) for i in idx])
def middle():
    g = [inst(BM, (.25*cos(a), .25*sin(a), .0), 1.0, (-.42*sin(a), .42*cos(a), a)) for a in (.5, 1.75, 3.0, 4.25, 5.5)]+[inst(BLUM, (.43*cos(a), .43*sin(a), .06), 1, (0, 0, a)) for a in (.1, 1.1, 2.4, 3.6, 4.9)]
    return group('middle', g)
o = lathe([(.075*sin(pi*i/14), -.07*cos(pi*i/14)-(.02*math.exp(-(sin(pi*i/14)/.3)**2) if i > 7 else 0)) for i in range(15)], BLU, n=24); BLUM = o.data; bpy.data.objects.remove(o)
def crown(): return group('crown', [inst(BM, (0, 0, 0), 1.5)])
Zs = dict(base=0, cake=.22, glaze=.965, whip=.99, berry=.99, mid=1.0, crown=1.2)
def whole(): 
    ls = [base(), cake(), glaze()[0], whips(), berries(), middle(), crown()]
    for l, z in zip(ls, Zs.values()): l.location.z = z
    return group('cake_all', ls), ls
def cut():
    """Cake with one portion separate: (main, slice)."""
    out = []
    for nm, rng, ix in (('main', (A1, A0+2*pi), range(1, 8)), ('slice', (A0, A1), [0])):
        ls = [base(*rng), cake(CAKEF, *rng), glaze(*rng)[0], whips(ix), berries(ix)]
        for l, z in zip(ls, Zs.values()): l.location.z = z
        if nm == 'main':
            for l, z in ((middle(), Zs['mid']), (crown(), Zs['crown'])): l.location.z = z; ls.append(l)
        out.append(group(nm, ls))
    return out
def cookie(r=.56):
    n = 72; pr = [(0, 0), (.9, 0), (1, .03), (1, .07), (.93, .1), (.86, .085), (0, .085)]; V = [(r*q*(1+.045*cos(a*18)*(q > .88))*cos(a), r*q*(1+.045*cos(a*18)*(q > .88))*sin(a), z) for a in [2*pi*i/n for i in range(n)] for q, z in pr]; k = len(pr)
    o = add('cookie', V, [(i*k+p, ((i+1) % n)*k+p, ((i+1) % n)*k+p+1, i*k+p+1) for i in range(n) for p in range(k-1)], COOK); g = [o]
    for x, y in [(0, 0)]+[(.55*r*cos(a), .55*r*sin(a)) for a in [2*pi*i/8 for i in range(8)]]: g.append(cyl((x, y, .083), .028*r/.56, .012, BISC, n=10))
    return group('cookie', g)

if not globals().get('CAKE_ONLY'):
    Z = 1.5; YB = -.3; ZB = Z+.13
    n0 = set(bpy.data.objects); belt(-3.2, 32.8, Z, 2.3)
    for o in set(bpy.data.objects)-n0: o.location.y += YB
    B = bpy.data.objects.new('B', None); sc.collection.objects.link(B); B.location = (0, YB, ZB); ST = [0, 6, 12, 18, 24, 30]; MV = [(64, 84), (148, 166), (216, 234), (282, 300), (336, 354)]; fr = [(1, 0)]
    for i, (a, b) in enumerate(MV): fr += [(a, ST[i]), (b, ST[i+1])]
    key(B, 'location', fr, idx=0)
    bd = lathe([(0, 0), (1.14, 0), (1.22, .04), (1.22, .09), (1.17, .12), (0, .12)], CREAM, (0, 0, -.125), n=72); bd.parent = B; torus((0, 0, -.06), 1.22, .03, GOLDM).parent = B
    def const(o, path):
        for fc in curves(o):
            if fc.data_path == path:
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    def show(o, f0, f1=None):
        o.hide_render = False
        for q in [o]+list(o.children_recursive):
            if q.type == 'EMPTY': continue
            for f, v in [(1, f0 > 1), (f0, False)]+([(f1, True)] if f1 else []): q.hide_render = v; q.keyframe_insert('hide_render', frame=f)
    def drop(o, f, z, h=5, t=9, hit=.16):
        o.parent = B; s = tuple(o.scale); key(o, 'location', [(1, z+20), (f-t, z+h), (f, z)], 'QUAD', 'EASE_IN', 2)
        for fc in curves(o):
            if fc.data_path == 'location': fc.keyframe_points[0].interpolation = 'CONSTANT'
        for q, a, b in ((f, 1, 1), (f+2, 1+hit*.5, 1-hit), (f+5, 1-hit*.15, 1+hit*.35), (f+9, 1, 1)): o.scale = (s[0]*a, s[1]*a, s[2]*b); o.keyframe_insert('scale', frame=q)
    def squash(o, f, a):
        for q, k in ((f, 0), (f+2, a), (f+6, -a*.3), (f+10, 0)): o.scale = (1+k*.4, 1+k*.4, 1-k); o.keyframe_insert('scale', frame=q)
    def burst(x, z0, f0, n, m, r0=.5, up=(.08, .2), out=(.04, .11), size=(.03, .08), life=27):
        for i in range(n):
            a = R(0, 2*pi); v_ = R(*out); vz = R(*up); s = R(*size); q = cyl((0, 0, 0), s, s*1.1, m, bv=s*.3, n=7)
            for f in range(f0, f0+life+3, 3): t_ = f-f0; q.location = (x+(r0+v_*t_)*cos(a), YB+(r0+v_*t_)*sin(a), max(Z+.04 if abs((r0+v_*t_)*sin(a)) < 1.2 else -1, z0+vz*t_-.0105*t_*t_)); q.rotation_euler = (t_*.4, t_*.3, a); q.keyframe_insert('location', frame=f); q.keyframe_insert('rotation_euler', frame=f)
            for fc in curves(q):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'
            show(q, f0)
    def vapor():
        m = bpy.data.materials.new('smoke'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes.new; L = nt.links.new
        o_ = N('ShaderNodeOutputMaterial'); mxs = N('ShaderNodeMixShader'); tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission'); at = N('ShaderNodeAttribute'); at.attribute_name = 'v'; nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.9
        tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mu = N('ShaderNodeMath'); mu.operation = 'MULTIPLY'; rp = N('ShaderNodeMapRange'); rp.inputs[1].default_value = .42; rp.inputs[2].default_value = .75; rp.inputs[4].default_value = .45; em.inputs[0].default_value = lin('#FFF3E6'); em.inputs[1].default_value = .9
        L(tc.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], nz.inputs['Vector']); L(nz.outputs[0], rp.inputs[0]); L(rp.outputs[0], mu.inputs[0]); L(at.outputs['Fac'], mu.inputs[1]); L(mu.outputs[0], mxs.inputs[0]); L(tr.outputs[0], mxs.inputs[1]); L(em.outputs[0], mxs.inputs[2]); L(mxs.outputs[0], o_.inputs[0])
        for f, v in ((1, 0), (481, -14)): mp.inputs[1].default_value = (0, 0, v); mp.inputs[1].keyframe_insert('default_value', frame=f)
        for fc in curves(nt):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        return m
    SMOKE = vapor()
    def steam(x, y, z, w=.35, h=1.7):
        v, f, c = [], [], []; ph = R(0, 6)
        for j in range(21):
            for i in range(9): u = i/8*2-1; q = j/20; v.append((u*(w+.6*w*q)+.12*sin(q*5+ph), .05*sin(q*7), q*h)); e = (1-u*u)**1.5*min(1, q*6)*(1-q)**1.2; c.append((e, e, e, 1))
        f = [(j*9+i, j*9+i+1, j*9+i+10, j*9+i+9) for j in range(20) for i in range(8)]; o = add('steam', v, f, SMOKE, True, (x, y, z), col=c); o.visible_shadow = False; return o
    def nozzle(X, m, f0, f1, zt, body=None):
        """Filling head that comes down at f0, pours until f1 and leaves; zt is the height of its tip."""
        nz = bpy.data.objects.new('noz', None); sc.collection.objects.link(nz)
        for o in [lathe([(.0, 0), (.1, 0), (.13, .02), (.26, .5), (.46, .6), (.46, 1.6), (.4, 1.72), (0, 1.72)], body or RED, n=48), torus((0, 0, .6), .46, .045, GOLDM), torus((0, 0, 1.55), .465, .045, GOLDM), poly([(0, 0, 1.6), (0, 0, 6)], .13, CHROME)]: o.parent = nz
        sm = lathe([(.0, -1.3), (.1, -1.3), (.075, -.9), (.085, 0), (0, 0)], m, n=24); sm.parent = nz
        for f, v in ((1, 0), (f0-1, 0), (f0+2, 1), (f1-3, 1), (f1, 0)): sm.scale = (v, v, 1); sm.keyframe_insert('scale', frame=f)
        show(sm, f0, f1); return nz

    # ===== 1. biscuits are crushed into the base (x=0)
    X = 0; cs = [cookie() for _ in range(5)]
    for i, (c, (x, y, z, rx, ry)) in enumerate(zip(cs, ((-.42, -.2, 0, 0, 0), (.45, -.3, .02, .05, 0), (.02, .42, .05, 0, .06), (-.1, -.15, .14, .09, -.05), (.12, .05, .25, -.06, .1)))):
        c.parent = B; c.rotation_euler = (rx, ry, i); t0 = 3+i*2; key(c, 'location', [(1, z+2.2+i*.55), (t0+2, z)], 'QUAD', 'EASE_IN', 2); c.location.x = x; c.location.y = y; show(c, 1, 17)
    bs = base(); bs.parent = B; show(bs, 17)
    for f, a, b in ((17, .9, .75), (20, .96, 1.25), (32, .96, 1.25), (35, 1, .9), (39, 1, 1.03), (43, 1, 1)): bs.scale = (a, a, b); bs.keyframe_insert('scale', frame=f)
    burst(X, ZB+.1, 16, 46, BISC, .6); burst(X, ZB+.2, 34, 22, BISC, .9, (.04, .12), (.03, .08), (.02, .05))
    pr = bpy.data.objects.new('press', None); sc.collection.objects.link(pr)
    for o in [cyl((0, 0, .15), 1.04, .3, CHROME, n=72), torus((0, 0, .32), .8, .06, RED), cyl((0, 0, .6), .34, .7, RED), torus((0, 0, .9), .34, .04, GOLDM), poly([(0, 0, .8), (0, 0, 8)], .16, CHROME)]: o.parent = pr
    pr.location = (X, YB, 0); key(pr, 'location', [(1, ZB+2.9), (11, ZB+2.9), (16, ZB+.16), (18, ZB+.16), (25, ZB+1.5), (30, ZB+1.5), (34, ZB+.2), (37, ZB+.2), (50, ZB+3.6)], idx=2)
    box((X, 2.0, .75), (4.4, 1.5, 1.5), RED, .12); box((X, 2.0, 1.55), (4.5, 1.6, .1), CREAM, .03)
    for x, k, s in ((-1.45, 7, 1.15), (1.5, 5, 1.1)):
        for i in range(k): c = cookie(.56*s); c.location = (X+x+R(-.05, .05), 2.0+R(-.05, .05), 1.6+i*.115); c.rotation_euler.z = R(0, 6)
    for a, p in ((.25, (-.3, 2.3, 2.35)), (-.3, (.45, 2.1, 2.2))): c = cookie(.72); c.location = (X+p[0], p[1], p[2]); c.rotation_euler = (pi/2-.15, a, 0)

    # ===== 2. cream cheese is poured (x=6)
    X = 6; ck = cake(CAKE); ck.parent = B; ck.location.z = Zs['cake']; show(ck, 101)
    for f, a, b in ((101, .15, .1), (110, .62, .2), (118, .93, .38), (138, 1, 1), (141, 1.01, .96), (146, 1, 1.01), (149, 1, 1)): ck.scale = (a, a, b); ck.keyframe_insert('scale', frame=f)
    nz = nozzle(X, CRM, 98, 138, 0); N0 = ZB+2.15
    nz.location = (X, YB, N0+2.4); nz.keyframe_insert('location', frame=84)
    for f in range(98, 138, 2): a = (f-98)*.33; r = .34*min(1, (f-98)/10)*min(1, (138-f)/8); nz.location = (X+r*cos(a), YB+r*sin(a), N0); nz.keyframe_insert('location', frame=f)
    nz.location = (X, YB, N0+2.8); nz.keyframe_insert('location', frame=150)
    box((X, 2.1, .6), (4.4, 1.6, 1.2), CREAM, .12); box((X, 2.1, 1.25), (4.5, 1.7, .1), GOLDM, .03)
    lathe([(0, 0), (.75, .0), (1.0, .25), (1.08, .8), (1.02, 1.05), (1.1, 1.12), (1.04, 1.15), (.95, 1.05), (.98, .85), (0, .8)], CHROME, (X-.95, 2.1, 1.3), n=72)
    w_ = inst(WM, (X-.95, 2.1, 2.1), 4.6); w_.scale.z = 3.4
    def brick(x, y, z, rz): o = box((x, y, z), (1.25, .62, .5), CRM, .05, (0, 0, rz)); q = box((x, y, z), (.7, .65, .53), RED, .05, (0, 0, rz))
    for x, y, z, rz in ((1.1, 1.9, 1.56, .08), (1.15, 2.5, 1.56, -.06), (1.15, 2.1, 2.07, -.1), (1.1, 2.2, 2.58, .15)): brick(X+x, y, z, rz)

    # ===== 3. the oven (x=12)
    X = 12; cr_ = [n for n in CAKE.node_tree.nodes if n.type == 'VALTORGB'][0].color_ramp.elements
    for f, hs in ((184, ('#F6DDA4', '#FFF4DC')), (212, ('#EFC57C', '#D98C3A'))):
        for e, h in zip((cr_[0], cr_[3]), hs): e.color = lin(h); e.keyframe_insert('color', frame=f)
    for f, k in ((186, 1), (206, 1.07), (214, 1.0)): ck.scale = (1, 1, k); ck.keyframe_insert('scale', frame=f)
    st = bpy.data.objects.new('lampS', None); sc.collection.objects.link(st); st.location = (X, YB, 0); HL = mat('heat', '#FF9A3C', .5, emit=0)
    for o in [lathe([(.12, 1.0), (.2, .95), (.3, .75), (1.1, .14), (1.24, 0), (1.18, 0), (1.05, .12), (.25, .7), (0, .75)], RED, n=72), torus((0, 0, 0), 1.21, .045, GOLDM), poly([(0, 0, .9), (0, 0, 7)], .07, CHROME)]+[torus((0, 0, .14), r, .035, HL) for r in (.35, .6, .85)]: o.parent = st
    key(st, 'location', [(174, 5.4), (184, 3.55), (210, 3.55), (220, 5.8)], idx=2); he = HL.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f, v in ((180, .4), (187, 9), (208, 9), (216, .4)): he.default_value = v; he.keyframe_insert('default_value', frame=f)
    box((X, 2.05, 2.6), (4.2, 1.7, 5.2), RED, .25); GLW = mat('ovenglow', '#FF7A22', .6, emit=2.2)
    box((X, 1.2, 2.75), (3.3, .1, 2.2), CHROME, .12); box((X, 1.14, 2.75), (2.9, .06, 1.8), GLW, .05); box((X, .98, 4.05), (2.9, .12, .12), GOLDM, .05)
    for s in (-1, 1): box((X+s*1.35, 1.05, 4.05), (.1, .22, .1), GOLDM, .03)
    for zq in (2.3, 3.0): box((X, 1.07, zq), (2.86, .05, .04), DARK, .01)
    for i in range(5): cyl((X-1.4+i*.7, 1.14, 4.65), .19, .16, CREAM if i % 2 else GOLDM, (pi/2, 0, 0)); box((X-1.4+i*.7, 1.04, 4.74), (.04, .05, .16), DARK, .01)
    steam(X-.4, -.6, 2.7, .4, 2.0); steam(X+.5, -.3, 2.7, .4, 2.2)

    # ===== 4. strawberry sauce (x=18)
    X = 18; gz, gk = glaze(); gz.parent = B; gz.location.z = Zs['glaze']; show(gz, 245); key(gk, 'value', [(245, 0), (262, .62), (280, 1)])
    nz = nozzle(X, JAM, 242, 268, 0, CREAM); N0 = ZB+2.25; key(nz, 'location', [(228, N0+2.6), (241, N0), (268, N0), (282, N0+3)], idx=2); nz.location.x, nz.location.y = X, YB
    box((X, 2.1, .6), (4.4, 1.6, 1.2), CREAM, .12); box((X, 2.1, 1.25), (4.5, 1.7, .1), GOLDM, .03)
    for dx, m_, s in ((-1.35, JAM, 1.0), (.0, JAM, 1.25), (1.4, mat('jam2', '#F29A1C', .08, coat=1), 1.0)):
        for pr_, mm in (([(0, 0), (.56, 0), (.64, .08), (.64, 1.15), (.56, 1.35), (0, 1.35)], m_), ([(.5, 1.33), (.56, 1.35), (.6, 1.38), (.6, 1.6), (.54, 1.66), (0, 1.66)], CREAM if m_ is JAM else RED), ([(.652, .35), (.652, .9)], CREAM)): o = lathe(pr_, mm, (X+dx, 2.1, 1.3), n=56); o.scale = (s,)*3
        b_ = inst(BM, (X+dx, 2.1-.66*s, 1.3+.45*s), 1.0*s, (pi, 0, 0)) if m_ is JAM else None
        if b_: b_.location.z += .36*s
    for x, y, r_ in ((-.75, 1.25, .4), (.8, 1.25, 2), (1.0, 1.4, 1.1)): inst(BM, (X+x, y+.15, 1.45), 1.2, (pi/2, 0, r_))

    # ===== 5. whipped cream and berries (x=24)
    X = 24; wh, bg_, md, cw = whips(), berries(), middle(), crown()
    drop(wh, 308, Zs['whip'], 5, 9, .3); drop(md, 316, Zs['mid'], 5, 9, .1); drop(bg_, 323, Zs['berry'], 5, 9, .1); drop(cw, 331, Zs['crown'], 5, 9, .12)
    for f in (308, 316, 323, 331): squash(bs, f, .05)
    for o, f in ((wh, 299), (md, 307), (bg_, 314), (cw, 322)): show(o, f)
    def crate(x, y, z, w, d, h, tilt=0):
        e = bpy.data.objects.new('crate', None); sc.collection.objects.link(e); e.location = (x, y, z); e.rotation_euler.x = tilt; ps = [box((0, 0, h*.35), (w, d, .05), DARK, .01)]
        for k in range(3): q = h*(k+.5)/3; ps += [box((0, -d/2, q), (w, .06, h/3-.05), WOOD, .015), box((0, d/2, q), (w, .06, h/3-.05), WOOD, .015), box((-w/2, 0, q), (.06, d, h/3-.05), WOOD, .015), box((w/2, 0, q), (.06, d, h/3-.05), WOOD, .015)]
        for o in ps: o.parent = e
        return e
    o = lathe([(0, -.3), (.05, -.28), (.09, -.24), (.2, -.14), (.235, 0), (.2, .14), (.09, .24), (.05, .28), (0, .3)], LEM, n=32); LM = o.data; bpy.data.objects.remove(o)
    def fill(x, y, z, w, d, me, st_, s, lay_=2, tilt=.45, flat=True):
        c = crate(x, y, z, w, d, .5, tilt)
        for lay in range(lay_):
            for i in range(int(w/st_)):
                for j in range(int(d/st_)): o = inst(me, (-w/2+st_*(i+.5)+(lay*.4)*st_*.5+R(-.03, .03), -d/2+st_*(j+.5)+R(-.03, .03), .40+lay*st_*.5), s*R(.92, 1.08), (R(-.7, .7)+(pi/2 if flat else 0), R(-.5, .5), R(0, 6))); o.parent = c
    for zc, yc in ((.9, 1.5), (2.35, 2.2)): box((X, yc+.1, zc-.47), (4.4, 1.2, .1), WOOD, .02)
    for sx in (-2.1, 2.1): box((X+sx, 2.2, 1.4), (.14, 1.2, 2.8), WOOD, .03)
    fill(X-1.05, 2.05, 2.05, 1.9, 1.0, BM, .36, 1.15, 3); fill(X+1.05, 2.05, 2.05, 1.9, 1.0, LM, .46, .95); fill(X-1.05, 1.75, .85, 1.9, .9, BLUM, .17, 1.15, 3, .3); fill(X+1.05, 1.75, .85, 1.9, .9, BM, .36, 1.1, 2, .3)
    for i in range(12):
        w = 4.8/12; v = [(-w/2, 0, 0), (w/2, 0, 0), (w/2, -1.5, -.7), (-w/2, -1.5, -.7), (-w/2, -1.5, -.95), (0, -1.5, -1.05), (w/2, -1.5, -.95)]; o = add('awn', v, [(0, 1, 2, 3), (3, 2, 6, 5, 4)], (RED if i % 2 else CREAM), False, (X-2.4+w*(i+.5), 2.7, 5.5)); o.modifiers.new('s', 'SOLIDIFY').thickness = .04
    for sx in (-2.3, 2.3): cyl((X+sx, 1.35, 2.45), .05, 4.9, GOLDM)

    # ===== 6. the first slice (x=30)
    X = 30; CF = 366; mn, sl = cut()
    for o in (mn, sl): o.parent = B; show(o, CF)
    for o in (bs, ck, gz, wh, bg_, md, cw):
        for q in o.children_recursive: q.hide_render = True; q.keyframe_insert('hide_render', frame=CF)
    for f, k in ((364, 0), (367, .05), (372, -.015), (377, 0)): mn.scale = (1+k*.4, 1+k*.4, 1-k); mn.keyframe_insert('scale', frame=f)
    key(sl, 'location', [(1, 0), (373, 0), (386, -.5)], idx=1)
    kn = bpy.data.objects.new('knife', None); sc.collection.objects.link(kn); kn.location = (X, YB, 0); top = ZB+Zs['crown']
    for a in (A0, A1):                                                 # two blades meeting at the centre, like a portion cutter
        L_ = 1.22; v = [(.3, 0, 0), (L_, 0, .1), (L_, 0, 1.95), (.3, 0, 1.95)]; o = add('blade', v, [(0, 1, 2, 3)], CHROME, False, rot=(0, 0, a)); q = o.modifiers.new('s', 'SOLIDIFY'); q.thickness = .035; q.offset = 0; o.parent = kn
        o = box((L_/2*cos(a), L_/2*sin(a), 2.0), (L_+.1, .16, .2), RED, .05, (0, 0, a)); o.parent = kn
    for o in [cyl((0, 0, 2.15), .2, .5, GOLDM), poly([(0, 0, 2.2), (0, 0, 8)], .12, CHROME)]: o.parent = kn
    key(kn, 'location', [(1, top+2.2), (357, top+1.5), (364, ZB+.06), (369, ZB+.06), (380, top+2.6)], idx=2)
    BU = [mat('bulb%d' % i, '#FFD98A', .4, emit=1) for i in range(2)]
    for s in (-1, 1): box((X+s*1.85, 1.3, 2.9), (.4, .6, 5.8), RED, .1); box((X+s*1.85, 1.3, .1), (.7, .9, .2), GOLDM, .04)
    box((X, 1.0, 5.6), (4.3, 1.5, .9), RED, .15); box((X, 1.0, 5.13), (4.35, 1.55, .08), GOLDM, .02)
    for i, m_ in enumerate(BU):
        s_ = m_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        for f in range(330, 400, 6): s_.default_value = 10 if (f//6+i) % 2 else .5; s_.keyframe_insert('default_value', frame=f)
    bl_ = lathe([(.085*sin(pi*i/14), -.085*cos(pi*i/14)) for i in range(15)], BU[0], n=20); m0 = bl_.data; m1 = m0.copy(); m1.materials[0] = BU[1]; bpy.data.objects.remove(bl_)
    for i in range(13): inst((m0, m1)[i % 2], (X-1.9+.3167*i, .2, 5.6))
    for s in (-1, 1):
        for i in range(12): inst((m0, m1)[i % 2], (X+s*1.85, .97, .7+.38*i))
    burst(X, ZB+.9, 365, 24, CRM, .9, (.05, .14), (.04, .09), (.015, .035))
    poly([(43.9, 2.75, 7.75), (52, 2.75, 7.75)], .09, CHROME); poly([(43.9, 2.75, 7.45), (52, 2.75, 7.45)], .05, CREAM)

    # ===== 7. hero (x=42)
    X = 42
    cyl((X, .2, .3), 2.5, .6, RED, bv=.08, n=96); cyl((X, .2, .64), 2.35, .1, GOLDM, bv=.03, n=96)
    lathe([(0, 0), (.7, 0), (.5, .06), (.2, .14), (.2, .22), (1.35, .3), (1.5, .34), (1.52, .38), (1.48, .4), (0, .36)], PORC, (X-.1, .1, .69), n=96).scale = (1.13, 1.13, 1)
    def place(e, name): e.scale = (1.3,)*3; e.location = (X-.1, .1, 1.05); e.name = name; return e
    hk, _ = whole(); place(hk, 'hookcake')
    for q in hk.children_recursive: q.hide_render = True
    mn2, sl2 = cut(); sl2.location.y = -.24; hb = place(group('hero', [mn2, sl2]), 'hero'); key(hb, 'rotation_euler', [(395, -.95), (480, .35)], 'LINEAR', idx=2)
    MC = [mat('mac%d' % i, h, .6, bump=.1, bscale=30) for i, h in enumerate(('#F08FA4', '#F6DE9A', '#A9CF8E'))]
    def macaron(x, y, z, m, r=.34, rot=(0, 0, 0)):
        g = [lathe([(0, 0), (.8*r, 0), (r, .04), (1.04*r, .07), (.99*r, .09), (.95*r, .17), (.7*r, .24), (0, .26)], m, (0, 0, .07), n=44), lathe([(0, 0), (.8*r, 0), (r, -.04), (1.04*r, -.07), (.99*r, -.09), (.95*r, -.17), (.7*r, -.24), (0, -.26)], m, (0, 0, -.0), n=44), cyl((0, 0, .035), r*.93, .09, CRM, n=44)]; e = group('mac', g, (x, y, z)); e.rotation_euler = rot; return e
    fx_, fy = X+1.3, -1.35
    for i in range(3): macaron(fx_+R(-.04, .04), fy+R(-.03, .03), .95+i*.53, MC[i], .36)
    macaron(fx_-.72, fy-.42, 1.02, MC[1], .33, (1.15, .2, .3))
    for x, y, r_ in ((-1.15, -1.35, .5), (-.75, -1.62, 2.4)): inst(BM, (X+x, y, .84), 1.25, (pi/2, 0, r_))
    for x, y in ((-.42, -1.8), (-1.5, -1.05), (.12, -1.85)): inst(BLUM, (X+x, y, .77), 1.15)
    cx_, cy_ = X-1.45, 1.15; MILK = mat('shake', '#F7A9B8', .3, coat=.3)
    lathe([(0, 0), (.34, 0), (.36, .05), (.1, .12), (.1, .3), (.42, .5), (.56, 1.75), (.56, 1.85)], MILK, (cx_, cy_, .7), n=56); w_ = inst(WM, (cx_, cy_, 2.5), 2.7); inst(BM, (cx_, cy_, 3.15), 1.1); poly([(cx_+.2, cy_, 2.5), (cx_+.45, cy_-.05, 3.7)], .05, CHERRY)
    ck_ = cookie(.17)
    for i in range(22):
        a = R(0, 2*pi); q = R(1.5, 2.4); k_ = random.choice((0, 0, 1, 2)); o = inst(BM, (0, 0, 0), .9) if k_ == 0 else (inst(BLUM, (0, 0, 0), 1.1) if k_ == 1 else cookie(.17)); per = R(120, 180); f0 = 395-R(0, per)
        o.name = 'fall'; o.location = (X+q*cos(a), .3+abs(q*sin(a))*.9, 0); key(o, 'location', [(f0, 8.6), (f0+per, .8)], 'LINEAR', idx=2, cyc=True); key(o, 'rotation_euler', [(f0, 0), (f0+per, R(5, 9))], 'LINEAR', idx=0, cyc=True)
    for o in list(ck_.children)+[ck_]: bpy.data.objects.remove(o)
    # cake fridge that fills the wall during the last camera move
    X = 35.9; GLOW = mat('fridge', '#FFF1D2', .5, emit=.9)
    box((X, 1.7, 2.9), (3.3, 1.5, 5.6), RED, .25); box((X, .93, 2.75), (2.8, .06, 4.3), GLOW, .02); box((X, .93, 5.3), (2.8, .08, .5), CREAM, .03)
    for s in (-1, 1): box((X+s*1.45, .9, 2.75), (.1, .14, 4.5), GOLDM, .02)
    for j in range(4):
        z = .72+j*1.08; box((X, .7, z-.04), (2.8, .5, .07), CHROME, .02)
        for i in range(3):
            x = X-.9+.9*i; m_ = (CAKEF, MC[0], MC[2], CRM)[(i+j) % 4]; cyl((x, .66, z+.2), .36, .36, m_, bv=.04, n=40); cyl((x, .66, z+.4), .37, .05, (JAM, CRM, RED)[(i*2+j) % 3], bv=.02, n=40); inst(BM, (x, .66, z+.42), .75)

    # ---------- light and camera
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; bgd = W.node_tree.nodes.get('Background') or W.node_tree.nodes.new('ShaderNodeBackground'); bgd.inputs[0].default_value = lin('#FFF0E6'); bgd.inputs[1].default_value = .5
    tgt = bpy.data.objects.new('tgt', None); rig = bpy.data.objects.new('rig', None); [sc.collection.objects.link(o) for o in (tgt, rig)]
    def area(loc, size, e, col, look=(0, 0, 2.4)):
        l = bpy.data.lights.new('a', 'AREA'); l.size = size; l.energy = e; l.color = lin(col)[:3]; o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.parent = rig; o.location = loc; o.rotation_euler = (Vector(look)-Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    area((-4.5, -5, 8), 2.6, 800, '#FFE9CC'); area((5, -5.5, 3.6), 4, 270, '#FFD9C8'); area((3, 2.0, 8.5), 2, 420, '#FFF6EA')
    hl = bpy.data.lights.new('h', 'POINT'); hl.color = lin('#FFA04A')[:3]; hl.shadow_soft_size = .4; ho = bpy.data.objects.new('h', hl); sc.collection.objects.link(ho); ho.location = (12, YB, 3.45); ho.visible_camera = ho.visible_glossy = False
    for f, v in ((180, 0), (187, 75), (208, 75), (216, 0)): hl.energy = v; hl.keyframe_insert('energy', frame=f)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.sensor_fit = 'VERTICAL'; cam.data.sensor_height = 36; cam.data.lens = 42
    t = cam.constraints.new('TRACK_TO'); t.target = tgt; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
    cam.data.dof.use_dof = True; cam.data.dof.focus_object = tgt; cam.data.dof.aperture_fstop = 1.4
    P = [(1, (0, 0, 2.5), (.3, -5.4, 1.6)), (16, (0, 0, 2.45), (.4, -6.2, 1.8)), (36, (0, 0, 2.6), (.4, -6.8, 1.9)), (62, (.1, 0, 2.7), (.6, -6.4, 2.0)),
     (86, (6, 0, 3.0), (-.6, -7.4, 1.9)), (122, (6, 0, 2.9), (.3, -6.8, 2.0)), (146, (6, 0, 2.7), (.5, -6.2, 1.9)),
     (168, (12, 0, 2.9), (-.5, -6.8, 1.5)), (212, (12, -.1, 2.7), (.4, -5.7, 1.3)),
     (236, (18, 0, 2.9), (-.5, -6.8, 2.2)), (280, (18, -.1, 2.6), (.4, -5.5, 2.0)),
     (302, (24, 0, 3.0), (-.5, -7.0, 1.9)), (334, (24, -.1, 2.8), (.4, -6.1, 1.9)),
     (356, (30, 0, 3.0), (.1, -7.2, 1.9)), (384, (30, -.2, 2.6), (.5, -6.0, 1.9)), (412, (42, 0, 2.75), (-.9, -8.6, 1.9)), (480, (42, 0, 2.65), (.7, -7.8, 1.6))]
    for f, a, o in P:
        tgt.location = a; cam.location = Vector(a)+Vector(o); rig.location = (a[0], 0, 0); [q.keyframe_insert('location', frame=f) for q in (tgt, cam, rig)]
    for o in (tgt, cam, rig):
        for fc in curves(o):
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y = 1080, 1920; r.use_persistent_data = True; r.use_motion_blur = True; r.motion_blur_shutter = .35
    c = sc.cycles; c.samples = 24; c.use_adaptive_sampling = True; c.adaptive_threshold = .04; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 4; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = .35
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/cake.blend', compress=True); print('OBJ', len(bpy.data.objects))
