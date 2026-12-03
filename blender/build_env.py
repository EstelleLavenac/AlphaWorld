import bpy, bmesh, mathutils, math, random
from mathutils import Vector
random.seed(4)
OUT='C:/Users/Estelle/Documents/Lettrins-3D/'
sc=bpy.data.scenes['Preview']
bpy.context.window.scene=sc

def mat(name,col,rough=.85,em=None,es=0):
    m=bpy.data.materials.get('e_'+name) or bpy.data.materials.new('e_'+name)
    m.use_nodes=True
    b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    if em:
        b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    return m
def srgb(h):
    h=h.lstrip('#');c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4 for x in c)

def bbx(o):
    bb=[o.matrix_world@Vector(c) for c in o.bound_box]
    return Vector([min(v[i] for v in bb) for i in range(3)]),Vector([max(v[i] for v in bb) for i in range(3)])

for o in list(sc.objects):
    if o.name.startswith('e_') or o.name.startswith('m_') or o.name=='tmp': bpy.data.objects.remove(o)
src=[o for o in sc.objects if o.type=='MESH' and not o.name.startswith('Landscape') and not o.name.startswith('e_') and not o.name.startswith('m_')]
by={o.name:o for o in src}

def dup_join(objs,name):
    cs=[]
    for o in objs:
        c=o.copy();c.data=o.data.copy();sc.collection.objects.link(c);cs.append(c)
    bpy.ops.object.select_all(action='DESELECT')
    for c in cs: c.select_set(True)
    bpy.context.view_layer.objects.active=cs[0]
    if len(cs)>1: bpy.ops.object.join()
    ob=bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    ob.name=name; ob.data.name=name
    # base centre to origin
    mn,mx=bbx(ob);off=Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2,mn.z))
    ob.data.transform(mathutils.Matrix.Translation(-off)); ob.location=(0,0,0)
    ob.data.materials.clear()
    return ob

def paint(ob,mats,fn):
    for m in mats: ob.data.materials.append(m)
    me=ob.data
    zs=[v.co.z for v in me.vertices];h=max(zs)-min(zs) or 1
    for p in me.polygons:
        p.material_index=fn(p,(p.center.z-min(zs))/h)
        p.use_smooth=False

def wrap(ob,name):
    e=bpy.data.objects.new('e_'+name,None);sc.collection.objects.link(e)
    ob.parent=e;ob.name='m_'+name
    return e


ROCK=mat('rock',srgb('#a99ad6')); ROCK2=mat('rock_dark',srgb('#7f72b8')); ROCKL=mat('rock_light',srgb('#cfc4ee'))
MOSS=mat('moss',srgb('#7fd08a')); MOSS2=mat('moss_teal',srgb('#5ec2a6'))
ORNG=mat('rock_orange',srgb('#f0a070')); ORNG2=mat('rock_orange_dark',srgb('#d9795a'))
TRUNK=mat('trunk',srgb('#8a5f4a'))
LEAF=[mat('pine_a',srgb('#2fae9c')),mat('pine_b',srgb('#4cc9b0')),mat('pine_c',srgb('#8be3c8'))]
LEAFP=[mat('pinep_a',srgb('#8a5fcf')),mat('pinep_b',srgb('#a983e6')),mat('pinep_c',srgb('#d3b8f5'))]
SNOW=mat('snow',srgb('#f6f4ff'));GRASS=mat('grass_far',srgb('#8fc98f'));MROCK=mat('mrock',srgb('#9c95c4'));MROCK2=mat('mrock2',srgb('#7d76ab'))

made=[]
def rockfn(top,side1,side2,light):
    def f(p,t):
        if p.normal.z>.72: return 0
        return 3 if t>.75 else (1 if (p.index*7)%5<3 else 2)
    return f

# --- Flèches rocheuses et rochers ---
spires=[n for n in ['Plane 103','Plane 104','Plane 105','Plane 106'] if n in by]+[o.name for o in src if len(o.data.polygons)==516]
rocks=[n for n in ['Plane 107','Plane 108','Plane 109','Plane 110','Plane 111.001','Plane 112.001','Plane 113','Plane 114.001'] if n in by]
spires=spires[:4]
for k,n in enumerate(spires):
    ob=dup_join([by[n]],'tmp');orange=k%2==1
    paint(ob,[MOSS,ORNG if orange else ROCK,ORNG2 if orange else ROCK2,ROCKL if not orange else ORNG],rockfn(0,0,0,0))
    made.append(wrap(ob,('spire_orange_' if orange else 'spire_')+str(k)))
for k,n in enumerate(rocks):
    ob=dup_join([by[n]],'tmp')
    paint(ob,[MOSS2,ROCK,ROCK2,ROCKL],rockfn(0,0,0,0))
    made.append(wrap(ob,'rock_'+str(k)))

# --- Sapins plumeux : tronc + frondes rattachées au tronc le plus proche ---
trunks=[o for o in src if len(o.data.polygons)==32 and (bbx(o)[1].z-bbx(o)[0].z)>6]
fronds=[o for o in src if len(o.data.polygons)==12]
groups={t.name:[] for t in trunks}
tinfo=[]
for t in trunks:
    mn,mx=bbx(t);tinfo.append((t,Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2)),mn.z,mx.z))
for f in fronds:
    mn,mx=bbx(f);c=Vector(((mn.x+mx.x)/2,(mn.y+mx.y)/2));cz=(mn.z+mx.z)/2
    best=None
    for t,tc,z0,z1 in tinfo:
        if cz<z0-.5 or cz>z1+1: continue
        h=z1-z0;d=(c-tc).length/(0.32*h)
        if d<1 and (best is None or d<best[0]): best=(d,t)
    if best: groups[best[1].name].append(f)
for k,t in enumerate(trunks):
    fs=groups[t.name]
    if len(fs)<6: continue
    ob=dup_join([t]+fs,'tmp');purple=k%3==2;L=LEAFP if purple else LEAF
    ob.data.materials.append(TRUNK);[ob.data.materials.append(m) for m in L]
    zs=[v.co.z for v in ob.data.vertices];h=max(zs) or 1
    # trunk polys = first 32 of joined mesh? use thinness: polys near axis
    for p in ob.data.polygons:
        r=math.hypot(p.center.x,p.center.y)
        t_=p.center.z/h
        p.material_index=0 if (r<.9*max(.35,h*.025) and len(p.vertices)>=4 and abs(p.normal.z)<.3) else (1 if t_<.4 else 2 if t_<.75 else 3)
    made.append(wrap(ob,('pinep_' if purple else 'pine_')+str(k)))

# --- Montagne (landscape) : herbe en bas, roche, neige au sommet ---
land=[o for o in sc.objects if o.name.startswith('Landscape')][0]
ob=dup_join([land],'tmp')
ob.data.transform(mathutils.Matrix.Scale(.06,4))
zs=[v.co.z for v in ob.data.vertices];H=max(zs)
for m in [GRASS,MROCK,MROCK2,SNOW]: ob.data.materials.append(m)
for p in ob.data.polygons:
    t=p.center.z/H
    p.material_index=3 if (t>.55 and p.normal.z>.45) or t>.8 else (0 if t<.12 and p.normal.z>.8 else (1 if p.normal.x>0 else 2))
    p.use_smooth=False
made.append(wrap(ob,'mountain'))

# vue d'ensemble
x=0
for e in made:
    if e.name=='e_mountain': continue
    ch=e.children[0];mn,mx=bbx(ch);w=mx.x-mn.x
    e.location=(x+w/2,60,0);x+=w+3
bpy.context.view_layer.update()
RESULT={'made':[e.name for e in made],'trunks':len(trunks),'fronds':len(fronds),'assigned':sum(len(v) for v in groups.values())}

def export():
    for e in made: e.location=(0,0,0)
    bpy.ops.object.select_all(action='DESELECT')
    for e in made:
        e.select_set(True)
        for c in e.children_recursive: c.select_set(True)
    bpy.ops.export_scene.gltf(filepath=OUT+'env_kit.glb',export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_materials='EXPORT')
