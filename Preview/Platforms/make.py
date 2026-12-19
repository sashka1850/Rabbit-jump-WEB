"""Run from this directory with Blender 4.3."""
import bpy as b, math, random
from math import sin, cos, pi
from pathlib import Path
from mathutils import Vector
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
O=b.ops.object
random.seed(31)
path=lambda name:str(Path(name).resolve())
mat=b.data.materials.new('Postal enamel')
mat.use_nodes=True
nodes=mat.node_tree
attr=nodes.nodes.new('ShaderNodeVertexColor')
attr.layer_name='Color'
nodes.links.new(attr.outputs[0],nodes.nodes.get('Principled BSDF').inputs[0])
gold,light,dark,teal='ee982f','ffdb66','502938','6f321c'
parts=[]
def finish(c,bev=0):
    o=b.context.object
    if bev:
        m=o.modifiers.new('Chamfer','BEVEL')
        m.width=bev
        m.segments=1
        O.modifier_apply(modifier=m.name)
    o.data.materials.append(mat)
    layer=o.data.color_attributes.new(name='Color',type='BYTE_COLOR',domain='CORNER')
    for f in o.data.polygons:
        color=c(f) if callable(c) else c
        rgba=[v/255 for v in bytes.fromhex(color)]+[1]
        for i in f.loop_indices: layer.data[i].color_srgb=rgba
    parts.append(o)
    return o

def box(x,y,z,w,d,h,c,r=.035,angle=0):
    b.ops.mesh.primitive_cube_add(size=1,location=(x,y,z))
    o=b.context.object
    o.scale=(w,d,h)
    O.transform_apply(location=False,rotation=False,scale=True)
    o.rotation_euler.y=angle
    return finish(c,r)

import sys
gray='--gray' in sys.argv
W=(6.6,4.4,8.4)
brass='ffab25'
iron='393042'
bolt='b6a8a4'
def collect(name,pivot=(0,0,0)):
    O.select_all(action='DESELECT')
    for o in parts:o.select_set(True)
    b.context.view_layer.objects.active=parts[0]
    if len(parts)>1:O.join()
    obj=b.context.object
    S.cursor.location=pivot
    O.origin_set(type='ORIGIN_CURSOR')
    obj.name=obj.data.name=name
    parts.clear()
    return obj

def raw(v,f,c,bevel=0):
    m=b.data.meshes.new('Form')
    m.from_pydata(v,[],f)
    o=b.data.objects.new('Form',m)
    S.collection.objects.link(o)
    b.context.view_layer.objects.active=o
    return finish(c,bevel)

def roundpart(x,y,z,r,d,c,up=False):
    b.ops.mesh.primitive_cylinder_add(vertices=24 if r>.26 else 10,radius=r,depth=d,location=(x,y,z),rotation=(0 if up else pi/2,0,0))
    return finish(c,min(d*.24,r*.105))

def rim(a,w,d):
    f=lambda t:math.copysign(abs(t)**.64,t)
    return Vector((w*.5*f(cos(a)),d*.5*f(sin(a)),0))

def strata(w,d,levels,rock=False):
    v=[]
    f=[]
    n=16 if rock else 32
    for j,(k,z) in enumerate(levels):
        for i in range(n):
            a=2*pi*(i+.5)/n
            p=rim(a,w,d)*k
            if rock:
                p*=random.uniform(.93,1.055)
                p.x-=.1*j
                zoff=random.uniform(-.13,.13)
            else:zoff=0
            v.append((p.x,p.y,z+zoff))
            if j:
                l=(j-1)*n+i
                q=(j-1)*n+(i+1)%n
                f.extend([(l,l+n,q),(q,l+n,q+n)])
    f.extend([tuple(range(n)),tuple(reversed(range(len(v)-n,len(v))))])
    colors=['7d5261','935854','815064','9d645c','684558','ac7061']
    raw(v,f,lambda face: random.choice(colors) if rock else ('96bd13' if face.center.z>-.12 else '709116'))

def sprout(origin,out,length,width,swing=0):
    side=Vector((-out.y,out.x,0))
    v=[]
    for u,h,t in [(0,0,0),(.9,.19,.15),(1,.52,.27),(0,1,.32),(-1,.52,.27),(-.9,.19,.15),(0,.43,.43),(0,.43,.08)]:
        v.append(origin+side*(width*u+swing*h)+out*(length*t)-Vector((0,0,length*h)))
    faces=[(6,i,(i+1)%6) for i in range(6)]+[(7,(i+1)%6,i) for i in range(6)]
    raw(v,[f[::-1] for f in faces],lambda p:['abc719','87ac0b','5b890e','779d10','9cb80c','c6d920'][p.index%6])

def flower(x,y,z,size):
    for j in range(6):
        a=j*pi/3
        b.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=size,location=(x+size*cos(a),y,z+size*sin(a)))
        o=finish('fff9ec')
        o.scale=(1.03,.62,.75)
        o.rotation_euler.y=-a
        for p in o.data.polygons:p.use_smooth=True
    roundpart(x,y-size*.59,z,size*.68,size*.66,'ffae19')

def garden(w,d):
    count=round(w*6)
    for i in range(count):
        a=2*pi*(i+.33)/count
        out=Vector((cos(a),sin(a),0))
        v=rim(a,w,d)
        v.z=-.064
        sprout(v,out,random.uniform(.45,.82) if w>5 else .39,.34,random.uniform(-.24,.24))
        if i%2==0:
            sprout(v+out*.05,out,.36,.25,.23)
    for sign in (-1,1):
        for j in range(round(w*3)):
            x=(j/(round(w*3)-1)-.5)*w*.91
            a=math.acos(math.copysign(abs(2*x/w)**(1/.64),x))
            y=rim(a,w,d).y*sign
            v=Vector((x,y+sign*.046,-.06))
            sprout(v,Vector((0,sign,0)),random.uniform(.39,.68) if w>5 else .34,.26,.17)
            if j%2==0:
                sprout(v+Vector((0,0,.065)),Vector((0,sign,0)),.23,.19,-.17)
    for s in (-1,1):
        x=w*(.21 if s>0 else -.28)
        a=math.acos(math.copysign(abs(2*x/w)**(1/.64),x))
        y=rim(-a,w,d).y
        if w>5:
            if w>7 and s>0:x=1.12
            for j in range(6):
                sprout(Vector((x,y-.05,-.42-.26*j)),Vector((0,-1,0)),.52-.034*j,.17,.24*(-1)**j)
        flower(x,y-.29,-.245 if w>5 else -.135,.158 if w>5 else .127)
    for j in range(int(w*6)):
        x=random.uniform(-.45,.45)*w
        y=random.uniform(.38,.435)*d
        raw([(x,y,-.04),(x+.1,y,-.04),(x+.18,y,.088),(x+.075,y+.04,-.04)],[(0,1,2),(1,3,2),(3,0,2),(0,3,1)],'88ae10')
    for j in range(int(w*4)):
        x=random.uniform(-.43,.43)*w
        y=random.uniform(-.36,.36)*d
        box(x,y,.002,.095,.023,.009,'728e0f',0).rotation_euler.z=random.uniform(-1,1)

def emblem():
    # Spiral in the rock, projected onto the front face
    from mathutils.bvhtree import BVHTree
    m=parts[0].data
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in m.polygons])
    pts=[]
    for j in range(44):
        t=j/43
        a=pi*.37+t*3.9*pi
        r=.055+.35*t
        x=.07+r*cos(a)
        z=-1.87+r*sin(a)*.87+.34*x
        if j>40:z+=.078*(j-40)
        hit=tree.ray_cast(Vector((x,-5,z)),Vector((0,1,0)))[0]
        pts.append(hit)
    for thick,offset,color in [(.077,.024,'039eff'),(.036,.09,'bcffff')]:
        v=[]
        faces=[]
        for i,p in enumerate(pts):
            tangent=(pts[min(43,i+1)]-pts[max(i-1,0)]).normalized()
            side=tangent.cross(Vector((0,-1,0))).normalized()
            for j in range(6):
                a=j*pi/3
                v.append(p+side*thick*cos(a)+Vector((0,-offset-thick*sin(a),0)))
                if i:
                    l=(i-1)*6+j
                    q=(i-1)*6+(j+1)%6
                    faces.append((l,q,q+6,l+6))
        faces.extend([(5,4,3,2,1,0),tuple(range(258,264))])
        raw(v,[f[::-1] for f in faces],color)

def plate(x,y,z):
    box(x,y,z,1.56,.185,.76,'ffac36',.08)
    box(x,y-.06,z,1.49,.136,.689,'86401c',.06)
    for s in (-1,1):
        for t in (-1,1):
            box(x+.283*s,y-.17,z+.1*t,.343,.085,.118,'ffcf46',.028,s*t*.79)
            roundpart(x+.609*s,y-.157,z+.193*t,.057,.065,bolt)
def wheel(x):
    roundpart(x,1.54,-1.41,.2,.11,bolt)
    roundpart(x,1.29,-1.41,.56,.26,iron)
    roundpart(x,1.45,-1.41,.41,.13,brass)
    roundpart(x,-1.637,-1.41,.215,.105,'8e471c')
    roundpart(x,-1.72,-1.41,.151,.093,bolt)
    roundpart(x,-1.78,-1.41,.077,.045,iron)
    for j in range(8):
        a=j*pi/4
        box(x+.448*cos(a),-1.534,-1.41+.448*sin(a),.128,.128,.139,brass,.019,-a)
        roundpart(x+.327*cos(a),-1.608,-1.41+.327*sin(a),.039,.042,'ffe06e')

def island(w):
    strata(w,3.55,[(.97,-.21),(.94,-1.06),(.77,-1.93),(.44,-2.87),(.055,-3.76)],True)
    if not gray:
        stone=parts[0].data
        for f in stone.polygons:
            if len(f.vertices)!=3 or f.center.z < -3 or (f.center.y<0 and abs(f.center.x)<.88): continue
            pts=[stone.vertices[i].co.copy() for i in f.vertices]
            center=f.center.copy()
            normal=f.normal.copy()
            v=[center+(p-center)*scale+normal*h for scale,h in [(.94,-.018),(.84,.079)] for p in pts]
            raw(v,[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],random.choice(['90595b','a76458','87565c','855168']))
    turf(w,3.65)
    if not gray:emblem()

def turf(w,d):
    strata(w,d,[(.94,0),(1,-.12),(.99,-.35),(.89,-.48)])

    if not gray:garden(w,d)

def trolley():
    for j in range(2):
        box(0,0,-.415-j*.31,4.29,2.52,.307,['d38338','b9642b'][j],.05)
    turf(4.4,2.64)
    box(0,0,-.97,3.84,2.13,.27,iron)
    if not gray:
        plate(0,-1.346,-.632)
        for side in (-1,1):
            box(1.36*side,0,-1.12,.43,2.4,.74,'723e29',.073)
            for z in (-.51,-.75):
                roundpart(1.94*side,-1.28,z,.05,.077,bolt)
                box(1.32*side,-1.264,z+.04,.65,.012,.017,'904123',0,.02)
    collect('Deck')
    for x in (-1.36,1.36):
        roundpart(x,0,-1.41,.148,2.94,iron)
        roundpart(x,-1.34,-1.41,.596,.28,iron)
        roundpart(x,-1.52,-1.41,.45,.16,brass)
        if not gray:wheel(x)
        collect('WheelLeft' if x<0 else 'WheelRight',(x,0,-1.41))
    box(0,0,-1.41,6,.17,.17,iron)
    if not gray:
        for i in range(43):
            box(-2.94+.14*i,-.083,-1.41,.044,.027,.169,'987f74',0,-.63)
    collect('Cable')

def switch():
    for r,z,c in [(1,.09,brass),(.87,.24,iron)]:
        roundpart(2.42,0,z,r,.19,c,True)
    if not gray:
        plate(2.42,-1.968,-.49)
        box(2.42,-1.51,-.26,.51,.93,.35,iron)
        for i in range(10):
            a=i*pi/5
            roundpart(2.42+.85*cos(a),.85*sin(a),.22,.069,.17,brass,True)
    collect('Socket')
    roundpart(2.42,0,.4,.7,.25,'f12e10',True)
    collect('Press',(2.42,0,.4))

def assemble():
    island(W[0])
    collect('Island')
    trolley()
    island(W[2])
    collect('Broad')
    switch()

S.render.engine='CYCLES'
S.cycles.samples=3 if gray else 24
S.cycles.use_denoising=False
S.render.resolution_x=1920
S.render.resolution_y=492
S.render.resolution_percentage=55 if gray else 100
S.view_settings.view_transform='Standard'
S.world=b.data.worlds.new('Studio')
S.world.color=(.28,.34,.57)
for loc,power in [((-6,-6,9),2.1),((4,4,5),3.2)]:
    b.ops.object.light_add(type='SUN',location=loc)
    sun=b.context.object
    sun.rotation_euler=Vector(loc).to_track_quat('Z','Y').to_euler()
    sun.data.energy=power
    sun.data.angle=.3
b.ops.object.camera_add()
S.camera=b.context.object
S.camera.name='Reference'
S.camera.data.type='ORTHO'
S.camera.data.ortho_scale=23.8
def render(file,angle):
    S.camera.location=(0,-40*cos(angle),40*sin(angle)-1.48)
    S.camera.rotation_euler=(pi/2-angle,0,0)
    if angle>pi/2:S.camera.rotation_euler.rotate_axis("Z",pi)
    S.render.filepath=path(file+'.png')
    b.ops.render.render(write_still=True)

assemble()
sets=[['Island'],['Deck','WheelLeft','WheelRight','Cable'],['Broad','Socket','Press']]
names=['Island','Trolley','SwitchIsland']
for group,name,offset in zip(sets,names,[-7.96,-.95,6.99]):
    O.select_all(action='DESELECT')
    objects=[b.data.objects[k] for k in group]
    for o in objects:o.select_set(True)
    print(name,sum(len(p.vertices)-2 for o in objects for p in o.data.polygons))
    if not gray:
        b.ops.export_scene.gltf(filepath=path(name+'.glb'),use_selection=True,export_vertex_color='ACTIVE',export_texcoords=False)
        b.ops.export_scene.fbx(filepath=path(name+'.fbx'),use_selection=True,bake_anim=False)
    for o in objects:o.location.x+=offset
if gray:
    nodes.links.clear()
    nodes.links.new(nodes.nodes.get('Principled BSDF').outputs[0],nodes.nodes.get('Material Output').inputs[0])
    render('/tmp/gray',.245)
else:
    render('Reverse',pi-.47)
    render('Platforms',.245)
    b.context.preferences.filepaths.save_version=0
    b.ops.wm.save_as_mainfile(filepath=path('Platforms.blend'),compress=True)
