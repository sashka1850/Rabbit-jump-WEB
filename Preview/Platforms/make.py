"""Rebuild from Preview/Platforms with blender -b --python-exit-code 1 -P make.py"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
from math import sin,cos,pi
import bpy as b
from mathutils import Vector as V
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import atlas, shapes, meadow, geology
from shapes import Mesh
b.ops.wm.read_factory_settings(use_empty=True)
S=b.context.scene
O=b.ops.object
GRAY='--gray' in sys.argv
TEST='--test' in sys.argv
SIZES=[(6.6,3.65),(4.4,2.64),(8.4,3.65)]
CENTERS=[-7.96,-.95,6.99]
NAMES=['Island','Trolley','SwitchIsland']
S.render.engine='CYCLES'
S.cycles.samples=9 if TEST else 80
S.cycles.use_denoising=False
S.cycles.adaptive_threshold=.035
S.cycles.max_bounces=4
S.cycles.sample_clamp_indirect=3
S.render.resolution_percentage=100
S.view_settings.view_transform='Khronos PBR Neutral'
S.world=b.data.worlds.new('Sky')
S.world.color=(.41,.48,.78)
for loc,power,color,angle in [((-4,-5,8),1.79,(1,.89,.73),.22),((4,4,3),3.7,(1,.71,.36),.25),((4,-4,-1),1.36,(1,.74,.57),.55)]:
    O.light_add(type='SUN',location=loc)
    sun=b.context.object
    sun.rotation_euler=V(loc).to_track_quat('Z','Y').to_euler()
    sun.data.energy=power
    sun.data.color=color
    sun.data.angle=angle
# Softboxes add broad specular reflections on the brass, ceramic cap and petals.
for location,power,size in [((-6,-6,5),380,5),((6,-5,5),440,5),((1,-6,5),325,4)]:
    O.light_add(type='AREA',location=location)
    lamp=b.context.object
    lamp.rotation_euler=V((.15,-6,5)).to_track_quat('Z','Y').to_euler()
    lamp.data.energy=power
    lamp.data.shape='DISK'
    lamp.data.size=size
O.camera_add()
S.camera=b.context.object
S.camera.name='Reference'
S.camera.data.type='ORTHO'
def render(file,angle=.245,az=0,x=0,z=-1.48,width=23.8,res=(1920,492)):
    S.camera.data.ortho_scale=width
    offset=V((sin(az)*cos(angle),-cos(az)*cos(angle),sin(angle)))
    S.camera.location=V((x,0,z))+offset*40
    S.camera.rotation_euler=offset.to_track_quat('Z','Y').to_euler()
    S.render.resolution_x,S.render.resolution_y=res
    S.render.filepath=str(ROOT/(file+'.png'))
    b.ops.render.render(write_still=True)

def build(i):
    w,d=SIZES[i]
    m=Mesh()
    if i==1:
        import hardware
        return hardware.trolley(m,w,d,GRAY)
    geology.island(m,w,d,GRAY)
    meadow.grass(m,w,d,GRAY)
    if i==2:
        import hardware
        return [m.object('Broad')]+hardware.switch()
    return [m.object('Island')]

tex=ROOT/'SkyMail.png'
atlas.build(tex)
shapes.materials(tex)
groups=[]
for i in range(3):
    objs=build(i)
    groups.append(objs)
    print(NAMES[i],sum(len(o.data.polygons) for o in objs),flush=True)
    if not TEST and not GRAY:
        O.select_all(action='DESELECT')
        for obj in objs:obj.select_set(True)
        b.context.view_layer.objects.active=objs[0]
        dest=str(ROOT/NAMES[i])
        b.ops.export_scene.gltf(filepath=dest+'.glb',use_selection=True,export_extras=True)
        b.ops.export_scene.fbx(filepath=dest+'.fbx',use_selection=True,bake_anim=False,
                              path_mode='COPY',embed_textures=True,add_leaf_bones=False)

    for o in objs:o.location.x+=CENTERS[i]

import presentation
if GRAY:
    graymat=b.data.materials.new('Clay')
    graymat.diffuse_color=(.42,.42,.42,1)
    for g in groups:
        for obj in g:
            for slot in obj.material_slots:slot.material=graymat
    render('/tmp/clay',.19)
else:
    presentation.setup(S)
    if '--export' in sys.argv:
        b.context.preferences.filepaths.save_version=0
        b.ops.wm.save_as_mainfile(filepath=str(ROOT/'Platforms.blend'),compress=True)
    elif TEST:
        render('/tmp/pass',.183)
        render('/tmp/angle',.44,.47,x=CENTERS[2],z=-1.24,width=11,res=(900,580))
        render('/tmp/cart',.22,-.28,x=CENTERS[1],z=-.91,width=6.7,res=(900,550))
    else:
        render('Reverse',.47,pi)
        for i,(angle,z,width) in enumerate([(.174,-1.92,8.54),(.127,-.91,6.42),(.214,-1.19,10.18)]):
            for j,g in enumerate(groups):
                for o in g:o.hide_render=i!=j
            render(NAMES[i],angle,0,CENTERS[i],z,width,(1220,774))
        for g in groups:
            for obj in g:obj.hide_render=False
        render('Platforms',angle=.19,z=-1.73,res=(2304,620))
        b.context.preferences.filepaths.save_version=0
        b.ops.wm.save_as_mainfile(filepath=str(ROOT/'Platforms.blend'),compress=True)
