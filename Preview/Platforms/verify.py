from pathlib import Path
import bpy as b
import math
def check(objects):
    total=0
    for o in objects:
        m=o.data
        assert m.color_attributes and not m.validate(),o.name
        m.calc_loop_triangles()
        assert all(t.area>1e-10 for t in m.loop_triangles),o.name
        assert all(math.isfinite(v) for vert in m.vertices for v in vert.co)
        total+=len(m.loop_triangles)
    return total

b.ops.wm.open_mainfile(filepath=str(Path('Platforms.blend').resolve()))
scene=[o for o in b.context.scene.objects if o.type=='MESH']
assert len(scene)==8
print('Scene',check(scene))
for name,expected in [('Island',{'Island'}),('Trolley',{'Deck','Cable','WheelLeft','WheelRight'}),('SwitchIsland',{'Socket','Broad','Press'})]:
    counts=[]
    for ext in ('glb','fbx'):
        b.ops.wm.read_factory_settings(use_empty=True)
        importer=b.ops.import_scene.gltf if ext=='glb' else b.ops.import_scene.fbx
        importer(filepath=str(Path(name+'.'+ext).resolve()))
        objects=b.context.scene.objects
        assert set(objects.keys())==expected
        counts.append(check(objects))
        print(name,ext,counts[-1])
        if 'Cable' in expected:
            assert abs(objects['Cable'].location.z)<.001
            for key in ('WheelLeft','WheelRight'):
                assert abs(objects[key].location.z+1.41)<.001
    assert counts[0]==counts[1]<20000
