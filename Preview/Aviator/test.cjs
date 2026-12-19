// Interaction checks for the offline viewer in Node. No dependencies.
const assert=require("node:assert/strict"),vm=require("node:vm"),fs=require("node:fs");
const text=fs.readFileSync(process.argv[2]||__dirname+"/dist/Rabbit-Jump-Studio.html","utf-8");
let now=1000,raf,frames=0;
class Tag{
  constructor(){this.children=[];this.style={};this.classList={toggle(){}}}
  append(...args){this.children.push(...args)}
  setAttribute(n,v){this[n]=v}
  querySelector(){return this}
  setPointerCapture(){}
  getBoundingClientRect(){return {top:0,bottom:400,height:400}}
}
class ImageData{constructor(data,w,h){assert.equal(data.length,w*h*4);this.data=data}}
const dom={};
for(const m of text.matchAll(/id="([a-zA-Z0-9]+)"/g)){dom[m[1]]=new Tag()}
Object.assign(dom.view,{clientWidth:320,clientHeight:250,getContext(){return {
  putImageData(img){frames++;assert(img.data.some((v,i)=>v<80&&i%4===0))}
}}});
const document={getElementById:id=>dom[id],createElement:()=>new Tag()};
const env={document,window:{devicePixelRatio:1},TextDecoder,ImageData,console,Uint8Array,atob,Math,Float32Array,Uint8ClampedArray,Uint16Array,DataView,
  ResizeObserver:class{observe(){}},performance:{now:()=>now},requestAnimationFrame:f=>{raf=f}};
vm.createContext(env);
vm.runInContext(text.split('<script>')[1].split('</script>')[0],env)
const tick=(dt=16)=>{now+=dt;raf(now)};
tick();
assert.equal(dom.list.children.length,23);
for(let i=0;i<23;i++){
 dom.list.children[i].onclick();dom.scrub.value=500;dom.scrub.oninput();tick();
 assert.equal(+dom.num.textContent,i+1);
 assert.equal(dom.scrub.value,500);
 assert.equal(dom.play['aria-label'],'Смотреть');
 if(i===5)assert.equal(dom.percent.textContent,'100%')
}
dom.next.onclick();tick();assert.equal(+dom.num.textContent,1)
dom.prev.onclick();tick();assert.equal(+dom.num.textContent,23)
dom.scrub.value=999;dom.scrub.oninput();dom.cycle.onclick();tick(100);
assert.equal(+dom.num.textContent,1)
dom.turn.onclick();tick();dom.in.onclick();tick();dom.out.onclick();tick();dom.reset.onclick();tick();
dom.view.onpointerdown({pointerId:1,clientX:10,clientY:20});dom.view.onpointermove({clientX:220,clientY:35});dom.view.onlostpointercapture();tick()
dom.reset.onclick();
for(let [delay,flight,landing] of [[100,8,11],[1200,9,11],[2400,10,12],[4700,8,11]]){
 dom.hold.onpointerdown({button:0,pointerId:3,preventDefault(){}});tick(delay);
 assert.equal(+dom.num.textContent,6);
 dom.hold.onpointerup();tick(40);assert.equal(+dom.num.textContent,7);
 tick(125);assert.equal(+dom.num.textContent,flight);
 tick(flight===10 ? 1200 : flight===9 ? 725 : 433);assert.equal(+dom.num.textContent,landing);
 tick(900);assert.equal(+dom.num.textContent,1);
}
console.log("Passed",frames,"renders, 23 manual selections, scrubbing, camera, sequencing and four jump tests")

