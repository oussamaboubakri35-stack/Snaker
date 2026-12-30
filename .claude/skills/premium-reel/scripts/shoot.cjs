// usage: node shoot.cjs PAGE.html DATA.json LIST.json     (in the project folder)
// LIST = [[seconds, "out.jpg"|"out.png", y, height], ...]. A .png is taken on transparent. The page offers init(data) and seek(seconds).
// or:    node shoot.cjs LABEL.html - OUT.png WIDTH HEIGHT     one transparent picture of a label
const {chromium}=require('playwright'),fs=require('fs');(async()=>{const[page,data,list,w,h]=process.argv.slice(2),one=data=='-';
const b=await chromium.launch({args:['--allow-file-access-from-files']}),p=await b.newPage({viewport:one?{width:+w,height:+h}:{width:1080,height:1920}});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+process.cwd()+'/'+page);await p.evaluate(()=>Promise.all([...document.fonts].map(f=>f.load().catch(()=>{}))));
if(one){await p.waitForTimeout(250);await p.screenshot({path:list,omitBackground:true});return b.close()}
await p.evaluate(c=>init(c),JSON.parse(fs.readFileSync(data)));await p.evaluate(()=>Promise.all([...document.images].filter(i=>i.getAttribute('src')).map(i=>i.decode().catch(()=>{}))));
for(const[t,o,y=0,H=1920]of JSON.parse(fs.readFileSync(list))){await p.evaluate(t=>seek(t),t);const png=o.endsWith('.png');await p.screenshot({path:o,type:png?'png':'jpeg',...(png?{omitBackground:true}:{quality:93}),clip:{x:0,y,width:1080,height:H}})}await b.close()})()
