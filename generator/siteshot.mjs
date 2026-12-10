import { chromium } from '/workspace/gh-readme-work/node_modules/playwright-core/index.mjs';
const [url,out,w,h,wait]=process.argv.slice(2);
const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
const p=await b.newPage({viewport:{width:+w,height:+h}});
p.on('pageerror',e=>console.log('err',e.message));p.on('console',m=>{if(m.type()==='error')console.log('console',m.text())});
await p.goto(url,{waitUntil:'networkidle',timeout:120000}).catch(e=>console.log('goto',e.message));
await p.waitForTimeout(+(wait||3000));await p.screenshot({path:out});await b.close();
