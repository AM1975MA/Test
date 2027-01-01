const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const html=fs.readFileSync(process.argv[2]||'Perseo_VA1.html','utf-8'),code=html.match(/<script>([\s\S]*)<\/script>/)[1],nodes={};
for(const m of html.matchAll(/ id="(\w+)"/g))nodes[m[1]]={innerHTML:'',value:'57',clientWidth:320};
nodes.area.value='TR';nodes.scenario.value='c1';
const context=vm.createContext({document:{getElementById:k=>nodes[k]},window:{addEventListener:()=>{}}});
vm.runInContext(code,context);
const csv=fs.readFileSync('va/out/saldi.csv','utf8').trim().split('\n').map(l=>l.split(','));
for(const w of [320,960])for(const a of ['TR','USA','EU'])for(const s of ['c1','c2','s1','s2']){
  nodes.area.value=a;nodes.scenario.value=s;nodes.chart.clientWidth=w;nodes.area.onchange();
  const r=csv.find(x=>x[0]==a&&x[2]==s&&x[3]=='netto');
  for(const [id,n] of [['switches',Number(r[4])],['peaks',Number(r[csv[0].indexOf('picchi')])],['months',58],['alternatives',10]]){
   assert.equal(nodes[id].innerHTML.split('<tr>').length-2,n);
  }
  assert(Math.abs(vm.runInContext('cur.v.at(-1).saldo',context)-Number(r[7]))<1e-4);
  for(let i=0;i<58;i++){nodes.slider.value=i;nodes.slider.oninput();assert(nodes.point.innerHTML.includes(vm.runInContext('cur.v['+i+'].mese',context)));assert(nodes.chart.innerHTML.includes('<svg'))}
  for(const x of Object.values(nodes))assert(!/NaN|undefined|Infinity/.test(x.innerHTML));
}
console.log("24 configurazioni, 1392 letture, importi e conteggi verificati");
