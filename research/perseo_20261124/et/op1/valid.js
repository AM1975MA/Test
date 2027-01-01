const fs=require('fs'),vm=require('vm'),assert=require('node:assert')
const f=process.argv[2]||'/mnt/data/OP1/Perseo_OP1.html'
let html=fs.readFileSync(f,'utf8'),code=html.split('<script>')[1].split('</script>')[0]
const els={};for(const id of ['market','period','filter','univ','sc','kpi','bars','info','marketStats','ttl','rules','fixed','before','subtitle','yearTable'])els[id]={querySelectorAll:()=>[],selectedOptions:[{text:'2022–2023'}],innerHTML:''}
const env={document:{getElementById:id=>els[id],querySelectorAll:()=>[]}}
function config(m,p,u,f,s){for(const [k,v] of Object.entries({market:m,period:p,univ:u,filter:f,sc:s}))els[k].value=v}
config('TR','2022-23','gruppi','ord','c1')
vm.runInNewContext(code,env)
console.log(els.info.innerHTML)
assert.ok(els.kpi.innerHTML.includes('-5,25%')&&els.info.innerHTML.includes('11 su 464'))
for(const id of Object.keys(els))if(els[id].innerHTML)html=html.replace('id="'+id+'"></','id="'+id+'">'+els[id].innerHTML+'</').replace('id="'+id+'" class="grid"></','id="'+id+'" class="grid">'+els[id].innerHTML+'</').replace('id="'+id+'" aria-live="polite"></','id="'+id+'" aria-live="polite">'+els[id].innerHTML+'</')
assert.ok(html.split('<script>')[0].includes('11 su 464'))
let n=0
for(let m of ['TR','USA','EU']) for(let p of ['2022','2023','2024','2022-23','2022-24'])for(let u of ['gruppi','liquidi'])for(let f of ['ord','all','neg','high'])for(let s of ['c1','c2','s1','s2']){
   config(m,p,u,f,s);env.draw()
   const v=Object.values(els).map(x=>x.innerHTML).join(' ')
   assert(!/NaN|undefined|null|Infinity|\[object /.test(v),[m,p,u,f,s].join(' '))
   assert.equal((els.rules.innerHTML.match(/<tr/g)||[]).length,21)
   n++
}
console.log(n,'combinazioni OK')
if(process.argv.includes('--static'))fs.writeFileSync(f,html)
