// The generated file embeds all geometry, textures, scripts and license notices.
const fs=require('node:fs');
const path=require('node:path');
const esbuild=require('esbuild');
const read=name=>fs.readFileSync(path.resolve(__dirname,name));
const source=read('viewer.html').toString();
const images=['Island','Trolley','SwitchIsland'].map(name=>read(name+'.glb').toString('base64'));
const clouds=read(fs.existsSync(path.join(__dirname,'Clouds.png'))?'Clouds.png':'../SkyMail/Clouds.png');
const js=esbuild.buildSync({entryPoints:[path.join(__dirname,'viewer.js')],bundle:true,
  nodePaths:require.resolve.paths('three'),minify:true,write:false,legalComments:'inline'}).outputFiles[0].text;
const license=fs.readFileSync(path.join(path.dirname(require.resolve('three')),'../LICENSE'),'utf8');
const out=source.replace('%%MODELS%%',JSON.stringify(images))
  .replace('%%CLOUDS%%',clouds.toString('base64'))
  .replace('%%VIEWER%%',()=> '/* '+license+' */\n'+js.replace(/<\/script/gi,'<\\/script'));
fs.writeFileSync(process.argv[2]||'Platforms.html',out);
