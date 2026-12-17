"""Portable report and Italian CSV. Run after diagnostics.py in et/."""
from pathlib import Path
import pandas as pd,html,re
P=Path('et127');d=P/'out'
a=pd.read_csv(d/'all.csv')
assert len(a)==216 and not a.duplicated(['market','key']).any()
def split(k):
    vals=k.split('_')
    if len(vals)==3:return ['UNICA','UNICA','UNICA',*vals[1:]]
    return [*vals[0],*vals[1:]]
a[['Rosa','Selettore','Pesi','Stop','Scenario']]=[split(k) for k in a.key]
maps={'Rosa':{'O':'ORIG','P':'ET90','V':'Volatilità'},'Selettore':{'O':'ORIG','P':'ET90','S':'Segno'},
 'Pesi':{'slot':'Per posizione','mv':'Minima varianza','equal':'Parità'},'Stop':{'on':'Nativo','off':'Rapido disattivato','lock':'LOCK1'},'Scenario':{'base':'Base','cost':'Costi doppi','lag':'Ritardo','joint':'Congiunto'}}
a=a.replace(maps)
a=a[['market',*maps,*a.columns[1:-5]]]
labels=['Paniere',*maps,'ID','Ordini','Stop eseguiti','Commissioni in valuta','Rotazione annua in multipli','Investito medio %','Ribilanciamenti bloccati','Posizioni con apertura assente per seduta, somma','Errore di saldo massimo','CAGR dal 2024 %','Capitale iniziale','Capitale finale','CAGR %','Calo massimo %','Sedute consecutive sotto il massimo','Volatilità annua %','Differenza CAGR vs UNICA pp','Differenza calo vs UNICA pp','Mesi migliori di UNICA','Scarto log cumulato senza i 3 migliori mesi ×100','Netto medio mensile pb','Commissioni medie mensili pb','Lordo stesse quantità pb','Posizioni presenti ai piani','Posizioni richieste ai piani']
a.set_axis(labels,axis=1).to_csv(P/'Perseo_ET127_conti.csv',sep=';',decimal=',',float_format='%.10g',index=False,encoding='utf-8-sig')
esc=html.escape
def num(x):return ('%.2f'%x).replace('.',',')
body="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · ET127</title>
<style>
*{box-sizing:border-box}body{margin:0;color:#153247;background:#f4f6f6;font:16px/1.49 system-ui,sans-serif}
header{background:#102e40;color:white}header>div,main{max-width:1070px;margin:auto;padding:26px 24px}header b{font-size:13px;letter-spacing:2px;color:#99dfce}header p{max-width:850px;color:#e3f2f1}h1{font-size:clamp(25px,4vw,36px);line-height:1.15;max-width:780px}h2{font-size:21px;margin:26px 0 7px}p{max-width:920px;margin:9px 0 16px}article{background:white;border:1px solid #d6e0e0;border-radius:12px;padding:12px 18px;margin:12px 0}article h2{margin-top:5px}
.scroll{overflow:auto}table{width:100%;font-size:14px;border-collapse:collapse;white-space:nowrap; font-variant-numeric:tabular-nums}th,td{text-align:right;padding:8px;border-bottom:1px solid #dae5e7}th:first-child,td:first-child{text-align:left}th{background:#e5efee}td.pos{background:#e1f3eb;color:#08604e}td.neg{background:#f9ebe5;color:#8b361b}tr.ref{background:#edf1fb;font-weight:bold}tr.primary{background:#fff2cb;font-weight:bold}aside{background:#e3f3ee;border-left:4px solid #11715b;padding:15px 20px}a{color:#05635b}select{color:#173444;background:white;border:1px solid #bdd1d4;border-radius:5px;padding:8px;font-size:15px}label{display:flex;flex-direction:column;gap:3px;font-size:13px}nav{display:flex;flex-wrap:wrap;gap:12px;margin:12px 0}small{color:#526a76}.note{font-size:14px;color:#496675}summary{cursor:pointer;font-weight:bold;padding:10px 0}details{margin-top:12px} @media(max-width:600px){main,header>div{padding:16px}article{padding:9px}td,th{padding:6px;font-size:13px}} @media print{body{background:white}header{color:#153247;background:white}header p,header b{color:#173444}nav{display:none}.scroll{overflow:visible}table{font-size:10px}}
</style>
<header><div><b>PERSEO &nbsp; / &nbsp; ET127 &nbsp; · &nbsp; 17 DIC 2026</b><h1>Quanto conta il modo in cui si combinano i segnali?</h1><p>216 simulazioni nei tre panieri. Gennaio 2022 – ottobre 2026, patrimonio valutato alla prima apertura di novembre. USA in USD, EU e Trade Republic in EUR.</p></div></header>
<main><aside><b>Conservare il filtro ET90 per ulteriori verifiche su TR.</b> Il candidato principale perde contro UNICA in tutti e tre i panieri e subisce cali maggiori. Cambiando selettore finale, il contributo del filtro cambia segno sia su TR sia in Europa. Le differenze restano statisticamente incerte.</aside>
<article><h2>1. Cambiare solo la rosa di dieci ETF</h2><p>Ogni cella indica la variazione del CAGR in punti percentuali passando dalla rosa ORIG alla rosa ET90, a selettore invariato. Si mostrano il minimo e il massimo su tre regole di peso e due modalità di stop. Le sei configurazioni condividono gli stessi mesi.</p>
<div class="scroll"><table><thead><tr><th>Selettore dei due</th><th>USA</th><th>EU</th><th>TR</th></tr></thead><tbody>"""
f=pd.read_csv(d/'directions.csv')
for k in 'OPS':
    body+='<tr><td>'+maps['Selettore'][k]+'</td>'
    for m in ['USA','EU','TR']:
        r=f[(f.market==m)&(f.selector==k)].iloc[0]
        cl='pos' if r.positive==6 else 'neg' if not r.positive else ''
        body+=f'<td class="{cl}">{num(r.minimum)} … {num(r.maximum)}</td>'
    body+='</tr>'
body+='''</tbody></table></div><p class="note">Il verde indica sei differenze positive, il rosso sei negative. Su TR, con minima varianza e stop nativi, l’interazione osservata vale +203 punti base logaritmici mensili. L’intervallo simultaneo al 95% va da −246 a +652. Nessuna interazione è conclusiva.</p></article>
<article><h2>2. Confronto principale con UNICA</h2><p>Il candidato registrato usa ET90 per la rosa, ORIG per la scelta, minima varianza a 63 sedute per i pesi e stop rapidi con rientro SHOCK_DEPTH. UNICA seleziona i propri ETF.</p><div class="scroll"><table><thead><tr><th>Paniere</th><th>CAGR UNICA</th><th>CAGR candidato</th><th>Calo UNICA</th><th>Calo candidato</th><th>Vol. UNICA</th><th>Vol. candidato</th></tr></thead><tbody>'''
for m in ['USA','EU','TR']:
    z=a[a.market==m].set_index('key')
    body+='<tr><td>'+m+'</td>'+''.join('<td>'+num(z.loc[k,c])+'%</td>' for c in ['cagr','dd','vol'] for k in ['UNICA_on_base','PO_mv_on_base'])+'</tr>'
body+='''</tbody></table></div><p class="note">Il calo è la perdita massima dal picco precedente. La volatilità è annualizzata. Per gli USA il divario con UNICA è sfavorevole anche nelle bande simultanee. Per gli altri due panieri resta incerto.</p></article>
<article><h2>3. Quanto pesa il rischio su TR?</h2><p>Con la stessa rosa ET90 e il selettore ORIG, i pesi uguali con stop nativi rendono il 52,45% annuo. Il vantaggio su UNICA sparisce togliendo i tre mesi più favorevoli alla differenza.</p><p>Disattivare gli stop rapidi porta il CAGR al 77,73%, con volatilità al 46,20% e calo massimo del 36,95%. Riducendo a posteriori l’esposizione fino alla volatilità di UNICA, il CAGR scende al 41,64%, contro il 43,69% del riferimento.</p><p class="note">Diagnosi aggiuntiva con volatilità calcolata sull’intero periodo e cassa a rendimento zero. La ripartizione è simulata senza nuovi costi e richiede informazioni future.</p></article>
<h2>Esplora i 216 conti</h2><p>Il blu indica UNICA e il giallo il candidato registrato. Scorri la tabella lateralmente per vedere le altre misure. Gli stress riguardano il sottoinsieme dichiarato nel protocollo.</p><nav>'''
for col in ['market','Scenario','Rosa','Selettore','Pesi','Stop']:
    body+='<label>'+('Paniere' if col=='market' else col)+f'<select data-key="{col}"><option value="">Tutti</option>'+''.join('<option>'+v+'</option>' for v in a[col].unique())+'</select></label>'
body+='''</nav><p id="count">216 conti</p><div class="scroll"><table id="runs"><thead><tr>'''+''.join('<th>'+v+'</th>' for v in ['Paniere',*maps,'CAGR %','Calo %','Vol. %','CAGR dal 2024 %','Investito %','Costi pb/mese','Ordini','Stop','Capitale finale'])+'</tr></thead><tbody>'
for _,r in a.sort_values(['market','Scenario','key']).iterrows():
    cl='ref' if r.key.startswith('UNICA_on') else 'primary' if r.key.startswith('PO_mv_on') else ''
    body+=f'<tr class="{cl}">'+''.join('<td>'+esc(str(v))+'</td>' for v in [r.market,*[r[k] for k in maps],*[num(r[k]) for k in ['cagr','dd','vol','cagr24','invested','fee_bp']],r.orders,r.stops,num(r.final)])+'</tr>'
body+='''</tbody></table></div><details><summary>Metodo e limiti</summary><p>La simulazione parte dallo stato ereditato dal 2020 per ciascuno scenario. Il patrimonio iniziale del 2022 è quindi diverso tra mercati. Commissioni di 15 punti base per lato più 1 per ordine. Gli stress portano il costo a 30 punti base, ritardano di una seduta o combinano entrambe le variazioni aggiungendo 10 punti base sugli stop. Possono mancare aperture osservate. Per 13 delle 1.566 coppie si ricorre a pesi uguali per insufficienza della stima della covarianza.</p><p>I risultati sono retrospettivi. Le bande della famiglia principale comprendono 21 confronti con 12.000 ricampionamenti mensili in blocchi di 6, ripetuti con blocchi di 3 e 12. Il campione dal 2024 è incluso nel periodo originale. Due posti sono un controllo sperimentale. Nessuna modifica di produzione.</p></details>
<p><a href="https://github.com/AM1975MA/Test/tree/e6ce8dd48f01ca9ca815674ab49ee3024e06023c/research/perseo_20261124/et/et127">Codice, scelte e conti congelati</a></p></main>
<script>
const sels=[...document.querySelectorAll('select')],runs=[...document.querySelectorAll('#runs tbody tr')];
function show(){let n=0;for(let r of runs){r.hidden=!sels.every((s,i)=>!s.value||s.value===r.cells[i].textContent);if(!r.hidden)n++}document.getElementById('count').textContent=n?n+' conti':'Nessun conto con questi filtri'}
sels.forEach(s=>s.onchange=show);show()
</script></html>'''
(P/'Perseo_ET127.html').write_text(body)
