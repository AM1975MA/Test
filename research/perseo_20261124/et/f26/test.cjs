const {chromium}=require('playwright'),assert=require('node:assert/strict');
(async()=>{
let b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});
try {
let p=await b.newPage(),errs=[];p.on('pageerror',e=>errs.push(e.message));
await p.goto('file://'+process.cwd()+'/out/Perseo_F26.html');
for(const width of [390,1040]){
 await p.setViewportSize({width,height:930});
 if(width===390&&process.env.PREVIEW)await p.screenshot({path:process.env.PREVIEW});
 assert.equal(await p.evaluate(()=>document.documentElement.scrollWidth),width);
 let count=await p.evaluate(()=>{let n=0;
 for(let a of ['TR','USA','EU'])for(let k of 'LABCDEFRXZJK')for(let s of ['c1','c2','s1','s2']){
 if('JK'.includes(k)&&(a!='TR'||s!='c2'))continue;
 id('area').value=a;id('rule').value=k;id('sc').value=s;id('window').value='82';update();
 let expected=D.conti.find(x=>x.area==a&&x.conto==k&&x.scenario==s);
 if(id('v1').textContent!==money(expected.finale))throw Error('finale');
 if(id('main').querySelectorAll('tr').length!==16)throw Error('tabella');
 for(let x of ['13','22','36','82','10']){id('filter').value=x;monthly();let num=x=='22'?expected.n_ord:x=='13'?expected.n_forti:Number(x);if(id('mon').querySelectorAll('tr').length!=1+num)throw Error('mesi')}
 if(k=='E'||k=='B')for(let w of ['36','24','10','12']){id('window').value=w;update();rg.value=plot.a;draw();if(!id('read').textContent.includes(date(plot.a)))throw Error('cursore')}
 n++
 }return n});
 assert.equal(count,122);console.log(width,count,'OK')
}
assert.deepEqual(errs,[])
} finally{await b.close()}
})().catch(err=>{console.error(err);process.exit(1)})
