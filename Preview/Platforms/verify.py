"""Fresh imports and checks of actual geometry, UVs and embedded colour atlas."""
from pathlib import Path
import math
import shutil
import tempfile
import bpy as b
import sys
import json

root=Path(__file__).resolve().parent
models={'Island':{'Island'},'Trolley':{'Deck','Cable','WheelLeft','WheelRight'},
        'SwitchIsland':{'Socket','Broad','Press'}}

def check(objects):
    total=0
    for o in objects:
        mesh=o.data
        assert not mesh.validate(),o.name
        mesh.calc_loop_triangles()
        assert all(t.area>1e-10 for t in mesh.loop_triangles),o.name
        assert all(math.isfinite(v) for vert in mesh.vertices for v in vert.co)
        assert mesh.uv_layers and len(mesh.uv_layers.active.data)==len(mesh.loops)
        assert all(-.0001<=c<=1.0001 for u in mesh.uv_layers.active.data for c in u.uv)
        total+=len(mesh.loop_triangles)
    return total

def check_materials(objects):
    materials={mat for o in objects for mat in o.data.materials}
    tex=set()
    for mat in materials:
        shader=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        if mat.name in ('Light','Rune'):
            continue
        assert shader.inputs['Base Color'].is_linked,mat.name
        image=shader.inputs['Base Color'].links[0].from_node.image
        assert tuple(image.size)==(1024,1024),mat.name
        assert image.has_data and image.packed_file,mat.name
        tex.add(image)
    assert tex
    return len(materials)

counts={}
for name,expected in models.items():
    results=[]
    for ext in ('glb','fbx'):
        with tempfile.TemporaryDirectory() as work:
            b.ops.wm.read_factory_settings(use_empty=True)
            file=Path(work)/(name+'.'+ext)
            shutil.copyfile(root/file.name,file)
            if ext=='glb':
                with file.open('rb') as f:
                    assert f.read(4)==b'glTF'
                    f.seek(12)
                    size=int.from_bytes(f.read(4),'little')
                    assert f.read(4)==b'JSON'
                    doc=json.loads(f.read(size))
                assert len(doc['images'])==1 and 'bufferView' in doc['images'][0]
                b.ops.import_scene.gltf(filepath=str(file))
            else:
                b.ops.import_scene.fbx(filepath=str(file),use_image_search=False)
            objects=b.context.scene.objects
            assert set(objects.keys())==expected
            results.append(check(objects))
            print(name,ext,results[-1],check_materials(objects),'materials')
            if 'Cable' in expected:
                assert max((objects['Cable'].matrix_world@v.co).z for v in objects['Cable'].data.vertices)<-1.26
                for key in ('WheelLeft','WheelRight'):
                    assert abs(objects[key].location.z+1.41)<.001
            if 'Press' in expected:
                assert abs(objects['Press'].location.x-2.42)<.001
    assert results[0]==results[1]<20000
    counts[name]=results[0]

if '--exports' not in sys.argv:
    with tempfile.TemporaryDirectory() as work:
        file=Path(work)/'Platforms.blend'
        shutil.copyfile(root/file.name,file)
        b.ops.wm.open_mainfile(filepath=str(file))
        scene=[o for o in b.context.scene.objects if o.type=='MESH']
        assert len(scene)==8 and check(scene)==sum(counts.values())
        check_materials(scene)
        for img in b.data.images:
            if img.source=='FILE':assert img.packed_file
        print('BLEND verified',counts)
