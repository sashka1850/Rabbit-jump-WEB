/* Offline glTF player for the courier. All matrices are row-major 3x4.
   The software renderer works on machines where WebGL is disabled. */
function model(buffer) {
  const size=new DataView(buffer).getUint32(12,true);
  const doc=JSON.parse(new TextDecoder().decode(new Uint8Array(buffer,20,size)));
  const access=doc.accessors.map(a=>{
    const v=doc.bufferViews[a.bufferView], type={5126:Float32Array,5123:Uint16Array}[a.componentType];
    return new type(buffer,28+size+v.byteOffset,v.byteLength/type.BYTES_PER_ELEMENT);
  });
  const srgb=Float32Array.from({length:65536},(_,k)=>{
    let x=k/65535;return x<.0031308?x*12.92:1.055*Math.pow(x,1/2.4)-.055;
  });
  const parts=doc.nodes.map(n=>{
    const obj={parent:-1,translation:n.translation,rotation:n.rotation,scale:n.scale,world:null};
    if(n.mesh==null)return obj;
    const prim=doc.meshes[n.mesh].primitives[0], attr=prim.attributes;
    const pos=access[attr.POSITION], normal=access[attr.NORMAL], color=access[attr.COLOR_0];
    const colors=new Float32Array(pos.length);
    for(let i=0,k=0;i<pos.length;i+=3,k+=4)
      for(let j=0;j<3;j++)colors[i+j]=srgb[color[k+j]];
    return Object.assign(obj,{pos,normal,colors,gloss:access[attr._GLOSS],
      triangles:access[prim.indices],output:new Float32Array(pos.length*2)});
  });
  doc.nodes.forEach((n,j)=>(n.children||[]).forEach(i=>parts[i].parent=j));
  const clips=doc.animations.map(a=>Object.assign({},a.extras,{
    name:a.name,tracks:a.channels.map(c=>{
      const sam=a.samplers[c.sampler];
      return {id:c.target.node,path:c.target.path,t:access[sam.input],value:access[sam.output]};
    })
  }));
  function sample(index,phase,yaw,pitch,lift=0,shift=0){
    const clip=clips[index],time=clip.duration*phase;
    doc.nodes.forEach((n,j)=>{
      const part=parts[j];part.translation=n.translation;part.rotation=n.rotation;part.scale=n.scale;
    });
    for(const {id,path,t,value} of clip.tracks) {
      let lo=0, hi=t.length-1;
      while(hi-lo>1) {let mid=(lo+hi)>>1;if(t[mid]<time)lo=mid;else hi=mid;}
      const k=(time-t[lo])/(t[hi]-t[lo]),count=path==='rotation'?4:3;
      const v=[];
      for(let r=0;r<count;r++)v.push(value[lo*count+r]*(1-k)+value[hi*count+r]*k);
      if(count===4){let d=1/Math.hypot(...v);for(let r=0;r<4;r++)v[r]*=d;}
      parts[id][path]=v;
    }
    const a=yaw*Math.PI/180,b=pitch*Math.PI/180;
    const c=Math.cos(a),s=Math.sin(a),cb=Math.cos(b),sb=Math.sin(b);
    const view=[c,0,s,shift,sb*s,cb,-sb*c,lift,-cb*s,sb,cb*c,0];
    for(const p of parts){
      const [x,y,z,w]=p.rotation,[u,v,r]=p.scale,[tx,ty,tz]=p.translation;
      const matrix=[
        (1-2*y*y-2*z*z)*u,(2*x*y-2*z*w)*v,(2*x*z+2*y*w)*r,tx,
        (2*x*y+2*z*w)*u,(1-2*x*x-2*z*z)*v,(2*y*z-2*x*w)*r,ty,
        (2*x*z-2*y*w)*u,(2*y*z+2*x*w)*v,(1-2*x*x-2*y*y)*r,tz];
      const M = p.parent<0?view:parts[p.parent].world;
      const dest=p.world||(p.world=new Float32Array(12));
      for(let i=0;i<12;i+=4)for(let k=0;k<4;k++)
        dest[i+k]=M[i]*matrix[k]+M[i+1]*matrix[k+4]+M[i+2]*matrix[k+8]+(k===3?M[i+3]:0);
    }
    return parts;
  }
  return {clips,sample};
}

function studio(width,height){
  const n=width*height, w=width,h=height;
  const pixels=new Uint8ClampedArray(n*4),base=new Uint8ClampedArray(n*4);
  const depth=new Float32Array(n);
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){
    let i=(y*w+x)*4, v=y/h;
    let light=Math.max(0,1.05-.76*((x/w-.42)**2+(v-.41)**2));
    let floor=Math.min(1,Math.max(0,(v-.60)*3.2));
    base[i]=115+67*light+43*v+16*floor;
    base[i+1]=172+46*light+17*v+1*floor;
    base[i+2]=204+43*light-2*v-14*floor;
    base[i+3]=255;
  }
  function draw(part,scale,cx,cy){
    const m=part.world,t=part.triangles,P=part.pos,N=part.normal,C=part.colors,out=part.output,S=part.gloss;
    const A=m[0],B=m[1],D=m[2],E=m[4],F=m[5],G=m[6],H=m[8],I=m[9],J=m[10];
    const na=F*J-G*I,nb=G*H-E*J,nc=E*I-F*H,ne=D*I-B*J,nf=A*J-D*H,ng=B*H-A*I,
      nh=B*G-D*F,ni=D*E-A*G,nj=A*F-B*E;
    if(A*na+B*nb+D*nc<.000008)return;
    for(let i=0,k=0;i<P.length;i+=3,k+=6){
      const x=P[i],y=P[i+1],z=P[i+2];
      out[k]=cx+scale*(A*x+B*y+D*z+m[3]);
      out[k+1]=cy-scale*(E*x+F*y+G*z+m[7]);
      out[k+2]=H*x+I*y+J*z+m[11];
      const a=N[i],b=N[i+1],c=N[i+2];
      let nx=na*a+nb*b+nc*c,ny=ne*a+nf*b+ng*c,nz=nh*a+ni*b+nj*c;
      const d=1/Math.sqrt(nx*nx+ny*ny+nz*nz+1e-20);
      nx*=d;ny*=d;nz*=d;
      // Broad warm key, soft sky fill, cool shadow and amber rim.
      const key=Math.max(0,.39+.61*(.46*nx+.696*ny+.55*nz));
      const rim=Math.max(0,-nx*.72+ny*.60-nz*.32);
      const edge=1-Math.max(0,nz);
      const fresnel=edge*edge*edge;
      const glint=Math.max(0,nx*.265+ny*.39+nz*.882);
      const s4=glint*glint*glint*glint,s16=s4*s4*s4*s4;
      const spec=(.32*s16+.88*s16*s16*s16)*S[i/3];
      const bnc=Math.max(0,-ny);
      const bloom=100*(spec*2.15+.22*fresnel+.4*rim*rim);
      out[k+3]=C[i]*(171+107*key+27*rim+42*bnc*bnc)+bloom;
      out[k+4]=C[i+1]*(165+101*key+24*rim+25*bnc*bnc)+bloom*.87;
      out[k+5]=C[i+2]*(193+68*key+18*rim+12*bnc*bnc)+bloom*.73;
    }
    for(let f=0;f<t.length;f+=3){
      const a=t[f]*6,b=t[f+1]*6,c=t[f+2]*6;
      const ax=out[a],ay=out[a+1],bx=out[b],by=out[b+1],cx=out[c],cy=out[c+1];
      const x1=bx-ax,y1=by-ay,x2=cx-ax,y2=cy-ay;
      const det=x1*y2-x2*y1;
      if(det>=-.0001)continue;
      const left=Math.max(0,Math.ceil(Math.min(ax,bx,cx))),right=Math.min(w-1,Math.floor(Math.max(ax,bx,cx)));
      const top=Math.max(0,Math.ceil(Math.min(ay,by,cy))),bottom=Math.min(h-1,Math.floor(Math.max(ay,by,cy)));
      const ux=y2/det,uy=-x2/det,vx=-y1/det,vy=x1/det;
      const z=out[a+2],z1=out[b+2]-z,z2=out[c+2]-z;
      for(let y=top;y<=bottom;y++){
        let u=(left-ax)*ux+(y-ay)*uy,v=(left-ax)*vx+(y-ay)*vy;
        for(let x=left,j=left+y*w;x<=right;x++,j++,u+=ux,v+=vx){
          if(u<-.00001||v<-.00001||u+v>1.00001)continue;
          const at=z+z1*u+z2*v;
          if(depth[j]>at)continue;
          depth[j]=at;
          const q=1-u-v;
          pixels[j*4]=q*out[a+3]+u*out[b+3]+v*out[c+3];
          pixels[j*4+1]=q*out[a+4]+u*out[b+4]+v*out[c+4];
          pixels[j*4+2]=q*out[a+5]+u*out[b+5]+v*out[c+5];
        }
      }
    }
  }
  function render(parts,scale,originX,originY,shadow=1,motion=0){
    pixels.set(base);depth.fill(-9);
    const shadowX=originX+motion*scale;
    const sw=scale*(.77+.22*(1-shadow)),sh=.122*scale;
    for(let y=Math.max(0,Math.floor(originY-sh*2));y<Math.min(h,originY+sh*2);y++){
      for(let x=Math.max(0,Math.floor(shadowX-sw*2));x<Math.min(w,shadowX+sw*2);x++){
        const d=((x-shadowX+.06*scale)/sw)**2+((y-originY)/sh)**2;
        const alpha=shadow*(.20*Math.exp(-d*1.6)+.30*Math.exp(-d*5.6));
        let j=4*(y*w+x);
        pixels[j]-=alpha*201;pixels[j+1]-=alpha*176;pixels[j+2]-=alpha*118;
      }
    }
    for(let p of parts)if(p.pos)draw(p,scale,originX,originY);
    // Paired samples cancel slopes, keeping convex cheeks luminous at any zoom.
    const offs=[];
    for(let r of [.026,.078,.164])for(let i=0;i<4;i++){
      const a=i*Math.PI/4+r*8;
      offs.push(Math.round(scale*r*Math.cos(a))+w*Math.round(scale*r*Math.sin(a)));
    }
    for(let j=0;j<n;j++){
      if(depth[j]===-9)continue;
      let ao=0;
      for(let k=0;k<12;k++){
        const r=k<4?.026:k<8?.078:.164;
        const a=depth[j+offs[k]]-depth[j],b=depth[j-offs[k]]-depth[j];
        const va=a<-.6?-.7:a>.65?0:Math.min(1,Math.max(-1,a/(r+.32*Math.abs(a))));
        const vb=b<-.6?-.7:b>.65?0:Math.min(1,Math.max(-1,b/(r+.32*Math.abs(b))));
        if(va+vb>.08)ao+=va+vb-.08;
      }
      ao=Math.min(.38,ao*.031);
      pixels[j*4]*=1-ao;pixels[j*4+1]*=1-ao*1.07;pixels[j*4+2]*=1-ao*.79;
    }
    return pixels;
  }
  return render;
}
if(typeof module!=='undefined')module.exports={model,studio};


// Both the continuous jump audition and the individual takes use the same in-place tracks.
const cameraAngles=[39,44,28,30,30,65,66,59,48,70,56,52,48,24,34,32,36,22,22,34,33,26,32];
function stagePose(hero,index,phase,yaw,pitch,test=null) {
  const num=index+1,clamp=x=>Math.max(0,Math.min(1,x)),arc=t=>4*t*(1-t);
  let y=0,x=0;
  if(test){
    y=test.y;x=test.x;
  } else if(num===7){
    const t=clamp((phase-.235)/.765);
    y=.78*t*(2-t);x=.65*t-.18;
  } else if(num>=8 && num<=10) {
    y=.22+[.4,.69,.974][num-8]*arc(phase);
    x=(phase-.50)*[.68,1.02,1.40][num-8];
  } else if(num>=11 && num<=13){
    const t=clamp(phase/(num===13?.144:.207));
    y=(num===12?.823:.496)*(1-t*t);x=-.237*(1-t);
  } else if(num===20){
    y=.84-.86*phase*phase;x=.44*phase;
  } else if(num===21){
    y=.59*Math.sin(phase*Math.PI)+.077*Math.sin(phase*Math.PI*4);
  } else if(num===22){
    y=.648*arc(clamp((phase-.141)/.606));
  }
  const motion=x*Math.sin(yaw*Math.PI/180);
  const parts=hero.sample(index,phase,yaw,pitch,y,motion);
  return {parts,y,motion,shadow:Math.max(.22,1-1.10*Math.max(0,y))};
}
if(typeof module!=='undefined')Object.assign(module.exports,{stagePose,cameraAngles});
