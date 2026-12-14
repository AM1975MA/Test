from base import *
from html import escape
def read(n):
    return pd.read_csv(O/(n+'.csv'),dtype={'h':str})
a=read('accuratezza')
p=read('placebo')
t=read('transizioni')
o=read('ottanti')
dur=read('permanenza')
e=read('eventi')
f=read('filtri')
b=read('intervalli')
y=read('annuale')
s=read('semi')
mr={'USA':'USA','EU':'Europa','TR':'Trade Republic'}
models={'Q':'Controllo Q','D2v':'2D · velocità e residui','D3':'3D · con accelerazione','D4':'4D · con jerk','Rob2':'2D · Kalman robusto','Kal2':'2D · Kalman standard','Ampiezza':'2D · ampiezza residua','VR':'2D · soli livelli','Livelli3':'3D · senza rotazione','Scala13':'3D · scala singola','Zero3':'3D · senza fascia','Limitato':'3D · residui limitati'}
def fmt(x,d=1,sign=False):
    if pd.isna(x):return '—'
    return ('{0:{1}.{2}f}'.format(x,'+' if sign else '',d)).replace('.',',').replace('-','−')
def pct(x):return fmt(x*100)+'%'
def diff(x):
    return '<span class="'+('good' if x>0 else 'bad' if x<0 else '')+'">'+fmt(x,5,True)+'</span>'
def tab(headers,rows,cls=''):
    return '<div class="scroll"><table class="'+cls+'"><thead><tr>'+''.join('<th>'+v+'</th>' for v in headers)+'</tr></thead><tbody>'+''.join('<tr>'+''.join('<td>'+str(c)+'</td>' for c in r)+'</tr>' for r in rows)+'</tbody></table></div>'
def det(title,content,opened=False):
    return '<details'+(' open' if opened else '')+'><summary>'+title+'</summary>'+content+'</details>'
def lookup(d,**kw):
    for k,v in kw.items():d=d[d[k]==v]
    assert len(d)==1, kw
    return d.iloc[0]
def prob(m,k,h='M',scope='ORIG',sample='Comuni'):
    return lookup(a,market=m,model=k,h=h,scope=scope,sample=sample)
def title(t,txt):
    return '<div class="eyebrow">'+t+'</div><h2>'+txt+'</h2>'
def note(t):return '<p class="note">'+t+'</p>'
def summary():
    z=tab(['Previsione mensile','USA','Europa','TR'],[[label]+[pct(prob(m,k)[field]) for m in M] for k,field,label in [('Q','up','Sempre rialzo'),('Q','accuracy','Controllo Q'),('D2v','accuracy','2D · fase'),('D3','accuracy','3D · ottanti'),('D4','accuracy','4D · jerk'),('Rob2','accuracy','2D · filtro robusto')]])
    return z+note('Quota di segni corretti tra i dieci ORIG. Per ogni paniere, 430 osservazioni in 43 mesi comuni. Una probabilità oltre il 50% indica rialzo. I pareggi rientrano tra i mancati rialzi. TR indica Trade Republic.')
def chart():
    out='<div class="chart"><div class="legend"><span>● Dati reali</span><span>◆ Rendimenti casuali</span></div>'
    for m in M:
        u=lookup(p,market=m,prev=1,oct=3)
        out+='<div class="bars"><b>'+mr[m]+'</b><div><div class="track"><i style="width:'+str(u.reale*100)+'%"></i></div><div class="track"><i class="sim" style="width:'+str(u.casuale*100)+'%"></i></div></div><div class="nums">'+pct(u.reale)+'<br>'+pct(u.casuale)+'</div></div>'
    return out+'</div>'
def price():
    s=''
    for ref,ev,label,target in [(1,3,'Rialzo in corso','Perdita'),(5,7,'Ribasso in corso','Rialzo')]:
        rows=[]
        for m in M:
            def ret(v):return lookup(e,market=m,h='5',kind='Passaggio',event=ev,case=v)
            d=ret(True);r=ret(False)
            conf=lookup(ei,market=m,h='5',kind='Passaggio',event=ev,metric='inv')
            rows.append([mr[m],str(d.obs),pct(d.inv),pct(r.inv),fmt(100*conf.delta,1,True),fmt(100*conf.l95)+' … '+fmt(100*conf.u95)])
        s+='<h3>'+label+' · '+target.lower()+' nelle cinque sedute seguenti</h3>'+tab(['Paniere','Casi',f'{ref} → {ev}',f'{ref} → {ref}','Δ pp','Intervallo 95% in pp'],rows)
    return s
ei=read('eventi_intervalli')
def res(h,scope='ORIG',sample='Comuni',keys=None):
    rows=[]
    for k in keys or list(models)[1:]:
        rows.append([models[k]]+[diff(prob(m,k,h,scope,sample)['diff']) for m in M])
    return tab(['Riduzione del Brier','USA','Europa','TR'],rows)
def by_market(m):
    chunk='<h3>Probabilità di rialzo per ottante</h3>'
    signs=['+++','++−','+−+','+−−','−−−','−−+','−+−','−++']
    rows=[]
    for i,sgn in enumerate(signs,1):
        sel=[lookup(o,market=m,oct=i,h=h) for h in HS[:3]]
        rows.append([str(i)+'　'+sgn,int(sel[0].n),fmt(lookup(dur,market=m,oct=i)['mean'])]+[pct(v.up) for v in sel]+[fmt(sel[2].ret*100,2,True)+'%'])
    chunk+=tab(['N°　V R A','Giorni ETF','Durata','5 gg','10 gg','21 gg','Rend. 21 gg'],rows)
    chunk+=note('Durata media in sedute consecutive nella rosa, troncata agli estremi. Ultima colonna riferita alla media dei rendimenti semplici. I denominatori dei rendimenti escludono gli esiti mancanti.')
    mtx=t[(t.market==m)&(t.lag==1)].pivot(index='origin',columns='dest',values='prob')
    rows=[]
    for i in range(1,9):
        rows.append([f'<b>{i}</b>']+[f'<span class="tile" style="background:rgba(7,119,119,{min(.47,x*.6):.3f})">{fmt(100*x)}</span>' for x in mtx.loc[i,[*range(1,9),0]]])
    chunk+='<h3>Probabilità di transizione a una seduta, in %</h3>'+tab(['Da / a']+list('12345678')+['N.'],rows,'matrix')
    chunk+=note('Leggere per riga. N. raccoglie fascia neutra o dati insufficienti. Il denominatore include questi casi per evitare che la persistenza appaia più alta.')
    year=[]
    for yr in range(2022,2027):
        def row(key):return lookup(y,market=m,scope='ORIG',h='M',year=yr,model=key)
        year.append([yr,int(row('Q').months),pct(row('Q').accuracy)]+[diff(row(k)['diff']) for k in ['D2v','D3','D4']])
    chunk+='<h3>Da piano a piano · anno di ingresso</h3>'+tab(['Anno','Mesi','Segno Q','Δ 2D','Δ 3D','Δ 4D'],year)
    chunk+=note('Tutte le origini mensili valide di questo mercato, 2026 parziale. Le tre differenze misurano il Brier risparmiato rispetto al controllo.')
    return chunk
def full_bands():
    rows=[]
    for h in ['M','21','10','5']:
        for k in ['D2v','D3','D4']:
            for m in M:
                z=lookup(b,market=m,h=h,model=k,scope='ORIG',block=6)
                rows.append(['Piano' if h=='M' else h+' gg',k.replace('D2v','2D').replace('D3','3D').replace('D4','4D'),mr[m],diff(z.delta),fmt(z.l95,5),fmt(z.u95,5)])
    return tab(['Orizzonte','Variante','Paniere','Δ Brier','Limite inf.','Limite sup.'],rows)
def filtri():
    rows=[]
    for m in M:
        for k,n in [('N','Senza filtro'),('K','Kalman'),('H','Robusto')]:
            z=lookup(f,market=m,filter=k,sample='Totale')
            rows.append([mr[m],n,pct(z.active),pct(z.change),pct(z.active_change)])
    return tab(['Mercato','Filtro','Stato attivo','Cambi totali','Cambi fra attivi'],rows)
html="""<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Perseo ET18 · Fase e direzione degli ETF</title><style>
*{box-sizing:border-box}body{background:#f2f5f4;color:#142e40;margin:0;font:16px/1.53 system-ui,-apple-system,sans-serif}main{max-width:950px;margin:auto;background:white;padding:clamp(16px,5vw,62px)}header{border-top:5px solid #097469;padding-top:18px}h1,h2,h3{line-height:1.15;letter-spacing:-.03em}h1{font-size:clamp(32px,5.1vw,53px);margin:22px 0 15px}h2{font-size:clamp(25px,3vw,32px);margin:9px 0 20px}h3{font-size:18px;margin:26px 0 12px}.eyebrow,header small{font-size:12px;letter-spacing:.11em;font-weight:770;color:#07695e;text-transform:uppercase}header p{font-size:19px;color:#294758}.verdict{padding:14px 18px;background:#e6f4f1;border-left:4px solid #14756b;margin:18px 0}section{border-top:1px solid #cad7d9;padding-top:26px;margin-top:32px}.note,footer{font-size:14px;color:#476170}.scroll{overflow-x:auto;margin:12px 0;-webkit-overflow-scrolling:touch}table{border-collapse:collapse;min-width:100%;font-size:14px;font-variant-numeric:tabular-nums}th,td{text-align:right;padding:9px;border-bottom:1px solid #dfe7ea;white-space:nowrap}td:first-child,th:first-child{text-align:left;white-space:normal;min-width:78px}th{background:#e8eef0;font-size:13px}tr:hover{background:#f6faf9}details{border:1px solid #dae5e7;padding:0 13px;border-radius:6px;margin:10px 0}summary{cursor:pointer;padding:13px 0;font-weight:650;color:#174e59}summary::marker{color:#14756b}.good{color:#076956;font-weight:600}.bad{color:#953d29}.chart{background:#f2f6f7;padding:18px;border-radius:6px;font-size:14px}.legend{display:flex;gap:16px;flex-wrap:wrap;font-weight:670;color:#006c68}.legend span+span{color:#77581c}.bars{margin-top:16px;display:grid;grid-template-columns:125px 1fr 56px;gap:12px;align-items:center}.track{background:#dee8e9;height:12px;margin:9px 0}.track i{display:block;height:100%;background:#057670}.track .sim{background:#b88a35}.nums{text-align:right;font-variant-numeric:tabular-nums}.matrix td,.matrix th{padding:3px 1px;text-align:center;min-width:38px}.tile{display:block;padding:6px 3px}footer{margin-top:34px;padding-top:14px;border-top:2px solid #174e59}a{color:#07675f}p{margin:12px 0} @media(max-width:550px){table{font-size:12px}th,td{padding:7px 5px}th{font-size:11px}.bars{grid-template-columns:70px 1fr 45px;gap:7px}.chart{padding:12px;font-size:13px}header p{font-size:17px}details{padding:0 8px}main{padding:18px 14px}}@media print{body,main{background:white;padding:0}details>summary{display:none}details:not([open]){display:none}tr,.chart,h2,h3{break-inside:avoid}h2,h3{break-after:avoid}.scroll{overflow:visible}table{font-size:11px}}
</style><main><header><small>Perseo　/　ET18　·　14 dicembre 2026</small><h1>La rotazione anticipa la frenata dell’indicatore. E il prezzo?</h1><p>Quando i residui si oppongono al rialzo, la pendenza stimata tende a frenare. Un esperimento con prezzi casuali riproduce quasi lo stesso effetto. La previsione di perdita resta incerta.</p></header>
<div class="verdict"><b>Decisione di ricerca</b>　Conservare UNICA. I tre modelli principali migliorano 3 confronti su 36. Nessuno supera la soglia statistica. La versione con jerk peggiora tutti e 12 i suoi confronti sul campione comune.</div>"""
html+=title('01　/　Il segno del prossimo mese','Quanto spesso viene prevista la direzione giusta?')+summary()
html+='<p>Il 2D passa dal 50,2% al 54,4% negli USA, dove prevedere sempre un rialzo avrebbe già dato il 54,2%. Il vantaggio rispetto a questa regola è una sola previsione corretta su 430. In Europa e su Trade Republic il 2D perde precisione rispetto al controllo.</p>'
html+='<section>'+title('02　/　La prova decisiva','Che cosa succede se togliamo il futuro reale?')+'''<p>Nell’ottante 1 velocità, residui direzionali e accelerazione sono positivi. Nel passaggio <b>1 → 3</b> solo i residui diventano negativi. Misuriamo quante volte l’accelerazione diventa negativa per almeno due chiusure consecutive nelle cinque sedute seguenti.</p>'''+chart()
html+=note('Stessi casi con una finestra di prezzi completa. USA 138, Europa 99, Trade Republic 126. Le barre mostrano percentuali da 0 a 100. Il controllo usa 512 traiettorie casuali gaussiane a media logaritmica nulla, calibrate sulla volatilità precedente di ciascun ETF.')
html+='''<p>Dopo cinque sedute <b>16 delle 21 chiusure</b> usate per stimare la velocità sono ancora quelle già osservate. Inoltre il calcolo dell’accelerazione confronta quella pendenza con una pendenza già nota. Il passato è sufficiente a produrre buona parte della rotazione attesa. Anche mantenendo il prezzo fermo la frequenza della frenata è tra l’86% e il 91%.</p>'''
html+=det('Controllo speculare del ribasso e dettaglio delle simulazioni',tab(['Mercato','Passaggio','Casi','Reale','Casuale','Prezzo fermo'],[[mr[r.market],f'{r.prev} → {r.oct}',r.n,pct(r.reale),pct(r.casuale),pct(r.piatto)] for r in p.itertuples()])+note('Test aggiunto dopo i risultati. Un confronto di meccanismo, senza ipotesi che i rendimenti di borsa siano gaussiani.'))+'</section>'
html+='<section>'+title('03　/　Prezzo osservato','Il cambio di ottante anticipa una perdita o un recupero?')+price()
html+=note('Rendimento fra l’apertura successiva al segnale e la quinta apertura seguente. Casi indica i passaggi con rendimento osservabile. Confronto con la permanenza nello stato iniziale. Si usano tutti gli estremi validi, quindi i conteggi possono differire dal controllo simulato. Δ in punti percentuali con bande simultanee a blocchi per la famiglia dei passaggi.')
html+='<p>Su Trade Republic il passaggio 1 → 3 coincide con un aumento di 9,3 punti nella frequenza di perdita. Il margine di incertezza va da −10,1 a +28,7 punti. Per il recupero 5 → 7 solo l’Europa va nella direzione ipotizzata. Nessuna delle sei differenze è conclusiva.</p></section>'
html+='<section>'+title('04　/　Probabilità fuori campione','Quanto errore risparmia il modello?')+'''<p>Il Brier è la media del quadrato della differenza fra probabilità di rialzo ed esito 0 o 1. Le tabelle mostrano <b>errore del controllo meno errore della variante</b>. I numeri positivi indicano un vantaggio. Una differenza di 0,001 riguarda l’errore e non equivale a un rendimento.</p>'''
for h in ['M','21','10','5']:html+=det(('Da un piano mensile al successivo' if h=='M' else h+' sedute')+' · dieci ORIG',res(h),h=='M')
html+=det('Due ETF del piano · da piano a piano',res('M','Piano')+note('Titolari indicati dalla rosa T00. Le difese attive possono modificare le posizioni effettivamente detenute.'))
html+=det('Sensibilità · tutte le date e finestre senza sovrapposizione','<h3>Tutte le date valide per mercato</h3>'+res('M',sample='Tutte')+'<h3>33 mesi comuni senza sovrapposizione</h3>'+res('M',sample='Separate'))
html+=det('I 36 confronti principali e gli intervalli simultanei al 95%',full_bands())
html+='<p>Il 2D migliora solo a 10 sedute negli USA e in Europa e da piano a piano negli USA. Cambiando il seme della foresta, anche il vantaggio mensile statunitense cambia segno. Per la coppia del piano si osservano nove peggioramenti su nove sul mensile.</p></section>'
html+='<section>'+title('05　/　Cuspidi e jerk','Filtrare stabilizza il segnale, con un ritardo')+filtri()
html+=note('Percentuali sulle giornate valide. Cambi totali comprende ingressi e uscite dalla zona neutra. L’ultima colonna considera solo coppie di giorni in cui entrambi gli stati sono attivi.')
html+='''<p>Il Kalman robusto riduce i passaggi diretti fra ottanti attivi a circa l’1%. In una prova sintetica con una variazione persistente di quattro unità, supera metà del salto alla sesta lettura, contro la seconda per il Kalman ordinario. La misura del ritardo vale per questa prova specifica.</p>
<p><b>Il caso da conservare per la ricerca</b> è il 2D con filtro robusto. Sul mese migliora il Brier di 0,00197 negli USA e 0,00410 su Trade Republic, mentre perde 0,00014 in Europa. Su Trade Republic, restringendo la valutazione ai due titolari, perde 0,00699. I due semi alternativi ribaltano il risultato USA. Anche la prova aggiuntiva con regressione logistica diretta migliora nei tre panieri sul mese comune, ma perde il vantaggio USA su tutte le date e peggiora sul piano TR.</p></section>'''
html+='<section>'+title('06　/　I tre panieri','Ottanti, transizioni e risultati annuali')
html+='<p>I tre segni seguono l’ordine velocità, bilancio dei residui, accelerazione. Le matrici descrivono le giornate dei dieci ETF della rosa mensile. Le tabelle annuali misurano la previsione fatta all’inizio di ogni piano.</p>'
for m in M:html+=det(mr[m],by_market(m))
html+='</section><section>'+title('07　/　Metodo e limiti','Come leggere la prova')
html+=tab(['Origini valide','5 gg','10 gg','21 gg','Piano'],[[mr[m]]+[int(prob(m,'Q',h,sample='Tutte').months) for h in HS] for m in M])
html+='''<p>Segnali dalla chiusura precedente. Training dal 2020, ristima trimestrale sui soli esiti conclusi prima del trimestre. Valutazione dal gennaio 2022 fino all’apertura del 2 novembre 2026. Si usano le date T00 e le barre D2 ricostruite. Si escludono le sezioni con almeno un estremo o volume mancante. I 43 mesi comuni non sono tutti consecutivi.</p>
<p>Il controllo replica Q2 a cinque sedute con 39 segnali, rango e titolarità. Alle altre scadenze si riaddestra lo stesso modello. La probabilità deriva dalla frequenza pesata dei rialzi nelle foglie della foresta di regressione. Il confronto riguarda i rendimenti lordi dei ticker. Nessuna simulazione aggiuntiva di ordini, stop, costi o CAGR.</p>'''
html+=det('Formule, scale e gestione delle cuspidi','''<p>V è la pendenza ai minimi quadrati delle ultime 21 chiusure logaritmiche. L’innovazione ε è il rendimento logaritmico meno V della vigilia. Su dieci sedute R = Σ ε|ε| / Σ ε². R positivo indica che prevalgono le sorprese positive in termini quadratici. Una sorpresa può derivare da errori del modello o dal mercato. La variante di ampiezza usa il rapporto fra il valore quadratico medio in radice degli ultimi 10 errori e quello dei 63 precedenti, meno uno.</p><p>A = (V oggi − V cinque sedute fa) / 5. J applica la stessa differenza ad A. Si scalano V, 5A e 25J con √21 / σ a 63 giorni. La seconda normalizzazione divide ogni asse per la radice della media dei quadrati delle 126 letture passate, senza spostare lo zero. La soglia neutra è 0,15. Limite di quattro unità e angolo fra vettori tramite atan2 su tre sedute. La concordanza di fase confronta le coppie livello e variazione invertita. È una misura locale, senza ipotesi di periodicità.</p><p>Kalman a livello locale, guadagno a regime 1/3 su ciascun asse. La variante robusta limita l’innovazione a 2,5 volte la scala passata delle differenze, con pavimento 0,025. Un’altra variante limita solo gli errori di rendimento a tre sigma prima del calcolo di R. I valori mancanti del modello sono codificati con zeri dopo le trasformazioni. Il dettaglio delle finestre e delle soglie è nel codice.</p>''')
html+=det('Verifiche e incertezza','''<p>Si aggregano gli errori prima per data e conto. Bootstrap circolare sincronizzato di 12.000 campioni su blocchi di sei mesi comuni in sequenza, con sensibilità a tre e dodici. Si usa il massimo scarto assoluto standardizzato per famiglia. Tutti i 36 intervalli principali sui dieci ORIG includono zero alle tre lunghezze. Per le osservazioni giornaliere sovrapposte i blocchi raggruppano i 58 mesi di ingresso. Le famiglie secondarie sono distinte.</p><p>Riprodotte 1.880 probabilità Q2 con errore assoluto massimo inferiore a 2 × 10⁻¹⁵. In 21 prove con storia troncata e futuro alterato i nuovi segnali coincidono. Quaranta ristime di controllo e 72 differenze di Brier verificate. Gli input storici di rango, piano e Q sono quelli archiviati. Revisioni dei prezzi, disponibilità originaria e composizione dell’universo restano limiti. Nessuna verifica su dati futuri inediti.</p>''')
html+='<footer>Perseo · ET18 v1　/　Ricerca retrospettiva. Le definizioni operative sono specifiche di questa prova. Letture di metodo sulla <a href="https://doi.org/10.1093/acprof:oso/9780199549498.003.0007">semivarianza realizzata</a> e sul <a href="https://proceedings.mlr.press/v235/duran-martin24a.html">filtraggio robusto</a>. Le due pubblicazioni non validano la strategia.</footer></section></main></html>'
Path('Perseo_ET18_Fase.html').write_text(html,encoding='utf-8')
