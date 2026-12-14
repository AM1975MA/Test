/* Prova funzionale senza browser con nodi minimi per il rapporto offline. */
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
class Element {
  constructor(tag='div'){this.tag=tag;this.children=[];this.style={};this.attrs={};this.value='';}
  append(node){this.children.push(node)}
  add(node){this.append(node)}
  replaceChildren(){this.children=[]}
  setAttribute(a,b){this.attrs[a]=b}
  set innerHTML(h){
    this.raw=h;
    if(this.tag==='tr') this.children=Array.from(h.matchAll(/<td>(.*?)<\/td>/g), m=>({raw:m[1]}))
  }
}
const page=fs.readFileSync('Perseo_ET22_Affidabilita.html','utf8');
const nodes=Object.fromEntries(Array.from(page.matchAll(/ id="(\w+)"/g),m=>[m[1],new Element()]));
nodes.market.value='TR';nodes.horizon.value='M';
const context={document:{getElementById:k=>nodes[k],createElement:k=>new Element(k)},Option:class{constructor(t,v){this.text=t;this.value=v}}};
const code=page.split('<script>')[1].split('</script>')[0];
vm.runInNewContext(code,context);
assert(nodes.score.raw.includes('26 / 62')&&nodes.score.raw.includes('32 / 62'));
let n=0;
for(const m of ['USA','EU','TR'])for(const h of ['M','21']){
  nodes.market.value=m;nodes.horizon.value=h;nodes.market.onchange();nodes.horizon.onchange();
  assert.equal(nodes.plot.children.length,31);
  assert.equal(nodes.month.children.length,31);
  let rows=0,errors=0;
  for(let i=0;i<31;i++){
    nodes.plot.children[i].onclick();assert.equal(nodes.month.value,i);
    nodes.month.onchange({target:{value:String(i)}});
    const lines=nodes.lines.children;
    assert.equal(lines.length,10);
    for(let k=3;k<6;k++)assert.equal(lines.filter(r=>r.children[k].raw.includes('<mark>')).length,2);
    assert.equal(nodes.plot.children.filter(b=>b.attrs['aria-pressed']==='true').length,1);
    const bad=lines.filter(r=>r.className==='hi').length;
    assert(nodes.case.textContent.includes('sbaglia '+bad+' previsioni'));
    for(const row of lines){assert.equal(row.children.length,7);assert(!row.raw.includes('NaN'));assert(row.children[1].textContent)}
    rows+=lines.length;errors+=bad;n++;
  }
  assert(nodes.score.raw.includes(errors+' / '+rows));
}
console.log(n,'piani verificati in Node');
