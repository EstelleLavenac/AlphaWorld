# Kit « Vallée des Sons » : pièces de décor modélisées à l'échelle du jeu (1 unité = 1 m, Z vers le haut).
import bpy, bmesh, math, random, os
from mathutils import Vector

OUT = 'C:/Users/Estelle/Documents/Lettrins-3D'
COL = 'Vallee'

def lin(h):
    h = h.lstrip('#'); c = [int(h[i:i+2], 16)/255 for i in (0, 2, 4)]
    return [(x/12.92 if x <= .04045 else ((x+.055)/1.055)**2.4) for x in c]
def mat(name, hexc, rough=.85, emit=0.0, metal=0.0):
    m = bpy.data.materials.get('v_'+name) or bpy.data.materials.new('v_'+name)
    try: m.use_nodes = True
    except Exception: pass
    b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value = (*lin(hexc), 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(hexc), 1); b.inputs['Emission Strength'].default_value = emit
    m.diffuse_color = (*lin(hexc), 1); return m

class S: pass
X = S()
def link(o):
    for c in o.users_collection: c.objects.unlink(o)
    X.col.objects.link(o); return o
def act(o):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
def apply_mods(o):
    act(o)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def tex(name, size, kind='CLOUDS'):
    t = bpy.data.textures.get(name) or bpy.data.textures.new(name, kind)
    if kind == 'CLOUDS': t.noise_scale = size; t.noise_depth = 2
    return t
def rocky(o, vox=.15, disp=.35, size=.9, smooth=4, dec=None):
    act(o)
    r = o.modifiers.new('rm', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox
    d = o.modifiers.new('dp', 'DISPLACE'); d.texture = tex(f'cl_{size}', size); d.strength = disp; d.texture_coords = 'GLOBAL'
    if smooth: s = o.modifiers.new('sm', 'SMOOTH'); s.factor = .7; s.iterations = smooth
    if dec: dc = o.modifiers.new('dc', 'DECIMATE'); dc.ratio = dec
    apply_mods(o); bpy.ops.object.shade_smooth(); return o
def soft(o, vox=.1, smooth=6, dec=None):
    act(o)
    r = o.modifiers.new('rm', 'REMESH'); r.mode = 'VOXEL'; r.voxel_size = vox
    s = o.modifiers.new('sm', 'SMOOTH'); s.factor = .8; s.iterations = smooth
    if dec: dc = o.modifiers.new('dc', 'DECIMATE'); dc.ratio = dec
    apply_mods(o); bpy.ops.object.shade_smooth(); return o
def setmat(o, m):
    o.data.materials.clear(); o.data.materials.append(m); return o
def sphere(loc, r, sc=(1,1,1), seg=24):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg//2, radius=r, location=loc); o = bpy.context.active_object; o.scale = sc; link(o); return o
def ico(loc, r, sub=1, sc=(1,1,1)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=loc); o = bpy.context.active_object; o.scale = sc; link(o); return o
def cyl(loc, r, h, verts=24, r2=None, rot=(0,0,0)):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=h, location=loc, rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=h, location=loc, rotation=rot)
    o = bpy.context.active_object; link(o); return o
def box(loc, dims, rot=(0,0,0), bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.active_object; o.scale = dims; link(o)
    act(o); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bev:
        b = o.modifiers.new('bv', 'BEVEL'); b.width = bev; b.segments = 3; apply_mods(o)
    return o
def torus(loc, R, r, rot=(0,0,0), half=None, segs=(48,14)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=segs[0], minor_segments=segs[1], location=(0,0,0))
    o = bpy.context.active_object
    if half:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,0), plane_no=half, clear_outer=True)
        bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(o.data); bm.free()
    o.location = loc; o.rotation_euler = rot; link(o); return o
def join(objs, name):
    objs = [o for o in objs if o]
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; bpy.ops.object.join(); o = bpy.context.active_object; o.name = name; return o
def asset(name, objs):
    root = bpy.data.objects.new('v_'+name, None); X.col.objects.link(root)
    for o in objs:
        if o.parent is None: o.parent = root
    return root
def clip_bottom(o, z=0):
    bm = bmesh.new(); bm.from_mesh(o.data)
    mw = o.matrix_world; inv = mw.inverted()
    co = inv @ Vector((0,0,z)); no = (inv.to_3x3().transposed() @ Vector((0,0,-1))).normalized()
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=co, plane_no=no, clear_outer=True)
    bm.to_mesh(o.data); bm.free(); return o

# ---------------- pièces ----------------
def arch(name, R, r, thick, col, grass=None, seed=1):
    a = torus((0,0,0), R, r, rot=(math.pi/2,0,0), half=None)
    a.scale = (1, 1, thick); act(a); bpy.ops.object.transform_apply(rotation=True, scale=True)
    rocky(a, vox=.16, disp=.55, size=1.1, smooth=3, dec=.5); clip_bottom(a, -.3); setmat(a, mat(name, col))
    objs = [a]
    if grass:
        g = torus((0,0,0), R, r*1.02, rot=(math.pi/2,0,0)); g.scale = (1,1,thick*1.06); act(g); bpy.ops.object.transform_apply(rotation=True, scale=True)
        rocky(g, vox=.16, disp=.4, size=.9, smooth=4, dec=.5); clip_bottom(g, -100)
        bm = bmesh.new(); bm.from_mesh(g.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,R+r*.35), plane_no=(0,0,-1), clear_outer=True)
        bm.to_mesh(g.data); bm.free(); setmat(g, mat('grass_cap', grass)); objs.append(g)
    return asset(name, objs)

def mesa(name, w, d, layers, lh, cols, top=None, seed=2):
    random.seed(seed); objs = []
    for k in range(layers):
        sh = 1 - k*.12
        b = box((random.uniform(-.4,.4), random.uniform(-.3,.3), lh*k + lh/2), (w*sh, d*sh, lh*1.02), bev=.3)
        rocky(b, vox=.22, disp=.45, size=1.4, smooth=2, dec=.45); setmat(b, mat(f'{name}_l{k%len(cols)}', cols[k % len(cols)])); objs.append(b)
    if top:
        t = box((0,0,lh*layers), (w*(1-(layers-1)*.12)*.96, d*(1-(layers-1)*.12)*.96, .35), bev=.15)
        rocky(t, vox=.2, disp=.2, size=1, smooth=4, dec=.5); setmat(t, mat(f'{name}_top', top)); objs.append(t)
    return asset(name, objs)

def blob_tree(name, h, col, col2, trunk='#8a5a3b', n=14, spread=1.6, flat=1.0, seed=3, coral=False):
    random.seed(seed)
    t = cyl((0,0,h*.3), .22, h*.6, verts=10, r2=.14); setmat(t, mat('trunk', trunk))
    mb = bpy.data.metaballs.new(name+'_mb'); mb.resolution = .14; mb.threshold = .6
    mo = bpy.data.objects.new(name+'_mo', mb); X.col.objects.link(mo)
    for k in range(n):
        e = mb.elements.new(); a = random.uniform(0, 2*math.pi); rr = random.uniform(0, spread)
        e.co = (math.cos(a)*rr, math.sin(a)*rr, h*.68 + random.uniform(-.5, .7)*flat); e.radius = random.uniform(.7, 1.15) * (spread/1.6)
    act(mo); bpy.ops.object.convert(target='MESH'); f = bpy.context.active_object
    if coral: rocky(f, vox=.09, disp=.35, size=.25, smooth=1, dec=.35)
    else: rocky(f, vox=.1, disp=.25, size=.6, smooth=3, dec=.35)
    # deux tons : on colore la moitié haute plus clair
    f.data.materials.clear(); f.data.materials.append(mat(name+'_a', col)); f.data.materials.append(mat(name+'_b', col2))
    zs = [v.co.z for v in f.data.vertices]; zm = (min(zs)+max(zs))/2 + .2
    for p in f.data.polygons: p.material_index = 1 if p.center.z > zm else 0
    return asset(name, [t, f])

def gem_tree(name, h, col):
    t = cyl((0,0,h*.2), .2, h*.4, verts=8, r2=.14); setmat(t, mat('trunk', '#8a5a3b'))
    c = ico((0,0,h*.62), 1, sub=1, sc=(h*.27, h*.27, h*.42)); act(c); bpy.ops.object.transform_apply(scale=True); setmat(c, mat(name, col, .6))
    return asset(name, [t, c])

def observatory():
    objs = []
    b = cyl((0,0,1.2), 2.6, 2.4, verts=32); setmat(b, mat('obs_wall', '#e9edf3', .6)); objs.append(b)
    r = cyl((0,0,2.45), 2.75, .2, verts=32); setmat(r, mat('obs_ring', '#b9c2d2', .5)); objs.append(r)
    d = sphere((0,0,2.5), 2.6, seg=40); bm = bmesh.new(); bm.from_mesh(d.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,0), plane_no=(0,0,-1), clear_outer=True); bm.to_mesh(d.data); bm.free()
    bpy.ops.object.shade_smooth(); setmat(d, mat('obs_dome', '#cfd6e2', .3, metal=.3)); objs.append(d)
    s = box((0,-1.2,3.9), (.6,1.8,2.6), rot=(math.radians(30),0,0), bev=.1); setmat(s, mat('obs_slit', '#3a4258', .6)); objs.append(s)
    tl = cyl((.6,-1.9,4.6), .32, 3.0, verts=16, r2=.24, rot=(math.radians(-55),0,math.radians(15))); setmat(tl, mat('brass', '#d2a64e', .35, metal=.6)); objs.append(tl)
    dr = box((0,-2.55,.9), (.9,.2,1.6), bev=.15); setmat(dr, mat('door', '#6b4a35', .7)); objs.append(dr)
    for k in range(6):
        a = k/6*2*math.pi+.5; w = box((math.cos(a)*2.58, math.sin(a)*2.58, 1.5), (.35,.08,.6), rot=(0,0,a+math.pi/2), bev=.05); setmat(w, mat('win_warm', '#ffcf7a', .5, emit=2)); objs.append(w)
    return asset('observatory', objs)

def library():
    objs = []
    for k, (r, h) in enumerate([(4.4,.35),(4.0,.35),(3.6,.35)]):
        st = cyl((0,0,h*k+h/2), r, h, verts=40); setmat(st, mat('lib_stone', '#e3d8c3', .8)); objs.append(st)
    core = cyl((0,0,1.05+3.2), 2.5, 6.4, verts=40); setmat(core, mat('lib_core', '#efe4cf', .7)); objs.append(core)
    for k in range(10):
        a = k/10*2*math.pi
        c = cyl((math.cos(a)*3.15, math.sin(a)*3.15, 1.05+3.1), .2, 6.2, verts=12); setmat(c, mat('lib_col', '#f6eedc', .6)); objs.append(c)
        cap = box((math.cos(a)*3.15, math.sin(a)*3.15, 7.2), (.5,.5,.18), bev=.04); setmat(cap, mat('lib_col', '#f6eedc', .6)); objs.append(cap)
        if k % 2 == 0:
            w = box((math.cos(a+.31)*2.52, math.sin(a+.31)*2.52, 3.6), (.6,.1,1.9), rot=(0,0,a+.31+math.pi/2), bev=.08); setmat(w, mat('win_warm', '#ffcf7a', .5, emit=2.5)); objs.append(w)
    ent = cyl((0,0,7.55), 3.5, .55, verts=40); setmat(ent, mat('lib_stone', '#e3d8c3', .8)); objs.append(ent)
    gr = torus((0,0,7.9), 3.1, .14, segs=(48,8)); setmat(gr, mat('gold', '#e2b14a', .35, metal=.7)); objs.append(gr)
    dm = sphere((0,0,7.85), 3.15, seg=40); bm = bmesh.new(); bm.from_mesh(dm.data)
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,0), plane_no=(0,0,-1), clear_outer=True); bm.to_mesh(dm.data); bm.free()
    dm.scale = (1,1,.75); bpy.ops.object.shade_smooth(); setmat(dm, mat('lib_dome', '#2d4f8e', .4)); objs.append(dm)
    fin = cyl((0,0,10.6), .25, .9, verts=12, r2=.02); setmat(fin, mat('gold', '#e2b14a', .35, metal=.7)); objs.append(fin)
    door = box((0,-2.55,2.2), (1.1,.25,2.4), bev=.2); setmat(door, mat('win_warm', '#ffcf7a', .5, emit=2.5)); objs.append(door)
    for k in range(6):
        sb = box((0,-4.8-k*.55,1.0-k*.18), (2.4,.6,.2), bev=.05); setmat(sb, mat('lib_stone', '#e3d8c3', .8)); objs.append(sb)
    return asset('library', objs)

def bridge_wood():
    objs = []; L = 9.0; n = 14
    for k in range(n):
        y0 = -L/2 + k*L/n; y1 = y0 + L/n; z0 = .9*math.sin(math.pi*(y0+L/2)/L); z1 = .9*math.sin(math.pi*(y1+L/2)/L)
        pl = box((0,(y0+y1)/2,(z0+z1)/2+.55), (3.0, L/n*1.02, .18), rot=(math.atan2(z1-z0, L/n),0,0), bev=.02); setmat(pl, mat('wood', '#b98a5c', .8)); objs.append(pl)
        for sx in (-1,1):
            rl = box((sx*1.45,(y0+y1)/2,(z0+z1)/2+1.35), (.12, L/n*1.02, .12), rot=(math.atan2(z1-z0, L/n),0,0)); setmat(rl, mat('wood_dark', '#8f6542', .8)); objs.append(rl)
            if k % 3 == 0:
                po = box((sx*1.45, y0, z0+.95), (.14,.14,.8)); setmat(po, mat('wood_dark', '#8f6542', .8)); objs.append(po)
    for sx in (-1,1):
        for sy in (-1,1):
            p = box((sx*1.75, sy*(L/2+.2), .9), (.7,.7,1.8), bev=.12); setmat(p, mat('pillar', '#b9bccb', .8)); objs.append(p)
            cap = box((sx*1.75, sy*(L/2+.2), 1.9), (.85,.85,.2), bev=.05); setmat(cap, mat('pillar', '#b9bccb', .8)); objs.append(cap)
            cr = ico((sx*1.75, sy*(L/2+.2), 2.45), .28, sub=0, sc=(1,1,1.8)); setmat(cr, mat('crystal_cyan', '#7ff2ff', .15, emit=3)); objs.append(cr)
    for sy in (-1,1):
        ab = box((0, sy*(L/2-.3), .3), (3.4,1.6,.8), bev=.15); rocky(ab, vox=.12, disp=.15, size=.6, smooth=2); setmat(ab, mat('pillar', '#b9bccb', .8)); objs.append(ab)
    return asset('bridge_wood', objs)

def bridge_stone():
    b = box((0,0,1.6), (3.6, 10, 3.2), bev=.2)
    c = cyl((0,0,-.2), 3.0, 8, verts=40, rot=(0, math.pi/2, 0))
    bo = b.modifiers.new('arch', 'BOOLEAN'); bo.object = c; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
    act(b); apply_mods(b); bpy.data.objects.remove(c, do_unlink=True)
    rocky(b, vox=.12, disp=.18, size=.7, smooth=1, dec=.5); setmat(b, mat('bridge_stone', '#8f97b2', .85))
    objs = [b]
    for sx in (-1,1):
        w = box((sx*1.65,0,3.45), (.35,10,.5), bev=.1); setmat(w, mat('bridge_stone2', '#a3abc4', .85)); objs.append(w)
    return asset('bridge_stone', objs)

def fountain():
    objs = []
    o = cyl((0,0,.4), 3.0, .8, verts=40); setmat(o, mat('plaza_stone', '#c9c2b4', .8)); objs.append(o)
    rim = torus((0,0,.82), 2.95, .22, segs=(48,10)); setmat(rim, mat('plaza_rim', '#d9d2c4', .7)); objs.append(rim)
    gr = cyl((0,0,.84), 2.7, .1, verts=40); setmat(gr, mat('grass_cap', '#6cbf5a', .9)); objs.append(gr)
    w = cyl((0,0,.9), 2.0, .1, verts=40); setmat(w, mat('water', '#5fd3ef', .1, emit=.3)); objs.append(w)
    ped = cyl((0,0,1.1), .9, .5, verts=16); setmat(ped, mat('plaza_rim', '#d9d2c4', .7)); objs.append(ped)
    random.seed(9)
    for k in range(6):
        a = k/6*2*math.pi; tilt = .35 if k else 0; r = 0 if k == 0 else .35
        h = 2.4 if k == 0 else random.uniform(1.0, 1.6)
        c = ico((math.cos(a)*r, math.sin(a)*r, 1.35+h*.45), .32 if k else .45, sub=0, sc=(1,1,h*1.1)); c.rotation_euler = (math.cos(a)*tilt, math.sin(a)*tilt, 0)
        setmat(c, mat('crystal_cyan', '#7ff2ff', .15, emit=3)); objs.append(c)
    return asset('fountain', objs)

def pedestal():
    a = cyl((0,0,.25), .95, .5, verts=8); setmat(a, mat('ped', '#bdb8cc', .8))
    b = cyl((0,0,.62), .7, .25, verts=8); setmat(b, mat('ped', '#bdb8cc', .8))
    random.seed(4); rs = []
    for k in range(4):
        ang = k*1.6+.3; r = ico((math.cos(ang)*1.05, math.sin(ang)*1.05, .12), .22, sub=1); setmat(r, mat('ped_dark', '#9a96ad', .9)); rs.append(r)
    return asset('pedestal', [a, b]+rs)

def lamp():
    p = cyl((0,0,1.7), .08, 3.4, verts=10); setmat(p, mat('iron', '#2f3446', .5, metal=.4))
    base = cyl((0,0,.15), .25, .3, verts=10, r2=.12); setmat(base, mat('iron', '#2f3446', .5, metal=.4))
    arm = box((.35,0,3.15), (.75,.06,.06)); setmat(arm, mat('iron', '#2f3446', .5, metal=.4))
    lt = box((0,0,3.55), (.32,.32,.45), bev=.04); setmat(lt, mat('lamp_glow', '#ffd98a', .4, emit=3))
    cap = cyl((0,0,3.85), .26, .2, verts=4, r2=.02); setmat(cap, mat('iron', '#2f3446', .5, metal=.4))
    bn = box((.45,0,2.45), (.55,.05,1.25), bev=.02); setmat(bn, mat('banner', '#3557a8', .8))
    em = cyl((.45,-.04,2.6), .14, .02, verts=16, rot=(math.pi/2,0,0)); setmat(em, mat('gold', '#e2b14a', .35, metal=.7))
    return asset('lamp', [p, base, arm, lt, cap, bn, em])

def bench():
    s = box((0,0,.5), (2.0,.6,.12), bev=.03); setmat(s, mat('wood', '#b98a5c', .8))
    l = [box((sx*.75,0,.22), (.18,.5,.45), bev=.03) for sx in (-1,1)]
    for o in l: setmat(o, mat('ped', '#bdb8cc', .8))
    return asset('bench', [s]+l)

def leafy(name='plant', col='#2f7d5a', n=8, size=1.0):
    objs = []
    for k in range(n):
        a = k/n*2*math.pi
        lf = sphere((math.cos(a)*.42*size, math.sin(a)*.42*size, .32*size), 1, sc=(.16*size, .5*size, .05*size), seg=16)
        lf.rotation_euler = (math.radians(-38), 0, a - math.pi/2); setmat(lf, mat(name, col, .7)); objs.append(lf)
    return asset(name, objs)

def boulder(name, col, seed=5):
    o = ico((0,0,.55), 1, sub=3, sc=(1.4,1.1,.85)); act(o); bpy.ops.object.transform_apply(scale=True)
    d = o.modifiers.new('dp','DISPLACE'); d.texture = tex(f'b{seed}', .8); d.strength = .25; apply_mods(o); bpy.ops.object.shade_smooth()
    setmat(o, mat(name, col, .9)); return asset(name, [o])

def crystal_big(name, col):
    o = ico((0,0,1.6), .9, sub=0, sc=(1,1,2)); setmat(o, mat(name, col, .2, emit=.6))
    b = ico((0,0,.2), .7, sub=1, sc=(1.2,1.2,.4)); setmat(b, mat('ped_dark', '#9a96ad', .9))
    return asset(name, [o, b])

def mountain(name, r, h, seed=7):
    random.seed(seed)
    bpy.ops.mesh.primitive_cone_add(vertices=48, radius1=r, radius2=0, depth=h, location=(0,0,h/2)); o = bpy.context.active_object; link(o)
    act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.subdivide(number_cuts=6); bpy.ops.object.mode_set(mode='OBJECT')
    d = o.modifiers.new('dp','DISPLACE'); d.texture = tex(f'm{seed}', r*.25); d.strength = r*.18; d.texture_coords = 'GLOBAL'
    sm = o.modifiers.new('sm','SMOOTH'); sm.iterations = 3; apply_mods(o); bpy.ops.object.shade_smooth()
    o.data.materials.clear(); o.data.materials.append(mat('mount', '#8f9fc4', .9)); o.data.materials.append(mat('snow', '#f4f7fc', .6))
    for p in o.data.polygons: p.material_index = 1 if p.center.z > h*.62 else 0
    return asset(name, [o])

def build_all():
    for c in list(bpy.data.collections):
        if c.name == COL:
            for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(c)
    X.col = bpy.data.collections.new(COL); bpy.context.scene.collection.children.link(X.col)
    made = []
    made.append(arch('arch_orange', 6.2, 1.7, 1.25, '#e9774f'))
    made.append(arch('arch_stone', 5.6, 1.5, 1.3, '#7f8aa6', grass='#5fae55'))
    made.append(mesa('cliff_orange', 11, 8, 4, 1.5, ['#e5794f','#d9663f','#f0955f','#c95a37']))
    made.append(mesa('cliff_grey', 16, 13, 4, 1.7, ['#8a93ad','#7a849f','#98a1ba'], top='#6cbf5a'))
    made.append(mesa('cliff_purple', 16, 12, 3, 1.6, ['#8b86b8','#7a74a8','#9893c4'], top='#8a7ad0'))
    made.append(observatory()); made.append(library()); made.append(bridge_wood()); made.append(bridge_stone())
    made.append(fountain()); made.append(pedestal()); made.append(lamp()); made.append(bench())
    made.append(blob_tree('tree_coral', 4.6, '#e8603c', '#f58a52', coral=True, seed=11))
    made.append(blob_tree('tree_pink', 4.2, '#e4586e', '#f48a96', coral=True, seed=12))
    made.append(blob_tree('tree_purple', 5.2, '#6f4cc4', '#9a72e6', n=16, spread=2.0, flat=.8, seed=13))
    made.append(blob_tree('tree_teal', 4.8, '#24806e', '#35a088', n=12, spread=1.5, seed=14))
    made.append(gem_tree('tree_gem', 5.0, '#1f8a6a'))
    made.append(leafy('plant', '#2f7d5a', 8, 1.0)); made.append(leafy('plant_teal', '#2a8f86', 7, 1.2))
    made.append(boulder('boulder', '#959bb0', 5)); made.append(boulder('boulder_purple', '#7f78b0', 6))
    made.append(crystal_big('crystal_purple', '#8a5ae0')); made.append(crystal_big('crystal_white', '#e8f6ff'))
    made.append(mountain('mountain', 40, 46, 7)); made.append(mountain('mountain2', 32, 34, 8))
    return [m.name for m in made]

def export():
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.collections[COL].all_objects: o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/vallee_kit.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True)
    return os.path.getsize(f'{OUT}/vallee_kit.glb')

def lineup():
    xs = 0
    for r in [o for o in bpy.data.collections[COL].objects if o.parent is None]:
        pts = [d.matrix_world @ Vector(c) for d in r.children_recursive if d.type == 'MESH' for c in d.bound_box]
        if not pts: continue
        w = max(p.x for p in pts) - min(p.x for p in pts)
        r.location.x = xs + w/2 - (max(p.x for p in pts)+min(p.x for p in pts))/2 + r.location.x; xs += w + 2
    return xs
