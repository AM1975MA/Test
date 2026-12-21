from base import *
from stile import style
import json
from html import escape
def read(n):return pd.read_csv(O/(n+'.csv'))
def pc(x):return f'{100*x:.2f}%'.replace('.',',')
def f(x):return f'{x:.3f}'.replace('.',',')
def table(head,rows):
 return '<div class="scroll"><table><thead><tr>'+''.join('<th>'+v+'</th>' for v in head.split('|'))+'</tr></thead><tbody>'+''.join('<tr>'+''.join(f'<td>{x}</td>' for x in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def select(name,choices):
 return '<label>'+name+'<select>'+''.join(f'<option value="{k}">{s}</option>' for k,s in choices)+'</select></label>'
labels=dict(UNICA='UNICA',UO='UNICA + O_7',X='X',E0013='E0013')
def tr(n):return read(n).query("area=='TR' and gruppo=='catalogo'")
def serialize(x,keys,fields):
 return {'|'.join(str(r[k]) for k in keys.split()):[r[j] for j in fields.split()] for r in x.to_dict('records')}
a=tr('esiti').query("mesi==34 and scenario=='base'")
j=tr('esiti').query("mesi==34 and scenario=='joint'").set_index('nome')
s=tr('finestre').query("mesi==34 and k==12 and scenario=='base' and ref=='UNICA'").set_index('nome')
h="""<!doctype html><html lang="it"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>ET194 · Tre finaliste per Trade Republic</title><style>"""+style+"""
.selector{grid-template-columns:repeat(auto-fit,minmax(144px,1fr))}th:first-child,td:first-child{position:sticky;left:0;background:#eff4f5}td,th{padding:9px 10px}.striscia{display:grid;grid-template-columns:repeat(23,1fr);gap:3px;margin:6px 0 12px}.striscia i{font:600 13px/26px system-ui;text-align:center;border-radius:4px;color:#152e3b}.neg{background:#ffccb8}.pos{background:#91d8c9}.pari{background:#e5ecee}.url{word-wrap:break-word}h2{max-width:880px} @media print{.striscia i{print-color-adjust:exact}#play{display:none}}@media(max-width:500px){.striscia{gap:1px}td,th{padding:8px 6px}}
</style></head><body><header><div><div class="tag">Perseo ETF &nbsp; / &nbsp; ET194 &nbsp; / &nbsp; 21 dicembre 2026</div><h1>Tre finaliste per Trade Republic</h1>
<p>UNICA + O_7 ha il vantaggio più regolare sul catalogo TR. X riduce il rischio di perdita nelle simulazioni. E0013 guida per rendimento con il peggior mese più severo.</p><div class="cards"><div><b>18 su 23</b>Finestre vinte da UNICA + O_7</div><div><b>−16,49%</b>Peggior mese di X</div><div><b>89,81%</b>CAGR storico di E0013</div></div></div></header>
<nav><a href="#tr">Catalogo TR</a><a href="#play">Confronto</a><a href="#etf">Dipendenze</a><a href="#risk">Perdite</a><a href="#future">Verifica futura</a></nav><main>
<section id="tr"><div class="tag">01 · Decisione</div><h2>UNICA + O_7 per la prossima verifica, X come sfidante</h2>
<p>Da gennaio 2024 a novembre 2026, 34 mesi di storico già osservato. UO aggiunge a UNICA una lettura settimanale con azioni selettive. X combina DIN, O_7 e le due protezioni di UNICA. E0013 è la versione originale più concentrata. Nessuna promozione operativa.</p>"""
h+=table('Catalogo TR|CAGR|Calo max|Sharpe|Sortino|Peggior mese|Media 2 peggiori|CAGR stress',[[labels[r.nome],pc(r.cagr),pc(r.DD),f(r.Sh),f(r.So),pc(r.peggiore),pc(r.duePeggiori),pc(j.loc[r.nome,'cagr'])] for r in a.itertuples()])
h+="""<small>Al netto dei costi simulati, prima delle imposte. Calo massimo da picco ad apertura, espresso in valore positivo. Base 15 punti base per lato più un’unità per ordine. Stress combinato a 30 punti base, un’apertura di ritardo e altri 10 punti base sugli stop.</small>
<h3>Le 23 finestre mobili di dodici mesi contro UNICA</h3><p>Ogni simbolo rappresenta un anno mobile sul catalogo TR. Il primo inizia il 2 gennaio 2024, l’ultimo il 3 novembre 2025. Le finestre consecutive condividono undici mesi.</p>"""
y=read('annuali_TR').query("gruppo=='catalogo' and ref=='UNICA'")
h=h.replace('3 novembre 2025',str(pd.Timestamp(y.dal.iloc[22]).day)+' novembre 2025')
for n in names[1:]:
 r=s.loc[n]
 h+=f'<strong>{labels[n]}</strong> · {r.vince} vinte, {r.pari} pari, {r.perde} perse<div class="striscia">'
 for z in y[y.nome==n].itertuples():
  cls,v=('pos','+') if z.relativo>eps else ('neg','−') if z.relativo<-eps else ('pari','=')
  h+=f'<i class="{cls}" title="{z.dal} → {z.al} · {pc(z.relativo)}">{v}</i>'
 h+='</div>'
h+="""<small>+ migliore di UNICA &nbsp; = pari &nbsp; − peggiore. I tre interventi di UO ricorrono in più finestre. Diciotto vittorie non equivalgono a diciotto segnali indipendenti.</small>
<div class="hint"><strong>Il confronto decisivo.</strong> X supera UO in 12 finestre su 23, con mediana del vantaggio relativo di appena +0,05%. In stress ne vince 7 e la mediana scende a −1,25%. Sui 90 panieri TR lo scarto mediano appaiato di X su UO è positivo in tutte le 23 finestre. Solo 15 singoli panieri vincono sempre in base.</div>
<p class="foot">ET193 dà priorità al superamento del catalogo, poi al numero di panieri che passano. UO supera catalogo e 32/90, E0013 catalogo e 7/90. X supera 21/90 e fallisce sul catalogo per concentrazione nei mesi migliori.</p></section>
<section id="play"><div class="tag">02 · Analisi interattiva</div><h2>Confronta le sei coppie</h2><p>Seleziona area e campione. Il rendimento relativo indica quanto capitale in più o in meno rimane a parità di capitale iniziale. Il segno è riferito al primo modello della coppia.</p><div class="selector">"""
h+=select('Area',[(m,m) for m in areas])+select('Universo',[('catalogo','Catalogo'),('panieri','90 panieri')])+select('Periodo',[(34,'34 mesi'),(58,'58 mesi')])+select('Scenario',[('base','Base'),('joint','Stress combinato')])+select('Finestra',[(k,str(k)+' mesi') for k in [12,6,24]])
h+='</div><div id="tab" aria-live="polite"></div><small>Sui 90, per ciascuna finestra si confrontano i logaritmi del capitale a coppie nello stesso paniere, poi si calcola la mediana. Vittorie e parità sono conteggi di finestre. Il controllo dal gennaio 2022 condivide gli ultimi 34 mesi, con O_7 attivo solo dal 2024. Sharpe e Sortino mensili annualizzati a tasso e soglia zero.</small></section>'
h+="""<section id="etf"><div class="tag">03 · Concentrazione</div><h2>Quanto resta se togliamo un contributo favorevole?</h2>
<p>Vantaggio cumulato contro UNICA sul catalogo TR. Per «ETF neutro» azzeriamo il contributo netto giornaliero dello stesso ETF nei due conti, conservando i pesi osservati. Riportiamo il caso peggiore. Le altre colonne sottraggono i maggiori contributi logaritmici positivi al vantaggio relativo.</p>"""
h+=table('Modello|Totale|ETF neutro|Senza 3 ETF|Senza 1 mese|Senza 3 mesi',[[labels[r.nome],pc(r.totale),pc(r.neutro),pc(r.etf3),pc(r.mese1),pc(r.mese3)] for r in tr('dipendenza').query("ref=='UNICA'").itertuples()])
h+="""<p>Contro UO, X guadagna l’11,41% cumulato. Senza il contributo giornaliero del singolo ETF più influente per questo confronto, il margine scende a −0,71%. Senza febbraio 2026 scende a −11,07%. Sui 90 TR X conserva il vantaggio su UNICA in 70 casi dopo la neutralizzazione singola più sfavorevole. UO in 39 ed E0013 in 46.</p>
<h3>Tre strumenti legati ai produttori di metalli preziosi</h3><p>Il principale contributo di ciascuna finalista su UNICA proviene da un ETF diverso dello stesso settore. La tabella riporta la verifica aggiunta dopo aver osservato i contributi e i link agli emittenti.</p>"""
df=pd.read_csv(T/'emittenti.csv').set_index('codice')
ss=pd.read_csv(T/'sensibilita.csv').query("area=='TR' and j==90 and ref=='UNICA'").set_index('nome')
it=read('insieme').query("gruppo=='catalogo' and ref=='UNICA'").set_index('nome')
rows=[]
for n in names[1:]:
 k=ss.loc[n,'etf'];u=df.loc[k];rows.append([labels[n],f'<a href="{escape(u.fonte)}">{escape(u.nome)}</a>',k,pc(it.loc[n,'cagr'])])
h+=table('Modello|Principale contributo relativo|ISIN|CAGR senza i tre',rows)
h+="""<small>UNICA scende al 33,40%. Si azzerano contemporaneamente gli effetti giornalieri dei tre strumenti in ogni strategia. La verifica non copre tutto il settore e non simula quali ETF il modello avrebbe scelto in loro assenza.</small></section>
<section id="risk"><div class="tag">04 · Distribuzione storica</div><h2>X contiene meglio le perdite assolute</h2><p>10.000 anni sintetici formati ciascuno da due blocchi di sei mesi. Le stesse date sono applicate a tutti i conti. La coda è il rendimento medio dei 500 percorsi peggiori. Il calo al 95° percentile è la soglia superata nel 5% dei casi, salvo parità.</p>"""
for sc,tit in [('base','Base'),('joint','Stress combinato')]:
 abs0=tr('assoluto').query('blocco==6 and scenario==@sc')
 rel=tr('relativo').query("blocco==6 and scenario==@sc and ref=='UNICA'").set_index('nome')
 rows=[[labels[r.nome],pc(r.perdita),pc(r.es05),pc(r.DD95),pc(rel.loc[r.nome,'sotto']) if r.nome in rel.index else '—',pc(rel.loc[r.nome,'pari']) if r.nome in rel.index else '—'] for r in abs0.itertuples()]
 h+='<h3>'+tit+'</h3>'+table('Catalogo TR|In perdita|Coda 5%|Calo P95|Sotto UNICA|Pari a UNICA',rows)
h+="""<p class="hint"><strong>Rischio assoluto e relativo.</strong> Con lo stress X chiude in perdita nel 6,61% dei percorsi ma resta sotto UNICA nel 37,26%. UO perde nel 9,49% e resta sotto UNICA nell’11,41%. Con blocchi di 3, 6 o 12 mesi, X è sotto UNICA nel 37,26–52,71% degli scenari di stress. Le percentuali descrivono questo campione. Non sono probabilità future.</p></section>
<section id="future"><div class="tag">05 · Decisione aperta</div><h2>Tre anni di osservazione avrebbero valore operativo</h2>
<p>Per rilevare un vantaggio di un punto log annuo sul catalogo con correzione per tre confronti, la potenza stimata a 36 mesi è 7,54% per UO, 2,44% per X e 2,08% per E0013. A 60 mesi è 10,84%, 2,72% e 2,22%. L’obiettivo è 80%. Stime indicative con blocchi di sei mesi e approssimazione normale.</p>
<p>Proposta da approvare. Registrare per 36 mesi piani, avvisi anche senza azione, disponibilità e costi effettivamente osservabili. Riesame una sola volta all’inizio del mese 37. Sospendere in caso di dati essenziali assenti o incoerenti. Servono un disegno con potenza adeguata e dati nuovi per una conferma formale. Nessun avvio automatico.</p>
<p class="foot">USA ed EU restano controlli. Nei rispettivi cataloghi su 23 finestre annuali E0013 supera UNICA 17 e 23 volte, X 3 e 3 volte, UO 0 e 4 volte. Prima di operare restano da verificare la disponibilità storica TR, i cessati, i rendimenti totali, gli spread, la valuta e le condizioni di esecuzione.</p>
<a href="https://github.com/AM1975MA/Test/blob/7d22884d6829dfe53faab873fcc4720b7367cd69/research/perseo_20261124/et/et194/PIANO.md">Piano iniziale</a> · <a href="https://github.com/AM1975MA/Test/blob/9e8870cd66fc952976c93b2cc87fffc3b5ccfe46/research/perseo_20261124/et/et194/PROTOCOLLO_TR.md">Protocollo proposto</a> · Simulazioni storiche</section></main>
<script>const d="""+json.dumps([serialize(read('esiti'),'area gruppo mesi scenario nome','cagr DD Sh So peggiore'),serialize(read('finestre'),'area gruppo mesi scenario k nome ref','vince pari perde mediana minimo'),labels,[[names[i],names[j]] for i,j in pairs]],allow_nan=False,separators=(',',':'))+""";
const inputs=Array.from(document.querySelectorAll('select')),pc=x=>(x*100).toFixed(2).replace('.',',')+'%',f=x=>x.toFixed(3).replace('.',',');
function table(h,r){return '<div class="scroll"><table><thead><tr>'+h.map(x=>'<th>'+x+'</th>').join('')+'</tr></thead><tbody>'+r.map(row=>'<tr>'+row.map(x=>'<td>'+x+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function render(){
 const a=inputs.map(o=>o.value),v=a.slice(0,4).join('|'),k=a.join('|'),names=d[2];
 let r=Object.keys(names).map(i=>{let b=d[0][v+'|'+i];return [names[i],pc(b[0]),pc(b[1]),f(b[2]),f(b[3]),pc(b[4])]});
 let s=d[3].map(([i,j])=>{let b=d[1][k+'|'+i+'|'+j];return [names[i]+' / '+names[j],...b.slice(0,3),pc(b[3]),pc(b[4])]});
 document.getElementById('tab').innerHTML=table(['Intero periodo','CAGR','Calo max','Sharpe','Sortino','Mese peggiore'],r)+table(['Confronto','Vinte','Pari','Perse','Mediana relativa','Peggiore'],s)
}inputs.forEach(x=>x.onchange=render);render();</script></body></html>"""
(R/'Perseo_ET194.html').write_text(h)
