"""Soft turf, folded heart-shaped leaves, runners, grass tufts and daisies."""
from math import sin,cos,pi,tau,copysign,acos
from random import Random
from mathutils import Vector as V, Matrix
from shapes import Z,FRONT

def edge(w,d,a):
    def f(t):return copysign(abs(t)**.65,t)
    return V((w*.5*f(cos(a)),d*.5*f(sin(a)),0))

def front(w,d,x):
    return -d*.5*max(0,1-abs(x*2/w)**(2/.65))**(.65/2)

def leaf(mesh,p,normal,length,width,bend,hue,full=True):
    side=Z.cross(normal)
    # A curl over the edge with a lifted midrib and two lobes.
    verts=[]
    uvs=[]
    faces=[]
    shape=[(0,.29),(.18,.95),(.38,1),(.63,.91),(.86,.42),(1,.042)]
    if not full:shape=[(0,.35),(.34,1),(.73,.65),(1,.06)]
    ks=(-1,-.55,0,.55,1) if full else (-1,0,1)
    n=len(ks)
    for j,(t,r) in enumerate(shape):
        for i,k in enumerate(ks):
            across=k*r*width
            v=side*(bend*t+across+.32*bend*sin(pi*t))
            v+=Z*(length*(.24*sin(pi*t)-t*.94)+abs(k)*width*.24*(1-t)+sin(pi*abs(k))*width*.19*(1-t))
            v+=normal*(length*(.33*sin(pi*t)+.24*t)+width*(.26-.30*k*k)*r)
            verts.append(p+v)
            uvs.append((.5+.49*k,t))
            if i and j:
                a=len(verts)-1
                faces.append((a-n-1,a-n,a,a-1))
    # Close with a low curved back; share only the lip between the two sides.
    for j in range(len(shape)-1):
        a=j*n
        faces.append((a,a+n,a+2*n-1,a+n-1))
    for j in (0,len(shape)-1):
        a=j*n
        faces.append(tuple(range(a,a+n)))
    mesh.add(verts,faces,'leaf'+str(hue),True,uvs)

def daisy(m,p,size,tilt,phase):
    axis=Matrix.Rotation(tilt,3,'X')
    tiny=size<.2
    for j in range(5):
        a=phase+j*tau/5
        rot=axis@Matrix.Rotation(a,3,'Y')
        m.egg(p+rot@V((size*.52,0,0)),(size*.52,size*.246,size*.371),'cream',6 if tiny else 8,3 if tiny else 5,rot)
    m.egg(p+axis@V((0,-size*.2,0)),(size*.31,size*.265,size*.31),'amber',7,4,axis)
    if tiny:return
    for j in range(5):
        a=j*tau/5
        m.egg(p+axis@V((size*.18*cos(a),-size*.39,size*.18*sin(a))),(size*.067,)*3,'sun',5,3)

def grass(m,w,d,gray=False):
    cart=w<5
    R=Random(311+int(w*100))
    n=48
    cap=[edge(w,d,tau*i/n) for i in range(n)]
    depth=.255 if cart else .44
    # Connected sides and a continuous flat centre with a narrow rolled edge.
    vs=[p*k-Z*z for k,z in [(.925,depth),(.995,.165),(1,.085),(.97,.012)] for p in cap]
    vs.append(V((0,0,0)))
    faces=[list(range(n))[::-1]]
    for j in range(3):
        for i in range(n):
            a=n*j+i
            b=n*j+(i+1)%n
            faces.append((a,b,b+n,a+n))
    faces.extend((4*n,3*n+i,3*n+(i+1)%n) for i in range(n))
    m.add(vs,faces,'lawn',True,[(.5+p.x/w,.5+p.y/d) for p in vs])
    if gray:return
    # Space leaves by distance, not angle, around the superellipse.
    path=[edge(w,d,tau*i/320) for i in range(321)]
    dist=[0]
    for a,b in zip(path,path[1:]):dist.append(dist[-1]+(b-a).length)
    for layer in (0,1):
        count=round(dist[-1]/((.25 if cart else .403)*(1 if layer==0 else .87)))
        k=0
        for i in range(count):
            u=(i+layer*.46+R.uniform(.01,.21))*dist[-1]/count
            while dist[k+1]<u:k+=1
            v=path[k].lerp(path[k+1],(u-dist[k])/(dist[k+1]-dist[k]))
            normal=(path[k+1]-path[k]).cross(Z).normalized()
            l=(.39 if cart else .71)*R.uniform(.72,1.145)*(.729 if layer else 1)
            width=(.195 if cart else .296)*R.uniform(.81,1.13)
            root=v*(.978 if layer else .979)+Z*(.001 if layer else -.054)
            leaf(m,root,normal,l,width,R.uniform(-.287,.287) if layer else R.uniform(-.265,.265),R.choice([0,3,3] if layer else [0,1,1,2]),normal.y<-.32 and not layer)
            if layer==1:
                for _ in range(R.randint(1,3)):
                    root=v*R.uniform(.83,.955)
                    lean=normal*R.uniform(.075,.17)+V((R.uniform(.074,.224),0,0))
                    tuft(m,root,lean,R.uniform(.066,.177),R)
    # Several small clusters bend along the wind, leaving the centre clear.
    grass_rng=Random(72)
    for j in range(23):
        x=grass_rng.uniform(-w*.45,w*.45)
        for k in range(3):
            y=-front(w,d,x)*grass_rng.uniform(.69,.94)
            tuft(m,V((x+.036*k,y,0)),V((grass_rng.uniform(.085,.245),.03,0)),
                 grass_rng.uniform(.074,.196),grass_rng)
    # Short blades break up the surface without changing the landing plane.
    for _ in range(round(4*w*d)):
        x=R.uniform(-.46,.46)*w
        y=R.uniform(-.47,.47)*d
        if abs(y)<-front(w,d,x)-.11:
            blade(m,V((x,y,0)),R.uniform(.031,.067),R.uniform(.015,.083),R)
    if cart:
        for i,x in enumerate((-1.02,1.32)):
            p=V((x,front(w,d,x)-.205,-.056))
            m.tube([p,p-FRONT*.248-Z*.081],.028,'ivy',5)
            daisy(m,p,.252,-.48,.13+i)
    else:
        spots=((-1.59,2.38),(2.28,1.92)) if w<7 else ((-3.06,2.02),(1.24,2.45))
        for j,(x,drop) in enumerate(spots):
            y=front(w,d,x)
            line=[V((x+.08*sin(i*.88+j),y-.07+.21*(i/9)**2,-.32-drop*i/9)) for i in range(10)]
            m.tube(line,lambda k:.043-k*.0025,'ivy',6)
            for i,p in enumerate(line):
                side=(-1)**(j+i)
                s=1-i*.055
                leaf(m,p,FRONT,.531*s,.21*s,side*R.uniform(.14,.41)*s,R.choice([0,1,2]),False)
            daisy(m,V((x+(j-.5)*.24,y-.32,-.156)),.392 if w<7 else .34,-.6,.74+j)
        if w>7:
            for x in (-3.14,1.64):daisy(m,V((x,.95,.036)),.168,-1.34,.9)

def blade(m,p,h,dx,R):
    dy=R.uniform(-.065,.065)
    w=h*.25
    vs=[p+V((-w,0,-.025)),p+V((w,0,-.025)),p+V((0,w*1.7,-.025)),p+V((dx,dy,h))]
    fs=[(0,2,1),(0,1,3),(1,2,3),(2,0,3)]
    m.add(vs,fs,R.choice(['lime','blade','lemon','lime']),True)

def tuft(m,p,lean,h,R):
    # Tapered cross-section and a curved tip, never a flat ribbon.
    cross=Z.cross(lean).normalized()*R.uniform(.022,.052)
    a=p-Z*.043
    b=p+lean*.175+Z*h*.69
    c=p+lean*.57+Z*h*.965
    end=p+lean+Z*h
    vs=[a-cross,a+cross,a-Z*.023,b-cross*.75,b+cross*.75,c-cross*.42,c+cross*.42,end]
    fs=[(2,1,0),(0,1,4,3),(1,2,4),(2,0,3),(3,4,6,5),(3,5,2),(4,2,6),
        (5,6,7),(2,5,7),(6,2,7)]
    m.add(vs,fs,R.choice(['blade','lemon','lime']),True)
