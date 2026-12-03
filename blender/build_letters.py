# Lettrins 3D — génère les 26 personnages-lettres en pâte à modeler, chacun avec sa couleur et sa personnalité.
# Usage dans Blender : exec(open(r'C:/Users/Estelle/Documents/Lettrins-3D/build_letters.py',encoding='utf-8').read()); build('A') ou build_all()
import bpy, bmesh, math, os
from mathutils import Vector
from mathutils.bvhtree import BVHTree

OUT = 'C:/Users/Estelle/Documents/Lettrins-3D'
FONT_NOTE = 'corps en métaballes, pas de police'

# ---------- personnalités ----------
L = {
 'A': dict(n='Alma',    c='#e9503b', acc='backpack',  eyes='round',  brows='up',    mouth='open'),
 'B': dict(n='Basile',  c='#e8954a', acc='chef',      eyes='happy',  brows='up',    mouth='grin'),
 'C': dict(n='Capucine',c='#f28bb3', acc='bow',       eyes='round',  brows='up',    mouth='smile', blush=True),
 'D': dict(n='Dino',    c='#43b58a', acc='headband',  eyes='round',  brows='brave', mouth='grin'),
 'E': dict(n='Émile',   c='#3996d2', acc='glasses',   eyes='round',  brows='up',    mouth='o'),
 'F': dict(n='Fifi',    c='#f2c14e', acc='flower',    eyes='happy',  brows='up',    mouth='open', blush=True),
 'G': dict(n='Gus',     c='#3fc1c9', acc='cap',       eyes='wink',   brows='up',    mouth='tongue'),
 'H': dict(n='Hugo',    c='#6c5ce7', acc='cape',      eyes='round',  brows='brave', mouth='smile'),
 'I': dict(n='Iris',    c='#b497e7', acc='beret',     eyes='sleepy', brows='up',    mouth='smile', blush=True),
 'J': dict(n='Jade',    c='#2fa07a', acc='bandana',   eyes='round',  brows='up',    mouth='open'),
 'K': dict(n='Kiki',    c='#ff7a6b', acc='party',     eyes='happy',  brows='up',    mouth='tongue'),
 'L': dict(n='Lulu',    c='#f7ae73', acc='scarf',     eyes='round',  brows='up',    mouth='smile', blush=True),
 'M': dict(n='Mimi',    c='#8ed081', acc='wizard',    eyes='round',  brows='up',    mouth='open'),
 'N': dict(n='Nino',    c='#3e5ba9', acc='nightcap',  eyes='sleepy', brows='flat',  mouth='o'),
 'O': dict(n='Olga',    c='#e8b83f', acc='crown',     eyes='round',  brows='up',    mouth='smile', blush=True),
 'P': dict(n='Pipo',    c='#d94f4f', acc='pirate',    eyes='round',  brows='brave', mouth='grin'),
 'Q': dict(n='Quentin', c='#4db6d0', acc='bowtie',    eyes='round',  brows='shy',   mouth='smile', blush=True),
 'R': dict(n='Roro',    c='#f05d5e', acc='goggles',   eyes='round',  brows='brave', mouth='open'),
 'S': dict(n='Sissi',   c='#3996d2', acc='headphones',eyes='happy',  brows='up',    mouth='open'),
 'T': dict(n='Titi',    c='#3fc1c9', acc='helmet',    eyes='round',  brows='up',    mouth='grin'),
 'U': dict(n='Ulysse',  c='#2e6fb7', acc='sailor',    eyes='round',  brows='up',    mouth='smile'),
 'V': dict(n='Victor',  c='#c98b4f', acc='cowboy',    eyes='wink',   brows='up',    mouth='grin'),
 'W': dict(n='Wanda',   c='#d58be0', acc='wings',     eyes='round',  brows='up',    mouth='open', blush=True),
 'X': dict(n='Xavier',  c='#4a4e69', acc='ninja',     eyes='round',  brows='brave', mouth='smile'),
 'Y': dict(n='Yoyo',    c='#a3d65c', acc='propeller', eyes='happy',  brows='up',    mouth='tongue'),
 'Z': dict(n='Zoé',     c='#8b65cc', acc='sunglasses',eyes='round',  brows='up',    mouth='grin'),
}

# ---------- squelettes des lettres (x horizontal, z vertical) ----------
def arc(cx, cz, rx, rz, a0, a1, n=10):
    pts = [(cx + rx*math.cos(math.radians(a0+(a1-a0)*k/n)), cz + rz*math.sin(math.radians(a0+(a1-a0)*k/n))) for k in range(n+1)]
    return [('c', pts[k], pts[k+1]) for k in range(n)]
SK = {
 'A': [('c',(-.6,.3),(-.12,1.55)),('c',(.6,.3),(.12,1.55)),('b',(0,1.58),.6),('c',(-.45,.7),(.45,.7))],
 'B': [('c',(-.45,.3),(-.45,1.85)),('c',(-.45,1.85),(-.1,1.85)),('c',(-.45,1.07),(-.1,1.07)),('c',(-.45,.3),(-.05,.3))]+arc(-.1,1.46,.5,.39,90,-90)+arc(-.05,.69,.58,.39,90,-90),
 'C': arc(.05,1.08,.62,.78,45,315,14),
 'D': [('c',(-.45,.3),(-.45,1.85)),('c',(-.45,1.85),(-.15,1.85)),('c',(-.45,.3),(-.15,.3))]+arc(-.15,1.08,.62,.78,90,-90,12),
 'E': [('c',(-.45,.3),(-.45,1.85)),('c',(-.45,1.85),(.5,1.85)),('c',(-.45,1.08),(.35,1.08)),('c',(-.45,.3),(.5,.3))],
 'F': [('c',(-.4,.3),(-.4,1.85)),('c',(-.4,1.85),(.55,1.85)),('c',(-.4,1.08),(.4,1.08))],
 'G': arc(.05,1.08,.62,.78,40,325,14)+[('c',(.15,.92),(.62,.92)),('c',(.62,.92),(.6,.55))],
 'H': [('c',(-.5,.3),(-.5,1.85)),('c',(.5,.3),(.5,1.85)),('c',(-.5,1.08),(.5,1.08))],
 'I': [('c',(0,.3),(0,1.85)),('c',(-.38,1.85),(.38,1.85)),('c',(-.38,.3),(.38,.3))],
 'J': [('c',(.35,1.85),(.35,.7)),('c',(-.25,1.85),(.6,1.85))]+arc(-.03,.7,.38,.38,0,-180,8),
 'K': [('c',(-.45,.3),(-.45,1.85)),('c',(-.4,1.0),(.5,1.85)),('c',(-.15,1.25),(.55,.3))],
 'L': [('c',(-.4,.3),(-.4,1.85)),('c',(-.4,.3),(.55,.3))],
 'M': [('c',(-.6,.3),(-.55,1.85)),('c',(.6,.3),(.55,1.85)),('c',(-.55,1.85),(0,.95)),('c',(0,.95),(.55,1.85))],
 'N': [('c',(-.5,.3),(-.5,1.85)),('c',(.5,.3),(.5,1.85)),('c',(-.5,1.85),(.5,.3))],
 'O': arc(0,1.08,.6,.78,0,360,16),
 'P': [('c',(-.45,.3),(-.45,1.85)),('c',(-.45,1.85),(-.05,1.85)),('c',(-.45,1.02),(-.05,1.02))]+arc(-.05,1.43,.55,.41,90,-90),
 'Q': arc(0,1.1,.6,.76,0,360,16)+[('c',(.2,.6),(.65,.22))],
 'R': [('c',(-.45,.3),(-.45,1.85)),('c',(-.45,1.85),(-.05,1.85)),('c',(-.45,1.02),(-.05,1.02)),('c',(-.05,1.02),(.55,.3))]+arc(-.05,1.43,.55,.41,90,-90),
 'S': arc(.02,1.47,.5,.38,25,270,10)+arc(.02,.7,.52,.39,90,-160,10),
 'T': [('c',(-.62,1.85),(.62,1.85)),('c',(0,1.85),(0,.3))],
 'U': [('c',(-.5,1.85),(-.5,.8)),('c',(.5,1.85),(.5,.8))]+arc(0,.8,.5,.48,180,360,8),
 'V': [('c',(-.62,1.85),(0,.32)),('c',(.62,1.85),(0,.32))],
 'W': [('c',(-.75,1.85),(-.38,.32)),('c',(-.38,.32),(0,1.3)),('c',(0,1.3),(.38,.32)),('c',(.38,.32),(.75,1.85))],
 'X': [('c',(-.58,1.85),(.58,.3)),('c',(.58,1.85),(-.58,.3))],
 'Y': [('c',(-.58,1.85),(0,1.08)),('c',(.58,1.85),(0,1.08)),('c',(0,1.08),(0,.3))],
 'Z': [('c',(-.55,1.85),(.55,1.85)),('c',(.5,1.85),(-.5,.3)),('c',(-.55,.3),(.58,.3))],
}
# visage : centre (x,z) et demi-écart des yeux ; pieds : x des pieds
FACE = {'A':(0,1.62,.22),'B':(-.3,1.58,.17),'C':(-.42,1.25,.16),'D':(-.3,1.55,.18),'E':(-.35,1.55,.15),'F':(-.3,1.55,.15),'G':(-.42,1.25,.16),
 'H':(0,1.1,.2),'I':(0,1.45,.15),'J':(.35,1.45,.15),'K':(-.42,1.5,.15),'L':(-.4,1.45,.15),'M':(-.52,1.5,.14),'N':(-.48,1.5,.14),
 'O':(0,1.72,.2),'P':(-.25,1.5,.18),'Q':(0,1.72,.2),'R':(-.25,1.5,.18),'S':(0,1.76,.2),'T':(0,1.83,.22),'U':(-.48,1.45,.14),
 'V':(-.38,1.45,.14),'W':(-.52,1.4,.13),'X':(0,1.08,.2),'Y':(0,1.18,.18),'Z':(0,1.83,.22)}
FEET = {'F':(-.62,-.18),'P':(-.64,-.2),'L':(-.55,.35),'K':(-.55,.45),'A':(-.62,.62),'V':(-.12,.12),'Y':(-.18,.18),'I':(-.3,.3),'T':(-.2,.2),'J':(-.35,.35),'O':(-.35,.35),'Q':(-.35,.35),'S':(-.35,.35),'C':(-.3,.4),'G':(-.3,.4),'U':(-.3,.3)}

def lin(hexc):
    h = hexc.lstrip('#'); rgb = [int(h[i:i+2],16)/255 for i in (0,2,4)]
    return [(c/12.92 if c <= 0.04045 else ((c+0.055)/1.055)**2.4) for c in rgb]
def shade(hexc, f):
    h = hexc.lstrip('#'); rgb = [int(h[i:i+2],16) for i in (0,2,4)]
    return '#' + ''.join('%02x' % max(0, min(255, int(c*f))) for c in rgb)
def mat(name, hexc, rough=.85, emit=0):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = [n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value = (*lin(hexc), 1); b.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*lin(hexc), 1); return m

class Ctx: pass
X = Ctx()
bvhs = []

def link(o):
    for c in o.users_collection: c.objects.unlink(o)
    X.col.objects.link(o); return o
def sel_only(o):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active = o; o.select_set(True)
def blob(name, loc, scale, m, rot=(0,0,0), seg=20, half=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(8,seg//2), radius=1, location=(0,0,0))
    o = bpy.context.active_object; o.name = name
    if half:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,0), plane_no=half, clear_outer=True)
        bmesh.ops.contextual_create(bm, geom=[e for e in bm.edges if e.is_boundary]); bm.to_mesh(o.data); bm.free()
    o.location = loc; o.scale = scale; o.rotation_euler = rot
    link(o); o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def rbox(name, loc, dims, m, bev=.06, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.active_object; o.name = name; o.scale = dims; o.rotation_euler = rot
    link(o); sel_only(o); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    b = o.modifiers.new('bev','BEVEL'); b.width = bev; b.segments = 3; bpy.ops.object.modifier_apply(modifier='bev')
    o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def cyl(name, loc, r, depth, m, rot=(0,0,0), r2=None, verts=24):
    if r2 is None: bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    else: bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object; o.name = name; link(o); o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def torus(name, loc, R, r, m, rot=(0,0,0), half=None, scale=(1,1,1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=28, minor_segments=10, location=(0,0,0))
    o = bpy.context.active_object; o.name = name
    if half:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,0), plane_no=half, clear_outer=True)
        bm.to_mesh(o.data); bm.free()
    o.location = loc; o.rotation_euler = rot; o.scale = scale; link(o); o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o

def make_body(key, m):
    mb = bpy.data.metaballs.new(key+'_meta'); mb.resolution = .045; mb.threshold = .6
    mo = bpy.data.objects.new('body_meta', mb); X.col.objects.link(mo)
    r = .4
    for el in SK[key]:
        if el[0] == 'c':
            a = Vector((el[1][0],0,el[1][1])); b = Vector((el[2][0],0,el[2][1])); d = b-a
            e = mb.elements.new(type='CAPSULE'); e.co = (a+b)/2; e.radius = r; e.size_x = max(.001, d.length/2)
            if d.length > 1e-4: e.rotation = Vector((1,0,0)).rotation_difference(d.normalized())
        else:
            e = mb.elements.new(type='ELLIPSOID'); e.co = (el[1][0],0,el[1][1]); e.radius = el[2]; e.size_y = .85
    sel_only(mo); bpy.ops.object.convert(target='MESH'); body = bpy.context.active_object; body.name = 'body_'+key
    body.scale = (1, 1.15, 1); bpy.ops.object.transform_apply(scale=True)
    if key == 'A':
        cuts = []
        for nm, pts in (('cut_hole', [(-.17,.9),(.17,.9),(0,1.2)]), ('cut_gap', [(-.36,-.2),(.36,-.2),(0,.48)])):
            me = bpy.data.meshes.new(nm); bm = bmesh.new()
            vs = [bm.verts.new((x,-2,z)) for x,z in pts] + [bm.verts.new((x,2,z)) for x,z in pts]
            bm.faces.new(vs[:3][::-1]); bm.faces.new(vs[3:])
            for i in range(3): bm.faces.new([vs[i],vs[(i+1)%3],vs[3+(i+1)%3],vs[3+i]])
            bm.to_mesh(me); c = bpy.data.objects.new(nm, me); X.col.objects.link(c); cuts.append(c)
            bo = body.modifiers.new('b'+nm, 'BOOLEAN'); bo.object = c; bo.operation = 'DIFFERENCE'; bo.solver = 'EXACT'
        sel_only(body)
        for mo_ in list(body.modifiers): bpy.ops.object.modifier_apply(modifier=mo_.name)
        for c in cuts: bpy.data.objects.remove(c, do_unlink=True)
    sel_only(body)
    rm = body.modifiers.new('remesh','REMESH'); rm.mode = 'VOXEL'; rm.voxel_size = .03
    sm = body.modifiers.new('smooth','SMOOTH'); sm.factor = .9; sm.iterations = 5
    bpy.ops.object.modifier_apply(modifier='remesh'); bpy.ops.object.modifier_apply(modifier='smooth')
    dc = body.modifiers.new('dec','DECIMATE'); dc.ratio = .35; bpy.ops.object.modifier_apply(modifier='dec')
    mnz = min(v.co.z for v in body.data.vertices); body.location.z = .16 - mnz; bpy.ops.object.transform_apply(location=True)
    bpy.ops.object.shade_smooth(); body.data.materials.clear(); body.data.materials.append(m)
    return body

def build(key):
    P = L[key]
    for c in list(bpy.data.collections):
        if c.name == 'Lettrin_'+key:
            for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
            bpy.data.collections.remove(c)
    X.col = bpy.data.collections.new('Lettrin_'+key); bpy.context.scene.collection.children.link(X.col)
    C = P['c']
    M = {'body': mat('clay_'+key, C), 'dark': mat('clay_dark_'+key, shade(C,.82)), 'white': mat('eye_white','#fbf7f0',.3),
         'pupil': mat('eye_dark','#2a1c18',.2), 'brow': mat('brow','#4e2c22',.8), 'mouth': mat('mouth','#4e1a1e',.6),
         'tongue': mat('tongue','#f2878a',.6), 'blush': mat('blush','#ff8fa3',.9), 'teeth': mat('teeth','#ffffff',.4)}
    body = make_body(key, M['body'])
    dg = bpy.context.evaluated_depsgraph_get(); bvh = BVHTree.FromObject(body, dg)
    def fy(x, z, d=-.3):
        h = bvh.ray_cast(Vector((x,-5,z)), Vector((0,1,0))); return h[0].y if h[0] else d
    def topz(x):
        h = bvh.ray_cast(Vector((x,0,6)), Vector((0,0,-1))); return h[0].z if h[0] else 1.9
    fx, fz, sep = FACE[key]
    # ----- yeux -----
    kinds = {'round':('round','round'),'happy':('happy','happy'),'sleepy':('sleepy','sleepy'),'wink':('round','happy')}[P['eyes']]
    eyes = []
    for i, sx in enumerate((-1,1)):
        x = fx + sx*sep; y = fy(x, fz); k = kinds[i]; eyes.append((x,y))
        if k in ('round','sleepy'):
            blob(f'eye_{sx}', (x, y+.03, fz), (.12,.05,.145), M['white'])
            blob(f'pupil_{sx}', (x-sx*.012, y-.012, fz-.018), (.075,.035,.092), M['pupil'])
            blob(f'shine_{sx}', (x-sx*.012+.03, y-.042, fz+.02), (.026,.013,.026), M['white'], seg=10)
            if k == 'sleepy': blob(f'lid_{sx}', (x, y-.01, fz+.005), (.13,.065,.155), M['body'], half=(0,0,-1))
        else:
            torus(f'eye_{sx}', (x, y-.005, fz-.02), .075, .022, M['pupil'], rot=(math.pi/2,0,0), half=(0,0,-1))
    # ----- sourcils -----
    tilt = {'up':.25,'flat':0,'brave':-.3,'shy':.45}[P['brows']]
    for sx in (-1,1):
        x = fx + sx*sep; blob(f'brow_{sx}', (x, fy(x, fz+.2)-.005, fz+.2), (.085,.026,.028), M['brow'], rot=(0, sx*tilt, 0), seg=12)
    # ----- bouche -----
    mz = fz - .2; my = fy(fx, mz)
    mo = P['mouth']
    if mo in ('open','tongue','grin'):
        blob('mouth', (fx, my+.012, mz), (.11,.03,.085), M['mouth'], half=(0,0,1))
        if mo == 'grin': rbox('teeth', (fx, my-.012, mz-.012), (.13,.02,.03), M['teeth'], bev=.008)
        else: blob('tongue', (fx, my-.008, mz-.05), (.055,.02,.03), M['tongue'], seg=12)
        if mo == 'tongue': blob('tongue_out', (fx+.03, my-.03, mz-.09), (.05,.03,.05), M['tongue'], seg=12)
    elif mo == 'smile':
        torus('mouth', (fx, my-.008, mz+.02), .085, .02, M['mouth'], rot=(math.pi/2,0,0), half=(0,0,1))
    else:
        blob('mouth', (fx, my-.004, mz), (.04,.02,.05), M['mouth'], seg=12)
    if P.get('blush'):
        for sx in (-1,1):
            x = fx + sx*(sep+.1); blob(f'blush_{sx}', (x, fy(x, mz+.06)+.006, mz+.06), (.06,.01,.035), M['blush'], seg=12)
    # ----- bras & pieds -----
    def side(z, sg):
        for yy in (0, -.15, .15):
            h = bvh.ray_cast(Vector((sg*6, yy, z)), Vector((-sg, 0, 0)))
            if h[0]: return h[0].x
        return sg*.5
    wl, wr = side(1.0, -1), side(1.0, 1)
    for sx, w in ((-1,wl),(1,wr)):
        a = blob('armL' if sx < 0 else 'armR', (w+sx*.06, -.02, 1.0), (.1,.1,.24), M['body'], rot=(0, sx*.45, 0))
        h = blob(f'hand_{sx}', (w+sx*.17, -.05, .8), (.12,.11,.11), M['body']); h.parent = a; h.matrix_parent_inverse = a.matrix_world.inverted()
    fl, fr = FEET.get(key, (-.45,.45))
    for sx, x in ((-1,fl),(1,fr)): blob('footL' if sx < 0 else 'footR', (x, -.1, .11), (.24,.32,.13), M['dark'])
    # ----- accessoire -----
    bvhs.clear(); bvhs.append(bvh)
    accessory(P['acc'], key, fx, fz, sep, eyes, fy, topz, body, M)
    root = bpy.data.objects.new('Lettrin_'+key, None); X.col.objects.link(root)
    for o in X.col.objects:
        if o is not root and o.parent is None: o.parent = root
    return root

def accessory(acc, key, fx, fz, sep, eyes, fy, topz, body, M):
    tz = topz(fx); by = max(v.co.y for v in body.data.vertices)
    def m(n, c, r=.8): return mat(f'acc_{n}', c, r)
    if acc == 'backpack':
        rbox('bag', (0,by+.12,1.1), (1.2,.42,.9), m('yellow','#ebc76a'), bev=.14)
        rbox('bag_pocket', (0,by+.34,.92), (.7,.12,.4), m('yellow','#ebc76a'), bev=.06)
        rbox('bag_flap', (0,by+.15,1.5), (1.05,.48,.22), m('mustard','#d9ab4b'), bev=.08)
        for sx in (-1,1):
            x = sx*.5; rbox(f'strap_{sx}', (x, fy(x,1.25)-.02, 1.25), (.11,.06,.75), m('mustard','#d9ab4b'), bev=.025, rot=(0, sx*-.38, 0))
    elif acc == 'chef':
        cyl('chef_band', (fx,0,tz+.06), .3, .18, m('white','#ffffff'))
        blob('chef_puff', (fx,0,tz+.32), (.38,.38,.28), m('white','#ffffff'))
    elif acc == 'bow':
        c = m('pinkbow','#ff5fa2'); x = fx+.25
        blob('bow_l', (x-.13,0,tz+.05), (.14,.08,.1), c, rot=(0,.3,0)); blob('bow_r', (x+.13,0,tz+.05), (.14,.08,.1), c, rot=(0,-.3,0)); blob('bow_c', (x,0,tz+.05), (.06,.07,.06), c)
    elif acc == 'headband':
        torus('band', (fx,0,fz+.33), .33, .05, m('red','#f05d5e'), scale=(1,1.05,1))
    elif acc == 'glasses':
        c = m('frame','#2a2a3a', .4)
        for (x,y) in eyes: torus(f'lens_{x:.2f}', (x, y-.05, fz), .13, .02, c, rot=(math.pi/2,0,0))
        cyl('bridge', (fx, eyes[0][1]-.05, fz+.02), .015, abs(eyes[1][0]-eyes[0][0])-.26, c, rot=(0, math.pi/2, 0))
    elif acc == 'flower':
        x = fx+.22; z = topz(x)+.03; c = m('petal','#ff7eb6')
        for k in range(5):
            a = k*2*math.pi/5; blob(f'petal_{k}', (x+.11*math.cos(a), -.02, z+.11*math.sin(a)), (.08,.04,.08), c, seg=12)
        blob('flower_c', (x,-.06,z), (.06,.04,.06), m('yellowc','#ffd166'), seg=12)
    elif acc == 'cap':
        c = m('capred','#f05d5e')
        blob('cap', (fx,0,tz), (.34,.34,.2), c, half=(0,0,-1)); rbox('visor', (fx,.32,tz+.02), (.32,.3,.04), c, bev=.02)
    elif acc == 'cape':
        c = m('cape','#f05d5e')
        rbox('cape', (0,by+.06,1.15), (1.15,.05,1.25), c, bev=.04); torus('cape_col', (fx,0,fz-.42), .32, .04, c)
    elif acc == 'beret':
        blob('beret', (fx+.05,0,tz+.03), (.36,.34,.1), m('beret','#4a3f6b')); blob('beret_tip', (fx+.05,0,tz+.13), (.04,.04,.05), m('beret','#4a3f6b'), seg=10)
    elif acc == 'bandana':
        c = m('bandana','#f05d5e'); torus('bandana', (fx,0,fz+.3), .3, .05, c); blob('knot', (fx+.25,.25,fz+.3), (.08,.06,.06), c, seg=12)
    elif acc == 'party':
        cyl('party', (fx+.05,0,tz+.25), .2, .5, m('party','#ffd166'), r2=0); blob('pompom', (fx+.05,0,tz+.52), (.07,.07,.07), m('pom','#3996d2'), seg=12)
    elif acc == 'scarf':
        c = m('scarf','#3fc1c9'); z = fz-.42
        hl = bvhs[0].ray_cast(Vector((-6,0,z)), Vector((1,0,0)))[0]; hr = bvhs[0].ray_cast(Vector((6,0,z)), Vector((-1,0,0)))[0]
        cx = (hl.x+hr.x)/2 if hl and hr else fx; w = (hr.x-hl.x)/2+.05 if hl and hr else .35
        torus('scarf', (cx,0,fz-.42), w, .07, c, scale=(1,.9,1)); rbox('scarf_end', (cx+.15,-.42,fz-.62), (.14,.05,.3), c, bev=.03, rot=(0,.2,0))
    elif acc == 'wizard':
        c = m('wizard','#8b65cc')
        cyl('wiz_brim', (fx,0,tz+.02), .42, .05, c); cyl('wiz_hat', (fx,0,tz+.38), .26, .7, c, r2=.02)
        for k in range(3): blob(f'wiz_star_{k}', (fx-.1+.1*k, -.19+.03*k, tz+.2+.15*k), (.035,.02,.035), m('star','#ffd166'), seg=10)
    elif acc == 'nightcap':
        c = m('nightcap','#9fb4ff'); cyl('nc', (fx,0,tz+.3), .3, .6, c, r2=.04, rot=(0,.5,0)); blob('nc_pom', (fx+.32,0,tz+.5), (.08,.08,.08), m('white','#ffffff'), seg=12)
        cyl('nc_band', (fx,0,tz+.04), .31, .1, m('white','#ffffff'))
    elif acc == 'crown':
        c = m('gold','#ffd166', .35); cyl('crown', (fx,0,tz+.12), .27, .22, c, verts=10)
        for k in range(5):
            a = k*2*math.pi/5; cyl(f'crown_pt_{k}', (fx+.25*math.cos(a), .25*math.sin(a), tz+.3), .06, .16, c, r2=0, verts=8)
        blob('jewel', (fx,-.27,tz+.12), (.05,.03,.05), m('jewel','#f05d5e', .2), seg=12)
    elif acc == 'pirate':
        c = m('pirate','#2a1c18'); (x,y) = eyes[1]
        blob('patch', (x, y-.05, fz), (.13,.03,.13), c); cyl('patch_str', (fx,0,fz+.05), .35, .03, c, rot=(0,-.35,0))
        blob('hat', (fx,0,tz+.05), (.42,.22,.14), c, half=(0,0,-1)); blob('skull', (fx,-.2,tz+.1), (.05,.02,.05), m('white','#ffffff'), seg=10)
    elif acc == 'bowtie':
        c = m('bowtie','#f05d5e'); z = fz-.42; y = fy(fx, z)-.03
        blob('bt_l', (fx-.1,y,z), (.1,.04,.07), c, rot=(0,.3,0)); blob('bt_r', (fx+.1,y,z), (.1,.04,.07), c, rot=(0,-.3,0)); blob('bt_c', (fx,y-.01,z), (.04,.04,.04), c, seg=10)
    elif acc == 'goggles':
        c = m('goggle','#9a6b4f'); g = m('glass','#9fe3f0', .1)
        for (x,y) in eyes: cyl(f'gog_{x:.2f}', (x, y-.03, fz+.28), .1, .08, c, rot=(math.pi/2,0,0)); cyl(f'gl_{x:.2f}', (x, y-.075, fz+.28), .075, .02, g, rot=(math.pi/2,0,0))
        torus('gog_strap', (fx,0,fz+.28), .34, .025, c)
    elif acc == 'headphones':
        c = m('hp','#f7ae73'); d = m('hpd','#3a3a50')
        torus('hp_arc', (fx,0,tz-.02), .38, .04, c, rot=(math.pi/2,0,0), half=(0,0,1))
        for sx in (-1,1): cyl(f'hp_cup_{sx}', (fx+sx*.4,0,tz-.1), .13, .12, d, rot=(0, math.pi/2, 0))
    elif acc == 'helmet':
        blob('helmet', (fx,0,tz-.02), (.4,.38,.3), m('helmet','#f05d5e'), half=(0,0,-1))
        for k in range(3): rbox(f'vent_{k}', (fx-.15+.15*k, -.05, tz+.24), (.06,.3,.04), m('vent','#ffffff'), bev=.015)
    elif acc == 'sailor':
        c = m('white','#ffffff'); cyl('sailor', (fx,0,tz+.1), .3, .2, c); torus('sailor_rim', (fx,0,tz+.02), .3, .06, c); cyl('sailor_band', (fx,0,tz+.13), .305, .05, m('navy','#2e3f7a'))
    elif acc == 'cowboy':
        c = m('cowboy','#8a5a3b'); cyl('cb_brim', (fx,0,tz+.03), .48, .05, c); blob('cb_crown', (fx,0,tz+.18), (.26,.24,.2), c); cyl('cb_band', (fx,0,tz+.1), .255, .05, m('cbband','#2a1c18'))
    elif acc == 'wings':
        c = mat('acc_wing', '#e8f7ff', .2)
        for sx in (-1,1): blob(f'wing_{sx}', (sx*.45, by+.08, 1.35), (.42,.03,.28), c, rot=(0, sx*.5, 0))
    elif acc == 'ninja':
        c = m('ninja','#2a2a3a'); torus('ninja', (fx,0,fz+.02), .34, .08, c, scale=(1,1,1.3)); rbox('ninja_tail', (fx+.3,.35,fz), (.06,.3,.08), c, bev=.02, rot=(0,0,.5))
    elif acc == 'propeller':
        blob('prop_cap', (fx,0,tz), (.3,.3,.16), m('propcap','#3996d2'), half=(0,0,-1)); cyl('prop_axis', (fx,0,tz+.2), .02, .12, m('frame','#2a2a3a'))
        for k in range(2): rbox(f'prop_{k}', (fx,0,tz+.26), (.5,.08,.02), m('prop',['#f05d5e','#ffd166'][k]), bev=.01, rot=(0,0,k*math.pi/2))
    elif acc == 'sunglasses':
        c = m('frame','#2a2a3a', .2)
        for (x,y) in eyes: rbox(f'sg_{x:.2f}', (x, y-.06, fz), (.2,.04,.13), c, bev=.03)
        rbox('sg_bridge', (fx, eyes[0][1]-.06, fz+.03), (abs(eyes[1][0]-eyes[0][0]), .03, .03), c, bev=.01)

def export(key, root):
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.collections['Lettrin_'+key].objects: o.select_set(True)
    bpy.context.view_layer.objects.active = root
    os.makedirs(OUT+'/glb', exist_ok=True)
    bpy.ops.export_scene.gltf(filepath=f'{OUT}/glb/lettrin_{key.lower()}.glb', export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_animations=False)

def build_all(keys=None, do_export=True):
    done = []
    for k in (keys or list(L.keys())):
        r = build(k)
        if do_export: export(k, r)
        done.append(k)
    return done

def lineup(keys=None):
    keys = keys or list(L.keys())
    for i, k in enumerate(keys):
        r = bpy.data.objects.get('Lettrin_'+k)
        if r: r.location = ((i % 7)*2.3 - 6.9, (i//7)*3.0, 0)
