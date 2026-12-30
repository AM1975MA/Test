const {chromium}=require('playwright'),path=require('path');
(async()=>{let b=await chromium.launch({executablePath:process.env.CHROMIUM||'/usr/bin/chromium',args:['--no-sandbox']});
try {
const p=await b.newPage({viewport:{width:393,height:860}}),err=[];
p.on('pageerror',e=>err.push(String(e)));await p.goto('file://'+path.resolve('out/Perseo_F23.html'));
for(let width of [393,1120]){
 await p.setViewportSize({width,height:860});await p.selectOption('#rule','E');await p.selectOption('#market','TR');await p.selectOption('#scenario','c1');
 if(process.argv[2])await p.screenshot({path:process.argv[2]+'/verifica'+width+'.png',fullPage:true});
 const count=await p.evaluate(()=>{
 let i=0;
 for(let m of ['TR','USA','EU']) for(let s of ['c1','c2','s1','s2'])for(let k of Object.keys(labels).filter(x=>x!='Z'))for(let w of [12,23,36]){
 el('market').value=m;el('rule').value=k;el('scenario').value=s;el('window').value=w;el('month').value=1+i%82;render();i++;
 if(document.documentElement.scrollWidth>innerWidth)throw Error('overflow');
 for(const id of ['long','short','point','intro','focus','fees','pan','board','cards','years','signal','dec']){
 if(!el(id).innerHTML||/NaN|undefined|Infinity/.test(el(id).innerHTML))throw Error(id+' '+m+s+k+w)}
 for(let id of ['long','short']){
 let lines=el(id).querySelectorAll('polyline');
 if(lines.length!=(k=='T'?2:3)||Array.from(lines).some(p=>p.points.length!=(id=='long'?83:w+1)))throw Error('lunghezza')
 }
 } return i;
 });console.log(width,count,'OK');
}
if(err.length)throw Error(err.join('/'))
}finally{await b.close()}})().catch(e=>{console.error(e);process.exit(1)})
