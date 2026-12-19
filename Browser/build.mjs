import fs from 'node:fs/promises';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {build} from 'esbuild';
const dir=path.dirname(fileURLToPath(import.meta.url));
const root=path.dirname(dir);
const out=path.join(dir,'dist');
await fs.mkdir(path.join(out,'assets'),{recursive:true});
const copies={
  'Island.glb':'Preview/Platforms/Island.glb',
  'Trolley.glb':'Preview/Platforms/Trolley.glb',
  'SwitchIsland.glb':'Preview/Platforms/SwitchIsland.glb',
  'Rabbit-Jump-Motions.glb':'Preview/Rabbit/Rabbit-Jump-Motions.glb',
  'Distance.webp':'Browser/art/Distance.webp','Clouds.webp':'Browser/art/Clouds.webp'
};
for(const [name,source] of Object.entries(copies))await fs.copyFile(path.join(root,source),path.join(out,'assets',name));
await build({entryPoints:[path.join(dir,'src/app.js')],bundle:true,format:'iife',minify:true,outfile:path.join(out,'app.js'),legalComments:'inline'});
for(const file of ['index.html','style.css'])await fs.copyFile(path.join(dir,file),path.join(out,file));
await fs.writeFile(path.join(out,'.nojekyll'),'');
await fs.copyFile(path.join(dir,'node_modules/three/LICENSE'),path.join(out,'THREE-LICENSE.txt'));
const embed={};
for(const name of Object.keys(copies)){
  const mime=name.endsWith('glb')?'model/gltf-binary':'image/webp';
  embed[name]='data:'+mime+';base64,'+(await fs.readFile(path.join(out,'assets',name))).toString('base64');
}
let html=await fs.readFile(path.join(dir,'index.html'),'utf8');
let css=await fs.readFile(path.join(dir,'style.css'),'utf8');
for(const name of ['Distance.webp','Clouds.webp'])css=css.replace('./assets/'+name,embed[name]);
const js=await fs.readFile(path.join(out,'app.js'),'utf8');
html=html.replace('<link rel="stylesheet" href="./style.css">',()=>'<style>'+css+'</style>');
html=html.replace('<script type="module" src="./app.js?v=rabbit-motions-v2"></script>',()=>'<script>window.OFFLINE='+JSON.stringify(embed)+';</script><script>'+js.replace(/<\/script/gi,'<\\/script')+'</script>');
await fs.writeFile(path.join(dir,'RabbitJump.html'),html);
console.log('Built dist and RabbitJump.html');
