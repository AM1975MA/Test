from pathlib import Path
import pandas as pd,numpy as np,sys
from html import escape
from html.parser import HTMLParser
base=Path(__file__).parent
files={p.stem:pd.read_csv(p,dtype={'periodo':str}) for p in (base/'out').glob('*.csv')}
files['dettaglio_ZK']=pd.read_parquet(base.parent/'p3'/'attribuzione.parquet').query("gruppo!='FULL' and fase=='stallo'")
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
def pct(x):return f(x)+'%' if pd.notna(x) else '—'
def num(x):return f(x,2,False)
def count(x,n=30):return str(int(x))+'/'+str(n) if n else '—'
def pt(x):return f(x)+' pt' if pd.notna(x) else '—'
def euro(x):return f(x,0)+' €' if pd.notna(x) else '—'
def bounds(a,b):return f(a)+' … '+f(b)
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
pieces=[]
def sec(k,no,title,content):
    pieces.append(f'<section id="{k}"><span class="tag">{no}</span><h2>{title}</h2>'+content+'</section>')
def wk(m):
    df=files['date'].query('area==@m').merge(files['passaggi_mese'].query('area==@m').drop(columns=['stallo','Z']),on=['area','gruppo','mese'],validate='one_to_one')
    df=df.merge(files['numeri'].query("area==@m and regola=='A'")[['mese','K','effettivi','ammissibili']],on='mese',validate='one_to_one')
    assert len(df)==58
    return df.sort_values('mese')
def timeline():
    out='<div class="plot"><svg viewBox="0 0 920 182" role="img" aria-label="Numero di ETF scelti nei mesi di stallo per mercato. Le celle grigie indicano i mesi che seguono Z." xmlns="http://www.w3.org/2000/svg"><g font-family="system-ui,sans-serif" font-size="13" fill="#163a49">'
    for j in range(3):out+=f'<text x="{72+279*j}" y="22" font-size="16" font-weight="bold">{2022+j}</text>'
    for n,m in enumerate(markets):
        y=36+n*40
        out+=f'<text x="5" y="{y+22}" font-size="15" font-weight="bold">{m}</text>'
        for j,r in enumerate(wk(m).iloc[:36].itertuples()):
            x=72+j*23+3*(j//12);c='#e4eaed' if not r.stallo else ['','#206579','#118173','#8e4f20'][min(r.K,3)]
            label=str(r.K) if r.stallo else 'Z'
            out+=f'<g><title>{m} · {r.mese} · {label}</title><rect x="{x}" y="{y}" width="21" height="32" fill="{c}" rx="3"/>'
            if r.stallo:out+=f'<text x="{x+10.5}" y="{y+21}" text-anchor="middle" fill="#fff">{label}</text>'
            out+='</g>'
    for j in range(36):out+=f'<text x="{82+j*23+3*(j//12)}" y="171" text-anchor="middle">{"GFMAMGLASOND"[j%12]}</text>'
    return out+'</g></svg></div>'
def trace(m):
    v=wk(m).iloc[:36]
    curves={k:100*np.r_[1,np.cumprod(1+v[k].to_numpy()/100)] for k in ['Z','AK','ZK']}
    high=np.ceil(max(max(u) for u in curves.values())/25)*25
    low=np.floor(min(min(u) for u in curves.values())/25)*25
    def y(z):return 210-187*(z-low)/(high-low)
    out=f'<div class="plot"><svg viewBox="0 0 780 250" role="img" aria-label="Valore dei tre conti {m}, base cento a inizio 2022." xmlns="http://www.w3.org/2000/svg"><g fill="#18374a" font-family="system-ui,sans-serif" font-size="13">'
    for i,b in enumerate(v.stallo):
        if b:out+=f'<rect x="{47+i*20}" y="23" width="20" height="187" fill="#e1f3eb"/>'
    for z in np.arange(low,high+1,25):
        out+=f'<path d="M47 {y(z)}H767" stroke="#cad8df"/><text x="40" y="{y(z)+5}" text-anchor="end">{int(z)}</text>'
    for j in range(3):out+=f'<text x="{47+j*240}" y="236">{2022+j}</text>'
    for k,color in [('Z','#133c54'),('AK','#b65522'),('ZK','#00866d')]:
        pts=' '.join(f'{47+20*i},{y(val):.3f}' for i,val in enumerate(curves[k]))
        dash=' stroke-dasharray="6 4"' if k=='ZK' else ''
        out+=f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="2.7"{dash}/>'
    return out+'</g></svg></div>'
def ab(p='2022-24',phase='stallo'):return rows('attribuzione',p,fase=phase)
def st(p='2022-24',phase='stallo',k='ZK',s='c1'):return rows('stress',p,fase=phase,metodo=k,sc=s)
def res(p='2022-24',phase='stallo',k='AK',r='Z',s='c1'):return rows('risultati',p,fase=phase,metodo=k,rif=r,sc=s)
def sums(p='2022-24',phase='stallo'):
    return table('Area|Mesi|Z|AK|AK meno Z|Su 10.000 €|ZK|ZK meno Z|Su 10.000 €',[(r.area,r.n,pct(r.Z),pct(r.AK),pt(r.totale),euro(100*r.totale),pct(r.ZK),pt(r.solo_ZK),euro(100*r.solo_ZK)) for r in ab(p,phase)],4)
s='''<p><b>Z</b> è il riferimento di Perseo. <b>AK</b> è la prova principale, con il numero di ETF deciso prima del mese, titoli fissi nel mese e pesi uguali sulla quota attiva. <b>ZK</b> è un controllo successivo. Applica lo stesso numero di ETF conservando gli aggiornamenti di Z durante il mese e, se possibile, il peso del primo titolo.</p>'''+sums()+'''
<p class="muted">Rendimenti composti sui soli mesi di stallo di ogni mercato. Le due colonne in euro riportano il differenziale su un capitale ipotetico di 10.000 € all’inizio della sequenza di mesi selezionati. I saldi effettivi della simulazione continua sono nella sezione Conti.</p>
<aside><b>Per TR la distinzione vale 1.497 € su 10.000 €.</b> Passare dalla selezione mensile AK alla gestione ZK porta il risultato negli stalli dal +4,67% al +19,64%. La differenza fra ZK e Z è molto più piccola, circa 205 €. Il controllo è nato dopo aver visto il risultato principale e richiede conferma.</aside>
<h3>Come si riconosceva uno stallo?</h3>
<p>Alla vigilia di ogni mese abbiamo contato le sedute dall’ultimo massimo di Z e confrontato quel numero con la media di tutte le durate giornaliere positive precedenti, dal 2020. Se l’attesa superava questa media, per il mese entrante il modello poteva cambiare le posizioni. Il criterio attribuisce più peso agli episodi lunghi. L’etichetta resta la stessa per tutte le varianti dello stesso universo.</p>'''
s+=table('Area|Sotto il massimo|Stallo lungo|Episodi|Soglia minima, sedute|Massima, sedute',[(v.area,count(v.sotto,36),count(v.stalli,36),v.ingressi,num(v.eta_min),num(v.eta_max)) for v in rows('copertura',gruppo='FULL')])
s+='<p>Uno stallo può includere proprio il mese della ripresa. Su TR, per esempio, la regola si è attivata sia a giugno sia a luglio 2022. Escludere dopo il fatto i rialzi cambierebbe la domanda.</p>'
sec('esito','01 · Risultato sui mesi di stallo','Quanto avremmo guadagnato in più?',s)
s='''<p>I numeri indicano gli ETF previsti per la componente attiva. Il grigio indica il piano ordinario di Z. Le lettere in basso sono le iniziali dei mesi. La quota separata nell’indice e la liquidità seguono il piano di riferimento.</p>'''+timeline()
s+=table('Area|1 ETF|2 ETF|3 o più|Massimo|Media prevista|Media detenuta¹|Esposizioni equivalenti',[(v.area,v.uno,v.due,v.oltre,v.massimo,num(v.media),num(t.detenuti),num(v.effettivi)) for v,t in zip(rows('quanti',campione='intero',regola='A'),rows('esecuzioni',sc='c1'))])
s+='''<p class="muted">¹ Numero medio giornaliero di titoli scelti presenti dopo gli scambi, mediato sui mesi di stallo per AK. I titoli previsti sono stati tutti presenti simultaneamente almeno una volta in ogni mese sui tre cataloghi interi. ETF fortemente correlati contano meno nelle esposizioni equivalenti, calcolate come inverso della varianza del portafoglio di rendimenti standardizzati.</p>
<p>Per ciascuna graduatoria abbiamo esaminato ogni numero possibile a partire da uno, con il vincolo di poter comprare almeno una quota di ciascun ETF. Il metodo usa i rendimenti delle graduatorie precedenti già maturati, la loro incertezza, la covarianza degli ETF e i costi stimati di riallocazione. Nelle 90 metà la regola principale arriva fino a 15 ETF.</p>'''
s+=det('Risultati con altre graduatorie',table('Area|Ordinamento|Uno|Due|Oltre due|Media|Massimo',[(r.area,{'A':'Priorità ai gruppi di Z','R':'Regressione di OP2','M':'Forza a 63 sedute'}[r.regola],r.uno,r.due,r.oltre,num(r.media),r.massimo) for r in rows('quanti',campione='intero')]))
sec('numero','02 · Decisioni prima dell’apertura','Il numero di ETF cambia nel tempo',s)
s='''<p>Per capire da dove viene il divario, cambiamo una cosa alla volta. Le differenze in punti si sommano secondo l’ordine scelto. Un altro ordine può ripartire diversamente le interazioni.</p>'''
s+=table('Area|Pesi uguali|Nomi bloccati per un mese|Lista di due ETF|Numero variabile|Totale AK meno Z',[(r.area,pt(r.pesi),pt(r.blocco),pt(r.lista),pt(r.numero),pt(r.totale)) for r in ab()],4)
s+='''<p>Passando da Z a ZE i titoli attivi di Z ricevono pesi uguali. ZF fissa quei titoli a inizio mese. A2 passa ai primi due gruppi idonei della graduatoria A. AK varia il numero su questa lista. Negli USA il blocco dei nomi pesa molto di più del passaggio da due posizioni al numero variabile.</p>
<h3>Quanto vale il solo cambiamento del numero?</h3>'''
s+=table('Area|AK meno A2|A rischio allineato|Altri pesi¹|RK meno R2eq|MK meno Z',[(p.area,pt(p.extra),pt(q.extra),pt(r.extra),pt(t.extra),pt(u.extra)) for p,q,r,t,u in zip(res(r='A2'),res(k='AKr',r='A2r'),res(k='AI',r='AK'),res(k='RK',r='R2eq'),res(k='MK'))])
s+='''<p class="muted">Rischio allineato riducendo l’esposizione dei due portafogli al minore dei rischi stimati sulla quota attiva. ¹ AI meno AK usa pesi inversi alla volatilità, stesso numero e stessi titoli. RK e R2eq usano l’ordinamento di OP2 a numero libero e a due, MK usa la forza a 63 sedute. Ogni confronto riguarda le stesse date.</p>
<aside class="w"><b>Come leggere ZK.</b> Con un ETF, tutta la quota attiva va al primo di Z. Con due, Z resta invariato. Oltre due, rimane il peso del primo e la parte restante è suddivisa fra il secondo e i nuovi gruppi. Questo controllo è esplorativo e non sostituisce la regola principale.</aside>'''
sec('effetti','03 · Scomposizione','Quanto dipende davvero dal numero di ETF?',s)
s='''<p>I conti partono nel 2020 con un controvalore di 10.000 euro per mercato. A inizio 2022 hanno già saldi diversi fra aree. Le sostituzioni iniziano nel 2022 e durano solo nei mesi di stallo, poi il piano torna a Z. Posizioni residue, stop e costi possono avere effetti sui mesi successivi.</p>'''
s+=table('Area|Inizio 2022|Z triennio|AK triennio|ZK triennio|Finale Z|Finale AK|Finale ZK|Extra AK|Extra ZK',[(r.area,euro(a.nav0),pct(r.Z),pct(r.AK),pct(r.ZK),euro(a.nav1_Z),euro(a.nav1),euro(b.saldo_tot),euro(a.delta_saldo),euro(b.delta_saldo_tot)) for r,a,b in zip(ab(phase='periodo'),rows('saldo',sc='c1'),st(phase='periodo'))])
s+=table('Area|Calo max Z|Calo max AK|Calo max ZK|Attesa max Z|Attesa max AK|Attesa max ZK',[(r.area,pct(r.dd_Z),pct(r.dd),pct(a.dd_tot),r.eta_max_Z,r.eta_max,int(a.eta_tot)) for r,a in zip(rows('saldo',sc='c1'),st())])
s+='''<p class="muted">Il calo massimo è misurato dalle aperture giornaliere interne al periodo. L’attesa è il massimo numero di sedute trascorse dall’ultimo picco, includendo il passato dal 2020.</p>
<h3>Andamento a fine mese, base 100 alla prima apertura del 2022</h3><p class="muted"><b style="color:#133c54">Z in blu</b>, <b style="color:#b65522">AK in arancio</b>, <b style="color:#00866d">ZK in verde tratteggiato</b>. Fasce verdi sui mesi di stallo. Le scale dei mercati sono diverse.</p>'''
s+=''.join('<b>'+m+'</b>'+trace(m) for m in markets)
s+='''<h3>I 22 mesi ordinari di TR del 2022–2023</h3>
<p>Usando la classificazione storica di OP1, Z rende −5,25%, AK −13,01% e ZK −3,04%. ZK avrebbe recuperato 2,21 punti, circa 221 € su 10.000 €. Sono date ricostruite a posteriori escludendo i due rialzi di almeno il 10%. Non sono il segnale di attivazione di OP3.</p>'''
s+=det('Mesi ordinari del 2022–2024 nei tre cataloghi',sums(phase='ordinari')+'<p class="muted">Il limite convenzionale del 10% viene usato esclusivamente per confrontarsi con OP1.</p>')
sec('conti','04 · Conti continui','I risultati dell’intero triennio',s)
s='''<p>Ogni catalogo è stato suddiviso 15 volte in due metà complementari, comprese le relative stime di Z, del numero di ETF e delle date di intervento. Le 90 metà si sovrappongono. La mediana esprime il vantaggio rispetto al rispettivo Z, in punti di rendimento composto.</p>'''
s+=table('Area|AK sopra Z|Mediana AK|K libero sopra due¹|ZK sopra Z|Mediana ZK|ZK senza tre mesi',[(a.area,count(a.vantaggi),pt(a.mediana),count(b.vantaggi),count(c.vantaggi),pt(c.mediana),count(c.senza3)) for a,b,c in zip(rows('meta',sc='c1',fase='stallo',metodo='AK',rif='Z'),rows('meta',sc='c1',fase='stallo',metodo='AK',rif='A2'),rows('meta_stress',sc='c1',fase='stallo',metodo='ZK'))])
s+='<p class="muted">¹ AK confrontato con A2, a graduatoria fissa. Il controllo di concentrazione elimina i tre migliori mesi di rendimento logaritmico relativo di ciascun paniere, anche quando il risultato iniziale è sfavorevole. Si tratta di una diagnosi retrospettiva.</p>'
s+='<h3>Differenza rispetto a Z negli stalli, in punti</h3>'
s+=table('Area|Regola|Base c1|Ritardo c2|Stress s1|Stress s2|c1 senza 3 mesi|Banda 95% c1',[(m,k,*[pt(v.extra) for v in group],pt(group[0].senza3),bounds(ci.inf,ci.sup)) for k in ['AK','ZK'] for i,m in enumerate(markets) for group in [[list(res(s=sc) if k=='AK' else st(s=sc))[i] for sc in ('c1','c2','s1','s2')]] for ci in [list(rows('intervalli',metodo='AK',rif='Z',fase='stallo',blocco=6) if k=='AK' else rows('intervalli_extra',metodo='ZK',blocco=6))[i]]])
s+='''<aside class="w">Il vantaggio di ZK negli stalli europei è positivo in tutti e quattro gli scenari, ma si inverte togliendo i tre mesi più favorevoli. Nelle metà europee migliora soltanto 10 volte su 30. Le bande al 95% di AK e ZK comprendono lo zero.</aside>
<h3>Riscontro da gennaio 2025 a ottobre 2026</h3>'''+sums('2025-26')+'''<p>Il confronto riguarda solo cinque mesi TR e quattro EU. Il catalogo USA intero non ha date di stallo secondo la definizione fissata. I trattini indicano assenza di confronto. Queste date erano già note al progetto.</p>'''
sec('prove','05 · Stabilità e costi','Il miglioramento si ripete nei 90 panieri?',s)
s='''<p>Abbiamo ricostruito anche un acquisto mensile indipendente, dividendo 10.000 euro per il numero scelto prima dell’apertura. Si confrontano la media disponibile, i primi titoli della lista A e gli stessi K migliori individuati a posteriori. Sono medie di rendimento mensile dopo i costi, senza stop o aggiornamenti inframensili.</p>'''
s+=table('Area|Date complete|Media ETF|Scelti|Migliori K ex post|Quota del margine|Scelti, tutte le date¹',[(r.area,count(r.comparabili,r.n),pct(r.media),pct(r.scelta),pct(r.migliori),pct(r.cattura),pct(r.esito_teorico)) for r in rows('opportunita',gruppo='FULL')])
s+='''<p class="muted">La quota del margine divide la somma dei vantaggi sulla media per la somma dei vantaggi della migliore selezione sulla stessa media. I mesi sono considerati solo se tutti i titoli scelti sono entrati e l’uscita è misurabile. ¹ Nella verifica estesa un acquisto mancato resta in liquidità locale, una vendita incompleta è valorizzata all’apertura con costi teorici. Il cambio in euro può incidere anche sulla cassa.</p>
<p>Su TR questa esclusione cambia il segno della media della selezione. Il migliore paniere a posteriori è un riferimento teorico, conoscibile solo alla fine. Le opportunità così misurate non sono un guadagno che si possa attribuire alla strategia di Z.</p>'''
sec('teoria','06 · Diagnosi a parità di numero','Quanto offrivano gli ETF nel mese?',s)
s='<p>Le righe dei mesi attivi mostrano il numero di ETF pianificato e gli esiti alla prima apertura del mese successivo. Il trattino segnala il ritorno al piano ordinario. I confronti delle metà riguardano il triennio 2022–2024.</p>'
for m in markets:
    df=wk(m)
    s+=det(m+' · 58 decisioni mensili',table('Mese|Età in sedute|Media passata|K|Z|AK|ZK|AK meno Z|ZK meno Z',[(r.mese,r.eta,num(r.media_eta),r.K if r.stallo else '—',pct(r.Z),pct(r.AK),pct(r.ZK),pt(r.AK-r.Z),pt(r.ZK-r.Z)) for r in df.itertuples()],3))
    pan=files['panieri'].query("area==@m and periodo=='2022-24'").copy()
    zk=files['dettaglio_ZK'].query("area==@m and periodo=='2022-24'")
    a=pan.merge(zk[['gruppo','ZK','solo_ZK']],on='gruppo',validate='one_to_one')
    assert len(a)==30
    s+=det(m+' · 30 panieri',table('Metà|Stalli|Z|AK|ZK|AK meno Z|ZK meno Z|AK meno Z triennio',[(r.gruppo,r.n,pct(r.base),pct(r.nuovo),pct(r.ZK),pt(r.extra),pt(r.solo_ZK),pt(r.delta_tot)) for r in a.itertuples()]))
sec('dati','07 · Dettaglio consultabile','Esamina ogni decisione e ciascun paniere',s)
s='''<h3>Che cosa ha deciso il modello?</h3>
<p>Per ciascun mese e paniere il modello sceglie il numero di posizioni con un unico criterio. Gli ETF sono ordinati dando precedenza ai gruppi dei titolari attivi di Z presenti nel catalogo idoneo, poi al punteggio R di OP2. Si valuta ogni prefisso della graduatoria fino alla disponibilità delle quote intere. La graduatoria considera un rappresentante per gruppo W17. Il primo ETF di un gruppo può differire dalla linea di Z. L’insieme degli ETF e la liquidità sono ricostruiti, con possibile distorsione da sopravvivenza.</p>
<p>Per ogni data storica si misura come varia il rendimento netto al variare del logaritmo negativo del rango standardizzato. Solo i mesi già chiusi alimentano la stima, escluso quello in scadenza. La pendenza positiva media è ridotta col fattore b²/(b² + errore standard²). La stima del beneficio è ridotta della metà della varianza prevista, compresa l’incertezza della pendenza, e dei costi della rotazione del piano mensile. Si massimizza questa approssimazione della crescita logaritmica. I costi preventivi si riferiscono ai pesi obiettivo su 10.000 euro. Il conto usa i suoi ordini effettivi e il capitale disponibile.</p>
<p>La covarianza usa 63 sedute riportate a 21. Gli intervalli di 5, 21 e 63 sedute e il calendario mensile mantengono il confronto con OP2. La famiglia di modelli, la forma della graduatoria, l’obiettivo e la definizione di stallo sono scelte di ricerca comuni alle tre aree. Non sono state selezionate sui rendimenti di questo confronto.</p>
<h3>Come si eseguono gli ordini?</h3>
<p>Motore X8 con protezioni E/J ed estensione della lista attiva. In c1 e c2, esecuzione a una e due sedute, costo di 15 punti base più un’unità monetaria locale per ordine, 10 punti base sullo stop e limite al 10% del minore fra volume mediano precedente e volume giornaliero. Negli stress s1 e s2, 30 punti base più uno, 50 punti base sullo stop, volume all’1%. Quote intere, obiettivo al 95% del capitale per l’esposizione pianificata e acquisto entro il 102% della chiusura precedente. Il volume della giornata serve a simulare l’esecuzione, non a scegliere. Cambio TC09. Esclusi imposte, costi specifici di cambio e remunerazione della cassa. Disponibilità sul broker storico e volumi esatti d’asta non certificati.</p>
<h3>Qual è la forza delle prove?</h3>
<p>4.999 ricampionamenti circolari sincronizzati sulle 36 date, a blocchi di tre e sei mesi. La tabella riporta quelli di sei. Le bande sono simultanee fra aree per singolo confronto. Non correggono la scelta successiva di ZK. I mesi inattivi contribuiscono zero al confronto degli stalli. La procedura non riaddestra i modelli. Un solo episodio USA, due TR e tre EU limitano l’inferenza. I panieri sovrapposti non sono prove indipendenti.</p>
<p>Verificate 5.394 decisioni mensili, 102 controlli di prefisso per tre graduatorie, 372 repliche del riferimento e riconciliazione di ordini e cassa. Seconda esecuzione da nove archivi con tutte le 26 tabelle di calcolo e i 388 file privati identici. La tabella di dettaglio ZK per la consultazione è estratta dai risultati verificati. La replica conferma i calcoli sullo stesso ambiente, senza fornire nuove osservazioni di mercato.</p>
<aside><b>Decisione di ricerca.</b> Conservare Z. Per una verifica prospettica mantenere separata la scelta del numero dagli aggiornamenti dei titoli e dei pesi di Z. Non scegliere retrospettivamente una variante per mercato.</aside>'''
sec('metodo','08 · Metodo e limiti','Come interpretare la prova',s)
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
assert not c.stack and c.ids==c.links and len(c.ids)==8 and c.charts==4 and c.tables>=18
target=Path(sys.argv[1] if len(sys.argv)>1 else 'Perseo_OP3.html')
target.write_text(html)
print(c.tables,'tabelle,',c.charts,'grafici, collegamenti verificati')
