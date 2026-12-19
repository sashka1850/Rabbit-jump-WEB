const {chromium}=require('playwright');
const assert=require('node:assert/strict');
const fs=require('node:fs');
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium',
    args:['--enable-unsafe-swiftshader']});
  try {
    const page=await browser.newPage({viewport:{width:960,height:680}});
    page.on('console',m=>{if(m.type()!=='log')console.log(m.text().slice(0,200))});
    const errors=[];
    page.on('pageerror',e=>{errors.push(e.message);console.log(e.message)});
    await page.setContent(fs.readFileSync(process.argv[2]||'Platforms.html','utf-8'));
    await page.locator('output').waitFor({state:'detached',timeout:25000});
    const buttons=page.locator('nav button');
    for(let i=0;i<3;i++){
      await buttons.nth(i).click();
      assert.equal(await buttons.nth(i).getAttribute('aria-pressed'),'true');
      await page.screenshot({path:'/tmp/model'+i+'.png'});
    }
    const before=await page.locator('canvas').screenshot();
    await page.mouse.move(350,310);
    await page.mouse.down();
    await page.mouse.move(515,340,{steps:4});
    await page.mouse.up();
    const after=await page.locator('canvas').screenshot();
    assert(!before.equals(after));
    await page.click('#reset');
    assert(before.equals(await page.locator('canvas').screenshot()));
    await page.setViewportSize({width:390,height:844});
    await page.screenshot({path:'/tmp/mobile.png'});
    assert(await page.evaluate(()=>document.body.scrollWidth===innerWidth));
    assert.deepEqual(errors,[]);
    console.log('Viewer OK');
  } finally {await browser.close()}
})();
