"""Fracture a floating island into bevelled Voronoi blocks, then fit a light seal."""
import math
from math import sin,cos,tau,pi
import bmesh
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np
from scipy.spatial import ConvexHull,HalfspaceIntersection
from meadow import edge
from shapes import Z

def cell(mesh,points,center,rng):
    # Dissolve triangulation edges of the convex cell before cutting the bevels.
    hull=ConvexHull(points)
    bm=bmesh.new()
    verts=[bm.verts.new(p) for p in points]
    for tri,(a,b,c,_) in zip(hull.simplices,hull.equations):
        f=bm.faces.new([verts[j] for j in tri])
        f.normal_update()
        if f.normal.dot(V((a,b,c)))<0:f.normal_flip()
    bmesh.ops.dissolve_limit(bm,angle_limit=.084,edges=list(bm.edges),verts=list(bm.verts))
    bm.normal_update()
    # Cut larger chips where a cell meets the sky. Collapse very short edges
    # before beveling so a single thin face cannot clamp an entire block.
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.085)
    bm.normal_update()
    for v in bm.verts:
        d=V(v.co)-V(center)
        v.co-=.012*d
    bmesh.ops.bevel(bm,geom=list(bm.edges),offset=.064,segments=1,affect='EDGES',clamp_overlap=True)
    bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.002)
    bm.normal_update()
    bmesh.ops.triangulate(bm,faces=list(bm.faces))
    tile='rock'+str(rng.integers(4))
    bm.verts.index_update()
    vs=[v.co.copy() for v in bm.verts]
    # Per-face box projection with a common tile origin per stone.
    fs=[tuple(v.index for v in f.verts) for f in bm.faces]
    axes=[max(range(3),key=lambda j:abs(f.normal[j])) for f in bm.faces]
    extent=max(.83,max((p-V(center)).length for p in vs))
    def uv(i,k):
        p=(vs[k]-V(center))*(.49/extent)
        return (.5+p[(axes[i]+1)%3],.5+p[(axes[i]+2)%3])
    mesh.add(vs,fs,tile,False,uv)
    bm.free()

def crag(mesh,w,d,layers,seed,count,xoff=0,gray=False):
    rng=np.random.default_rng(seed)
    outline=[]
    for j,(sx,sy,z,drift) in enumerate(layers):
        for i in range(14):
            a=tau*(i+.33+.3*j)/14
            p=edge(w*sx,d*sy,a)*rng.uniform(.96,1.025)
            outline.append([p.x+drift+xoff,p.y,z+rng.uniform(-.068,.068)])
    hull=ConvexHull(outline)
    planes=hull.equations
    if gray:
        mesh.add(outline,hull.simplices,'rock0',False,[(.5,.5)]*len(outline))
        return
    lo,hi=np.min(outline,axis=0),np.max(outline,axis=0)
    candidates=rng.uniform(lo,hi,(8000,3))
    inside=(candidates@planes[:,:3].T+planes[:,3]).max(axis=1)<-.017
    pool=candidates[inside]
    # Spread the seeds throughout the volume instead of making regular rows.
    sites=[pool[0]]
    distances=np.full(len(pool),1e8)
    for it in range(count-1):
        distances=np.minimum(distances,np.sum((pool-sites[-1])**2,axis=1))
        sites.append(pool[np.argmax(distances*rng.uniform(.55,1.35,len(pool)))])
    sites=np.asarray(sites)
    for i,origin in enumerate(sites):
        rest=np.delete(sites,i,axis=0)
        cuts=np.column_stack((rest-origin,((origin**2).sum()-(rest**2).sum(axis=1))/2))
        points=HalfspaceIntersection(np.concatenate((planes,cuts)),origin).intersections
        # The inner skeleton gives the fissures a dark floor.
        if (points@planes[:,:3].T+planes[:,3]).max() < -1e-4:continue
        avg=np.mean(points,axis=0)
        shift=avg-np.array([xoff,0,.1])
        shift*=rng.uniform(-.026,.092)/np.linalg.norm(shift)
        cell(mesh,points+shift,avg+shift,rng)
    core=np.asarray(outline)
    scale=np.array([.88,.84,.88])
    core=(core-np.array([xoff,0,0]))*scale+np.array([xoff,0,0])
    mesh.add(core,hull.simplices,'dirt')

def seal(mesh,x,z):
    # Trace the same asymmetric outer loop and inner oval on both fronts.
    tree=BVHTree.FromPolygons(mesh.v,mesh.faces)
    def drape(coords):
        hits=[]
        for a,b in coords:
            px=x+a*.9-b*.52
            pz=z+b*.9+a*.52
            hit=tree.ray_cast(V((px,-6,pz)),V((0,1,0)))[0]
            hits.append(hit)
        # Bridge fine joints instead of drawing lines down the cracks.
        original=[p.copy() for p in hits]
        for j in range(len(hits)):
            hits[j].y=min(h.y+.78*abs(h.z-hits[j].z)+.76*abs(h.x-hits[j].x) for h in original)-.018
        for radius,offset,material in [(.053,.01,'Rune'),(.022,.056,'Light')]:
            mesh.tube([p-V((0,offset,0)) for p in hits],radius,'ice',5,material=material)
    loop=[(.406*cos(a),.31*sin(a)) for a in np.linspace(1.035,7.23,34)]
    loop.extend([(.14,.34),(.145,.435),(.23,.48),(.375,.495)])
    drape(loop)
    drape([(.136*cos(a),.105*sin(a)) for a in np.linspace(0,6.275,17)])

def island(mesh,w,d,gray):
    wide=w>7
    if wide:
        crag(mesh,w,d,[(.99,.99,-.15,0),(.956,.95,-.96,-.11),(.67,.77,-1.89,-.46),
                        (.32,.48,-2.83,-.92),(.014,.04,-3.44,-1.02)],673,56,gray=gray)
        crag(mesh,2.77,2.89,[(.96,.97,-.26,0),(.91,.94,-1.35,.04),(.13,.135,-2.69,-.38)],394,12,2.77,gray)
    else:
        crag(mesh,w,d,[(.98,.97,-.18,0),(.953,.96,-1.18,.06),(.716,.83,-2.38,.05),
                        (.35,.46,-3.49,-.13),(.018,.04,-4.24,-.1)],501,73,gray=gray)
    if not gray:seal(mesh,-.46 if wide else .48,-2.03 if wide else -2.29)
