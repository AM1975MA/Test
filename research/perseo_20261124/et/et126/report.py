from pathlib import Path
import pandas as pd, json,html
P=Path('et126')
F=P/'out'; M=['USA','EU','TR']
d=pd.read_csv(F/'table.csv');b=pd.read_csv(F/'bands.csv.gz')
groups=[
('Disponibilità','Disponibilità|Ultima chiusura','ET87 copre più linee con esito. Verificare separatamente la presenza dell’ultima chiusura. I filtri non provano che un ordine fosse eseguibile.'),
('Famiglie','Famiglie 2+','Confronto con la mediana delle linee idonee della famiglia. Negli USA le famiglie multiple hanno solo due linee e le distanze coincidono. In EU e TR i primi sono diversi. Non è misurato lo scarto dal sottostante.'),
('Ampiezza','Ampiezza catalogo|Ampiezza titolari','ET90 stima la probabilità di un movimento estremo usando la volatilità. ET99 la corregge per il ruolo di titolare. Conservare le due risposte per le rispettive popolazioni.'),
('Direzione','Segno a pari rischio|Segno catalogo|Segno P01|Segno titolari|Rialzi titolari|Ribassi titolari','A rischio simile ET122 ordina meglio in USA e in Europa. Nessun vantaggio direzionale comune dimostrato rispetto a 0,5. I 25 mesi comuni sono un sottoinsieme dei 43, 32 e 55 mesi locali. Le probabilità di rialzo sui titolari includono anche la probabilità di estremo.'),
('Magnitudine','Importo rialzi|Importo ribassi|Importo centro|Scarto titolari|Guadagno atteso|Perdita attesa|Magnitudine Rialzo|Magnitudine Ribasso|Magnitudine Centro|Scarto primi dieci','Per le code del catalogo conviene studiare la scala di volatilità in USA e TR. La media semplice è prima in EU. Sui titolari le code condividono solo 7 mesi con rialzi e uno con ribassi. Nessuna scelta affidabile in questi due sottoinsiemi. Lo scarto dei primi dieci usa la media del paniere, le altre prove la mediana.'),
('Incertezza','Intervallo catalogo|Copertura catalogo|Fascia 80%|Copertura fascia|Intervallo HF03B','Le fasce del catalogo adattate alla volatilità migliorano la precisione in tutti i mercati. Fascia 80% riguarda i soli titolari. HF03B è un altro campione di 45 mesi. Toto precede la combinazione per rango, ma in EU la combinazione ha evidenza più stabile contro la volatilità multiscala.'),
('Graduatoria','Graduatoria rialzi|AUC catalogo','ET90 e volatilità condividono il primo posto sui rappresentanti P01. Confrontare la graduatoria completa e il taglio ai primi dieci separatamente. La Lasso assegna lo stesso punteggio a tutti.'),
('Rosa e scelta','Rosa rialzi|Rosa ribassi|Rosa richiamo|Rosa ET124|Ribassi ET124|Scelta finale','Con undici criteri restano 26 mesi interamente osservabili. Nella verifica ET124 a tre criteri ne restano 49 e vince ET90. Una rosa con pochi ribassi può anche perdere molti rialzi. Lasso usa ORIG per le parità. Nella scelta finale la prima lettera indica la rosa, la seconda il selettore. O = ORIG, P = probabilità ET90, V = volatilità, S = segno.'),
('Sostituzione','Sostituzione estesa|Sostituzione base|Tutti gli scambi','Tra le 154 proposte ET118, 146 hanno un esito. Nei 35 mesi comuni ET99 è primo per rango medio fra sette, ma in USA arriva quinto. Zero significa prevedere lo stesso rendimento per i due ETF. Il confronto su tutte le alternative ET79 è distinto.'),
('Costi','Costi apertura|Costi rinnovo','ET96 stima il costo aggiuntivo della modifica. All’apertura è il più preciso in tutti i panieri e il distacco è stabile in USA ed EU. Fino al rinnovo F7 è stabile solo in EU. Costi di simulazione, 15 pb per lato e 1 per ordine.'),
('Dipendenza','Dipendenza','Covarianza prevista contro quella osservata sui due titolari. 63 sedute è un riferimento comune. Negli USA 126 sedute precede 63. Il periodo futuro va dalla chiusura del piano a quella del rinnovo mensile.'),
('Dimensionamento','Dimensionamento rischio|Concentrazione|Allocazione ET40','La minima varianza storica a 63 giorni riduce la volatilità osservata della coppia a capitale investito costante. Nessun budget imposto. ET40 premia l’allocazione che riduce le conseguenze degli errori sul secondo ETF. H è storico, KX combina normalizzazione, Huber, coefficienti locali e contesto, S include altre coppie più correlate.'),
('Uscita','uscita','Il Freno di ET09, sigla F9, è primo in USA e TR. In Europa prevale mantenere. Senza i tre eventi migliori il vantaggio di F9 diventa negativo ovunque. Orizzonte di cinque sedute sui trigger di UNICA. Dal 2024 prevale mantenere per rango medio.'),
('Rientro','rientro','SHOCK_DEPTH ha il rango medio migliore e conserva un saldo positivo senza i tre casi migliori. LOCK1 prevale in EU, TR e per rango medio dal 2024. Cassa uguale dopo la vendita. Termine al primo tra rinnovo e 21 sedute. Eventi su ET09, separati dal controllo D2.'),
('Esecuzione','Esecuzione','Il motore replica il bersaglio dopo i vincoli sui 306 trasferimenti appaiati. Spostare l’ordine di una seduta manca la prima apertura per costruzione. Confronto tecnico. Nessuna misura di spread, liquidità o slippage reale.')]
tasks=[x for _,ks,_ in groups for x in ks.split('|')]
assert len(set(tasks))==len(tasks)==d.task.nunique() and set(tasks)==set(d.task)
def stable(task):
    v=d[(d.task==task)&(d['sample']=='comune')]
    if task.startswith('Costi'):
        c=pd.read_csv(P/'costi/intervals.csv')
        ans=[]
        for m in M:
            z=c[(c.layer==task)&(c.market==m)&(c.model_a=='ET96')]
            if len(z)==6 and (z.hi<0).all():ans.append(m)
        return ans
    if task in ['Disponibilità','Ultima chiusura','Concentrazione']:return []
    ans=[]
    for m in M:
        w=v.loc[v['rank_'+m]==1,'model']
        if len(w)!=1:continue
        k=w.iat[0];z=b[(b.market==m)&(b.task==task)&((b['first']==k)|(b.second==k))]
        if len(z)==3*(len(v)-1) and len(z) and ((z.lo>0)|(z.hi<0)).all():ans.append(m)
    return ans
def first(g,m):
    r=g['rank_'+m] if m!='avg' else g.avg
    return ' / '.join(g.loc[r==r.min(),'model'])
note={'uscita':'Uscita','rientro':'Rientro','Famiglie 2+':'Famiglie con più linee','Ampiezza catalogo':'Probabilità di un estremo · catalogo','Segno a pari rischio':'Segno tra estremi a rischio simile','Importo rialzi':'Entità dei forti rialzi · catalogo','Intervallo catalogo':'Fascia 80% · catalogo','Graduatoria rialzi':'Graduatoria dei forti rialzi · P01','Rosa rialzi':'Primi 10 · undici criteri','Rosa ET124':'Primi 10 · tre criteri','Scelta finale':'Saldo tra forti rialzi e ribassi nei due posti','Dipendenza':'Previsione della covarianza','Dimensionamento rischio':'Volatilità futura della coppia'}
stable_map={k:stable(k) for k in tasks}
d['stable']=d.apply(lambda r:' '.join(m for m in stable_map[r.task] if r['rank_'+m]==1) if r['sample']=='comune' else '',axis=1)
d['layer']=d.task.map({x:l for l,ks,_ in groups for x in ks.split('|')})
d.sort_values(['layer','task','sample','position']).rename(columns={'task':'Prova','model':'Componente','unit':'Unità','sample':'Campione','avg':'Rango medio','better':'Obiettivo','position':'Posizione','stable':'Primo stabile nei panieri','layer':'Layer'}).to_csv(P/'Perseo_ET126_classifiche.csv',index=False,sep=';',decimal=',',encoding='utf-8-sig',float_format='%.10g')
def fmt(x):
    return f'{x:,.4f}'.rstrip('0').rstrip('.').replace(',',' ').replace('.',',')
def block(task,sub):
    g=d[(d.task==task)&(d['sample']==sub)];v=g.iloc[0];n=[int(v['n_'+m]) for m in M]
    count=' / '.join(map(str,n))+' eventi' if task in ('uscita','rientro') else str(n[0])+' mesi' if len(set(n))==1 else ' / '.join(map(str,n))+' mesi'
    direction=dict(min='minore è meglio',max='maggiore è meglio',target='più vicino a 80 è meglio')[v.better]
    msg=' · '.join([v.unit,direction,count])
    if sub=='comune':
        if stable_map[task]:msg+=' · Primo stabile in '+' e '.join(stable_map[task])
        elif task in ('uscita','rientro','Esecuzione','Intervallo HF03B') or min(n)<24:msg+=' · Solo descrittivo'
        else:msg+=' · Nessun primo stabile dimostrato'
    s=f'<div class="tbl" data-s="{sub}"><p class="meta">{msg}</p><div class="scroll"><table><thead><tr><th>Componente</th><th>USA</th><th>EU</th><th>TR</th><th>Rango medio</th></tr></thead><tbody>'
    for _,r in g.iterrows():
        s+='<tr><th>'+html.escape(r.model)+'</th>'
        for m in M:
            cl='best' if r['rank_'+m]==g['rank_'+m].min() else ''
            s+=f'<td class="{cl}">{fmt(r[m])} <small>#{fmt(r["rank_"+m])}</small></td>'
        s+=f'<td>{fmt(round(r.avg,2))}</td></tr>'
    return s+'</tbody></table></div></div>'
page="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo · Classifica dei componenti</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f3f5f4;color:#142e38;font:16px/1.48 system-ui,sans-serif}
main,header>div,nav>div{max-width:1080px;padding:20px;margin:auto}header{background:#102e3a;color:white}header>div{padding-block:36px}header b{letter-spacing:.13em;color:#9cdccf;font-size:.8rem}h1{font:normal clamp(30px,5vw,49px)/1.08 Georgia;margin:14px 0}header p{max-width:820px;color:#daecef}h2{font-size:21px}p{margin:9px 0}
nav{background:#fff;border-bottom:1px solid #ccd7d7;position:sticky;top:0;z-index:3}nav>div{padding-block:10px;display:flex;gap:10px;flex-wrap:wrap}
select,button{padding:9px;border-radius:6px;border:1px solid #aebfc2;font:inherit;background:white;color:#193743;max-width:100%}button{background:#12665e;color:white}
details{border:1px solid #d5dfdf;background:white;margin:10px 0;border-radius:9px;overflow:hidden}summary{cursor:pointer;padding:16px;list-style:none}summary::-webkit-details-marker{display:none}summary:before{content:'+';float:right;font-size:23px;color:#10766c}details[open]>summary:before{content:'−'}summary strong{font-size:18px}summary span{color:#17665c;font-weight:600;display:block;margin-left:31px;font-size:.95rem}summary i{font:13px monospace;color:#71838a;margin-right:13px}
article{padding:0 16px 16px}article>p{max-width:910px}section{border-top:1px solid #d5dfdf;margin-top:18px;padding-top:12px}h3{font-size:16px;margin:0}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:14px}th,td{text-align:right;padding:8px;white-space:nowrap}th:first-child{text-align:left;white-space:normal;min-width:100px}thead th{background:#e8eef0;font-weight:600}tbody tr{border-bottom:1px solid #e8eded}td.best{color:#096059;background:#e4f5ef;font-weight:bold}td small{color:#637b84;margin-left:5px;font-weight:normal}.scroll{overflow:auto}.meta,footer{font-size:14px;color:#46616a}a{color:#08685f}article h3+p{color:#476570}.tbl:not([data-s=comune]){display:none}footer{margin:24px 0}aside{background:#e4eeea;padding:12px 18px;border-left:4px solid #247a70} @media(max-width:600px){main,header>div,nav>div{padding:12px}select,button{font-size:14px}nav{position:static}summary{padding:12px}article{padding:0 10px 10px}th,td{font-size:12px;padding:5px}td small{display:block}table{min-width:370px}}@media print{nav,button{display:none}body{background:white}details{break-inside:auto}section{break-inside:avoid}header{color:#123;background:white}header p,header b{color:#345}}
</style>
<header><div><b>PERSEO &nbsp; / &nbsp; ET126 &nbsp; · &nbsp; 17 DIC 2026</b><h1>Quale componente risponde meglio?</h1><p>15 layer, 46 confronti e 223 voci nella classifica principale. Ogni paniere pesa un terzo. Un componente può dare una risposta utile anche se la strategia che lo conteneva è stata scartata.</p></div></header>
<nav><div><select id="layer" aria-label="Layer"><option value="">Tutti i layer</option>"""+''.join(f'<option>{l}</option>' for l,_,_ in groups)+"""</select><select id="period" aria-label="Campione"><option value="comune">Campione principale</option><option value="dal2024">Dal 2024 · mesi comuni</option><option value="locale">Tutti i mesi disponibili per paniere</option></select><button id="expand">Apri tutti</button></div></nav>
<main><aside><b>Due risultati stabili su tutti i panieri</b><p>ET90 migliora la stima della probabilità di un movimento estremo. Per prevedere una fascia di rendimento, i quantili adattati alla volatilità battono quelli fissi. Sulla direzione del movimento l’evidenza è più debole.</p></aside>
<h2>Classifica per domanda</h2><p class="meta">Apri un livello per vedere tutti i candidati. Il verde indica il primo valore locale, inclusi i pareggi. Il rango medio più basso è preferibile. Su telefono scorri le tabelle lateralmente. Le sintesi dei livelli si riferiscono al campione principale anche cambiando il filtro.</p>"""
for i,(l,ks,desc) in enumerate(groups,1):
    part=ks.split('|');s=d[(d.task==part[0])&(d['sample']=='comune')]
    winner=first(s,'avg')
    if i==3:winner='ET90 sul catalogo · ET99 sui titolari'
    if i==4:winner='ET122 a rischio simile · vantaggio incerto'
    if i==5:winner='Scala di volatilità nelle code · media al centro'
    if i==12:winner='Minima varianza a 63 sedute per ridurre il rischio'
    if i==13:winner='F9 · vantaggio fragile'
    if i==2:winner='Parità tra i tre criteri'
    if i==8:winner='Volatilità tra 11 criteri · ET90 tra 3 criteri'
    if i==9:winner='ET99 tra sette candidati · esito instabile'
    if i==14:winner='SHOCK_DEPTH · LOCK1 dal 2024'
    page+=f'<details data-layer="{l}"><summary><i>{i:02}</i><strong>{l}</strong><span>{winner}</span></summary><article><p>{desc}</p>'
    for task in part:
        page+='<section><h3>'+note.get(task,task)+'</h3>'+''.join(block(task,z) for z in d[d.task==task]['sample'].unique())+'<p class="missing" hidden>Confronto disponibile solo nel campione principale.</p></section>'
    page+='</article></details>'
page+="""
<footer><h2>Come leggere i risultati</h2>
<p>Gennaio 2022 – ottobre 2026. USA in USD, EU e Trade Republic in EUR. Un estremo è uno scarto di almeno cinque punti percentuali dalla mediana dei rappresentanti del paniere. Ogni mese pesa una volta. Si confrontano i mesi osservabili per tutti i candidati e i mercati della singola prova. Uscite e rientri usano eventi comuni tra regole nello stesso mercato, in ordine USA / EU / TR.</p>
<p>Per i confronti mensili, “primo stabile” richiede vantaggio su tutti i concorrenti nel paniere con bande simultanee al 95% per prova e blocchi di 3, 6 e 12 osservazioni. I campioni sotto 24 mesi restano descrittivi. Nessuna correzione globale per tutte le ricerche storiche. Dal 2024 si riusano mesi del campione precedente. Non è una validazione indipendente.</p>
<p>Brier ed errore quadratico medio (MSE) misurano errori di probabilità e di importo. MAE è l’errore assoluto medio. IS penalizza fasce troppo ampie ed esiti esterni. AUC misura l’ordinamento, con 0,5 come riferimento neutro. HHI è la somma dei quadrati dei pesi. Un punto base (pb) è un centesimo di punto percentuale (pp).</p>
<p>ET122 confronta linee di famiglie distinte, rapporto fra volatilità fino a 1,05 e probabilità di estremo distanti fino a un punto percentuale. ET93 V usa volatilità, M aggiunge il movimento e P include la traiettoria. La frequenza di ruolo usa il passato dei titolari o delle alternative. ET99 corregge le probabilità di ET90 per il ruolo. La componente ET90 detta ampiezza interna misura la frequenza dei segni dei rendimenti relativi.</p>
<p>Risultati simulati su storico già esaminato. Le serie non certificano la disponibilità al tempo di ogni linea o il rendimento totale. Il riesame include i componenti storici con risultati confrontabili, compresi quelli delle strategie accantonate. Il conto completo con i componenti primi in classifica non è stato simulato. UNICA resta il riferimento.</p>
<a href="https://github.com/AM1975MA/Test/tree/de9eb748d5793731cea0ce7ceac0246c5690d2d6/research/perseo_20261124/et/et126">Codice e verifiche su GitHub</a></footer></main>
<script>
const layer=document.getElementById('layer'), period=document.getElementById('period'), btn=document.getElementById('expand'), items=[...document.querySelectorAll('details')];
function sync(){let all=items.filter(x=>!x.hidden).every(x=>x.open);btn.textContent=all?'Chiudi tutti':'Apri tutti'}
function show(){for(let it of items){it.hidden=!!layer.value&&it.dataset.layer!==layer.value;if(layer.value&&!it.hidden)it.open=true}
for(let s of document.querySelectorAll('section')){let hit=false;for(let t of s.querySelectorAll('.tbl')){let ok=t.dataset.s===period.value;t.style.display=ok?'block':'none';if(ok)hit=true}s.querySelector('.missing').hidden=hit}sync()}
layer.onchange=show;period.onchange=show;btn.onclick=()=>{let open=btn.textContent==='Apri tutti';items.forEach(it=>{if(!it.hidden)it.open=open});sync()};items.forEach(it=>it.ontoggle=sync);show()
</script></html>"""
(P/'Perseo_ET126.html').write_text(page)
