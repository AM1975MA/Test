const fs=require('fs'),vm=require('vm'),assert=require('assert');
const s=fs.readFileSync('Perseo_ET11_Strategia.html','utf-8'),code=s.split('<script>')[1].split('</script>')[0];
let vals={market:'TR',diagsc:'base',scenario:'base'};
let elements={},svg
function get(id){
 if(!elements[id])elements[id]={textContent:'',value:vals[id]||'',clientWidth:1024,dataset:{},setAttribute(n,v){this[n]=v},getAttribute(n){return this[n]},set innerHTML(x){this.html=x;if(id==='svg'){let t=get('pointer');t.dataset.start=x.match(/data-start="([^"]*)"/)[1];t.dataset.length=x.match(/data-length="([^"]*)"/)[1]}},get innerHTML(){return this.html||''}}
 return elements[id]
}
const ctx={document:{getElementById:get},window:{}}
vm.runInNewContext(code,ctx)
let tests=0
for(let m of ['EU','USA','TR'])for(let sc of ['base','cost','lag','joint','slip50'])
for(let w of [275,1024])for(let chart of ['dd','nav']){
 get('market').value=m;get('scenario').value=sc;get('market').onchange();get('svg').clientWidth=w;get(chart).onclick()
 for(let n of [0,500,1231]){
  get('date').oninput({target:{value:n}})
  for(let id of ['table','year','intro','ci','trace','legend','events','limits','origin','svg','variants']){
   const z=get(id).innerHTML+get(id).textContent;assert(z.length>20&&!/NaN|undefined|Infinit/.test(z),id)
  }
  assert(Number.isFinite(get('pointer').x1))
  assert.equal((get('table').innerHTML.match(/<tr/g)||[]).length,sc=='slip50'?5:6)
  assert.equal((get('svg').innerHTML.match(/<path/g)||[]).length,9);tests++
 }
}
for(let sc of ['base','cost','lag','joint']){
 get('diagsc').value=sc;get('diagsc').onchange()
 assert.equal((get('ablation').innerHTML.match(/<tr/g)||[]).length,19)
 tests++
}
console.log('test',tests,'OK')
console.log(get('intro').innerHTML.replace(/<[^>]+>/g,' ').replace(/ +/g,' '))
