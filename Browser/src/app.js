import * as T from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {CONFIG,ROUTE,createGame,step,startCharge,releaseCharge,resetCharge} from './mechanics.mjs';
import {RABBIT_ASSET,RABBIT_CLIPS,beginVisualJump,sampleFlight,inPlaceTracks} from './rabbit-motion.mjs';

const $=id=>document.getElementById(id);
let manualTest=false;
let game=createGame(), mode='intro', pointer=null, keyboard=false, acc=0,last=0;
let loaded=false, started=false, toastUntil=0, activeClip=null, visualTime=0, jumpVisual=null, landingAge=Infinity, winDelay=null;
let rabbit,mixer,anim={},motion={},boostPress,models=[];
let musicEnabled=true,audio;
const stage=$('stage'),scene=new T.Scene();
const renderer=new T.WebGLRenderer({alpha:true,antialias:true,powerPreference:'high-performance'});
renderer.setPixelRatio(Math.min(1.7,devicePixelRatio));
renderer.toneMapping=T.NeutralToneMapping;
renderer.shadowMap.enabled=true;
renderer.shadowMap.type=T.PCFSoftShadowMap;
renderer.setClearColor(0,0);
stage.appendChild(renderer.domElement);
const camera=new T.PerspectiveCamera(33,1,.1,100);
const sun=new T.DirectionalLight(0xffecc9,2.1);
sun.position.set(-5,12,8);sun.castShadow=true;
sun.shadow.mapSize.set(1024,1024);
Object.assign(sun.shadow.camera,{left:-12,right:12,top:9,bottom:-9,near:.1,far:40});
sun.shadow.bias=-.00015;sun.shadow.normalBias=.018;
scene.add(sun,sun.target,new T.HemisphereLight(0xdcefff,0xc77949,1.8));
const rim=new T.DirectionalLight(0xffca78,2.4);rim.position.set(1,6,-5);scene.add(rim);
const pmrem=new T.PMREMGenerator(renderer);
const room=new RoomEnvironment();scene.environment=pmrem.fromScene(room,.06).texture;
scene.environmentIntensity=.22;pmrem.dispose();room.dispose();
const loader=new GLTFLoader();

function bytes(encoded){return Uint8Array.from(atob(encoded),c=>c.charCodeAt(0));}
function asset(name){return window.OFFLINE?.[name]||'./assets/'+name;}
async function glb(name){
  const embedded=window.OFFLINE?.[name];
  return embedded?loader.parseAsync(bytes(embedded.slice(embedded.indexOf(',')+1)).buffer,''):loader.loadAsync(asset(name));
}
function prepare(object){
  object.traverse(o=>{
    if(!o.isMesh)return;
    o.castShadow=true;o.receiveShadow=true;
    const mats=Array.isArray(o.material)?o.material:[o.material];
    for(const m of mats){
      if(m.map)m.map.anisotropy=Math.min(8,renderer.capabilities.getMaxAnisotropy());
    }
  });
}
function clip(key,time=null){
  if(!anim[key])return;
  if(activeClip!==key){
    const previous=activeClip&&anim[activeClip];
    anim[key].reset().setEffectiveWeight(1).play();
    if(previous)anim[key].crossFadeFrom(previous,.09,false);
    activeClip=key;
  }
  if(time!==null){
    anim[key].paused=true;
    anim[key].time=Math.min(time,anim[key].getClip().duration);
  } else anim[key].paused=false;
  visualTime=anim[key].time;
}
function toast(text,seconds=3){
  $('toast').textContent=text;$('toast').classList.add('show');
  toastUntil=performance.now()+seconds*1000;
}
function sound(freq,duration=.12,type='sine',volume=.06){
  if(!audio||!musicEnabled)return;
  try{
    const osc=audio.createOscillator(),gain=audio.createGain();
    osc.type=type;osc.frequency.setValueAtTime(freq,audio.currentTime);
    osc.frequency.exponentialRampToValueAtTime(freq*.65,audio.currentTime+duration);
    gain.gain.setValueAtTime(volume,audio.currentTime);
    gain.gain.exponentialRampToValueAtTime(.001,audio.currentTime+duration);
    osc.connect(gain);gain.connect(audio.destination);osc.start();osc.stop(audio.currentTime+duration);
  }catch{}
}
function unlockSound(){
  try{audio??=new (window.AudioContext||window.webkitAudioContext)();audio.resume().catch(()=>{});}catch{}
}
function inputCancel(){
  pointer=null;keyboard=false;resetCharge(game);
}
function begin(){
  unlockSound();
  if(startCharge(game))return true;
  return false;
}
function setPlaying(){
  mode='play';game.status='playing';started=true;acc=0;
  $('overlay').hidden=true;$('pause').disabled=false;$('jump').disabled=false;
  $('jump').focus({preventScroll:true});
}
function newRun(){
  inputCancel();game=createGame();last=0;jumpVisual=null;landingAge=Infinity;winDelay=null;
  $('toast').classList.remove('show');toastUntil=0;
  models.forEach((g,i)=>g.position.x=ROUTE[i].center);
  setPlaying();
}
function modal(title,text,button,next){
  $('modal-title').innerHTML=title;$('modal-text').innerHTML=text;
  $('instructions').hidden=true;$('instructions').style.display='none';
  $('primary').textContent=button;$('primary').onclick=next;
  $('restart').hidden=mode!=='pause';
  $('footnote').textContent=mode==='pause'?'Время и тележки остановлены':'Небесная почта · первый маршрут';
  $('overlay').hidden=false;$('pause').disabled=true;$('jump').disabled=true;
  $('primary').focus({preventScroll:true});
}
function pause(){
  if(!loaded||mode!=='play')return;
  inputCancel();game.status='paused';mode='pause';
  modal('Передышка','Небесная почта подождёт.<br>Продолжим с той же платформы?','Продолжить',setPlaying);
}
$('pause').onclick=pause;$('restart').onclick=newRun;
function eventActions(){
  for(const event of game.events){
    if(event==='jump'){sound(480);jumpVisual=beginVisualJump(game.vx);landingAge=Infinity;}
    if(event==='land'){sound(170,.11,'sine',.04);landingAge=0;}
    if(event==='boost'){sound(810,.25,'triangle');toast('Связь <> · следующая тележка ×2',4);}
    if(event==='fall'){
      inputCancel();mode='failed';
      modal('Ещё один<br>рейс?','Облака мягкие. Попробуй другую силу<br>или дождись тележки ближе.','Попробовать ещё',newRun);
      sound(120,.25);
    }
    if(event==='win'){
      inputCancel();mode='won';sound(850,.25,'triangle');
      // Let the final touchdown read before opening the results overlay.
      winDelay=jumpVisual?.key==='JumpPower'?.78:.43;
    }
  }
}

for(const target of [stage,$('jump')]){
  target.addEventListener('pointerdown',e=>{
    if(e.button!==0||pointer!==null||keyboard||mode!=='play')return;
    if(begin()){pointer=e.pointerId;target.setPointerCapture?.(pointer);e.preventDefault();}
  });
  target.addEventListener('pointerup',e=>{
    if(e.pointerId===pointer){pointer=null;releaseCharge(game);e.preventDefault();}
  });
  target.addEventListener('pointercancel',e=>{if(pointer===e.pointerId)inputCancel();});
  target.addEventListener('lostpointercapture',e=>{if(pointer===e.pointerId)inputCancel();});
  target.addEventListener('contextmenu',e=>e.preventDefault());
}
addEventListener('keydown',e=>{
  if(e.code==='Escape'){if(mode==='play')pause();else if(mode==='pause')setPlaying();}
  if(e.code==='Space'&&mode==='play'){
    e.preventDefault();
    if(!e.repeat&&!keyboard&&pointer===null&&begin())keyboard=true;
  }
});
addEventListener('keyup',e=>{
  if(e.code==='Space'&&keyboard){e.preventDefault();keyboard=false;releaseCharge(game);}
});
addEventListener('blur',pause);
document.addEventListener('visibilitychange',()=>{if(document.hidden)pause();});

const pinGroup=new T.Group();
function goal(){
  const p=new T.Group();
  const mat=new T.MeshStandardMaterial({color:0xc57932,roughness:.5});
  const rod=new T.Mesh(new T.CylinderGeometry(.035,.047,1.8,8),mat);
  rod.position.y=.9;p.add(rod);
  const pennant=new T.Mesh(new T.BoxGeometry(.8,.45,.04),new T.MeshStandardMaterial({color:0xffe185,roughness:.7}));
  pennant.position.set(.4,1.42,.02);p.add(pennant);
  const mail=new T.Group();
  const ink=new T.LineBasicMaterial({color:0x9b4826});
  const points=[[-.28,-.12],[.28,-.12],[.28,.12],[-.28,.12],[-.28,-.12],[-.28,.12],[0,-.055],[.28,.12]];
  const line=new T.Line(new T.BufferGeometry().setFromPoints(points.map(([x,y])=>new T.Vector3(x,y,.045))),ink);
  mail.add(line);mail.position.set(.4,1.42,.02);p.add(mail);
  p.position.set(ROUTE[4].center+.65,ROUTE[4].y,-.47);scene.add(p);
}
let camX=2.5;
function cameraPose(){
  const aspect=innerWidth/innerHeight;
  const span=aspect<.85?10.7:aspect<1.3?15:19;
  const height=Math.max(9,span/aspect);
  camera.aspect=aspect;
  camera.position.set(camX,2.2+height*.145,height/(2*Math.tan(camera.fov*Math.PI/360)));
  camera.lookAt(camX,1.1,0);camera.updateProjectionMatrix();
}
function resize(){renderer.setSize(innerWidth,innerHeight);cameraPose();}
addEventListener('resize',resize);
function renderFrame(now){
  const elapsed=Math.min(.25,Math.max(0,(now-last)/1000||0));last=now;
  if(loaded){
    if(game.status==='playing'&&!manualTest){
      acc+=elapsed;
      while(acc>=CONFIG.fixedStep){step(game);eventActions();acc-=CONFIG.fixedStep;}
    } else acc=0;
    for(let i=0;i<models.length;i++){
      const m=models[i],p=game.platforms[i];
      m.position.x=p.x;
      if(p.kind==='cart'){
        for(const name of ['WheelLeft','WheelRight']){
          const w=m.getObjectByName(name);if(w)w.rotation.z=-(p.x-p.center)/(.57*CONFIG.modelScale);
        }
      }
    }
    if(boostPress)boostPress.position.y=boostPress.userData.home-(game.boost?.14:0);
    rabbit.position.set(game.x,game.y+.02,.12);
    if(game.charging)clip('Charge',(game.charge-CONFIG.minimum)/(CONFIG.maximum-CONFIG.minimum)*motion.Charge.duration);
    else if(jumpVisual&&game.support===null){
      const key=jumpVisual.key;
      clip(key,sampleFlight(jumpVisual,game.vy,motion[key]));
    } else if(jumpVisual&&landingAge<motion[jumpVisual.key].duration-motion[jumpVisual.key].contact){
      const key=jumpVisual.key;
      clip(key,motion[key].contact+landingAge);
    } else clip('Idle');
    if(game.status!=='paused'){
      mixer.update(elapsed);landingAge+=elapsed;
      if(winDelay!==null){
        winDelay-=elapsed;
        if(winDelay<=0){
          winDelay=null;
          modal('Маршрут<br>пройден!','Все пять платформ позади.<br>'+game.jumps+' прыжков · '+Math.round(game.clock)+' секунд','Пройти ещё раз',newRun);
        }
      }
    }
    const target=Math.max(2.5,Math.min(25,game.x+(innerWidth/innerHeight<.85?2.45:3.55)));
    if(!started)camX=2.5;else camX+=(target-camX)*(1-Math.exp(-elapsed*4.5));
    cameraPose();
    sun.position.x=camX-5;sun.target.position.x=camX;
    const pc=Math.round((game.charge-1)/6*100);
    $('meter').style.setProperty('--charge',pc+'%');
    $('meter').querySelector('i').style.width=pc+'%';
    $('meter').querySelector('b').style.left=pc+'%';
    $('meter').setAttribute('aria-valuenow',pc);
    $('charge-value').textContent=pc+'%';
    $('charge-label').textContent=game.support===null?'В полёте':game.charging?'Отпусти для прыжка':'Сила прыжка';
    $('stage-label').textContent=['Стартовый остров','Первая тележка','Остров с кнопкой','Быстрая тележка','Почта доставлена'][game.furthest];
    document.querySelectorAll('#route i').forEach((el,i)=>el.classList.toggle('done',i<=game.furthest));
    $('hint').textContent=game.support===2&&!game.boost?'Короткий прыжок к кнопке — тележка ускорится':game.boost?'Тележка <> ускорена · выбирай момент':'Удерживай · отпускай · прыгай';
    $('sky').style.backgroundPosition='calc(50% - '+(camX-2.5)*3+'px) center';
    if(toastUntil&&now>toastUntil)$('toast').classList.remove('show');
    renderer.render(scene,camera);
  }
  requestAnimationFrame(renderFrame);
}
async function load(){
  const [island,cart,wide,hero]=await Promise.all(['Island.glb','Trolley.glb','SwitchIsland.glb',RABBIT_ASSET].map(glb));
  for(let i=0;i<ROUTE.length;i++){
    const p=ROUTE[i];
    const model=(p.kind==='island'?island:p.kind==='cart'?cart:wide).scene.clone(true);
    model.scale.setScalar(CONFIG.modelScale);
    if(p.kind==='cart'){
      const cable=model.getObjectByName('Cable');
      if(cable){
        cable.removeFromParent();
        const rig=new T.Group();rig.scale.setScalar(CONFIG.modelScale);
        rig.position.set(p.center,p.y,0);rig.add(cable);
        // Keep the cable fixed while the carriage travels beneath its landing surface.
        cable.scale.x=1.65;scene.add(rig);prepare(rig);
      }
    }
    model.position.set(p.center,p.y,0);
    if(p.kind==='switch'){
      boostPress=model.getObjectByName('Press');
      boostPress.userData.home=boostPress.position.y;
    }
    prepare(model);models.push(model);scene.add(model);
  }
  rabbit=new T.Group();rabbit.scale.setScalar(1.15);rabbit.rotation.y=1.25;
  rabbit.add(hero.scene);prepare(rabbit);
  hero.scene.traverse(mesh=>{if(mesh.isSkinnedMesh)mesh.frustumCulled=false;});
  scene.add(rabbit);mixer=new T.AnimationMixer(hero.scene);
  for(const key of RABBIT_CLIPS){
    const original=hero.animations.find(a=>a.name===key);
    if(!original)throw new Error('Missing Rabbit Jump clip: '+key);
    const action=mixer.clipAction(new T.AnimationClip(key,original.duration,inPlaceTracks(original.tracks)));
    if(key!=='Idle'){action.setLoop(T.LoopOnce,1);action.clampWhenFinished=true;}
    motion[key]={...original.userData,duration:original.duration};
    if(key.startsWith('Jump')&&!(motion[key].takeoff<motion[key].contact))
      throw new Error('Missing contact timing: '+key);
    anim[key]=action;
  }
  goal();loaded=true;resize();clip('Idle');mixer.update(.1);
  $('primary').disabled=false;$('primary').textContent='Отправиться в путь';$('primary').onclick=()=>{unlockSound();setPlaying();};
  if(location.hash==='#test'){
    window.__game={
      state:()=>JSON.parse(JSON.stringify(game)),
      visual:()=>({name:activeClip,time:visualTime,available:Object.keys(anim),root:hero.scene.getObjectByName('Root').position.toArray()}),
      setManual:value=>{manualTest=value;acc=0;},
      start:newRun,
      advance:seconds=>{for(let i=0;i<Math.round(seconds/CONFIG.fixedStep);i++){step(game);eventActions();}},
      hold:()=>startCharge(game),release:()=>releaseCharge(game),
      pause, resume:setPlaying
    };
  }
}
load().catch(error=>{
  console.error(error);
  $('modal-title').textContent='Не удалось загрузить';
  $('modal-text').textContent='Проверь соединение и попробуй открыть страницу ещё раз.';
  $('instructions').style.display='none';
  $('primary').textContent='Повторить';$('primary').disabled=false;$('primary').onclick=()=>location.reload();
});
requestAnimationFrame(renderFrame);
