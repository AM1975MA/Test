"""Rebuild the local report and the six diagnostic comparisons from released tables."""
import json
from pathlib import Path
import pandas as pd

def read(name,packed=False):
    return pd.read_csv('results/'+name+'.csv'+('.xz' if packed else ''),float_precision='round_trip')

def alerts():
    a=read('avviso_azioni').query("mode=='fascia' and choice>0").rename(columns={'choice':'action'})
    j=['market','date']
    a=a.merge(read('azioni',True),on=j+['action'],validate='1:1')
    p=read('base_coppie',True)
    a=a.merge(p[j+['pos','valid','common','warning','error','delta']],left_on=j+['old_position'],right_on=j+['pos'],validate='1:1')
    assert a[['common','warning','valid']].all().all() and (a.position==a.old_position+1).all()
    a['net']=a.delta*a.weight-a.cost
    return a[j+['old_position','position','weight','cost','delta','net']].sort_values(j)
def pack():
    arms=['Livello','Variazione','Dinamica','Breve','Media','Lunga','Insieme','Settimane','Filtro']
    c=read('confronti').query("ref=='UNICA'").set_index(['market','arm'])
    b=read('metriche').query("period=='main' and scenario=='base' and arm=='UNICA'").set_index('market')
    f=read('errori').query("ref=='Controllo' and sample=='common' and scope=='near' and version=='base'").set_index(['market','target','arm'])
    s=read('sorpassi').query("scope=='near' and version=='base'").set_index(['market','signal'])
    markets={}
    for m in ['USA','EU','TR']:
        x=c.loc[m].loc[arms]
        v=f.loc[m].reduction
        markets[m]=dict(base=float(b.loc[m,'cagr']),rules=json.loads(x.reset_index().to_json(orient='records')),
            brier=[-v.loc['error',k] for k in ['D','DA']],mse=[-v.loc['delta',k] for k in ['D','DA']],
            wins=int(s.loc[(m,'warning'),'overtakes']),n=int(s.loc[(m,'warning'),'n']),other=float(s.loc[(m,'other'),'rate']))
    a=alerts()
    print(a.round(6).to_string(index=False))
    return json.dumps(dict(markets=markets,alerts=json.loads(a.to_json(orient='records'))),allow_nan=False,ensure_ascii=False)

PAGE="""<!doctype html>
<html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Perseo · Stabilità e sorpassi</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f5f5f0;color:#142e36;font:16px/1.53 system-ui,sans-serif}
main,header{max-width:980px;margin:auto;padding:28px 5%}header{padding-bottom:0}
small,.small{font-size:.87rem;color:#48616b}p{margin:.65em 0}
h1,h2{line-height:1.13;letter-spacing:-.03em}h1{font-size:clamp(2rem,4.7vw,3rem);margin:.35em 0}h2{font-size:1.42rem}
.tag{color:#00635e;font-weight:700;letter-spacing:.13em;font-size:.8rem}section{border-top:1px solid #c5d3d0;margin-top:24px;padding-top:8px}
strong{font-weight:730}button,select{font:inherit;font-weight:600;background:white;color:#1b3c44;border:1px solid #9bb9b7;padding:8px 13px;border-radius:6px;cursor:pointer}
button[aria-pressed=true]{color:white;background:#123d45}nav{display:flex;gap:6px;flex-wrap:wrap;margin:8px 0}
table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:.94rem}td,th{text-align:right;border-bottom:1px solid #dae1de;padding:.5rem .3rem;white-space:nowrap}td:first-child,th:first-child{text-align:left}
th{font-size:.82rem;font-weight:600;color:#48616b}.scroll{overflow:auto}tr.hl{background:#e2ece9;font-weight:700}
.pos{color:#00615a}.neg{color:#9e3b24}.banner{padding:10px 16px;border-left:4px solid #08786d;background:#e4efea;margin:20px 0}
.w{display:inline-block;width:clamp(72px,21vw,220px);height:12px;background:linear-gradient(90deg,transparent 49.8%,#91a7a5 49.8%,#91a7a5 50.2%,transparent 50.2%);position:relative}.w i{position:absolute;height:8px;top:2px}
select{max-width:100%;margin:6px 0}summary{cursor:pointer;font-weight:600}footer{margin-top:24px;padding:12px 0;font-size:.83rem;color:#48616b}
@media print{body{background:white}main,header{padding:8px 0}section{break-inside:avoid}button[aria-pressed=false]{display:none}}
</style>
<header><div class="tag">PERSEO &nbsp; / &nbsp; HF10 &nbsp; / &nbsp; 13 DIC 2026</div>
<h1>Quando la crescita perde regolarità</h1>
<p>Se due ETF sono quasi alla pari, conviene scegliere quello che migliora?</p>
<div class="banner"><strong>Verdetto &nbsp;·&nbsp; UNICA resta invariata.</strong> Variazione e Dinamica peggiorano la previsione dei sorpassi nei tre panieri. Nessuna delle due passa alla verifica prospettica V01.</div>
</header><main>
<div class="tag">CONFRONTO SUI TRE PANIERI</div>
<div class="scroll"><table><thead><tr><th>Δ CAGR</th><th>USA</th><th>Europa</th><th>Trade Republic</th></tr></thead><tbody id="total"></tbody></table></div>
<p class="small">Punti percentuali annui rispetto a UNICA, costi base inclusi. Periodo dal 3 gennaio 2022 al 2 novembre 2026.</p>
<section><h2>Esplora un paniere</h2>
<nav aria-label="Paniere"><button data-m="USA">USA</button><button data-m="EU">Europa</button><button data-m="TR">Trade Republic</button></nav>
<div id="detail" aria-live="polite"></div></section>
<section><h2>Quanto cambia il conto?</h2>
<label>Scenario &nbsp;<select id="scenario"><option value="delta">Costi base</option><option value="delta_cost">Costi raddoppiati per lato</option><option value="delta_lag">Una seduta di ritardo</option><option value="delta_joint">Costi, ritardo e stop più onerosi</option><option value="delta_2023">Dal 2023</option><option value="D2">Prezzi rettificati D2</option><option value="min_without">Omissione singola più sfavorevole</option></select></label>
<div class="scroll"><table><thead><tr><th>Regola</th><th>Cambi base</th><th>Δ CAGR</th><th>pp</th></tr></thead><tbody id="rules"></tbody></table></div>
<p id="note"></p>
<details><summary>Come leggere le regole</summary><p>Livello misura quanto sono regolari i rialzi in tratti di 5 sedute su 20, 40 e 60 sedute. Variazione aggiunge il cambiamento rispetto a 20 sedute prima. Dinamica aggiunge anche la variazione di quel cambiamento. Breve, Media e Lunga isolano Dinamica su ciascun orizzonte.</p>
<p>Insieme considera bassa volatilità e regolarità della traiettoria. Settimane usa il solo livello a 60 sedute. Filtro lo applica solo se a 60 sedute il titolare peggiora e lo sfidante migliora. Le varianti rispettano le fasce di punteggio e lasciano invariati i pesi.</p></details></section>
<section><h2>L’avviso arriva fino alla scelta?</h2>
<p>In questa verifica esplorativa il secondo ETF migliora e il primo peggiora in media sui tre orizzonti. Si considerano i vicini di classifica nella stessa fascia, con un budget massimo di preferenza di 25 punti base per il peso della posizione.</p>
<div id="alert"></div><div class="scroll"><table><thead><tr><th>Piano</th><th>Rango</th><th>Peso</th><th>Effetto</th></tr></thead><tbody id="cases"></tbody></table></div>
<p class="small">Effetto sul singolo periodo a parità di stato iniziale dopo il costo stimato di transizione. Il conto autonomo può seguire un percorso diverso. I casi sono troppo pochi per trarne una regola.</p>
</section>
<footer>Ricerca retrospettiva su storico già esaminato. Previsioni trimestrali con soli esiti maturi. I mercati possono sovrapporsi. Gli intervalli simultanei al 95% non mostrano un vantaggio economico robusto. Nessun ordine reale. <a href="https://github.com/AM1975MA/Test/tree/DATA_SHA/research/perseo_20261124/hf10_dinamica">Codice e risultati congelati</a></footer>
</main><script>
const data=PAYLOAD,root=data.markets, el=id=>document.getElementById(id);
let market='USA';
const fmt=(x,n=2)=>x.toLocaleString('it-IT',{minimumFractionDigits:n,maximumFractionDigits:n});
const val=x=>'<span class="'+(x<0?'neg':'pos')+'">'+(x>0?'+':'')+fmt(x*100)+'</span>';
const row=(cols,hl=false)=>'<tr class="'+(hl?'hl':'')+'">'+cols.map(t=>'<td>'+t+'</td>').join('')+'</tr>';
el('total').innerHTML=[0,1,2].map(i=>row([root.USA.rules[i].arm,...Object.values(root).map(d=>val(d.rules[i].delta))],i===2)).join('');
function render(){
 document.querySelectorAll('button').forEach(b=>b.setAttribute('aria-pressed',String(market===b.dataset.m)));
 const x=root[market],k=el('scenario').value;
 const bar=v=>'<span class="w"><i style="left:'+(50+Math.min(0,v*400))+'%;width:'+Math.abs(v*400)+'%;background:'+(v<0?'#ab4b34':'#087b70')+'"></i></span>';
 el('detail').innerHTML='<p><strong>CAGR simulato di UNICA '+fmt(100*x.base)+'%</strong> su 58 mesi. Sui 51 mesi comuni con esito disponibile ci sono 255 coppie vicine.</p><table><thead><tr><th>Errore relativo</th><th>Sorpasso</th><th>Rendimento</th></tr></thead><tbody>'+[0,1].map(i=>row([i?'Con accelerazione':'Con variazione',fmt(100*x.brier[i])+'%',fmt(100*x.mse[i])+'%'])).join('')+'</tbody></table><p class="small">Aumenti dell’errore rispetto al controllo che conosce già classifica, rendimenti passati, volatilità, percorso e livelli. In entrambe le colonne un aumento indica una previsione peggiore.</p>';
 el('rules').innerHTML=x.rules.map(y=>row([y.arm,y.changes,bar(y[k]),val(y[k])],['Dinamica','Variazione'].includes(y.arm))).join('');
 el('note').textContent=({USA:'Senza la decisione del 2 ottobre 2026, Variazione passa da +3,30 a −0,33 punti. Anche Lunga perde il vantaggio cumulato se si escludono i tre mesi più favorevoli.',EU:'Variazione e Dinamica cambiano 16 piani ciascuna. Entrambe perdono anche contro F7.',TR:'Variazione e Dinamica cambiano 6 piani ciascuna. Il vantaggio di Settimane si inverte dal 2023.'})[market];
 const a=data.alerts.filter(z=>z.market===market);
 el('alert').innerHTML='<p>Il secondo vince <strong>'+x.wins+' volte su '+x.n+'</strong> ('+fmt(x.wins/x.n*100,1)+'%) con avviso, contro il '+fmt(x.other*100,1)+'% negli altri duelli vicini. Scelte possibili dopo i filtri di UNICA &nbsp;<strong>'+a.length+'</strong>.</p>';
 el('cases').innerHTML=a.map(v=>row([v.date.split('-').reverse().join('/'),v.old_position+' → '+v.position,fmt(v.weight*100,1)+'%',val(v.net)+' pp'])).join('');
}
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{market=b.dataset.m;render()});
el('scenario').onchange=render;render();
</script></html>"""
if __name__=='__main__':
    commit='947fe929f71a125c0a92df44665a92b653d7d9d6'
    Path('Perseo_HF10.html').write_text(PAGE.replace('DATA_SHA',commit).replace('PAYLOAD',pack()))
