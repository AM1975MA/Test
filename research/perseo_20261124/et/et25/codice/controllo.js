const fs=require('fs'),vm=require('vm'),assert=require('assert');
const code=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
let ns={}
const node=id=>ns[id]??={value:id==='rot'?'35':'',textContent:'',hidden:false,innerHTML:'',setAttribute(k,v){this[k]=v},replaceChildren(...args){this.list=args;this.value=args[0]?.value??''},scrollIntoView(){}}
const env={document:{getElementById:node},Option:class{constructor(lab,val){this.label=lab;this.value=String(val)}}};
vm.runInNewContext(code,env);
assert.equal(ns.pick.list.length,2083);assert(ns.single.textContent.includes('DIA'));
let shown=0
for(let i=0;i<2083;i++){
 ns.pick.value=String(i);ns.pick.onchange()
 assert(!/NaN|undefined|null|Infinity/.test(ns.horiz.innerHTML))
 if(ns.image.hidden)continue
 shown++
 for(let name of ['p','r']){
 ns[name].onclick(); ns.rot.value=String(i%361);ns.rot.oninput()
 assert(!/NaN|undefined|null|Infinity/.test(ns.scores.innerHTML+ns.coord.innerHTML+ns.plot.innerHTML+ns.reality.textContent))
 assert.equal(ns.plot.innerHTML.split('<circle').length,4)
 assert.equal(ns.scores.innerHTML.split('<tr>').length,8)
 }}
assert.equal(shown,1659)
ns.example.onclick();assert(ns.single.textContent.includes('IE00BMH5Y871'));assert.equal(ns.r['aria-pressed'],true)
ns.search.value='mtum';ns.search.oninput();assert(ns.all.hidden)
ns.market.value='USA';ns.market.onchange();assert(ns.single.textContent.includes('MTUM'))
ns.market.value='EU';ns.search.value='OD7F.DE';ns.search.oninput();assert(ns.image.hidden)
console.log('Schede 2083, traiettorie',shown,'e filtri OK')
