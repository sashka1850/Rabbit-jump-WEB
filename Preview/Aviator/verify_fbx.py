"""Blender 4.3.2 read-back test, comparing deformed FBX vertices against the glTF tracks."""
from pathlib import Path
import struct
import json
from math import pi
import bpy
import numpy as np
from mathutils import Matrix, Vector, Quaternion

folder=Path(__file__).parent/'dist'
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
bpy.ops.import_scene.fbx(filepath=str(folder/'Aviator.fbx'),use_anim=True,anim_offset=0)
rig=next(o for o in scene.objects if o.type=='ARMATURE')
skin=next(o for o in scene.objects if o.type=='MESH')
print('BONES',len(rig.pose.bones),'COLORS',skin.data.color_attributes.keys())
print('TAKES',[(x.name,tuple(x.frame_range)) for x in bpy.data.actions])
assert len(bpy.data.actions)==23 and len(skin.data.color_attributes)>=1
b=(folder/'Aviator.glb').read_bytes()
length,=struct.unpack_from('<I',b,12)
doc=json.loads(b[20:20+length])
def get(k):
    a=doc['accessors'][k]
    v=doc['bufferViews'][a['bufferView']]
    return np.frombuffer(b,dtype=np.float32,count=v['byteLength']//4,offset=28+length+v['byteOffset']).reshape(a['count'],-1)
parents={j:i for i,n in enumerate(doc['nodes']) for j in n.get('children',[])}
def expected(clip,u):
    pose=[dict(n) for n in doc['nodes']]
    for c in clip['channels']:
        sampler=clip['samplers'][c['sampler']]
        t=get(sampler['input']).ravel()
        v=get(sampler['output'])
        dst=c['target']
        pose[dst['node']][dst['path']]=[np.interp(u*t[-1],t,component) for component in v.T]
    matrices=[]
    points=[]
    for i,n in enumerate(pose):
        r=n['rotation']
        m=Matrix.LocRotScale(Vector(n['translation']),Quaternion((r[3],*r[:3])).normalized(),Vector(n['scale']))
        p=matrices[parents[i]] if i in parents else Matrix.Rotation(pi/2,4,'X')
        matrices.append(p@m)
        if 'mesh' in n:
            xyz=get(doc['meshes'][n['mesh']]['primitives'][0]['attributes']['POSITION'])
            points.append((np.c_[xyz,np.ones(len(xyz))]@np.asarray(matrices[-1]).T)[:,:3])
    return np.vstack(points)

maximum=0
for clip in doc['animations']:
    action=next(a for a in bpy.data.actions if a.name.endswith(clip['name']))
    rig.animation_data.action=action
    errors=[]
    for u in (0.,.25,.5,.75,1.):
        a,bend=action.frame_range
        frame=round(a+u*(bend-a))
        scene.frame_set(frame)
        obj=skin.evaluated_get(bpy.context.evaluated_depsgraph_get())
        vertices=np.empty(len(obj.data.vertices)*3,dtype=np.float32)
        obj.data.vertices.foreach_get('co',vertices)
        points=np.c_[vertices.reshape(-1,3),np.ones(len(vertices)//3)]@np.asarray(obj.matrix_world).T
        delta=np.linalg.norm(points[:,:3]-expected(clip,(frame-a)/(bend-a)),axis=1)
        errors.append(delta.max())
        maximum=max(maximum,delta.max())
    print(clip['name'],np.around(errors,4))
print('Maximum error', maximum)
assert maximum<.015,maximum

