// Validate the same numerical kernel in the browser and exercise its controls.
const assert=require('node:assert/strict');
const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const root=path.resolve(__dirname,'../../..');
const output=path.join(root,'reproduction/reports/minimal_rotation');
async function main(){
 const runtime=process.env.CODEX_NODE_MODULES;
 if(!runtime)throw Error('Set CODEX_NODE_MODULES to the bundled Node packages directory.');
 const {chromium}=require(path.join(runtime,'playwright'));
 const browser=await chromium.launch({headless:true,channel:'msedge'});
 try{
 const page=await browser.newPage({viewport:{width:1180,height:1100}}),errors=[];
 page.on('pageerror',e=>errors.push(e.message));
 await page.goto(pathToFileURL(path.join(__dirname,'index.html')).href);
 await page.waitForFunction(()=>window.RotationModel&&document.querySelector('#sourceValue').textContent);
 const checks=[];
 for(const preset of ['teaching','ring98','sphere','damped']){
  await page.selectOption('#preset',preset);
  checks.push(await page.evaluate(()=>({preset:document.querySelector('#preset').value,
    source:document.querySelector('#sourceValue').textContent,midpoint:document.querySelector('#midpointValue').textContent,
    exact:document.querySelector('#exactValue').textContent,status:document.querySelector('#status').textContent})));
 }
 assert.equal(checks[1].source,'328.2103');assert.equal(checks[2].source,'1');
 await page.selectOption('#preset','ring98');await page.click('#halve');
 const halved=await page.locator('#sourceValue').textContent();assert.equal(halved,'18.1394');
 const original=JSON.parse(fs.readFileSync(path.join(output,'validation.json'),'utf8'));
 const js=await page.evaluate(()=>{
   const M=window.RotationModel;return M.run({...M.defaults,omega3:3405,dt:1e-5,duration:.1}).stats.source.amp;
 });
 assert.ok(Math.abs(js-original.presets.ring98_spin.results.source_kick.final_transverse_amplitude)<1e-9);
 await page.fill('#dt','0.000000001');await page.click('#run');
 assert.match(await page.locator('#status').textContent(),/200,000/);
 await page.selectOption('#preset','ring98');await page.check('#referenceScale');
 await page.screenshot({path:path.join(output,'interactive_desktop.png'),fullPage:true});
 const download=page.waitForEvent('download');await page.click('#export');
 const file=await download;await file.saveAs(path.join(output,'browser_export.json'));
 const exported=JSON.parse(fs.readFileSync(path.join(output,'browser_export.json'),'utf8'));
 assert.ok(exported.traces.source.length>0);assert.equal(exported.parameters.omega3,3405);
 await page.setViewportSize({width:390,height:844});await page.emulateMedia({colorScheme:'dark'});
 await page.screenshot({path:path.join(output,'interactive_mobile.png'),fullPage:true});
 const overflow=await page.evaluate(()=>document.documentElement.scrollWidth>window.innerWidth);
 assert.equal(overflow,false);assert.deepEqual(errors,[]);
 fs.writeFileSync(path.join(output,'browser_validation.json'),JSON.stringify({checks,halved_source:halved,python_js_amplitude_difference:Math.abs(js-original.presets.ring98_spin.results.source_kick.final_transverse_amplitude),mobile_horizontal_overflow:overflow,page_errors:errors},null,2));
 console.log('Browser controls, numerical agreement, export, budget guard and mobile layout passed.');
 }finally{await browser.close();}
}
main().catch(e=>{console.error(e);process.exitCode=1;});
