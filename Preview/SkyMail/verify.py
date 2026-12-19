import bpy as b
from pathlib import Path
for ext in ('fbx','glb'):
    b.ops.wm.read_factory_settings(use_empty=True)
    importer=b.ops.import_scene.fbx if ext=='fbx' else b.ops.import_scene.gltf
    importer(filepath=str(Path('Route.'+ext).resolve()))
    objects=b.context.scene.objects
    assert set(objects.keys())==set('Launch Landing Press SwitchBase Local Express Cable0 Cable1'.split())
    assert all(o.data.color_attributes for o in objects)
    assert objects['Press']['target']=='Express'
    assert all(abs(objects[k].location.z)<.001 for k in objects.keys())
    print(ext,sum(len(p.vertices)-2 for o in objects for p in o.data.polygons))
