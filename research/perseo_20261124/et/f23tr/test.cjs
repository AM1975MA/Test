const {chromium}=require("playwright"),assert=require("node:assert/strict");
(async()=>{
let b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});
try {
let p=await b.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+process.cwd()+'/out/Perseo_F23_TR.html');
for(const width of [390,1040]){
 await p.setViewportSize({width,height:970});
 if(width===390&&process.env.PREVIEW)await p.screenshot({path:process.env.PREVIEW});
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width);
 let count=await p.evaluate(()=>{let n=0;
 for(let a of ['g','X','E'])for(let s of ['c1','c2','s1','s2'])for(let w of ['82','36','24','12']){
 id('rule').value=a;id('sc').value=s;id('window').value=w;update();
 let expected=D.risultati.find(x=>x.conto==a+'L'&&x.scenario==s);
 if(w=='82'&&id('v1').textContent!==money(expected.finale))throw Error('finale');
 if(id('names').querySelectorAll('tr').length!==D.copertura.find(v=>v.scenario==s).cambi+1)throw Error('proposte');
 for(let x of ['13','22','36','82']){id('filter').value=x;monthly();if(id('mon').querySelectorAll('tr').length!=1+Number(x))throw Error('mesi')}
 rg.value=plot.a;draw();if(!id('read').textContent.includes(date(plot.a)))throw Error('cursore');n++
 }return n});
 assert.equal(count,48);console.log(width,count,'OK')
}
assert.deepEqual(errs,[])
} finally{await b.close()}
})().catch(err=>{console.error(err);process.exit(1)})
