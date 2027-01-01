const fs=require('fs');
const filename=process.argv[2]||'Perseo_TC09.html';
let html=fs.readFileSync(filename,'utf8');
let script=html.split('<script>')[1].split('</script>')[0];
let output=[],line=[],doc={market:{value:'TR'},sc:{value:'c1'},year:{value:'2024'},log:{checked:true}};
const ctx={scale(){},fillText(s,x,y){output.push('<text x="'+x+'" y="'+y+'" font-size="12" text-anchor="'+({left:'start',center:'middle',right:'end'})[this.textAlign]+'" fill="'+this.fillStyle+'">'+s+'</text>')},
beginPath(){line=[]},moveTo(x,y){this.lineTo(x,y)},lineTo(x,y){if(!isFinite(x+y))throw Error();line.push(x.toFixed(1)+','+y.toFixed(1))},
stroke(){output.push('<polyline points="'+line.join(' ')+'" fill="none" stroke="'+this.strokeStyle+'" stroke-width="'+(this.lineWidth||1)+'"/>')},
fillRect(){},arc(){},fill(){}};
doc.c={clientWidth:350,clientHeight:250,getContext:()=>ctx,getBoundingClientRect:()=>({left:0})};
let file;
const document={getElementById:id=>doc[id]??(doc[id]={}),createElement:()=>({click(){file=this.download}})};
const window={devicePixelRatio:1,onresize:null};
eval(script+`
for(let W of [350,920])for(let area of ['EU','USA','TR'])for(let yr0 of [2020,2024])for(let s of ['s1','s2','c2','c1']){
 doc.c.clientWidth=W;doc.c.clientHeight=W===350?250:330;doc.market.value=area;doc.year.value=yr0;doc.sc.value=s;
 output=[];update();doc.log.checked=false;draw();cv.onpointermove({clientX:149});cv.onpointerleave({pointerType:'mouse'});doc.log.checked=true;output=[];draw();
 if(doc.all.innerHTML.split('<tr').length!==4||doc.main.innerHTML.split('<tr').length!==4||doc.controls.innerHTML.split('<tr').length!==6)throw Error('tabelle');
 if(/NaN|undefined/.test(JSON.stringify(doc)))throw Error('JS');
 for(let k of keys)if(lines[k][0]!==10000||Math.abs(lines[k].at(-1)-view.find(r=>r.area===m&&r.metodo===k).saldo_eur)>.006)throw Error('valori');
 if(!output.filter(x=>x.startsWith('<polyline')).length)throw Error('grafico');
}
doc.save.onclick();if(!file.endsWith('TR_2024_c1.csv'))throw Error(file);
`);
for(let [id,v] of Object.entries(doc))if(v.innerHTML||v.textContent){
 const regex=new RegExp('(<[^>]+ id="'+id+'"[^>]*>)(</[^>]+>)');
 if(!regex.test(html))throw Error(id);
 html=html.replace(regex,(_,before,after)=>before+(v.innerHTML||v.textContent)+after);
}
html=html.replace('<canvas id="c"','<svg id="static" viewBox="0 0 920 330" width="100%" xmlns="http://www.w3.org/2000/svg">'+output.join('')+'</svg><canvas id="c" style="display:none"').replace('<script>','<script>\ndocument.getElementById("static").style.display="none";document.getElementById("c").style.display="block";');
fs.writeFileSync(filename,html);
console.log('48 viste, saldi, scale, grafico e nome CSV verificati tramite Node');
