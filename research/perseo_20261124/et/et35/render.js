/* Pre-render the initial tables for readers with scripts disabled, test data switches in Node. */
const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict")
const src=fs.readFileSync(process.argv[2],"utf-8")
let model=Object.fromEntries(Array.from(src.matchAll(/\bid="([^"]+)"/g)).map(([k,id])=>[id,{innerHTML:"",value:"",textContent:"",options:[],add(x){this.options.push(x)},get selectedIndex(){return this.options.findIndex(x=>x.value===this.value)},set selectedIndex(n){this.value=this.options[n].value}}]))
model.market.value="EU";model.year.value="2022";model.scenario.value="base";model.sort.value="-1"
const ctx={document:{getElementById:name=>model[name]},Option:class{constructor(text,value){this.text=text;this.value=value}}}
vm.runInNewContext(src.split("<script>")[1].split("</script>")[0],ctx)
let out=src
for(const id of ['metrics','annual','chart','detail','critical','stages','loo','method']){
 const el=model[id];const content=el.innerHTML||el.textContent;assert.ok(content.length>10)
 out=out.replace(new RegExp('(<[a-z]+[^>]* id="'+id+'"[^>]*>)'),x=>x+content)
}
assert.equal(model.month.options.length,58)
assert.ok(model.metrics.innerHTML.includes("24,71%"))
assert.ok(model.detail.innerHTML.includes('EXV3.DE'))
for(const market of ['USA','EU','TR'])for(const year of ['2020','2022','2024'])for(const scenario of ['base','joint','cost','lag','intere','no_primo_stop']){
  Object.assign(model.market,{value:market});model.year.value=year;model.scenario.value=scenario;model.market.onchange()
  assert.equal(model.metrics.innerHTML.split('<tr').length,15)
  for(const name of ['metrics','annual','chart'])assert.ok(!/NaN|undefined|Infinity/.test(model[name].innerHTML))
}
for(let i=0;i<58;++i){model.month.selectedIndex=i;model.month.onchange();assert.ok(!/NaN|undefined|Infinity/.test(model.detail.innerHTML));assert.ok(model.detail.innerHTML.includes(model.month.value))}
assert.equal(model.loo.innerHTML.split('<tr').length,242)
out=out.replace('<main>','<main><noscript><p>Anteprima statica europea. Per variare il periodo e il mercato apri il file in un browser con JavaScript.</p><style>.ctrl{display:none}</style></noscript>')
fs.writeFileSync(process.argv[2],out)
console.log("Passed 54 account scenarios, 58 monthly views and 240 fit deletions.")
