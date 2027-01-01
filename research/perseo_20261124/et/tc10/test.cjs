const fs=require('fs'),assert=require('assert'),vm=require('vm'),f=process.argv[2];let html=fs.readFileSync(f,'utf8');
let src=html.split('<script>')[1].split('</script>')[0];
let opts=Object.fromEntries([...html.matchAll(/<select id="(\w+)">([\s\S]+?)<\/select>/g)].map(([,id,txt])=>[id,[...txt.matchAll(/<option(?: value="(.*?)")?>([^<]*)<\/option>/g)].map(([,v,l])=>({value:v||l,text:l}))]));
let els={};for(let id of Object.keys(opts))els[id]={value:opts[id][0].value,get selectedOptions(){return [opts[id].find(x=>x.value===this.value)]}};
let document={getElementById:id=>els[id]??(els[id]={}),querySelectorAll:()=>Object.keys(opts).map(k=>els[k])};
const ctx=vm.createContext({document});vm.runInContext(src,ctx);
assert(els.tiles.innerHTML.includes("44.092"));let n=0;
for(let id of ['title','descr','tiles','key','period','comment','sums','costs','groups','signals','warning','monthly','plot']){
 let val=els[id].innerHTML||els[id].textContent;assert(val);
 if(id=='plot')fs.writeFileSync('/tmp/tc10_check.svg','<svg xmlns="http://www.w3.org/2000/svg" width="910" height="300">'+val+'</svg>');
 html=html.replace(new RegExp('(<[a-z0-9]+[^>]*id="'+id+'"[^>]*>)(</)'),(_,a,b)=>a+val+b);
}
for(let a of opts.a)for(let y of opts.y)for(let s of opts.s)for(let k of opts.k){
 for(let [key,t] of Object.entries({a,y,s,k}))els[key].value=t.value;
 els.k.onchange();
 assert(!/NaN|undefined|Infinity/.test(JSON.stringify(els)));
 assert.equal((els.plot.innerHTML.match(/polyline/g)||[]).length,3);
 assert.equal(els.monthly.innerHTML.split('<tr').length-2,y.value==2024?31:82);
 let vals=vm.runInContext("data.m[aKey]",Object.assign(ctx,{aKey:a.value+y.value+s.value}))[k.value];
 const expected=vals.reduce((v,r)=>v*(1+r/100),10000);
 assert(els.tiles.innerHTML.includes(Math.round(expected).toLocaleString('it-IT')));n++;
}
assert.equal(n,336);fs.writeFileSync(f,html);console.log(n,'combinazioni verificate');
