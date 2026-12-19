"""Blender 4.3.2 batch job for the optional Unity FBX. Run after export.py."""
import bpy
import json
import struct
from math import pi
from mathutils import Matrix, Vector, Quaternion
from pathlib import Path
import numpy as np

folder = Path(__file__).parent / 'dist'
raw = (folder / 'Aviator.glb').read_bytes()
length, = struct.unpack_from('<I',raw,12)
doc=json.loads(raw[20:20+length])
nodes=doc['nodes']
binary=memoryview(raw)[28+length:]

def array(key):
    a=doc['accessors'][key]
    view=doc['bufferViews'][a['bufferView']]
    dtype={5126:np.float32,5123:np.uint16}[a['componentType']]
    v=np.frombuffer(binary,dtype=dtype,offset=view['byteOffset'],
                    count=view['byteLength']//np.dtype(dtype).itemsize)
    return v.reshape(a['count'],-1)

def quat(q):
    return Quaternion((q[3],q[0],q[1],q[2])).normalized()

bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
arm=bpy.data.armatures.new('Aviator')
rig=bpy.data.objects.new('Aviator',arm)
scene.collection.objects.link(rig)
bpy.context.view_layer.objects.active=rig
rig.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
parents={j:i for i,n in enumerate(nodes) for j in n.get('children',[])}
world=[]
lengths=[]
vertices=[]
faces=[]
colors=[]
groups=[]
count=0
for i,node in enumerate(nodes):
    name=node['name']
    parent=parents.get(i)
    p=world[parent] if parent is not None else Matrix.Rotation(pi/2,4,'X')
    bind=p@Matrix.LocRotScale(Vector(node['translation']),quat(node['rotation']),Vector(node['scale']))
    loc,rot,scale=bind.decompose()
    world.append(bind)
    lengths.append(scale)
    bone=arm.edit_bones.new(name)
    if parent is not None: bone.parent=arm.edit_bones[nodes[parent]['name']]
    bone.head=loc
    bone.tail=loc+rot@Vector((0,.086,0))
    bone.align_roll(rot@Vector((0,0,1)))
    if 'mesh' not in node: continue
    part=doc['meshes'][node['mesh']]['primitives'][0]
    attr=part['attributes']
    v=array(attr['POSITION'])
    vertex=np.c_[v,np.ones(len(v))]@np.asarray(bind).T
    vertices.append(vertex[:,:3])
    faces.append(array(part['indices']).astype(np.int32).reshape(-1,3)+count)
    colors.append(array(attr['COLOR_0']).astype(np.float32)/65535.)
    groups.append((name,count,len(v)))
    count+=len(v)
bpy.ops.object.mode_set(mode='OBJECT')

mesh=bpy.data.meshes.new('Courier')
mesh.from_pydata(np.vstack(vertices).tolist(),[],np.vstack(faces).tolist())
mesh.update()
mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
col=mesh.color_attributes.new(name='Color',type='FLOAT_COLOR',domain='POINT')
col.data.foreach_set('color',np.vstack(colors).ravel())
material=bpy.data.materials.new('Aviator')
material.use_nodes=True
graph=material.node_tree
attr=graph.nodes.new('ShaderNodeVertexColor')
attr.layer_name='Color'
graph.links.new(attr.outputs['Color'],graph.nodes.get('Principled BSDF').inputs['Base Color'])
mesh.materials.append(material)
skin=bpy.data.objects.new('Courier',mesh)
scene.collection.objects.link(skin)
skin.parent=rig
deform=skin.modifiers.new(name='Aviator',type='ARMATURE')
deform.object=rig
for name,start,size in groups:
    skin.vertex_groups.new(name=name).add(list(range(start,start+size)),1.,'REPLACE')

# Mesh positions are in the neutral pose. Express every channel relative to
# the corresponding edit bone. All vertices in each rigid region share a joint.
rig.animation_data_create()
def curve(action,name,prop,t,v):
    for axis,values in enumerate(v.T):
        f=action.fcurves.new(f'pose.bones["{name}"].{prop}',index=axis,action_group=name)
        f.keyframe_points.add(len(t))
        f.keyframe_points.foreach_set('co',np.c_[t,values].astype(np.float32).ravel())
        for point in f.keyframe_points: point.interpolation='LINEAR'
        f.update()

for clip in doc['animations']:
    action=bpy.data.actions.new(name=clip['name'])
    action.use_fake_user=True
    end=round(clip['extras']['duration']*scene.render.fps)
    channels={}
    for channel in clip['channels']:
        path=channel['target']['path']
        idx=channel['target']['node']
        sampler=clip['samplers'][channel['sampler']]
        t=array(sampler['input']).ravel()
        times=1+np.rint(end*t/t[-1])
        channels[idx,path]=times,array(sampler['output'])
    for i,node in enumerate(nodes):
        name=node['name']
        ps=lengths[parents[i]] if i in parents else Vector((1,1,1))
        inv=quat(node['rotation']).inverted()
        for path,prop in [('translation','location'),('rotation','rotation_quaternion'),('scale','scale')]:
            t,val=channels.get((i,path),([1,1+end],[node[path],node[path]]))
            if path=='translation':
                v=np.array([inv@((Vector(row)-Vector(node[path]))*ps) for row in val])
            elif path=='rotation':
                v=np.array([inv@quat(row) for row in val])
                v[1:]*=np.cumprod(np.where((v[1:]*v[:-1]).sum(1)<0,-1.,1.))[:,None]
            else:
                v=np.array(val)/np.array(node[path])
            curve(action,name,prop,t,v)

scene.frame_start=1
scene.frame_end=109
rig.animation_data.action=bpy.data.actions['01_Breathe']
scene.frame_set(1)
bpy.ops.export_scene.fbx(filepath=str(folder/'Aviator.fbx'),object_types={'ARMATURE','MESH'},
    add_leaf_bones=False,apply_scale_options='FBX_SCALE_UNITS',colors_type='SRGB',
    bake_anim=True,bake_anim_use_all_bones=True,bake_anim_force_startend_keying=True,
    bake_anim_use_all_actions=True,bake_anim_use_nla_strips=False,bake_anim_simplify_factor=.10,
    axis_forward='-Z',axis_up='Y')
print('Exported',len(rig.pose.bones),'bones,',len(bpy.data.actions),'takes,',len(mesh.polygons),'triangles')

