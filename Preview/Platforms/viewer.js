import * as T from 'three';
import {OrbitControls} from 'three/addons/controls/OrbitControls.js';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';

const viewport = document.querySelector('main');
const renderer = new T.WebGLRenderer({antialias:true, alpha:true});
renderer.setPixelRatio(Math.min(2,devicePixelRatio));
renderer.toneMapping=T.NeutralToneMapping;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
viewport.appendChild(renderer.domElement);
const scene=new T.Scene();
const pmrem=new T.PMREMGenerator(renderer);
const studio=new RoomEnvironment();
scene.environment=pmrem.fromScene(studio,.035).texture;
scene.environmentIntensity=.35;
pmrem.dispose();
studio.dispose();
const camera=new T.OrthographicCamera(-1,1,1,-1,.1,100);
const orbit=new OrbitControls(camera,renderer.domElement);
orbit.enablePan=false;
orbit.minZoom=.59;
orbit.maxZoom=3.6;
const hemi=new T.HemisphereLight(0xfff8ef,0xffcfb9,1.52);
scene.add(hemi);
function sun(x,y,z,color,energy){
  const light=new T.DirectionalLight(color,energy);
  light.position.set(x,y,z);
  if(x<0){
    light.castShadow=true;
    light.shadow.mapSize.set(2048,2048);
    Object.assign(light.shadow.camera,{left:-5,right:5,bottom:-5,top:5,near:.1,far:24});
    light.shadow.normalBias=.012;
    light.shadow.bias=-.00015;
  }
  scene.add(light);
}
sun(-4,7,5,0xffefd7,1.93);
sun(2,3,-4,0xffdd97,2.52);
sun(4,1,6,0xfff4ef,.86);
const loader=new GLTFLoader();
const assets=[];
const tabs=[...document.querySelectorAll('nav button')];
let index=0, mainWidth=9, mainHeight=6;
const draw=()=>renderer.render(scene,camera);
function resize(){
  const {clientWidth:w,clientHeight:h}=viewport;
  const scale=Math.max(mainWidth/w,mainHeight/h)/2;
  camera.left=-w*scale;
  camera.right=w*scale;
  camera.top=h*scale;
  camera.bottom=-h*scale;
  camera.updateProjectionMatrix();
  renderer.setSize(w,h);
  draw();
}
function select(i){
  index=i;
  assets.forEach((g,j)=>g.visible=j===i);
  tabs.forEach((tab,j)=>tab.setAttribute('aria-pressed',j===i));
  [mainWidth,mainHeight]=[[8.7,6.52],[7.1,4.52],[10.61,6.6]][i];
  const y=[-1.95,-.91,-1.47][i];
  orbit.target.set(0,y,0);
  camera.position.set(1,y+4,18);
  camera.zoom=1;
  camera.lookAt(orbit.target);
  orbit.update();
  resize();
}
async function run(){
  for (const encoded of window.kit){
    const data=Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));
    const {scene:model}=await loader.parseAsync(data.buffer,'');
    model.visible=false;
    model.traverse(o=>{
      if(!o.isMesh)return;
      o.castShadow=o.receiveShadow=true;
      if(o.material.map)o.material.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
    });
    scene.add(model);
    assets.push(model);
  }
  window.kit=null;
  select(0);
  tabs.forEach((tab,i)=>{tab.onclick=()=>select(i);tab.disabled=false;});
  document.querySelector('#reset').onclick=()=>select(index);
  orbit.addEventListener('change',draw);
  window.addEventListener('resize',resize);
  document.querySelector('output').remove();
}
run().catch(e=>{document.querySelector('output').textContent='Ошибка загрузки 3D';console.error(e);});
