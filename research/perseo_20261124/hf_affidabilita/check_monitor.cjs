const fs=require("node:fs"),vm=require("node:vm"),assert=require("node:assert/strict")
const src=fs.readFileSync("Perseo_HF03.html","utf-8").split("<script>")[1].split("</script>")[0]
const el={month:{opt:[],add(a){this.opt.push(a.value)},get value(){return this.opt[this.selectedIndex]},set value(x){this.selectedIndex=this.opt.indexOf(x)}},prev:{},next:{},reveal:{setAttribute(k,x){this[k]=x},getAttribute(k){return this[k]}},grid:{}}
const context={document:{getElementById:id=>el[id]},Option:class{constructor(label,value){this.value=value}}}
vm.runInNewContext(src,context)
assert.equal(el.month.opt.length,52)
assert.equal(el.month.value,'2023-07')
el.reveal.onclick()
assert(el.grid.innerHTML.includes('-1,36%'))
let n=0
for(let i=0;i<52;i++){
 el.month.selectedIndex=i
 el.month.onchange()
 let out=el.grid.innerHTML
 assert.equal((out.match(/<article>/g)||[]).length,3)
 assert(!out.includes('Esiti'))
 assert.equal((out.match(/class="bar"/g)||[]).length,6)
 assert.equal(el.prev.disabled,i===0)
 assert.equal(el.next.disabled,i===51)
 for (let [_,left,width] of out.matchAll(/left:([.0-9]+)%;width:([.0-9]+)%/g)){assert(Number(left)+Number(width)<=100.0001)}
 el.reveal.onclick()
 out=el.grid.innerHTML
 assert.equal((out.match(/class="out"/g)||[]).length,3)
 assert(!/NaN|undefined|Infinity/.test(out))
 if(!out.includes('Esiti non valutabili'))n++
 el.reveal.onclick()
 assert(!el.grid.innerHTML.includes('Esiti'))
}
assert.equal(n,45)
el.prev.onclick()
assert.equal(el.month.value,'2026-09')
el.next.onclick()
assert.equal(el.month.value,'2026-10')
console.log('52 months, all 312 interval pairs, 45 complete results, reset & navigation OK')
