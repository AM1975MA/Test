const fs=require('fs'),vm=require('vm'),assert=require('assert');
const code=fs.readFileSync(process.argv[2],'utf8').split('<script>')[1].split('</script>')[0];
let ns={},n=0;
const node=id=>ns[id]??={value:({market:'USA',pair:'AV',hor:'21'})[id]||'',clientWidth:320,innerHTML:'',textContent:'',replaceChildren(...args){this.list=args;this.value=args[0]?.value??''}};
const env={window:{},document:{getElementById:node},Option:class{constructor(lab,val){this.value=String(val)}}};
vm.runInNewContext(code,env);
function check(...ids){for(let id of ids)assert.ok(!/NaN|undefined|null|Infinity/.test(ns[id].innerHTML),id)}
for(let [m,total] of Object.entries({USA:76,EU:159,TR:1848})){
 ns.market.value=m;ns.market.onchange();assert.equal(ns.pick.list.length,total);
 for(let h of ['1','5','10','21','M']){
  ns.hor.value=h;ns.hor.onchange();check('scores','ranking','credit','bands');assert.equal(ns.scores.innerHTML.split('<tr>').length,9);
 }
 for(let k of ['AV','AR','RA','RV','VA','VR','Rf','Af','Vf']){
  ns.pair.value=k;ns.pair.onchange();
  for(let width of [275,320,900]){ns.chart.clientWidth=width;env.window.onresize();check('chart','peak');assert.equal(ns.chart.innerHTML.split('<circle').length,22)}
 }
 for(let id of ns.pick.list){ns.pick.value=id.value;ns.pick.onchange();assert(ns.single.innerHTML.includes(id.value));check('single');n++}
 ns.search.value='zzzzz';ns.search.oninput();assert(ns.single.textContent.includes('Nessuna'));
}
ns.search.value='ie00b66f4759';ns.search.oninput();assert(ns.single.innerHTML.includes('IE00B66F4759'));assert.equal(n,2083);console.log(n,'schede, 15 tabelle, 81 grafici e ricerca OK')
