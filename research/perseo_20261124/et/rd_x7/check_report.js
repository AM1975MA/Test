const fs=require('fs'),vm=require('vm'),assert=require('assert')
let html=fs.readFileSync(process.argv[2],'utf8'),code=html.split('<script>')[1].split('</script>')[0]
const els={};class E{constructor(){this.value='126';this.rows=[]}append(b){this.rows.push(b)}set innerHTML(x){this.html=x;this.rows=[]}get innerHTML(){return this.html}setAttribute(){}}
const env={document:{createElement:()=>new E(),getElementById:id=>els[id]??(els[id]=new E()),createTextNode:()=>''}}
vm.runInNewContext(code,env)
let tests=0
for(let m=0;m<3;m++)for(let h=0;h<2;h++)for(let k of [42,126]){
  els.markets.rows[m].onclick();els.horizons.rows[h].onclick();els.block.value=String(k);els.block.onchange()
  for(let id of ['bars','limits','states','periods','learn'])assert(els[id].innerHTML&&!/NaN|undefined/.test(els[id].innerHTML))
  assert(els.stat.textContent.includes(k+' sedute'))
  assert(els.sample.textContent.includes(['USA','TR','EU'][m]+' · '+[5,21][h]+' sedute'))
  if(m===0 && h===1)assert(els.bars.innerHTML.includes('0,1010'))
  tests++
}
console.log(tests+' configurazioni verificate')
