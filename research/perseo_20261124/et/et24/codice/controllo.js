/* Test funzionale del JavaScript del rapporto su oggetti DOM simulati, senza browser. */
const vm=require('vm'),fs=require('fs'),assert=require('assert');
const input=fs.readFileSync(process.argv[2],'utf8'),code=input.split('<script>')[1].split('</script>')[0];
let nodes={};
const cl={toggle(){}};
const elem=id=>nodes[id]??={value:'',classList:cl,innerHTML:'',textContent:'',hidden:false,replaceChildren(...args){this.list=args;this.value=args[0]?.value??''},querySelectorAll(){return this.tiles??=Array.from({length:64},(_,i)=>({dataset:{v:10*(1+Math.floor(i/8))+1+i%8},classList:cl}))}};
const ctx={document:{getElementById:elem},Option:class{constructor(label,value){this.value=String(value);this.label=label}}};
vm.runInNewContext(code,ctx);
assert.equal(nodes.pick.list.length,2083);
assert(nodes.single.innerHTML.includes('DIA'));
let shown=0,cells=0;
for(let k=0;k<2083;k++){
 nodes.pick.value=k;nodes.pick.onchange();
 if(nodes.visible.hidden)continue;
 shown++;
 for(let key of ['p','r']){
  nodes[key].onclick();assert(!/NaN|undefined|null|Infinity/.test(nodes.scores.innerHTML+nodes.horiz.innerHTML));
 }
 assert.equal(nodes.heat.innerHTML.split('<button').length-1,64);
 for(let btn of nodes.heat.querySelectorAll()){
  btn.onclick();assert(!/NaN|undefined|null|Infinity/.test(nodes.descr.innerHTML));
  if(!nodes.descr.innerHTML.includes('Nessun episodio'))cells++;
 }
}
assert.equal(shown,1659);assert.equal(cells,66509);
nodes.search.value='mtum';nodes.search.oninput();assert(nodes.single.innerHTML.includes('MTUM'));
nodes.market.value='TR';nodes.market.onchange();assert(nodes.map.hidden);
nodes.search.value='IE00BCHWNW54';nodes.search.oninput();assert(nodes.single.innerHTML.includes('IE00BCHWNW54'));
nodes.market.value='EU';nodes.search.value='OD7F.DE';nodes.search.oninput();assert(nodes.visible.hidden);
nodes.search.value='EM1015.MI';nodes.search.oninput();assert(!nodes.visible.hidden);
console.log('Serie 2083, con risultati',shown,'celle osservate',cells,'filtri e viste OK');
