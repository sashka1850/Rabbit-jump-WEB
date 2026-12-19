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

def disk(x,y,z,r,d,c,vertical=False):
    b.ops.mesh.primitive_cylinder_add(vertices=16 if r>.25 else 8,radius=r,depth=d,location=(x,y,z),rotation=(0 if vertical else pi/2,0,0))
    finish(c,.024 if r>.36 else 0)

def group(name,x,z):
    O.select_all(action='DESELECT')
    for obj in parts: obj.select_set(True)
    b.context.view_layer.objects.active=parts[0]
    O.join()
    obj=b.context.object
    S.cursor.location=(0,0,0)
    O.origin_set(type='ORIGIN_CURSOR')
    obj.name=obj.data.name=name
    obj.location=(x,0,z)
    parts.clear()
    return obj

def leaf(x,y,z,length,tilt):
    mesh=b.data.meshes.new('Leaf')
    mesh.from_pydata([(0,0,0),(-.24,0,-.17),(-.22,0,-length*.63),(0,0,-length),(.22,0,-length*.63),(.24,0,-.17),(0,-.18,-length*.48),(0,.08,-length*.48)],[],[(i,(i+1)%6,6) for i in range(6)]+[((i+1)%6,i,7) for i in range(6)])
    obj=b.data.objects.new('Leaf',mesh)
    S.collection.objects.link(obj)
    b.context.view_layer.objects.active=obj
    obj.location=(x,y,z)
    obj.rotation_euler.y=tilt
    finish(lambda f:('8abe16','729f14','64851a','567919','80aa16','aaca20')[f.index%6])

def island(w):
    # Irregular rock strata below a level turf cap
    n=16
    verts=[]
    faces=[]
    for j,(scale,z) in enumerate([(1,-.38),(.93,-1.34),(.68,-2.36),(.32,-3.17),(.13,-3.65)]):
        for i in range(n):
            a=2*pi*(i+.5)/n
            shape=lambda v:math.copysign(abs(v)**.62,v)
            k=scale*random.uniform(.9,1.02)
            verts.append((w*.49*k*shape(cos(a))+.14*j,1.36*k*shape(sin(a)),z+random.uniform(-.31,.31)*(j>0)))
            if j:
                p=(j-1)*n+i
                q=(j-1)*n+(i+1)%n
                faces.extend([(p,p+n,q),(q,p+n,q+n)])
    faces.extend([tuple(range(n)),tuple(reversed(range(4*n,5*n)))])
    mesh=b.data.meshes.new('Rock')
    mesh.from_pydata(verts,[],faces)
    o=b.data.objects.new('Rock',mesh)
    S.collection.objects.link(o)
    b.context.view_layer.objects.active=o
    finish(lambda f:random.choice(('764555','885255','ab6850') if f.center.z>-1.6 else ('844357','713950','965062')))
    box(0,0,-.55,w-.16,2.88,.5,'844132',.21)
    box(0,0,-.31,w,3,.54,'449345',.19)
    box(0,0,-.135,w+.04,3.04,.27,'b6d522',.11)
    for side in (-1,1):
        x=side*(w/2-.07)
        box(x,0,-1.03,.44,1.4,.77,gold,.075)
        for z in (-.84,-1.22): disk(x,-.71,z,.075,.08,dark)
    for i in range(int(w*2)):
        x=-w/2+.34+i*.49
        h=random.uniform(.25,.68)
        leaf(x,-1.49,-.13,h+.22,.31)
        leaf(x+.2,-1.55,-.13,h+.09,-.45)
        if i%4==1:
            for j in range(4):
                leaf(x,-1.36,-.63-j*.28,.48,.54*(-1)**j)
        if i%5==2:
            for j in range(5):
                disk(x+.13*cos(j*1.257),-1.74,-.34+.13*sin(j*1.257),.095,.06,'fff7cf')
            disk(x,-1.8,-.34,.093,.07,gold)

def badge(y,z):
    box(0,y,z,1.32,.16,.82,light,.075)
    box(0,y-.09,z,1.2,.09,.69,teal,.04)
    for s in [-1,1]:
        for t in [-1,1]:
            disk(.497*s,y-.148,z+.217*t,.043,.05,"ada2ac")
            box(.228*s,y-.16,z+.109*t,.33,.06,.113,'ffcf38',.018,.83*s*t)

def cart(mark):
    box(0,0,-.43,3.96,2.32,.48,dark,.11)
    for i in range(8):
        x=(i-3.5)*.55
        box(x,0,-.17,.548,2.65,.34,['e99246','f4aa52','db783f'][i%3],.043)
        disk(x,-1.33,-.176,.05,.04,dark)
    box(0,-1.18,-.494,4.14,.24,.255,'a34e32')
    for i in range(11):
        leaf(-2+.4*i,-1.33,-.03,.28,.35)
    box(0,-1.325,-.37,4.21,.085,.045,dark,0)
    for s in [-1,1]:
        x=s*1.39
        box(x,0,-.72,.44,2.4,.84,teal,.07)
        for y,r,d,c in [(-1.16,.54,.24,dark),(-1.31,.48,.16,gold),(-1.41,.365,.08,'f9aa22'),(-1.47,.188,.1,dark),(-1.55,.112,.08,"9e8d92")]:
            disk(x,y,-1.03,r,d,c)
        for j in range(6):
            a=j*pi/3
            box(x+.448*cos(a),-1.37,-1.03+.448*sin(a),.145,.105,.15,light,0,-a)
            disk(x+.287*cos(a),-1.47,-1.03+.287*sin(a),.046,.05,light)
        box(s*1.96,0,-.214,.22,2.72,.422,gold)
    if mark: badge(-1.46,-.69)

island(6.6)
group('Launch',-12.5,0)
island(8.4)
group('Landing',3.3,0)
for i,(x,z) in enumerate([(-5,0),(12.2,0)]):
    cart(i)
    group('Express' if i else 'Local',x,z)
    length=9.42 if i else 8.52
    box(0,0,-1.03,length,.18,.18,'392f44',.04)
    for j in range(int(length*5)):
        box(-length/2+.1+j*.2,-.091,-1.03,.056,.02,.165,'aa93a1',0,-.64)
    box(0,-.103,-.974,9.42 if i else 8.52,.026,.032,'b68059',0)
    group('Cable'+str(i),x-.45*i,z)
disk(0,0,.074,1,.148,teal,True)
disk(0,0,.193,.93,.12,light,True)
badge(-1.64,-.43)
group('SwitchBase',5.88,0)
disk(0,0,.347,.8,.216,'cb243c',True)
disk(0,0,.467,.75,.098,'ff5848',True)
pad=group('Press',5.88,0)
pad['target']='Express'
pad['speedFactor']=2.0
print('Triangles',sum(len(p.vertices)-2 for o in S.objects for p in o.data.polygons))
b.ops.export_scene.gltf(filepath=path('Route.glb'),export_extras=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False)
b.ops.export_scene.fbx(filepath=path('Route.fbx'),use_custom_props=True,bake_anim=False)
b.ops.import_scene.gltf(filepath=path('../Aviator/dist/Aviator.glb'))
root=b.data.objects['Courier']
root.rotation_mode='XYZ'
root.rotation_euler.z=1.19
root.location.x=-11.94
S.frame_set(1)
b.ops.object.camera_add(location=(0,-46,9.54),rotation=(pi/2-.16,0,0))
S.camera=b.context.object
S.camera.data.type='ORTHO'
S.camera.data.ortho_scale=34
S.world=b.data.worlds.new('Sky')
S.world.color=(.5,.57,.72)
for loc,power in [((-6,-6,9),2.35),((3,4,5),2)]:
    b.ops.object.light_add(type='SUN',location=loc)
    sun=b.context.object
    sun.rotation_euler=Vector(loc).to_track_quat('Z','Y').to_euler()
    sun.data.energy=power
    sun.data.angle=.3
S.render.engine='CYCLES'
S.cycles.samples=16
S.cycles.use_denoising=False
S.render.film_transparent=True
S.view_settings.view_transform='Standard'
S.render.resolution_x=2040
S.render.resolution_y=900
S.render.resolution_percentage=100
S.render.filepath='//front.png'
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=path('SkyMail.blend'),compress=True)
b.ops.render.render(write_still=True)
for label,visible in [('stationary',None),('local','Local'),('express','Express'),('press','Press')]:
    for o in S.objects:
        if o.type=='MESH':
            o.hide_render=(o.name!=visible if visible else o.name in ('Local','Express','Press'))
    S.render.filepath='/tmp/sky-'+label+'.png'
    b.ops.render.render(write_still=True)
