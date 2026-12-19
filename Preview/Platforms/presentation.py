"""A camera-only sky plate and gentle highlights for Cycles, excluded from game files."""
from pathlib import Path
import bpy as b

def setup(scene):
    # Use the same cloud layer as Preview/SkyMail if available.
    layer=Path(__file__).resolve().parent.parent/'SkyMail'/'Clouds.png'
    if not layer.exists():
        layer=Path(__file__).resolve().parent/'Clouds.png'
    world=scene.world
    color=world.color[:]
    world.use_nodes=True
    nt=world.node_tree
    def node(kind,x,y):
        n=nt.nodes.new('ShaderNode'+kind)
        n.location=x,y
        return n
    def link(a,b):nt.links.new(a,b)
    env=nt.nodes['Background']
    env.inputs['Color'].default_value=(*color,1)
    original=nt.nodes['World Output']
    env.location=(-400,250)
    original.location=(250,50)
    bg=node('Background',-380,-70)
    uv=node('TexCoord',-1530,-500)
    xyz=node('SeparateXYZ',-1290,-240)
    link(uv.outputs['Window'],xyz.inputs[0])
    gradient=node('ValToRGB',-1040,-180)
    gradient.color_ramp.elements[0].color=(.58,.65,1,1)
    gradient.color_ramp.elements[1].color=(.035,.242,.97,1)
    link(xyz.outputs['Y'],gradient.inputs['Fac'])
    if layer.exists():
        clouds=node('TexImage',-1050,-470)
        clouds.image=b.data.images.load(str(layer))
        clouds.image.pack()
        link(uv.outputs['Window'],clouds.inputs['Vector'])
        blend=node('MixRGB',-680,-250)
        link(clouds.outputs['Alpha'],blend.inputs[0])
        link(gradient.outputs[0],blend.inputs[1])
        link(clouds.outputs[0],blend.inputs[2])
        link(blend.outputs[0],bg.inputs[0])
    else:link(gradient.outputs[0],bg.inputs[0])
    mix=node('MixShader',-60,50)
    rays=node('LightPath',-430,615)
    link(rays.outputs[0],mix.inputs[0])
    link(env.outputs[0],mix.inputs[1])
    link(bg.outputs[0],mix.inputs[2])
    link(mix.outputs[0],original.inputs['Surface'])
    # Use emission-only glare so the bright grass never washes out.
    scene.use_nodes=True
    comp=scene.node_tree
    scene.view_layers[0].use_pass_emit=True
    rl=comp.nodes.get('Render Layers')
    out=comp.nodes.get('Composite')
    glare=comp.nodes.new('CompositorNodeGlare')
    glare.glare_type='FOG_GLOW'
    glare.quality='HIGH'
    glare.threshold=.6
    glare.size=7
    glare.mix=1
    add=comp.nodes.new('CompositorNodeMixRGB')
    add.blend_type='ADD'
    add.inputs[0].default_value=1
    comp.links.new(rl.outputs['Emit'],glare.inputs[0])
    comp.links.new(rl.outputs['Image'],add.inputs[1])
    comp.links.new(glare.outputs[0],add.inputs[2])
    comp.links.new(add.outputs[0],out.inputs[0])
    rl.location=(-500,0)
    glare.location=(-230,-220)
    add.location=(10,0)
    out.location=(240,0)
