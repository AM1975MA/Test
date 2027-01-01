from pathlib import Path
import pandas as pd,numpy as np,sys
from html import escape
from html.parser import HTMLParser
base=Path(__file__).parent
files={p.stem:pd.read_csv(p,dtype={'periodo':str}) for p in (base/'out').glob('*.csv')}
markets=['TR','USA','EU'];periods=['2022-24','2025-26']
def frame(k,p='2022-24',**kw):
    d=files[k]
    if p and 'periodo' in d:d=d[d.periodo==p]
    for col,val in kw.items():d=d[d[col]==val]
    return d.set_index('area').loc[markets].reset_index()
def rows(*a,**kw):return frame(*a,**kw).itertuples(index=False)
def f(x,n=2,sign=True):
    if pd.isna(x):return '—'
    return format(x,('+' if sign and x else '')+'.'+str(n)+'f').replace('.',',').replace('-','−')
def pct(x):return f(x)+'%'
def num(x):return f(x,2,False)
def count(x,n=30):return str(int(x))+'/'+str(n)
def bounds(a,b):return f(a)+' … '+f(b)+'%'
def table(head,vals,focus=-1):
    labels=head.split('|')
    res='<div class="scroll" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+escape(c)+'</th>' for c in labels)+'</tr></thead><tbody>'
    for v in vals:
        assert len(v)==len(labels),(v,labels)
        res+='<tr>'
        for i,k in enumerate(v):
            a=escape(str(k))
            css=('focus ' if i==focus else '')+('neg' if a.startswith('−') else 'pos' if a.startswith('+') else '')
            res+='<td class="'+css+'">'+a+'</td>'
        res+='</tr>'
    return res+'</tbody></table></div>'
def det(title,body):return '<details><summary>'+title+'</summary>'+body+'</details>'
def plot():
    def x(v):return 98+(v+15)*16.8
    s='<div class="plot"><svg viewBox="0 0 890 180" role="img" aria-label="Intervalli della quota di margine. Tutti includono zero." xmlns="http://www.w3.org/2000/svg"><g font-family="system-ui,sans-serif" font-size="15" fill="#203f51">'
    for v in range(-10,31,5):
        s+=f'<path d="M{x(v)} 10V145" stroke="'+('#385163' if v==0 else '#d2e0e5')+f'"/><text x="{x(v)}" y="168" text-anchor="middle">{v}%</text>'
    for j,r in enumerate(rows('intervalli',metrica='cattura',blocco=6)):
        y=30+j*49
        s+=f'<text x="12" y="{y+5}" font-weight="bold">{r.area}</text><path d="M{x(r.inf)} {y}H{x(r.sup)}" stroke="#548ba0" stroke-width="5" stroke-linecap="round"/><circle cx="{x(r.stima)}" cy="{y}" r="8" fill="#006956" stroke="white" stroke-width="2"/><text x="{x(r.stima)}" y="{y-13}" text-anchor="middle" fill="#006956">{num(r.stima)}%</text>'
    return s+'</g></svg></div>'
def lines(m):
    t=files['sensibilita'].query('area==@m').iloc[:36]
    s='<div class="plot"><svg viewBox="0 0 810 180" role="img" aria-label="Soglia di '+m+' con limite iniziale e con due componenti aggiuntive." xmlns="http://www.w3.org/2000/svg"><g font-family="system-ui,sans-serif" font-size="13" fill="#203f51">'
    high=int(np.ceil(max(t.alt.max(),t.limite.max())/10))*10
    def y(v):return 142-127*v/high
    for v in range(0,high+1,10):
        s+=f'<path d="M54 {y(v)}H790" stroke="#dae2e4"/><text x="48" y="{y(v)+4}" text-anchor="end">{v}%</text>'
    for j in range(3):s+=f'<text x="{54+j*252}" y="167">{2022+j}</text><path d="M{54+j*252} 10V142" stroke="#c7d5da"/>'
    for k,color in [('alt','#bc601b'),('limite','#087664')]:
        pts=' '.join(f'{54+i*21},{y(v):.2f}' for i,v in enumerate(t[k]))
        s+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="3"/>'
    return s+'</g></svg></div>'
pieces=[]
def sec(k,no,title,content):
    pieces.append(f'<section id="{k}"><span class="tag">{no}</span><h2>{title}</h2>'+content+'</section>')
def cap(p):
    z=list(rows('selezione',p,metodo='R'))
    a=list(rows('intervalli',p,metrica='cattura',blocco=6))
    return table('Area|Media ETF|Coppia prevista|Migliore ex post|Extra mensile|Quota colta|Intervallo 95%|Senza 3 mesi|Mesi sopra media',
        [(r.area,pct(r.media),pct(r.scelta),pct(r.top),f(r.extra)+' pt',pct(r.cattura),bounds(i.inf,i.sup),pct(r.senza3),count(r.n_batte,r.mesi)) for r,i in zip(z,a)],5)
s='''<p>Ogni mese abbiamo scelto due ETF alla chiusura prima della prima apertura locale. La media dei candidati indica quanto avrebbe reso in media una coppia casuale a pesi uguali. La coppia migliore si conosce solo a fine mese. Tutti i valori di rendimento delle coppie sono medie mensili in euro dopo i costi simulati.</p>'''+cap(periods[0])+plot()+'''
<p class="muted">Le barre sono intervalli simultanei al 95% sulle tre aree, con blocchi di sei mesi. Anche con blocchi di tre mesi tutti includono lo zero. La colonna finale conta i mesi in cui la coppia scelta ha superato la media.</p>
<aside><b>Come leggere TR.</b> Il vantaggio medio di 0,635 punti al mese diviso per i 15,633 punti disponibili dà il 4,06%. È la quota del vantaggio teorico ottenuta da questo modello. Non misura il rendimento del conto né pone un limite a ciò che altri modelli potrebbero prevedere.</aside>
<h3>Quanto pesano i mesi migliori?</h3>
<p>Rimuovendo per ogni area i tre maggiori vantaggi sulla media e ricalcolando anche il denominatore, TR e USA scendono sotto zero ed EU si avvicina allo zero. Questa esclusione è possibile solo a posteriori.</p>'''
s+=table('Area|Anno|Media ETF|Coppia prevista|Migliore ex post|Quota colta|Mesi sopra media',[(r.area,r.periodo,pct(r.media),pct(r.scelta),pct(r.top),pct(r.cattura),count(r.n_batte,12)) for r in rows('selezione',None,metodo='R') if r.periodo in ['2022','2023','2024']],5)
s+='''<h3>Riscontro da gennaio 2025 a ottobre 2026</h3><p>Le regole sono le stesse, aggiornate progressivamente. Il progetto aveva già esaminato anche queste date. Una verifica prospettica richiede nuove osservazioni.</p>'''+cap(periods[1])
sec('quanto','01 · Risultato principale','Il vantaggio dipende da pochi mesi',s)
s='''<p>Ogni mese il modello ha cercato una classe di rialzi eccezionali fra i rendimenti positivi dei <b>singoli ETF</b> già osservati. Riporta il confine alla volatilità nota alla vigilia. I rendimenti futuri servono solo per valutare la previsione. La selezione della coppia è indipendente dalla soglia.</p>'''
s+=table('Area|Regimi stimati|Minimo|Mediana|Massimo|Mediana alternativa|Scelte sopra soglia|Con soglia alternativa',
[(x.area,str(x.k_min)+'–'+str(x.k_max),pct(x.soglia_min),pct(x.soglia),pct(x.soglia_max),pct(y.mediana_alt),count(z.scelte,72),count(z.scelte_alt,72)) for x,y,z in zip(rows('regimi'),rows('robustezza'),rows('rialzi'))],3)
s+='''<aside class="w"><b>Non emerge un confine unico.</b> Permettendo al modello due componenti aggiuntive, il numero di classi di rendimento cambia in 90 casi su 108. Il numero di regimi di mercato cambia solo in 5. La quota di margine colta si sposta di meno di 0,19 punti per ogni area. I conteggi dei rialzi sono molto più sensibili.</aside>
<h3>Soglie stimate nelle 36 date di ogni catalogo</h3><p class="muted"><b style="color:#087664">Verde</b> per la stima principale. <b style="color:#ad5518">Arancio</b> per il controllo con due componenti disponibili in più. Ogni grafico ha la sua scala.</p>'''
s+=''.join('<b>'+m+'</b>'+lines(m) for m in markets)
s+='<p class="muted">Aumentare la complessità consente di isolare code più estreme. Entrambe le versioni sono rimaste nel rapporto. Su 30 date ricalcolate senza compressione dei dati lo scarto massimo della soglia è 0,00125 punti.</p>'
sec('soglie','02 · Stime di vigilia','Il confine si muove con il mercato e con il modello',s)
s='''<p>I regimi rappresentano combinazioni di rendimento mediano, dispersione, volatilità e correlazione. La tabella mostra la riduzione percentuale dell’errore quadratico medio rispetto alla media storica disponibile alla stessa data. I valori negativi segnalano una previsione peggiore. L’ultima colonna misura la differenza di rendimento della coppia prevista rispetto alla versione addestrata senza regimi.</p>'''
s+=table('Area|Mediana ETF|Migliore coppia|Quota sopra soglia|Segno corretto|Segno base|Extra da regimi al mese',[(a.area,pct(a.med_skill),pct(a.max_skill),pct(a.quota_skill),count(a.direzione,36),count(a.direzione_base,36),f(b.delta_senza)+' pt') for a,b in zip(rows('regimi'),rows('selezione',metodo='R'))])
s+='''<p>In EU le stime della mediana e della coppia migliore migliorano, con intervalli che comprendono anche un peggioramento. Nelle tre aree manca un vantaggio statisticamente chiaro nel selezionare i due ETF con l’aiuto dei regimi.</p>
<aside><b>Giugno e luglio 2022 su TR.</b> A giugno il modello stimava una mediana di +3,55%, seguita da −6,56%. A luglio stimava +0,48% e si è osservato +6,62%. La coppia selezionata ha reso rispettivamente −11,71% e +14,85%. Una regola utile avrebbe dovuto distinguere la caduta dal rimbalzo prima che avvenissero.</aside>'''
s+=det('Confronto fra i quattro metodi di selezione',table('Area|Metodo|Quota colta|Extra mensile|Correlazione di rango|Fra i primi due|Oltre soglia',[(v.area,dict(R='R · Con regimi',S='S · Senza regimi',M='M · Forza 63',P='P · Placebo')[v.metodo],pct(v.cattura),f(v.extra)+' pt',f(v.ic,3),count(v.fra_due,72),count(v.n_hit,72)) for v in rows('selezione')])+'<p class="muted">Il conteggio fra i primi due considera ciascuna delle 72 scelte. Il placebo sposta i punteggi su altri titoli. La forza usa 63 sedute pregresse.</p>')
sec('stati','03 · Previsione della direzione','I regimi aiutano solo in alcuni confronti',s)
s='''<p>Ogni scelta è stata confrontata con un gruppo di ETF vicini per volatilità a 21 e 63 sedute, escludendo i due scelti. La frequenza di perdite è misurata usando lo stesso confine con segno negativo. Le colonne in percentuale sono frequenze, l’ultima è una differenza di rendimento mensile.</p>'''
s+=table('Area|Rialzi scelti|Rialzi simili|Rialzi tutti|Perdite scelte|Perdite simili|Perdite tutti|Extra sui simili',[(r.area,*[num(x)+'%' for x in [r.piu_scelti,r.piu_pari,r.piu_tutti,r.meno_scelti,r.meno_pari,r.meno_tutti]],f(r.delta_pari)+' pt') for r in rows('rischio')])
s+='''<p>In TR i titoli scelti si collocano in media all’88° percentile di volatilità. Il vantaggio nei grandi rialzi sui titoli simili scende a 4,98 punti. L’intervallo al 95% va da +0,015 a +9,95 punti a blocchi di sei mesi e da −2,55 a +12,51 a blocchi di tre mesi. Il rendimento mensile aggiuntivo sui simili è incerto in tutte le aree.</p>'''
s+=table('Area|Extra 2022–24|Intervallo 95% in punti|Extra 2025–ott. 2026|Metà positive prima|Metà positive dopo',[(r.area,f(r.stima)+' pt',f(r.inf)+' … '+f(r.sup),f(v.delta_pari)+' pt',count(x.vantaggio),count(y.vantaggio)) for r,v,x,y in zip(rows('intervalli_rischio',metrica='rendimento',blocco=6),rows('rischio',periods[1]),rows('meta_rischio'),rows('meta_rischio',periods[1]))])
sec('rischio','04 · Controllo esplorativo','Quanto conta la volatilità degli ETF scelti?',s)
s='''<p>Alla vigilia di ogni decisione si conosceva l’ultimo valore di apertura del conto Z. Lo confrontiamo con il suo massimo alle aperture giornaliere dal 2020. Sono inclusi anche arretramenti brevi. La condizione copre quasi tutto il triennio e distingue poco i periodi di stallo più lunghi.</p>'''
s+=table('Area|Mesi sotto il massimo|Margine colto|Senza tre mesi|Z mensile|R mensile|R2 mensile|R2 sopra Z',[(r.area,count(r.sotto,r.n),pct(r.cattura),pct(r.senza3),pct(r.Z),pct(r.R),pct(r.R2),count(r.batteZ,r.sotto)) for r in rows('stagnazione')])
s+='''<p class="muted">Z, R e R2 sono medie mensili sulle stesse date dei percorsi già simulati. Il calcolo non riavvia i conti all’inizio di ogni mese. Il margine colto riguarda la prova separata su due linee equiponderate.</p>
<h3>Quanto hanno pesato i grandi mesi di Z?</h3>
<p>Per questa diagnosi usiamo il confine dei singoli ETF come riferimento esterno. Alla vigilia si conosceva il limite. Solo dopo si è potuto sapere se il conto Z lo avrebbe superato. I risultati nei due gruppi si compongono per moltiplicazione.</p>'''
s+=table('Area|Mesi alti di Z|Z nei mesi alti|Z negli altri|R2 nei mesi alti|R2 negli altri|R2 sotto Z nei mesi alti',[(a.area,count(a.alti,36),pct(a.r_alti),pct(a.r_resto),pct(b.r_alti),pct(b.r_resto),count(b.peggiori,a.alti)) for a,b in zip(rows('classi_Z',metodo='Z'),rows('classi_Z',metodo='R2'))])
s+='''<aside><b>Il biennio TR cambia lettura.</b> Con la soglia del mercato solo dicembre 2023 è eccezionale (+45,64% rispetto al limite +6,98%). Gli altri 23 mesi compongono +4,99%. La classificazione originaria di OP1 isolava 22 mesi ordinari. Cambiare il criterio modifica quali mesi rientrano nella diagnosi.</aside>'''
sec('stallo','05 · Due letture della stagnazione','Ciò che si sapeva alla vigilia e ciò che si vede dopo',s)
def accounts(p,sc):
    a=frame('conti',p,sc=sc).set_index(['area','metodo'])
    return table('Area|Z|I150|R|R2|Calo max Z|Calo max R|Calo max R2',[(m,*[pct(a.loc[(m,k),'tot']) for k in ('Z','I150','R','R2')],*[pct(a.loc[(m,k),'dd']) for k in ('Z','R','R2')]) for m in markets],1)
s='''<p><b>Z</b> è il riferimento di Perseo. <b>R</b> sostituisce entrambi gli ETF attivi con i due scelti. <b>R2</b> conserva il primo e assegna al secondo il candidato preferito distinto. <b>I150</b> aumenta la quota indice entro il capitale disponibile. Il conto conserva i pesi, le regole di uscita e i vincoli di esecuzione. Rendimento cumulato in euro e massimo calo dal picco nel periodo.</p>
<h3>Gennaio 2022 – dicembre 2024 · c1</h3>'''+accounts(periods[0],'c1')+'''<p>In nessuno dei 12 confronti fra aree e condizioni di esecuzione R o R2 supera Z nel triennio. Nelle 90 metà, R2 supera Z in 39 casi nello scenario c1.</p>'''
s+=det('Ritardo e costi più alti nel 2022–2024',''.join('<h3>'+sc+' · '+label+'</h3>'+accounts(periods[0],sc) for sc,label in [('c2','Due sedute'),('s1','Costi maggiori e volume ridotto'),('s2','Costi maggiori, volume ridotto e due sedute')]))
s+=det('Riscontro da gennaio 2025 a ottobre 2026 · c1',accounts(periods[1],'c1'))
s+='''<h3>Quanto cambia il risultato nei 90 panieri?</h3><p>Per ogni catalogo abbiamo ripetuto l’intera stima su 15 divisioni in due metà complementari. Le metà di divisioni diverse si sovrappongono e condividono le date. Il conteggio indica stabilità al variare dei titoli.</p>'''
s+=table('Area|Quota mediana|Min … max|Oltre media|Senza tre mesi|Regimi utili|R2 sopra Z',[(a.area,pct(a.med),bounds(a.minimo,a.massimo),count(a.positive),count(a.positive_senza3),count(a.effetto_regime),count(b.vantaggi)) for a,b in zip(rows('meta'),rows('meta_conti',sc='c1',metodo='R2'))])
s+='<p class="muted">“Regimi utili” conta le metà in cui R supera S, la stessa regressione senza il peso di regime. Senza i tre mesi di maggior vantaggio di ciascun paniere le metà sopra la media scendono da 73 a 22 su 90.</p>'
sec('conti','06 · Prova economica','Le sostituzioni riducono il rendimento dei tre conti',s)
s='''<p>Apri un’area per vedere le 58 decisioni mensili o i 30 panieri del triennio. Le tabelle si possono scorrere in orizzontale. K è il numero di regimi, la durata è la media delle sequenze settimanali nella stima corrente. La quota di rialzi è la percentuale di ETF che superano il confine.</p>'''
for m in markets:
    df=files['mensili'].query('area==@m').merge(files['sotto_massimo'].query('area==@m'),on=['area','gruppo','mese'],validate='one_to_one')
    assert len(df)==58
    s+=det(m+' · Previsioni ed esiti mese per mese',table('Mese|Vigilia|ETF|K|Durata sett.|Soglia|Mediana prevista|Mediana esito|Quota prevista|Quota esito|Media ETF|Coppia R|Migliore|Z in vigilia dal max|Conto Z|Conto R2',
        [(r.mese,r.chiusura,r.n,r.K,num(r.durata),pct(r.soglia),pct(r.stima_med),pct(r.mediana),num(100*r.stima_quota)+'%',num(100*r.quota)+'%',pct(r.media),pct(r.R),pct(r.top),pct(r.dist),pct(r.conto_Z),pct(r.conto_R2)) for r in df.itertuples()]))
    df=files['panieri'].query('area==@m and periodo=="2022-24"').sort_values('gruppo')
    assert len(df)==30
    s+=det(m+' · 30 panieri nel 2022–2024',table('Paniere|Media ETF|R|Migliore|Quota colta|Senza tre mesi|Mesi sopra media|Mesi con soglia|Extra da regimi',
        [(r.gruppo,pct(r.media),pct(r.scelta),pct(r.top),pct(r.cattura),pct(r.senza3),count(r.n_batte,36),count(r.n_soglia,36),f(r.delta_senza)+' pt') for r in df.itertuples()]))
sec('dati','07 · Dati consultabili','Dalla vigilia all’esito',s)
s='''<h3>Quali dati erano già disponibili?</h3>
<p>Per ciascun universo, dati dal 2020, una linea per gruppo W17 con preferenza per il maggiore controvalore medio a 21 sedute, data di ammissione se disponibile, 60 rendimenti validi su 63 e capacità stimata per 5.000 euro. Al primo mese del 2022 erano disponibili almeno 89 settimane e 19 mesi di esiti completi. Il mese in scadenza resta fuori dall’addestramento. L’ultima apertura di valutazione è quella di novembre 2026.</p>
<h3>Come si stimano regimi, soglie e selezione?</h3>
<p>Ogni cinque sedute si aggiornano le osservazioni dei quattro indicatori. Una miscela gaussiana su componenti principali con varianze diagonali sceglie il numero di regimi per minimo criterio informativo bayesiano (BIC). Il confine della classe alta è stimato separatamente da rendimenti mensili positivi divisi per la volatilità mediana nota prima del mese. A varianza comune, il confine è il punto oltre il quale la classe più alta diventa la più probabile. Con un’unica classe resta assente. I limiti di complessità sono le parti intere delle radici cubiche delle settimane e dei mesi chiusi, rispettivamente. In 24 decisioni delle metà USA la soglia è assente. In nove casi EU c’è una sola coppia possibile.</p>
<p>R ordina i titoli con regressione ridge sui ranghi di undici indicatori, con penalizzazione scelta progressivamente su esiti già chiusi. I mesi hanno peso base uguale, aumentato in funzione della somiglianza tra le probabilità dei regimi. Il periodo di osservazione, gli indicatori, la famiglia statistica e i vincoli di negoziazione sono scelte di ricerca. Il criterio BIC su ETF correlati è descrittivo. L’algoritmo iterativo è limitato a 120 aggiornamenti e può fermarsi su una soluzione locale.</p>
<h3>Esecuzioni e dati mancanti</h3>
<p>Ogni linea indipendente da 5.000 euro mira al 95% della dotazione, con acquisto entro il 102% della chiusura precedente, costo di 15 punti base più un’unità monetaria locale per lato e limite del 10% del minore tra volume mediano e volume giornaliero. Chi non entra rimane in cassa locale. Le vendite incomplete sono valorizzate all’apertura con costi teorici. Per i soli mesi con coppia eseguita e almeno tre candidati completi il confronto viene ricalcolato sui candidati eseguiti. È una verifica a posteriori.</p>'''
s+=table('Area|Candidati-mese|Acquisti|Uscite incomplete|Mesi confrontabili|Quota su eseguiti',[(a.area,a.n,a.entrati,a.incompleti,count(b.coppie_ok,36),pct(b.cattura_ok)) for a,b in zip(rows('regimi'),rows('selezione',metodo='R'))])
s+='''<p>I conti E/J partono dal controvalore di 10.000 euro nel 2020. Da gennaio 2022 si applicano le scelte OP2. Gli scenari c1 e c2 usano rispettivamente una e due sedute di ritardo, 15 punti base più un’unità locale per lato, 10 punti base sugli stop e volume al 10%. In s1 e s2 diventano 30 punti base più uno, 50 punti base sugli stop e volume all’1%. Cambio USA secondo TC09. Restano esclusi imposte, costi valutari specifici e interessi sulla cassa.</p>
<h3>Portata dei controlli</h3>
<p>Ricampionamento circolare di 4.999 serie a blocchi di tre e sei mesi sincronizzati fra aree. Bande simultanee per area, separatamente per misura. Le simulazioni condividono la stessa storia. I controlli su volatilità, soglie alternative e stagnazione sono esplorativi. I 105 test sui dati troncati e con esiti futuri alterati non hanno dato scarti. Verificati 1.488 conti e 24 indicatori su sei serie aggregate con TradingCalc 2.17.0.</p>
<aside class="w"><b>Limiti decisivi.</b> Il catalogo è ricostruito e può risentire della sopravvivenza degli strumenti. Non disponiamo della lista giornaliera effettiva del broker o dei volumi esatti in asta. Il volume di giornata limita l’esecuzione simulata. L’analisi usa un periodo già studiato e non certifica l’eseguibilità storica o rendimenti futuri.</aside>'''
sec('metodo','08 · Metodo e limiti','Che cosa dimostra questa simulazione',s)
html=(base/'modello.html').read_text().replace('{{BODY}}','\n'.join(pieces))
assert all(x not in html.lower() for x in ('nan%','{{body}}','>nan<','<script','http://cdn'))
class Check(HTMLParser):
    def __init__(self):
        super().__init__();self.ids=[];self.links=[];self.tables=0;self.charts=0;self.stack=[]
    def handle_starttag(self,k,a):
        d=dict(a)
        if 'id' in d:self.ids.append(d['id'])
        if 'href' in d:self.links.append(d['href'][1:])
        if k=='table':self.tables+=1
        if k=='svg':self.charts+=1
        if k!='meta':self.stack.append(k)
    def handle_endtag(self,k):
        assert self.stack.pop()==k,k
c=Check();c.feed(html);c.close()
assert not c.stack and c.ids==c.links and len(c.ids)==8 and c.charts==4 and c.tables>=21
target=Path(sys.argv[1] if len(sys.argv)>1 else 'Perseo_OP2.html')
target.write_text(html)
print(c.tables,'tabelle,',c.charts,'grafici, collegamenti verificati')
