"""Generate offline HTML and the Italian spreadsheet export."""
import pandas as pd,html,re
from pathlib import Path
P=Path('et129')
a=pd.read_csv(P/'out/all.csv')
assert len(a)==150 and not a.key.duplicated().all()
names={'plan':{'PO_equal':'PO 50/50'},'size':{'base':'Origine','pesi':'Pesi','cassa':'Cassa','insieme':'Insieme','tilt':'ET99','cap':'ET99 limitato'},'stop':{'vol':'U93','fixed':'Fisso'},'scenario':{'base':'Base','cost':'30 pb','lag':'Ritardo','joint':'Congiunto'}}
a=a.replace(names)
labels='Paniere|ID|Piano|Stop|Pesi|Scenario|Ordini|Stop eseguiti|Sedute|Sedute oltre bersaglio|Oltre bersaglio %|Rischio nominale massimo %|Rischio nominale medio %|Scarto massimo pp|Eccesso positivo medio pp|Investito prima degli stop %|Rientri|Commissioni in valuta|Rotazione annua in multipli|Investito medio %|Ribilanciamenti bloccati|Posizioni con apertura assente sommate per seduta|Errore di saldo massimo|CAGR dal 2024 %|Media peggiori 3 mesi %|Capitale iniziale|Capitale finale|CAGR %|Calo massimo %|Sedute consecutive sotto il massimo|Volatilità annua %|Commissioni medie mensili pb|Delta CAGR pp|Delta calo pp|Delta volatilità pp|Delta peggiori 3 mesi pp|Delta log medio mensile pb|Mesi migliori di Origine|Delta log cumulato senza i 3 mesi migliori ×100|Delta CAGR dal 2024 pp'.split('|')
a.set_axis(labels,axis=1).to_csv(P/'Perseo_ET129_conti.csv',sep=';',decimal=',',float_format='%.10g',index=False,encoding='utf-8-sig')
page="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET129 · Pesi e liquidità</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f6f7;color:#183748;font:16px/1.53 system-ui,sans-serif}
main,header div{max-width:1070px;margin:auto;padding:20px}header{background:#123049;color:white}
h1,h2{line-height:1.17;letter-spacing:-.03em}h1{font-size:clamp(28px,4vw,43px);max-width:780px}h2{font-size:25px;margin:6px 0 14px}small{color:#86e1cc;font-weight:700;letter-spacing:.08em}
article{background:white;border-radius:12px;padding:24px;margin:0 0 18px}article:first-child{border-left:6px solid #148272}
p{margin:12px 0;max-width:94ch}a{color:#006961}header a{color:white}
.scroll{overflow:auto;max-height:520px;margin:18px 0}table{border-collapse:separate;border-spacing:0;font-size:14px;width:100%;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:10px;white-space:nowrap;border-bottom:1px solid #deeaec}th{position:sticky;top:0;background:#193f57;color:white}th:first-child,td:first-child{text-align:left}td:first-child{white-space:normal;min-width:125px}tr:nth-child(even){background:#eff7f7}
nav{display:flex;flex-wrap:wrap;align-items:end;gap:12px}label{font-size:13px;font-weight:600}select{display:block;font:inherit;background:#f3f7f8;border:1px solid #9db8c1;border-radius:5px;padding:8px}output{color:#006961;font-weight:700}#data td:first-child{min-width:auto}#data tr[data-size="Insieme"]{background:#daf4ea}
@media(max-width:600px){main{padding:9px}article{padding:13px}th,td{font-size:13px;padding:7px}body{font-size:15px}}
@media print{body{background:white}article{padding:0}header,header a,small,th{background:white;color:#123049}.scroll{max-height:none;overflow:visible}#conti{display:none}table{break-inside:avoid}}
</style></head><body><header><div><small>PERSEO &nbsp; / &nbsp; ET129 &nbsp; · &nbsp; 18 DICEMBRE 2026</small><h1>Quanto rischio riducono i pesi e quanto la liquidità?</h1><p>150 simulazioni · 3 panieri · 58 mesi · <a href="#conti">Confronta i conti</a></p></div></header><main><article>"""
def inline(line):
    line=re.sub(r'\[([^]]+)\]\([^)]+\)',r'\1',line)
    return re.sub(r'\*\*(.*?)\*\*',r'<strong>\1</strong>',html.escape(line))
tab=False
for line in (P/'README.md').read_text().splitlines()[4:]:
    if line.startswith('[Registrazione]'):break
    if line.startswith('|'):
        if line.startswith('|---'):continue
        tag='td' if tab else 'th'
        if not tab:page+='<div class="scroll"><table>';tab=True
        page+='<tr>'+''.join(f'<{tag}>{inline(x.strip())}</{tag}>' for x in line.strip('|').split('|'))+'</tr>'
        continue
    if tab:page+='</table></div>';tab=False
    if line.startswith('## '):page+='</article><article><h2>'+inline(line[3:])+'</h2>'
    elif line:page+='<p>'+inline(line)+'</p>'
page+='''</article><article id="conti"><h2>Confronta i conti</h2><p>La riga Origine indica i pesi di partenza con lo stesso stop e scenario. PO usa ripartizione iniziale 50/50. Per le prove sotto stress seleziona U93. ET99 è disponibile solo su UNICA. I dati sono percentuali, salvo sedute, numero di stop e costi medi mensili in punti base.</p><nav>'''
for k,name in [('market','Paniere'),('plan','Piano'),('stop','Stop'),('scenario','Scenario'),('size','Pesi')]:
    page+=f'<label>{name}<select id="{k}"><option value="">Tutti</option>'+''.join(f'<option>{x}</option>' for x in a[k].unique())+'</select></label>'
page+='''<output aria-live="polite"></output></nav><div class="scroll"><table id="data"><thead><tr>'''
cols='market plan stop scenario size cagr dd vol worst3 under invested pct_over stops fee_bp cagr24'.split()
page+=''.join('<th>'+x+'</th>' for x in ['Mercato','Piano','Stop','Scenario','Pesi','CAGR','Calo max','Vol.','3 peggiori','Sedute sotto max','Investito','Oltre bersaglio','Stop eseguiti','Costi','CAGR dal 2024'])+'</tr></thead><tbody>'
for _,r in a.iterrows():
    page+='<tr '+ ' '.join(f'data-{x}="{r[x]}"' for x in cols[:5])+'>'+''.join('<td>'+ (f'{r[x]:.2f}'.replace('.',',') if isinstance(r[x],float) else str(r[x]))+'</td>' for x in cols)+'</tr>'
page+='''</tbody></table></div></article></main><script>
const controls=[...document.querySelectorAll("select")],rows=[...document.querySelectorAll("#data tbody tr")];
function update(){let n=0;for(const row of rows){row.hidden=controls.some(c=>c.value&&c.value!==row.dataset[c.id]);if(!row.hidden)n++} document.querySelector("output").textContent=n?n+" / 150 conti":"Combinazione assente. Prova U93 o UNICA."}
for(const c of controls)c.addEventListener("change",update);document.getElementById("stop").value="U93";document.getElementById("scenario").value="Base";update()
</script></body></html>'''
(P/'Perseo_ET129.html').write_text(page)
