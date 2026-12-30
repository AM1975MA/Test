const fs=require('fs'),vm=require('node:vm');
const final=process.argv.length>2,code=fs.readFileSync(final?'out/Perseo_F22.html':'tmp22/prova.html','utf-8').split('<script>')[1].split('</script>')[0]
let fields={};for(const id of ['market','scenario','rule','cards','chart','board','pan','years','units','marker','dates','detail','confr','descr','tempi','dist','info','win','fees','stallfees','anni','pausa','full'])fields[id]={value:({market:'TR',win:'36',rule:'P',scenario:'c1',dates:'82'})[id],clientWidth:320,dataset:{a:'47',step:'4'},setAttribute(k,x){this[k]=x},getAttribute(k){return this[k]}};
const ctx={document:{getElementById:id=>fields[id],querySelectorAll:()=>[]},window:{addEventListener:()=>{}},console,final};
vm.runInNewContext(code,ctx);
if(!fields.cards.innerHTML.includes('82 mesi'))throw Error('TR');
vm.runInNewContext(`
let n=0;for(let m of (final?['TR','USA','EU']:['TR']))for(let s of ['c1','c2','s1','s2'])for(let k of 'gMBNFRTQPDI')for(let win of [12,23,36,82]){el('win').value=win;
      el('market').value=m;el('rule').value=k;el('scenario').value=s;el('chart').clientWidth=n%2?880:320;render();n++
      if(el('fees').innerHTML.includes('—')||el('stallfees').innerHTML.includes('—'))throw Error(m+s+k);
      if(el('chart').innerHTML.split('polyline').length!==4||hist.some(a=>a.length!=win+1))throw Error('serie')
      for(let j of [0,6,win]){el('dates').value=j;cursor();for(let key of ['board','pan','chart','cards','detail','full','pausa','fees','stallfees','anni'])if(!el(key).innerHTML||/NaN|undefined|Infinity/.test(el(key).innerHTML))throw Error(key)}
}
console.log(n,'combinazioni OK')`,ctx)
