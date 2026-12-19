"""Parametric geometry for the Rabbit Jump courier. Y up, nose along +Z, metres."""
import numpy as np
from math import sin, cos, pi, sqrt
from scipy.spatial.transform import Rotation
from scipy.interpolate import CubicSpline

def rotation(angles):
    return Rotation.from_euler('xyz', angles, degrees=True).as_matrix()

def rgb(s):
    if not isinstance(s,str): return np.array(s)
    return np.array(list(bytes.fromhex(s.lstrip('#'))))/255.

def mix(a,b,x):
    return rgb(a)*(1-x)+rgb(b)*x

def norm(v):
    return v / np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1.e-10)

def signed(x,p):
    return np.sign(x)*np.abs(x)**p

class Joint:
    all = {}
    def __init__(self,name,parent=None,p=(0,0,0),r=(0,0,0),s=(1,1,1)):
        assert name not in Joint.all
        self.name,self.parent = name,parent
        self.bind = np.array((p,r,s),float)
        self.index = len(Joint.all)
        self.chunks = []
        self.children = []
        if parent: parent.children.append(self.index)
        Joint.all[name] = self

    def add(self,v,f,color,shine=.035,center=(0,0,0),angles=(0,0,0),flip=False):
        v=np.asarray(v,dtype=float).reshape(-1,3)
        f=np.asarray(f,dtype=int).reshape(-1,3)
        if flip: f=f[:,::-1]
        colors=np.broadcast_to(rgb(color),v.shape).copy()
        v=v@rotation(angles).T+center
        self.chunks.append((v,f,colors,np.full(len(v),shine)))

    def geometry(self):
        if not self.chunks: return None
        vs,fs,cs,ss=zip(*self.chunks)
        f=np.concatenate([a+i for a,i in zip(fs,np.cumsum([0]+[len(v) for v in vs]))])
        v=np.vstack(vs)
        a,b,c=v[f].transpose((1,0,2))
        n=np.cross(b-a,c-a)
        good=np.linalg.norm(n,axis=1)>1.e-11
        f,n=f[good],n[good]
        smooth=np.zeros_like(v)
        for k in range(3): np.add.at(smooth,f[:,k],n)
        return v,norm(smooth),np.vstack(cs),np.concatenate(ss),f

    def ball(self,center,size,color,angles=(0,0,0),N=16,M=10,power=1,shine=.035,form=None):
        # Shared pole vertices keep the highlights smooth on a rounded silhouette.
        a=np.arange(N)*2*pi/N
        b=np.arange(1,M)[:,None]*pi/M-pi/2
        ring=np.stack([np.sin(a)*np.cos(b),np.broadcast_to(np.sin(b),(M-1,N)),np.cos(a)*np.cos(b)],-1)
        v=np.vstack([ring.reshape(-1,3),[0,-1,0],[0,1,0]])
        v=signed(v,power)
        if form: v,color=form(v.copy(),color)
        f=strip(N,M-1).tolist()
        for i in range(N):
            j=(i+1)%N
            f.extend([(len(v)-2,j,i),(len(v)-1,i+(M-2)*N,j+(M-2)*N)])
        self.add(v*size,f,color,shine,center,angles)

    def line(self,pts,r,color,steps=0,N=8,shine=.04,loop=False):
        pts=np.asarray(pts,float)
        if loop: pts=np.vstack([pts,pts[0]])
        rad=np.broadcast_to(r,(len(pts),))
        if steps>1:
            t=np.arange(len(pts))
            u=np.linspace(0,len(pts)-1,steps)
            pts=CubicSpline(t,pts,bc_type='periodic' if loop else 'natural')(u)
            rad=np.interp(u,t,rad)
        if loop: pts,rad=pts[:-1],rad[:-1]
        tangent=norm(np.roll(pts,-1,axis=0)-np.roll(pts,1,axis=0))
        if not loop:
            tangent[0],tangent[-1]=norm(pts[1]-pts[0]),norm(pts[-1]-pts[-2])
        axis=np.eye(3)[np.argmin(np.max(abs(tangent),axis=0))]
        right=norm(np.cross(tangent,axis))
        up=np.cross(right,tangent)
        a=np.arange(N)[None,:,None]*2*pi/N
        grid=pts[:,None]+rad[:,None,None]*(right[:,None]*np.sin(a)+up[:,None]*np.cos(a))
        self.add(grid,strip(N,len(pts),loop),color,shine)
        if not loop:
            for end in (0,-1):
                f=[(N,i,(i+1)%N) for i in range(N)]
                self.add(np.vstack([grid[end],pts[end]]),f,color,shine,flip=(end==0))

    def torus(self,center,rx,ry,r,color,angles=(0,0,0),N=32,M=8,shine=.22,power=1):
        a,b=np.arange(N)[:,None]*2*pi/N,np.arange(M)[None,:]*2*pi/M
        x,y=signed(np.cos(a),power),signed(np.sin(a),power)
        v=np.stack([x*(rx+r*np.cos(b)),y*(ry+r*np.cos(b)),np.broadcast_to(r*np.sin(b),(N,M))],axis=2)
        self.add(v,strip(M,N,True),color,shine,center,angles,flip=True)

def strip(n,m,loop=False):
    a=np.arange(n*(m if loop else m-1))
    b=a+1-((a+1)%n==0)*n
    c=(a+n)%(m*n)
    d=(b+n)%(m*n)
    return np.concatenate([np.stack([a,b,c],1),np.stack([b,d,c],1)])

def tube(joint,a,b,r,c,**kwargs):
    a,b=np.array(a),np.array(b)
    v=b-a
    l=np.linalg.norm(v)
    e=Rotation.align_vectors([v/l],[[0,1,0]])[0].as_euler('xyz',degrees=True)
    joint.ball((a+b)*.5,(r,l/2+r*.66,r),c,e,**kwargs)

