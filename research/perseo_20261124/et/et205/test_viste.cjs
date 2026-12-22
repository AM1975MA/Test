const assert=require('node:assert/strict'),fs=require('fs');
const src=fs.readFileSync('Perseo_ET205.html','utf-8').split('<script>')[1].split('</script>')[0];
const elms={};
function element(tag){return {tag,value:'',children:[],style:{},append(x){this.children.push(x)},replaceChildren(){this.children=[]},setAttribute(key,x){this[key]=x}}}
const document={getElementById(id){return elms[id]??=element('div')},createElementNS(ns,tag){return element(tag)}};
for(const [id,v] of [['account','P'],['pair','SV'],['scenario','base']])document.getElementById(id).value=v
eval(src+`
assert.equal(el('better').textContent,'48/90');assert.equal(el('safer').textContent,'70/90');assert.equal(el('both').textContent,'44/90')
for(const n of ['L','P','D2_TR','D2_EU','D2_USA'])for(const v of ['SV','CT','SC','CA'])for(const t of ['base','costo','ritardo','congiunto']){
 el('account').value=n;el('pair').value=v;el('scenario').value=t;draw()
 let points=el('cloud').children.filter(z=>z.tag=='circle')
 assert.equal(points.length,90);assert(!el('detail').textContent.includes('NaN'));assert(el('detail').textContent.includes('Catalogo'))
 for(const o of points){assert(o.cx>70&&o.cx<570&&o.cy>32&&o.cy<313);o.onclick();assert(el('detail').textContent.includes('Paniere'))}
}
console.log('80 viste e 7.200 punti verificati')`)
