const {chromium}=require('playwright')
const assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({executablePath:process.env.CHROMIUM || '/usr/bin/chromium'})
 try {
 const page=await browser.newPage({viewport:{width:2040,height:1000}})
 await page.goto('http://127.0.0.1:8137/index.html#still')
 assert(await page.evaluate(()=>[...document.images].every(i=>i.naturalWidth)))
 await page.locator('main').screenshot({path:'Side.png'})
 await page.evaluate(()=>advance(1))
 await page.click('#hit')
 assert.deepEqual(await page.evaluate(()=>{advance(1);return [first,second,fast]}),[2,3,true])
 await page.click('#toggle')
 assert.deepEqual(await page.evaluate(()=>{advance(1);return [first,second,fast]}),[3,4,false])
 } finally {await browser.close()}
})()
