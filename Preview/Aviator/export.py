"""Run 'python export.py' to build the standard glTF 2.0 asset and the offline viewer."""
import json, struct, base64
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from courier import build, Joint
from motion import clips, pose

HERE=Path(__file__).parent
doc={'asset':{'version':'2.0','generator':'Rabbit Jump • Aviator'},'scene':0,
     'scenes':[{'nodes':[0]}],'nodes':[],'meshes':[],'animations':[],
     'materials':[{'name':'Courier enamel & cotton','doubleSided':True,
                   'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.625}}],
     'buffers':[], 'bufferViews':[], 'accessors':[]}
buf=bytearray()

def add(values,kind,normalized=False,bounds=False):
    while len(buf)%4: buf.append(0)
    data=values.tobytes()
    doc['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(data)})
    buf.extend(data)
    a={'bufferView':len(doc['bufferViews'])-1,'count':len(values),'type':kind,
       'componentType':{'f':5126,'B':5121,'H':5123}[values.dtype.char]}
    if bounds:
        a.update(min=values.min(axis=0).reshape(-1).tolist(),max=values.max(axis=0).reshape(-1).tolist())
    if normalized: a['normalized']=True
    doc['accessors'].append(a)
    return len(doc['accessors'])-1

def encode(raw):
    q=Rotation.from_euler('xyz',raw[:,:,1,:].reshape(-1,3),degrees=True).as_quat().reshape(*raw.shape[:2],4)
    q[1:]*=np.cumprod(np.where((q[1:]*q[:-1]).sum(2)<0,-1.,1.),axis=0)[:,:,None]
    return dict(translation=raw[:,:,0,:],rotation=q,scale=raw[:,:,2,:])

def export(folder):
    build()
    joints=list(Joint.all.values())
    rest=encode(pose(1,0.,clips[0][2])[None])
    for j in joints:
        node={'name':j.name}
        for path,x in rest.items():
            node[path]=x[0,j.index].round(7).tolist()
        if j.children: node['children']=j.children
        geo=j.geometry()
        if geo:
            v,n,c,shine,f=geo
            assert np.max(f)<65535 and np.min(f)>=0
            # glTF stores linear RGB. _GLOSS is optional in third-party viewers.
            color=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
            attr={'POSITION':add(v.astype('f'),'VEC3',bounds=True),
                  'NORMAL':add(n.astype('f'),'VEC3'),
                  'COLOR_0':add(np.round(np.c_[np.clip(color,0,1),np.ones(len(c))]*65535).astype('H'),'VEC4',True),
                  '_GLOSS':add(shine.astype('f'),'SCALAR')}
            node['mesh']=len(doc['meshes'])
            doc['meshes'].append({'name':j.name,'primitives':[{'attributes':attr,
                'indices':add(f.ravel().astype('H'),'SCALAR'),'material':0}]})
        doc['nodes'].append(node)
    for i,(name,ru,dur,category) in enumerate(clips,1):
        times=np.linspace(0,dur,round(dur*30)+1)
        raw=np.array([pose(i,t/dur,dur) for t in times])
        assert np.isfinite(raw).all() and (raw[:,:,2,:]>0).all(),name
        samplers,channels=[],[]
        keys={}
        for path,x in encode(raw).items():
            for j in joints:
                vals=x[:,j.index]
                error=np.linalg.norm(vals-rest[path][0,j.index],axis=1)
                if np.max(error)<1e-6: continue
                keep=[0]
                # Drop redundant flat keys. Keep the end time on every channel.
                for k in range(1,len(vals)-1):
                    if np.max(abs(vals[k]-vals[k-1]))>1.e-6 or np.max(abs(vals[k]-vals[k+1]))>1.e-6:
                        keep.append(k)
                keep.append(len(vals)-1)
                if tuple(keep) not in keys: keys[tuple(keep)]=add(times[keep].astype('f'),'SCALAR',bounds=True)
                channels.append({'sampler':len(samplers),'target':{'node':j.index,'path':path}})
                samplers.append({'input':keys[tuple(keep)],'interpolation':'LINEAR',
                                 'output':add(vals[keep].astype('f'),'VEC'+str(vals.shape[1]))})
        doc['animations'].append({'name':f'{i:02}_{name}','samplers':samplers,'channels':channels,
                                   'extras':{'label':ru,'category':category,'duration':dur}})
    while len(buf)%4: buf.append(0)
    doc['buffers']=[{'byteLength':len(buf)}]
    data=json.dumps(doc,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    data+=b' '*(-len(data)%4)
    binary=struct.pack('<4sIIII',b'glTF',2,28+len(buf)+len(data),len(data),0x4e4f534a)+data
    binary+=struct.pack('<I4s',len(buf),b'BIN\0')+buf
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'Aviator.glb').write_bytes(binary)
    if (HERE/'index.html').exists():
        html=(HERE/'index.html').read_text(encoding='utf-8').replace('<script src="viewer.js"></script>\n<script>', '<script>\n'+(HERE/'viewer.js').read_text(encoding='utf-8'))
        html=html.replace('@@ASSET@@',base64.b64encode(binary).decode())
        (folder/'Rabbit-Jump-Studio.html').write_text(html,encoding='utf-8')
    print(len(joints),'nodes,',len(clips),'clips,',len(binary),'bytes')

if __name__=='__main__': export(HERE/'dist')

