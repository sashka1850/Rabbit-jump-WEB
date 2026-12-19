const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--enable-unsafe-swiftshader']});
 try{
 const page=await browser.newPage({viewport:{width:1366,height:768}});
 const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});
 page.on('console',m=>{if(m.type()==='error')console.log(m.text())});
 await page.goto(process.env.URL||'http://127.0.0.1:3010/#test');
 await page.waitForFunction(()=>window.__game,null,{timeout:60000});
 assert.deepEqual(await page.evaluate(()=>__game.visual().available),['Idle','Charge','JumpShort','JumpMedium','JumpPower']);
 await page.screenshot({path:'/tmp/intro.png'});
 await page.click('#primary');await page.screenshot({path:'/tmp/start.png'});
 await page.click('#pause');
 const before=await page.evaluate(()=>__game.state());
 await page.waitForTimeout(150);
 const paused=await page.evaluate(()=>__game.state());
 assert.equal(before.clock,paused.clock);
 await page.click('#primary');assert.equal(await page.evaluate(()=>__game.state().status),'playing');
 await page.keyboard.down('Space');
 await page.waitForFunction(()=>__game.state().charge>2.5,null,{timeout:20000});
 await page.waitForFunction(()=>__game.visual().name==='Charge');
 await page.keyboard.up('Space');
 await page.waitForFunction(()=>__game.state().jumps===1&&__game.visual().name==='JumpShort');
 await page.evaluate(()=>__game.pause());
 await page.evaluate(()=>__game.start());
 await page.setViewportSize({width:390,height:844});
 await page.screenshot({path:'/tmp/phone.png'});
 assert(await page.evaluate(()=>document.body.scrollWidth===innerWidth));
 await page.evaluate(()=>{__game.setManual(true);__game.start();});
 const route=[{hold:1.9,id:1,clip:'JumpMedium'},{hold:2.18,id:2,clip:'JumpPower'},{hold:.82,id:2,clip:'JumpShort'},{hold:2.18,id:3,clip:'JumpPower'},{hold:1.98,id:4,clip:'JumpPower'}];
 for(const item of route){
  await page.keyboard.down('Space');
  await page.evaluate(t=>__game.advance(t),item.hold);
  await page.keyboard.up('Space');
  await page.evaluate(()=>__game.advance(.02));
  await page.waitForFunction(name=>__game.visual().name===name,item.clip);
  assert.deepEqual(await page.evaluate(()=>__game.visual().root),[0,0,0]);
  const landed=await page.evaluate(()=>{
    for(let i=0;i<125&&__game.state().support===null;i++)__game.advance(.02);
    return __game.state();
  });
  assert.equal(landed.support,item.id);
 }
 assert.equal(await page.evaluate(()=>__game.state().status),'won');
 assert.equal(await page.evaluate(()=>__game.state().boost),true);
 await page.waitForFunction(()=>document.getElementById('primary').textContent==='Пройти ещё раз');
 await page.screenshot({path:'/tmp/win.png'});
 assert.deepEqual(errors,[]);
 const offline=await browser.newPage({viewport:{width:960,height:540}});
 const external=[];
 offline.on('request',req=>{if(/^https?:/.test(req.url()))external.push(req.url());});
 offline.on('pageerror',e=>errors.push(e.message));
 await offline.setContent(require('node:fs').readFileSync(require('node:path').join(__dirname,'../RabbitJump.html'),'utf8'));
 await offline.waitForFunction(()=>!document.getElementById('primary').disabled,null,{timeout:60000});
 assert.deepEqual(external,[]);
 assert.deepEqual(errors,[]);
 console.log('Browser smoke, full route and offline build OK');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
