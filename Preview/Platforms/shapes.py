"""Small indexed-mesh builder. Disconnected solids stay selectable in Edit Mode."""
from math import cos, sin, tau, pi
from mathutils import Vector as V, Matrix
from pathlib import Path
import bpy
import bmesh
import atlas

MATERIALS={}
Z=V((0,0,1))
FRONT=V((0,-1,0))
IDENT=Matrix.Identity(3)
YAXIS=Matrix.Rotation(pi/2,3,'X')
XAXIS=Matrix.Rotation(pi/2,3,'Y')
METAL={'brass','bronze','honey','silver','steel','gun','black','lip'}
def materials(filename):
    image=bpy.data.images.load(str(Path(filename).resolve()))
    image.pack()
    for name,metal,rough in [('Meadow',0,.68),('Foundry',.55,.235),('Lacquer',.14,.24)]:
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        mat.use_backface_culling=True
        nt=mat.node_tree
        shader=nt.nodes.get('Principled BSDF')
        shader.inputs['Roughness'].default_value=rough
        shader.inputs['Metallic'].default_value=metal
        tex=nt.nodes.new('ShaderNodeTexImage')
        tex.image=image
        tex.location=(-530,250)
        nt.links.new(tex.outputs['Color'],shader.inputs['Base Color'])
        MATERIALS[name]=mat
    for name,color,energy in [('Rune',(0,.17,1),2.6),('Light',(.045,.76,1),4.8)]:
        mat=bpy.data.materials.new(name)
        mat.use_nodes=True
        mat.use_backface_culling=True
        shader=mat.node_tree.nodes.get('Principled BSDF')
        shader.inputs['Base Color'].default_value=(*color,1)
        shader.inputs['Emission Color'].default_value=(*color,1)
        shader.inputs['Emission Strength'].default_value=energy
        MATERIALS[name]=mat

def bridge(a,b):
    if len(a)==1:
        return [(a[0],b[(j+1)%len(b)],n) for j,n in enumerate(b)]
    if len(b)==1:
        return [(n,a[(j+1)%len(a)],b[0]) for j,n in enumerate(a)]
    return [(n,a[(j+1)%len(a)],b[(j+1)%len(a)],b[j]) for j,n in enumerate(a)]

class Mesh:
    def __init__(self):
        self.v=[]
        self.faces=[]
        self.uv=[]
        self.mat=[]
        self.smooth=[]

    def add(self,verts,faces,color,smooth=False,uv=None,material=None):
        base=len(self.v)
        self.v.extend(map(V,verts))
        for i,face in enumerate(faces):
            key=color(i) if callable(color) else color
            self.faces.append(tuple(k+base for k in face))
            if uv is None:
                self.uv.extend([atlas.pixel(key)]*len(face))
            else:
                self.uv.extend(atlas.uv(key,*(uv(i,k) if callable(uv) else uv[k])) for k in face)
            self.mat.append(material or ('Foundry' if key in METAL else 'Meadow'))
            self.smooth.append(smooth)

    def rings(self,rings,color,smooth=True,material=None):
        vs=[]
        fs=[]
        for j,ring in enumerate(rings):
            ids=list(range(len(vs),len(vs)+len(ring)))
            vs.extend(ring)
            if j:fs.extend(bridge(prev,ids))
            elif len(ids)>1:fs.append(ids[::-1])
            prev=ids
        if len(prev)>1:fs.append(prev)
        self.add(vs,fs,color,smooth,material=material)

    def turn(self,p,profile,color,n=24,rot=IDENT,material=None):
        # Profile is radius, axial offset. A pole is always a single vertex.
        rings=[]
        for r,z in profile:
            ring=[V(p)+rot@V((r*cos(tau*i/n),r*sin(tau*i/n),z)) for i in range(n if r else 1)]
            rings.append(ring)
        self.rings(rings,color,True,material)

    def disc(self,p,r,h,color,n=20,rot=YAXIS,rim=None,material=None):
        e=min(h*.24,r*.12) if rim is None else rim
        a=h/2
        self.turn(p,[(r-e,-a),(r,-a+e),(r,a-e),(r-e,a),(r-e*1.35,a)],color,n,rot,material)

    def egg(self,p,radii,color,n=10,m=6,rot=IDENT):
        rings=[]
        for j in range(m+1):
            t=pi*(j/m-.5)
            rings.append([V(p)+rot@V((radii[0]*cos(t)*cos(a*tau/n),radii[1]*cos(t)*sin(a*tau/n),radii[2]*sin(t))) for a in range(1 if j in (0,m) else n)])
        self.rings(rings,color)

    def block(self,p,size,color,bevel=.035,rot=IDENT,wood=None,segments=2):
        bm=bmesh.new()
        bmesh.ops.create_cube(bm,size=1)
        for v in bm.verts:v.co=V([v.co[i]*size[i] for i in range(3)])
        if bevel:
            bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(bevel,min(size)*.46),segments=segments,affect='EDGES',profile=.5)
        bm.verts.index_update()
        vs=[v.co.copy() for v in bm.verts]
        fs=[tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        uv=None
        if wood is not None:
            uv=[(.5+v.x/size[0],wood+.22-.39*v.z/size[2]+.03*v.y/size[1]) for v in vs]
        self.add([V(p)+rot@v for v in vs],fs,color,False,uv)

    def tube(self,points,r,color,n=6,smooth=True,material=None):
        pts=list(map(V,points))
        rings=[]
        first=(pts[1]-pts[0]).normalized()
        side=first.orthogonal().normalized()
        for i,p in enumerate(pts):
            tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            other=tangent.cross(side).normalized()
            side=other.cross(tangent).normalized()
            rad=r(i) if callable(r) else r
            rings.append([p+rad*(cos(tau*j/n)*side+sin(tau*j/n)*other) for j in range(n)])
        self.rings(rings,color,smooth,material)

    def object(self,name,pivot=(0,0,0)):
        geo=bpy.data.meshes.new(name)
        geo.from_pydata([v-V(pivot) for v in self.v],[],self.faces)
        slots=list(dict.fromkeys(self.mat))
        for key in slots:geo.materials.append(MATERIALS[key])
        for face,mat,smooth in zip(geo.polygons,self.mat,self.smooth):
            face.material_index=slots.index(mat)
            face.use_smooth=smooth
        lay=geo.uv_layers.new(name='Atlas')
        for d,uv in zip(lay.data,self.uv):d.uv=uv
        bm=bmesh.new()
        bm.from_mesh(geo)
        bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
        # Explicit triangulation preserves the chosen diagonals for every engine.
        bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.to_mesh(geo)
        bm.free()
        geo.update()
        obj=bpy.data.objects.new(name,geo)
        bpy.context.scene.collection.objects.link(obj)
        obj.location=pivot
        return obj
