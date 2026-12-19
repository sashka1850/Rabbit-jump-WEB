const {chromium}=require('playwright');
const assert=require('node:assert/strict');
(async()=>{
 const browser=await chromium.launch({executablePath:'/usr/bin/chromium',args:['--enable-unsafe-swiftshader']});
 try{
 const page=await browser.newPage({viewport:{width:1366,height:768}});
 const errors=[];page.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});
 page.on('console',m=>{if(m.type()==='error')console.log(m.text())});
 await page.goto(process.env.URL||'http://127.0.0.1:3010/#test');
 await page.waitForFunction(()=>window.__game,{timeout:60000});
 await page.screenshot({path:'/tmp/intro.png'});
 await page.click('#primary');await page.screenshot({path:'/tmp/start.png'});
 await page.keyboard.down('Space');
 await page.waitForFunction(()=>__game.state().charge>2.5,{timeout:20000});
 assert((await page.evaluate(()=>__game.state())).charge>2.5);
 await page.keyboard.up('Space');
 await page.waitForTimeout(40);
 const airborne=await page.evaluate(()=>__game.state());
 assert.equal(airborne.support,null);
 await page.click('#pause');
 const before=await page.evaluate(()=>__game.state());
 await page.waitForTimeout(150);
 const paused=await page.evaluate(()=>__game.state());
 assert.equal(before.clock,paused.clock);
 await page.click('#primary');assert.equal(await page.evaluate(()=>__game.state().status),'playing');
 await page.setViewportSize({width:390,height:844});
 await page.screenshot({path:'/tmp/phone.png'});
 assert(await page.evaluate(()=>document.body.scrollWidth===innerWidth));
 assert.deepEqual(errors,[]);
 console.log('Browser smoke OK');
 }finally{await browser.close();}
})().catch(e=>{console.error(e);process.exit(1)});
