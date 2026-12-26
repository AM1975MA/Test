from pathlib import Path
import pandas as pd,numpy as np,re,json,html
B=Path(__file__).resolve().parent
def inline(x):
 x=html.escape(x)
 x=re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',x)
 x=re.sub(r'`(.*?)`',r'<code>\1</code>',x)
 return re.sub(r'\[(.*?)\]\((https://.*?)\)',r'<a href="\2">\1</a>',x)
data={}
for m in ['TR','USA','EU']:
 d=pd.DatetimeIndex(np.load(B.parent/f'rebuild/senza/grid_{m}d2.npz')['dates'])
 d=d[d>='2024-01-01']
 with np.load(B/f'{m}_nav.npz') as z:
    data[m]={'date':list(d.strftime('%Y-%m-%d'))}
    for scen in ['base','ritardo1','combinato']:
        val=[z[k+'_'+scen] for k in ['Ridge','Esteso_rigido','Esteso_libero','Esteso_graduale']]
        data[m][scen]=[x.round(2).tolist() for x in val]
out=['''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Perseo · W11 | Il veto sul drawdown</title><style>
*{box-sizing:border-box}body{margin:0;background:#f4f6f7;color:#152f41;font:16px/1.55 system-ui,sans-serif;font-variant-numeric:tabular-nums}main{max-width:980px;margin:auto;padding:36px 5% 80px;background:white}header{letter-spacing:.14em;font-size:12px;font-weight:bold;color:#066c68;border-top:5px solid;padding:18px 0}h1,h2{line-height:1.16;letter-spacing:-.03em}h1{font-size:clamp(32px,5vw,51px);margin:10px 0 22px}h1+p{font:21px/1.48 Georgia,serif}h1+p+p,small{font-size:13px;color:#516779}h2{font-size:25px;border-top:1px solid #c8d6dd;margin:38px 0 18px;padding-top:24px}a,strong{color:#05635e}p{max-width:80ch}.scroll{overflow:auto}table{border-collapse:collapse;font-size:14px;width:100%;margin-bottom:10px}td,th{padding:10px 9px;border-bottom:1px solid #dfe7ea;text-align:right}th{background:#193b50;color:white}td:first-child,th:first-child{text-align:left}td{white-space:nowrap}tr:nth-child(odd){background:#f4f7f8}tr.hi{font-weight:bold;background:#e1f4ec;color:#104938}figure{padding:14px 0;margin:20px 0}.ctrl,#legend{display:flex;gap:8px;align-items:center;flex-wrap:wrap}select{font:inherit;font-size:14px;border:1px solid #b1c4cf;padding:7px;background:white;color:#193b50;border-radius:4px}svg{display:block;width:100%;touch-action:pan-y}#legend{font-size:13px;justify-content:space-between;font-weight:600}#legend span{border-top:3px solid;padding-top:5px}input{width:100%;accent-color:#066c68}code{overflow-wrap:anywhere} @media(max-width:600px){main{padding-top:16px}body{font-size:15px}#legend span{width:46%}td,th{padding:8px 6px}table{font-size:13px}} @media print{table,figure{break-inside:avoid}h2{break-after:avoid}main{padding:0}input{display:none}}
</style><main><header>PERSEO &nbsp; / &nbsp; RICERCA ETF &nbsp; + &nbsp; 26 DIC 2026</header>''']
fig='''<figure><div class="ctrl"><strong>Conti simulati</strong><select id="area" aria-label="Catalogo"><option>TR</option><option>USA</option><option>EU</option></select><select id="sc" aria-label="Scenario"><option value="base">Base</option><option value="ritardo1">Ritardo di 1 seduta</option><option value="combinato">Stress combinato</option></select><select id="metric" aria-label="Misura"><option>Patrimonio</option><option>Drawdown</option></select></div><svg id="chart" role="img" aria-label="Confronto fra i quattro conti"></svg><input id="sel" type="range" min="0" aria-label="Seduta"><small id="date"></small><div id="legend"></div><small>La fascia ombreggiata indica giugno 2025 – luglio 2026, i 14 mesi di esclusione su TR. Sposta il cursore per leggere i valori alla singola apertura.</small></figure>'''
for para in (B/'README.md').read_text().strip().split('\n\n'):
 if para.startswith('# '):out.append('<h1>'+inline(para[2:])+'</h1>')
 elif para.startswith('## '):
    if para.startswith('## 2'):out.append(fig)
    out.append('<h2>'+inline(para[3:])+'</h2>')
 elif para.startswith('|'):
    out.append('<div class="scroll"><table>')
    for i,line in enumerate(para.splitlines()):
        if i==1:continue
        row=[x.strip() for x in line.strip('|').split('|')];tag='td' if i else 'th'
        out.append(('<tr class="hi">' if row[0]=='Graduale' else '<tr>')+''.join(f'<{tag}>{inline(x)}</{tag}>' for x in row)+'</tr>')
    out.append('</table></div>')
 else:out.append('<p>'+inline(para)+'</p>')
out.append('</main><script>const data='+json.dumps(data,separators=(',',':'))+';')
out.append('''const $=s=>document.getElementById(s),svg=$('chart'),range=$('sel'),colors=['#586487','#ae5016','#7550aa','#007967'],names=['Ridge','Veto','Solo capitale','Graduale'];
function draw(reset=false){
let a=$('area').value,d=data[a],dates=d.date,n=dates.length-1,dd=$('metric').selectedIndex,rows=d[$('sc').value].map(v=>{let peak=0;return dd?v.map(k=>{peak=Math.max(k,peak);return 100*(k/peak-1)}):v});
range.max=n;if(reset)range.value=n;let k=+range.value,w=Math.max(300,svg.clientWidth),h=w<500?245:320,X=i=>50+(w-63)*i/n,unit=a==='USA'?' $':' €',inc=dd?10:Math.ceil(Math.max(...rows.flat())/5/5000)*5000,y0=dd?-50:0,Y=t=>h-32-(t-y0)*(h-59)/(5*inc),x1=X(dates.findIndex(t=>t>='2025-06')),x2=X(dates.findIndex(t=>t>='2026-08'));
let s='<rect fill="#edf1e8" x="'+x1+'" y="24" width="'+(x2-x1)+'" height="'+(h-56)+'"/>';
for(let j=0;j<=5;j++){let v=y0+j*inc,y=Y(v);s+='<path stroke="#d7e1e5" d="M47 '+y+'H'+(w-10)+'"/><text x="42" y="'+(y+4)+'" text-anchor="end">'+(dd?v+'%':v/1000+'k')+'</text>'}
for(let year of ['2024','2025','2026'])s+='<text x="'+X(dates.findIndex(t=>t.startsWith(year)))+'" y="'+(h-8)+'">'+year+'</text>';
rows.forEach((v,i)=>{s+='<polyline stroke="'+colors[i]+'" stroke-width="'+(i===2?2.7:1.65)+'" fill="none" points="'+v.map((y,j)=>X(j).toFixed(2)+','+Y(y).toFixed(2)).join(' ')+'"/>'});
s+='<path d="M'+X(k)+' 22V'+(h-32)+'" stroke="#43515f" stroke-dasharray="3 3"/>';rows.forEach((v,i)=>s+='<circle cx="'+X(k)+'" cy="'+Y(v[k])+'" r="3" fill="'+colors[i]+'"/>');
svg.setAttribute('viewBox','0 0 '+w+' '+h);svg.innerHTML='<g font-size="12" fill="#43515f">'+s+'</g>';$('date').textContent=dates[k].split('-').reverse().join('/')+' · '+a;
$('legend').innerHTML=rows.map((v,i)=>'<span style="color:'+colors[i]+'">'+names[i]+' '+v[k].toLocaleString('it-IT',{maximumFractionDigits:dd?2:0})+(dd?'%':unit)+'</span>').join('')}
document.querySelectorAll('select').forEach(el=>el.onchange=()=>draw(true));range.oninput=()=>draw();window.onresize=()=>draw();svg.onpointermove=e=>{if(e.pointerType==='mouse'){range.value=Math.round((e.clientX-svg.getBoundingClientRect().left-50)/(svg.clientWidth-63)*range.max);draw()}};draw(true)</script></html>''')
(B.parent/'Perseo_W11.html').write_text(''.join(out))
