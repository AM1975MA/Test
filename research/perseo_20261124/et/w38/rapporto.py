from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W38')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W38.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W38 | Conviene sostituire un ETF?')
c.setAuthor('Perseo ETF')
ink='#152D3D';sea='#006964';light='#E8F4F1';grey='#425D6B';rule='#D6E3E4';rust='#993D1F'
def rect(x,y,l,t,color):
    c.setFillColor(HexColor(color));c.rect(x,h-y-t,l,t,fill=1,stroke=0)
def txt(x,y,t,z=10,f='i',clr=ink,right=False):
    c.setFillColor(HexColor(clr));c.setFont(f,z)
    if right:x-=pdfmetrics.stringWidth(t,f,z)
    assert x>20 and x+pdfmetrics.stringWidth(t,f,z)<w-20,(x,t)
    c.drawString(x,h-y,t)
def par(y,t,size=10.4,x=40,width=515,dy=15,color=ink):
    line=''
    for word in t.split():
        trial=(line+' '+word).strip()
        if pdfmetrics.stringWidth(trial,'i',size)>width:
            txt(x,y,line,size,clr=color);line=word;y+=dy
        else:line=trial
    txt(x,y,line,size,clr=color)
    return y
def frame(n,tag,title):
    rect(0,0,w,6,sea)
    txt(40,39,'PERSEO   /   ETF      +      W38     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W38      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  7',8.7,'b',sea,True)
def title(y,s):
    txt(40,y,s,13,'b',ink)
def table(y,cols,rows,xx,height=25):
    for j,row in enumerate([cols]+rows):
        yy=y+j*height
        rect(40,yy,515,height,ink if not j else ('#F0F5F6' if j%2 else '#FFFFFF'))
        prev=0
        for i,k in enumerate(row):
            size=9.5 if j else 9.0
            f='b' if not i or not j else 'i'
            width=pdfmetrics.stringWidth(k,f,size)
            assert xx[i]-(width if i else 0)>prev+4,(k,prev)
            txt(xx[i],yy+height*.5+3.4,k,size,f,'#FFFFFF' if not j else ink,i>0)
            prev=xx[i]+(width if not i else 0)
    rect(40,yy+height,515,.7,rule)
def fmt(x,sign=False):
    return (format(x,'+.2f' if sign else '.2f')).replace('.',',').replace('-','−')
read=lambda f:pd.read_csv(p/(f+'.csv'))
import numpy as np
areas=['TR','USA','EU']
def pct(x):return fmt(x)+'%'
def line(x,y,x1,y1,color=rule,width=.65):
    c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,h-y,x1,h-y1)
def box(y,label,t,height=72):
    rect(40,y,515,height,light);rect(40,y,3,height,sea)
    txt(53,y+19,label,10.5,'b',sea)
    assert par(y+37,t,9.9,53,489,14)<=y+height-5

def wrap(y,t,limit,sz=10.4):assert par(y,t,sz)<=limit,t
def num(x,sg=False):return format(x,'+.3f' if sg else '.3f').replace('.',',').replace('-','−')
def end():c.showPage()
def bullet(y,label,t):
    txt(40,y,label,10,'b',sea)
    assert par(y,t,10,151,404,14)<=y+32
A=read("cataloghi")
S=A.set_index(['area','metodo','scenario'])
pri='cap_rit'
def row(m,k,s=pri):
    return S.loc[m,k,s]
def perf(y,entries,orig='Mercato / strategia',ht=22):
    d=[]
    for label,v in entries:
        d.append([label,pct(v.CAGR),pct(v.maxDD),num(v.Calmar),num(v.Sortino)])
    table(y,[orig,'CAGR','MaxDD','Calmar','Sortino'],d,[48,285,371,458,544],ht)

T=read('panieri_intero')
def cmp(topic,label):
    d=T[(T.domanda==topic)&(T.confronto==label)]
    assert len(d)==3
    return d.set_index('area')
def win(k,ref='RELATIVA'):
    d=T[(T.domanda=='riferimento')&(T.metodo==k)&(T.base==ref)]
    assert len(d)==3
    return d.set_index('area')
def area_rows(keys):
    return [(m+'   /   '+k,row(m,k)) for m in areas for k in keys]
def bars(y,name,v):
    a,b,c,d=[int(v[k].sum()) for k in ['entrambi','peggio','pari','discordi']]
    txt(40,y+11,name,9.3,'b')
    x=180
    for z,col in zip([a,b,c,d],[sea,rust,'#A9BBC0','#DBAD5C']):
        if z:rect(x,y,252*z/90,14,col)
        x+=252*z/90
    txt(552,y+11,f'{a}  /  {b}  /  {c}  /  {d}',9.7,'b',right=True)
def legend(y):
    for x,name,col in zip([40,158,275,379],['Entrambi migliori','Entrambi peggiori','Invariati','Segni discordi o un solo cambio'],[sea,rust,'#A9BBC0','#DBAD5C']):
        rect(x,y,8,8,col);txt(x+12,y+7,name,8.2,clr=grey)
frame(1,'DECISIONE','Quando conviene sostituire un ETF?')
wrap(114,'BP resta il riferimento comune. VITA migliora il rapporto fra rendimento e drawdown su TR rispetto a RELATIVA, il piano su cui interviene. Il vantaggio dipende da poche date. Negli Stati Uniti e in Europa la modifica peggiora sia il Calmar sia il Sortino rispetto a RELATIVA.',164)
title(182,'Intero periodo   /   2 gennaio 2020 – fine ottobre 2026')
perf(197,area_rows(['BP','RELATIVA','VITA']),ht=23)
wrap(449,'CAGR e massimo drawdown alle aperture. Il Calmar divide il CAGR per il valore assoluto del drawdown massimo. Il Sortino confronta il rendimento medio con il rischio delle sedute negative. Più alti sono i due rapporti, migliore è il risultato storico.',501,9.8)
title(521,'Quante delle 90 metà migliorano entrambi i rapporti?')
for i,k in enumerate(['BP','RELATIVA','DIRETTA','REL_RINVIO']):bars(540+24*i,'VITA vs '+k,win('VITA',k))
legend(642)
box(676,'La misura decisiva è il beneficio aggiuntivo', 'Su TR VITA guadagna 1,23 punti di CAGR rispetto a RELATIVA, ma il drawdown peggiora di 0,34 punti. In EU la flessione massima si riduce di 0,60 punti al costo di 3,06 punti di CAGR. La strategia non soddisfa i criteri comuni.',88)
end()
frame(2,'PERSISTENZA  /  DETERIORAMENTO','La perdita di rango anticipa una debolezza?')
wrap(116,'L’ingresso coincide con la prima presenza continuativa nella coppia BP. Un cambio di posizione nella coppia non azzera l’età. La forza è la media dei ranghi percentili dei rendimenti a 21 e 63 sedute rispetto alle linee osservabili del singolo paniere.',165)
title(187,'1   Il vantaggio iniziale rimane informativo?')
wrap(209,'A considera forza iniziale, età e frequenza sopra il 70° percentile. B misura la variazione di rango, la distanza dalla migliore alternativa ammissibile e il rendimento recente rispetto al mercato. Si stima la probabilità di non superare la mediana nelle cinque sedute successive.',265)
b=read('brier').query('gruppo=="FULL"').set_index(['area','bersaglio'])
def f4(x):return format(x,'.4f').replace('.',',')
def brtable(y,t,l1,l2):
    rows=[]
    for m in areas:
        v=b.loc[m,t]
        rows.append([m,str(int(v.casi)),*[f4(v[k]) for k in ['minima','solo_'+l1,'solo_'+l2,'completa','no_'+l1,'no_'+l2]]])
    table(y,['Area','Casi','Base','Solo '+l1,'Solo '+l2,'Tutto','Senza '+l1,'Senza '+l2],rows,[48,134,196,264,329,393,470,545],23)
brtable(277,'sotto_mediana','A','B')
wrap(391,'Il punteggio di Brier misura l’errore quadratico delle probabilità, dando lo stesso peso a ogni data. Più basso è meglio. Una previsione costante del 50% vale 0,25. Togliere A o B riduce l’errore del modello completo in tutti e tre i cataloghi per questo bersaglio.',438,9.9)
title(467,'2   Quando un ETF perde almeno 20 punti di rango')
u=read('stati').query('gruppo=="FULL"').set_index(['area','stato'])
rows=[]
for m in areas:
    v=u.loc[m,'calo_20'];a=u.loc[m,'tutte']
    rows.append([m,str(int(v.casi)),pct(a.sotto_mediana),pct(v.sotto_mediana),pct(v.sotto_alternativa),pct(v.rendimento)])
table(483,['Area','Casi','Tutti ≤ med.','Calo ≤ med.','Calo < alt.','Rend. 5 gg'],rows,[48,139,245,342,440,545],24)
wrap(602,'Il confronto descrive le posizioni con esito disponibile. La soglia di 20 punti è stata usata per leggere i risultati e non interviene negli ordini. La prima percentuale riguarda tutte le osservazioni. Le ultime tre colonne riguardano il solo sottogruppo in calo.',655,9.9)
box(672,'Il calo di rango ha significati diversi','In EU dopo il calo l’ETF rimane sotto o alla mediana nel 59% dei casi. Negli USA succede nel 39% dei casi e il rendimento successivo medio è positivo. Lo stesso criterio di uscita nei due mercati rischia di vendere prima di un recupero.',90)
end()
frame(3,'TITOLO  /  GRUPPO','Il trend si è esaurito anche tra i vicini?')
wrap(116,'T descrive il singolo ETF con rendimento, distanza dal massimo e volatilità negativa. G descrive il suo gruppo con rendimento mediano, partecipazione al rialzo e flessione. La domanda è se l’ETF perderà valore nelle cinque sedute dall’apertura successiva.',171)
title(192,'3   Errore di Brier sulla probabilità di perdita')
brtable(207,'negativo','T','G')
wrap(324,'In EU il gruppo da solo migliora la base da 0,2503 a 0,2474. L’effetto condizionato è piccolo e cambia segno negli altri due cataloghi. Rimuovere T dal modello completo riduce l’errore in tutte e tre le aree.',371)
title(392,'Quando il titolo e il gruppo vanno in direzioni opposte')
rows=[]
for m in areas:
    for label,tag in [('ETF giù, gruppo su','titolo_giu_gruppo_su'),('ETF su, gruppo giù','titolo_su_gruppo_giu')]:
        v=u.loc[m,tag]
        rows.append([m+'   /   '+label,str(int(v.casi)),pct(v.negativo),pct(v.rendimento),pct(v.sotto_alternativa)])
table(410,['Segno nelle ultime 5 sedute','Casi','Perdite','Rend. 5 gg','Sotto alt.'],rows,[48,282,360,451,544],23)
wrap(594,'In EU la differenza tra le due situazioni è ampia, ma su meno di 60 casi per verso. I gruppi derivano dai prezzi e possono contenere strumenti molto simili. Gli episodi si sovrappongono nel tempo e non costituiscono osservazioni indipendenti.',648,9.9)
box(666,'Costruzione del gruppo alla vigilia','Fino a cinque vicini con correlazione almeno 0,35 sulle 58 variazioni precedenti le ultime cinque sedute. Almeno 40 osservazioni comuni. Con meno di tre vicini si usa un valore neutro e si registra l’assenza. Gruppo disponibile in 54.203 casi su 57.657 attivi nei 93 universi.',98)
end()
frame(4,'CONVENIENZA NETTA','Vendere, sostituire o mantenere?')
wrap(115,'VITA confronta il beneficio stimato delle due azioni su ciascuno dei due ETF. Esegue al massimo un intervento se la miglior stima supera 5 punti base del patrimonio. L’effetto scade alla prossima revisione, al massimo dopo cinque sedute. Restano attivi stop e limiti di esecuzione.',165)
title(182,'4   Effetto netto a otto sedute sui segnali selezionati')
dec=read('decisioni').query('gruppo=="FULL"').set_index(['area','tipo'])
rows=[]
for m in areas:
    for label,tag in [('Liquidità','uscita'),('Sostituzione','cambio')]:
        v=dec.loc[m,tag]
        a=[str(int(v.positivi)),fmt(v.previsto_pb,True),fmt(v.netto_pb,True),fmt(v.altra_azione_pb,True)] if v.casi else ['—']*4
        rows.append([m+'   /   '+label,str(int(v.casi)),*a])
table(198,['Scelta','Segnali','Positivi','Stima','Esito','Altra azione'],rows,[48,232,302,378,454,545],23)
wrap(384,'Stima ed esito in punti base del conto rispetto al mantenimento. L’ultima colonna simula l’altra azione sullo stesso ETF nelle stesse date. Per ciascun confronto si parte dallo stato di RELATIVA. Un punto base corrisponde a 1 su 10.000. Le medie locali non sono sommabili.',435,9.95)
title(458,'Sul conto continuo cambia anche ciò che si possiede')
ps=read('posizioni').query('ambito=="catalogo" and cambio==1').set_index(['area','detenuto'])
rows=[]
for m in areas:
    for k in (1,0):
        v=ps.loc[m,k]
        rows.append([m+'   /   '+('Già in portafoglio' if k else 'Assente'),str(int(v.n)),str(int(v.acquisti)),str(int(v.rotazioni)),fmt(v.continuo_pb,True)])
table(474,['Prima dell’ordine','Segnali','Acquisti','Rotazioni','Effetto in pb'],rows,[48,278,365,455,545],21)
box(651,'Perché distinguere nove rotazioni e quindici altri segnali su TR','Sul conto VITA, in 9 casi si vende il vecchio ETF e si compra l’alternativa. Negli altri 15 il vecchio ETF è assente e si osservano 13 acquisti. L’ultima colonna confronta il saldo a otto sedute sul percorso effettivamente simulato con quello ottenuto saltando il singolo intervento. È una diagnosi successiva al test.',113)
end()
frame(5,'ROBUSTEZZA  /  TR','Il risultato resiste alle omissioni?')
wrap(115,'Le prime sostituzioni di TR compaiono solo nel febbraio 2025. I 24 segnali riguardano 16 alternative distinte. Per misurare la concentrazione ripeto l’intero conto, eliminando a turno le istruzioni e mantenendo tutte le date di mercato.',164)
o=read('omissioni').query('area=="TR"').set_index('unita')
blocchi=read('blocchi').query('area=="TR"')
def worst(k):
    u=blocchi[blocchi.omissione==k]
    return u.loc[u.Calmar.idxmin()]
perf(185,[('RELATIVA',row('TR','RELATIVA')),('VITA',row('TR','VITA')),('Senza il 7 aprile 2025',o.loc['2025-04-07']),('Senza agosto 2025',o.loc['2025-08']),
          ('Senza la linea più scelta',worst('alternativa')),('Senza interventi 2025',worst('anno')),('Senza interventi 2026',blocchi[(blocchi.omissione=='anno')&(blocchi.indice==2026)].iloc[0])],orig='TR   /   conto ricostruito',ht=24)
wrap(400,'Il solo 7 aprile cambia il verdetto sul Calmar perché limita il drawdown. L’omissione dell’alternativa più selezionata elimina cinque interventi. Le esclusioni per anno e per identità sono controlli esplorativi aggiunti dopo i primi risultati.',451,10.1)
title(475,'La stessa politica di ordini può invertire il giudizio')
perf(492,[('RELATIVA con parziali',row('TR','RELATIVA')),('RELATIVA con rinvio',row('TR','REL_RINVIO')),
          ('VITA con parziali',row('TR','VITA')),('VITA, solo rinvio',row('TR','RINVIO')),('VITA, rinvio e ristima',row('TR','RISTIMA_RINVIO'))],orig='TR   /   esecuzione',ht=22)
box(648,'Un esempio di dipendenza fra layer','Rinviando gli acquisti troppo grandi a parità di istruzioni, il CAGR di VITA cresce al 27,25%. Quando il modello impara dagli esiti del rinvio, il CAGR scende al 26,06%. Il confronto corretto con RELATIVA al 26,50% cambia segno anche sul Calmar. Gli eseguiti del broker restano da verificare.',109)
end()
frame(6,'DIPENDENZE','Le altre scelte nascondono un vantaggio?')
wrap(115,'Per ogni domanda il controllo e il ramo modificato hanno la stessa opportunità di scegliere le impostazioni. La tabella conta le metà in cui migliorano insieme Calmar e Sortino. I 90 sottopanieri provengono da 15 divisioni in due per area e condividono titoli e date.',164)
title(182,'5   Risultati sui 90 sottopanieri')
rows=[]
for k,tag in [('A','A   Persistenza iniziale'),('B','B   Perdita di rango'),('T','T   Trend del titolo'),('G','G   Gruppo locale'),('segnali','Quattro gruppi vs base minima'),('cambio','Aggiungere la sostituzione'),('cassa','Aggiungere la liquidità'),('soglia','Soglia di 5 pb invece di zero'),('stop','Stop più stretto nello stato 1'),('attiva','Attivare il modello completo')]:
    rows.append([tag,*[str(int(cmp(k,t).entrambi.sum())) for t in ['fisso','trasferito','riesame']]])
table(200,['Effetto misurato','Fisso','Trasferito','Riesame'],rows,[48,361,456,545],22)
bullet(467,'Fisso','Si modifica una sola componente sulla configurazione di riferimento, ristimando i modelli che ne dipendono.')
bullet(510,'Trasferito','Il ramo modificato eredita dal controllo le altre impostazioni scelte nel passato disponibile per quel mese.')
bullet(553,'Riesame','I due rami scelgono separatamente la combinazione migliore sui dati interni. I conti esterni proseguono senza azzerare il capitale.')
wrap(606,'Il riesame migliora la lettura del cambio rispetto alla sola uscita, da 12 a 27 successi. Nell’attivazione completa si osservano 18 miglioramenti e 67 peggioramenti congiunti. La mediana delle differenze di Calmar resta negativa in tutte e tre le aree.',657,10)
box(676,'Il margine di 5 punti base aiuta a filtrare gli interventi','Con il riesame la soglia batte lo zero in 57 metà. Questo risponde alla domanda sulla soglia. Per giustificare l’uso della strategia serve anche battere la possibilità di lasciare invariato il piano, che qui resta preferibile.',88)
end()
frame(7,'VERIFICHE','Quanto è solida la conclusione?')
title(121,'VITA rispetto a RELATIVA   /   scarto del Calmar')
ci=read('intervalli').query('mesi==6 and metrica=="Calmar" and ambito=="catalogo" and base=="RELATIVA"').set_index('area')
mob=read('mobili').query('metodo=="VITA" and base=="RELATIVA"').set_index('area')
rows=[]
for m in areas:
    a=ci.loc[m];v=win('VITA').loc[m]
    rows.append([m,num(a.scarto,True),num(a.sim_inf,True)+'  /  '+num(a.sim_sup,True),num(v.med_Calmar,True),str(int(v.entrambi))+' / 30',str(int(mob.loc[m].entrambi))+' / 47'])
table(139,['Area','Scarto','Limiti simultanei 95%','Mediana 30','Metà +','Finestre +'],rows,[48,156,307,407,470,545],24)
wrap(259,'Le ultime due colonne richiedono anche un Sortino migliore. Finestre mobili di 36 mesi sovrapposte. Intervalli su 24 confronti con 10.000 ricampionamenti sincronizzati a blocchi circolari di 6 mesi, anche 3 e 12 in archivio. I modelli restano fissi nel ricampionamento.',313,9.9)
title(332,'Come è stata separata la decisione dalla verifica')
bullet(358,'Informazione','Dati fino alla chiusura precedente. Pesi e alternativa già fissati. Esiti economici a otto sedute e almeno altre cinque di distacco, anche per i bersagli più brevi.')
bullet(413,'Stima','Ogni mese, almeno 26 date mature. Scelta per bersaglio fra tre regressioni Ridge, media e costante sulle ultime 13–52 date già previste. All’avvio si usa Ridge 100.')
bullet(467,'Portafoglio','588 configurazioni per universo. Dopo 25 mesi iniziali, scelta su 24–36 mesi con ultimo mese escluso. Punteggio Calmar più metà Sortino, ciascun rapporto limitato tra −5 e +5.')
bullet(521,'Riproducibilità','6.975 conti ricalcolati, 1.116 impronte coincidenti con W37, 5.766 verifiche di ordini e saldi a 48 mesi. Nessuna anticipazione rilevata nei controlli sul nuovo calcolo.')
bullet(576,'Esecuzione','Capitale 10.000, 95% investibile, quote intere. Costo 1 per ordine, 15 pb per lato, 10 extra sugli stop. Limite 10%, ritardo di una seduta. Cassa infruttifera e valori prima delle imposte.')
box(643,'Limiti e prossimo quesito','Lo storico è già stato esplorato. Gli universi sono ricostruiti, le fonti U109, F7 e U76 sono verificabili solo in parte e mancano book ed eseguiti TR. Le prove non certificano la resa futura. La prossima verifica dovrebbe separare la decisione di vendere una posizione detenuta dalla scelta di un nuovo acquisto, tenendo conto dei costi di rientro.',120)
end()
c.save()
