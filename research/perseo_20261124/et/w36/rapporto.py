from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W36')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W36.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W36 | Quando conviene intervenire')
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
    txt(40,39,'PERSEO   /   ETF      +      W36     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W36      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  9',8.7,'b',sea,True)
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
A=read('cataloghi');B=read('cataloghiB')
S=pd.concat([A,B]).set_index(['area','metodo','scenario'])
pri='cap_rit'
def row(m,k,s=pri):
    return S.loc[m,k,s]
def perf(y,entries,orig='Mercato / strategia',ht=22):
    d=[]
    for label,v in entries:
        d.append([label,pct(v.CAGR),pct(v.maxDD),num(v.Calmar),num(v.Sortino)])
    table(y,[orig,'CAGR','MaxDD','Calmar','Sortino'],d,[48,285,371,458,544],ht)
def markets(ks):
    return [(m+'  /  '+k,row(m,k)) for m in areas for k in ks]
T=pd.concat([read('panieri_'+m) for m in areas])
E=read('contributi')
Q=pd.concat([read('qualita_'+m) for m in areas])
pos=read('posizioni');cal=read('calibrazione')
def hilo(t):
    return t.query("gruppo!='FULL'")
def bar(y,label,v,n=90):
    txt(40,y+11,label,10,'b')
    rect(220,y,259,13,light);rect(220,y,259*v/n,13,sea)
    txt(550,y+11,f'{v} / {n}',10,'b',right=True)
def count(k,ctrl='BP'):
    v=T.query("scenario=='cap_rit' and metodo==@k and base==@ctrl").set_index('area')
    return [int(v.loc[m,'migliorano']) for m in areas]
def group(k):return E[E.confronto==k].set_index('area')
frame(1,'DECISIONE','Quando vale la pena intervenire?')
wrap(115,'Mantengo BP come riferimento. INSIEME migliora il rapporto rendimento/rischio rispetto a BP su TR e USA, ma lo peggiora in EU. Rispetto a RELATIVA il Calmar diminuisce in tutti e tre i cataloghi.',166)
title(182,'Intero periodo con capienza del 10% e una seduta di ritardo')
perf(198,markets(['BP','RELATIVA','REL_R','MEDIA_D','INSIEME']),ht=20)
wrap(544,'RELATIVA è la base degli interventi. REL_R aggiunge la protezione esplorativa di W35B. MEDIA_D combina Ridge e rete temporale con una soglia dinamica e una correzione per il rischio. INSIEME aggiunge la riduzione selettiva della posizione più esposta al rischio della coppia.',602,10)
box(618,'Il punto decisivo per TR','Su TR INSIEME guadagna 2,40 punti di CAGR rispetto a BP e riduce il MaxDD di 2,86 punti. Rispetto a RELATIVA perde 0,18 punti annui e aumenta il calo massimo di 0,84 punti. Il contributo aggiuntivo della nuova regola va misurato su questa seconda differenza.',98)
wrap(742,'Simulazioni a costi inclusi, prima delle imposte. Saldi alle aperture. I limiti dei dati di esecuzione e del campione sono a pagina 7. Le estensioni W36B e W36C alle pagine 5, 8 e 9 sono esplorative.',782,9.3)
end()
frame(2,'ROBUSTEZZA','Quanto si ripete il risultato?')
wrap(116,'Per ogni area ci sono 15 divisioni in due metà. Conto un successo quando sia Calmar sia Sortino superano quelli del confronto sulla stessa metà e nelle stesse sedute. I panieri condividono titoli e shock di mercato.',163)
title(184,'Successi congiunti rispetto a BP, su 30 metà per area')
rows=[]
for k in ['TEMPI','RELATIVA','REL_R','PURO','FISSA','DINAMICA','QUANTILI','RETE','MEDIA_D','SECONDA','INSIEME']:
    x=count(k);y=sum(count(k,'RELATIVA')) if k!='RELATIVA' else None
    rows.append([k,*map(str,x),str(sum(x))+'/90','—' if y is None else str(y)+'/90'])
table(201,['Strategia','TR','USA','EU','Totale','vs RELATIVA'],rows,[48,199,261,321,410,544],20.5)
wrap(467,'L’ultima colonna cambia solo il riferimento. SECONDA dimezza il secondo ETF quando la coppia è molto correlata. Supera il Calmar di BP nei tre cataloghi, ma le mediane delle differenze sono negative in USA ed EU.',517,10)
title(546,'INSIEME nelle 47 finestre mobili di 36 mesi')
win=read('mobili').query("metodo=='INSIEME' and base=='BP'").set_index('area')
for j,m in enumerate(areas):bar(568+27*j,m,int(win.loc[m,'entrambi']),47)
box(671,'La fragilità europea si vede già prima del 2024','Tra 2020 e 2023 INSIEME in EU registra un CAGR del 3,20% e un MaxDD del −25,42%. Dal 2024 a ottobre 2026 passa al 22,07% e al −11,37%. Le finestre mobili si sovrappongono e non costituiscono 47 prove indipendenti.',99)
end()
frame(3,'DECISIONI E COSTI','Quali interventi conviene evitare?')
wrap(115,'Per ogni ETF ammissibile stimo il risultato incrementale a cinque sedute rispetto al mantenimento. Il confronto teorico include il ritorno alla posizione di partenza. Nel conto si ricalcolano i movimenti effettivi, inclusi stop, nuove revisioni e quote intere.',168)
title(188,'Decisioni sul catalogo TR e valore delle proposte rifiutate')
t=read('proposte').query("area=='TR' and gruppo=='FULL'")
rows=[]
for k,l in [('PURO','Nessuna soglia'),('FISSA','Soglia fissa'),('DINAMICA','Soglia dinamica')]:
    a=t[(t.metodo==k)&(t.rifiutate==0)].iloc[0];b=t[(t.metodo==k)&(t.rifiutate==1)]
    rows.append([l,str(int(a.valutabili)),fmt(a.media_pp,True),str(int(b.valutabili.sum())),fmt(b.media_pp.iloc[0],True) if len(b) else '—',str(int(row('TR',k).ordini))])
table(203,['Regola','Casi','Esito','Rifiuti','Esito rifiuti','Eseguiti'],rows,[48,227,290,353,455,545],23)
wrap(315,'Esiti in punti percentuali sulla singola quota, prima del ritardo, solo casi valutabili. Valore negativo nei rifiuti significa che intervenire sarebbe stato peggio. Le esecuzioni del conto comprendono l’intera strategia.',368,9.9)
title(394,'Quanto aiuta la zona di non intervento?')
for j,(k,l) in enumerate([('FISSA-PURO','Fissa contro nessuna'),('DINAMICA-PURO','Dinamica contro nessuna'),('DINAMICA-FISSA','Dinamica contro fissa')]):bar(413+28*j,l,int(group(k).entrambi.sum()))
wrap(515,'La soglia fissa richiede 0,20 punti di vantaggio oltre ai costi stimati. Quella dinamica aumenta con incertezza, scarsa liquidità e segnale poco persistente. Nel confronto diretto la dinamica prevale in 6/30 su TR, 21/30 negli USA e 19/30 in EU.',579,10)
title(595,'Calmar con una sola azione disponibile oltre al mantenimento')
ks=['META','USCITA','ATTESA','RIENTRO','CAMBIO']
table(610,['Area','Metà','Uscita','Attesa','Rientro','Cambio'],[[m]+[num(row(m,k).Calmar) for k in ks] for m in areas],[48,167,250,340,442,545],21)
wrap(713,'Attesa dimezza dopo due sedute. Rientro ricompra dopo due sedute. CAMBIO si attiva una volta su TR, tre negli USA e mai in EU. Il dato europeo coincide quindi con RELATIVA.',773,9.8)
end()
frame(4,'STIME E SELEZIONE','Il modello funziona sui titoli scelti?')
wrap(115,'La rete usa dieci rendimenti consecutivi e dodici variabili di contesto. Parte da pesi casuali e aggiorna dodici unità tanh in ordine cronologico. Ogni mese si sceglie sul passato quanto avvicinare la stima alla media storica.',164)
title(186,'Metà con errore quadratico inferiore alla media passata')
def success(data,h,col,benchmark):
    g=hilo(data);g=g[g.h==h]
    return str(int((g[col]<g[benchmark]-1.e-12).sum()))+'/90'
rowlist=[]
for t in [2,5,10,21]:
    rowlist.append([str(t)]+[success(Q,t,'mse_'+k,'mse_media_storica') for k in ['ridge','rete','mix']]+[success(pos,t,'mse_'+k,'mse_media') for k in ['rete','mix']])
table(204,['Sedute','Ridge','Rete','Media¹','Rete scelte','Media scelte¹'],rowlist,[48,167,238,319,420,545],22)
wrap(335,'¹ Media fra Ridge e rete dopo la selezione interna. Prime tre misure sull’universo ammissibile, con pari peso per settimana. Ultime due sulle posizioni attive alle revisioni, incluse quelle al cambio di coppia. Cambiano anche frequenza e composizione del campione.',391,9.8)
title(417,'Copertura a cinque sedute, intervallo nominale dell’80%')
rows=[]
for m in areas:
    a=Q.query("area==@m and gruppo=='FULL' and h==5").iloc[0]
    b=pos.query("area==@m and gruppo=='FULL' and h==5").iloc[0]
    rows.append([m,str(int(a.osservazioni)),pct(a.copertura*100),str(int(b.casi)),pct(b.copertura*100)])
table(436,['Area','Casi catalogo','Copertura','Casi scelti','Copertura'],rows,[48,212,318,430,545],22)
box(553,'La probabilità di recupero richiede un riferimento comparabile','Sui soli ETF scesi di almeno il 3% in cinque sedute, la media dei due modelli batte la probabilità storica generale. Contro la frequenza calcolata sui soli casi già scesi perde su tutte le 90 metà, a ogni orizzonte. Il confronto utile è con ETF che hanno già subito il calo.',107)
wrap(688,'La rete a piena intensità viene scelta in 1.328 dei 6.913 cicli mensili, inclusi i mesi di inizializzazione nel denominatore. Su TR, a cinque sedute, la media dei modelli riduce l’errore sul catalogo dello 0,11%, mentre sulle posizioni lo aumenta dello 0,05%.',764,10.1)
end()

frame(5,'W36B   /   ESPLORAZIONE','Correggere le stime cambia il conto?')
wrap(115,'Ho aggiunto W36B dopo aver osservato la copertura insufficiente. La correzione usa gli errori maturi sulle posizioni selezionate. Per il recupero si limita alle posizioni dopo il calo. I risultati restano esplorativi sul medesimo storico.',170)
title(191,'Verifica a cinque sedute sulle posizioni attive')
rows=[]
for m in areas:
    t=cal.query("area==@m and gruppo=='FULL' and h==5").iloc[0]
    rows.append([m,pct(t.cop0*100),pct(t.cop2*100),pct(t.width0*100),pct(t.width2*100),num(t.br0),num(t.br2)])
table(210,['Area','Cop. 1','Cop. 2','Amp. 1','Amp. 2','Brier 1','Brier 2'],rows,[48,155,228,309,391,468,545],23)
wrap(321,'1 indica la stima originale, 2 quella con correzione selezionata mensilmente. Ampiezza media fra i percentili 10 e 90. Un Brier inferiore indica meno errore sulle probabilità. Recuperi valutati su 103, 108 e 58 casi con entrambe le stime disponibili.',379,9.9)
title(401,'Effetto delle due correzioni su MEDIA_D')
perf(416,markets(['MEDIA_D','CORRETTA']),ht=22)
wrap(591,'In tutte le 90 metà migliorano sia la perdita quantile a cinque sedute sia il Brier rispetto alla versione grezza. La frequenza condizionata del catalogo rimane però più accurata sul recupero nei tre cataloghi completi.',646,10.2)
box(661,'La calibrazione migliora, il contributo economico resta negativo','Con entrambe le correzioni, Calmar e Sortino migliorano insieme in 24 metà e peggiorano in 61 rispetto a MEDIA_D. Le fasce più larghe modificano sia il rischio stimato sia il margine per intervenire. W36C separa i due effetti su questo storico. Manca una verifica su date successive.',109)
end()
frame(6,'RISCHIO ED ESECUZIONE','Quanto contano la coppia e la liquidità?')
title(124,'Calmar a parità di peso totale programmato')
rows=[[m]+[num(row(m,k).Calmar) for k in ['COPPIA','PROPORZIONE','MEDIA_D','INSIEME','PARI']] for m in areas]
table(141,['Area','Coppia','Proporzione','MEDIA_D','INSIEME','Pari'],rows,[48,166,270,363,453,545],22)
wrap(249,'COPPIA riduce chi contribuisce di più alla varianza quando la dipendenza è elevata e la prospettiva del titolo è debole. PROPORZIONE e PARI ripartiscono il taglio sui due ETF, replicando i pesi totali di COPPIA e INSIEME. Le esecuzioni possono cambiare l’esposizione realizzata.',315,10)
wrap(331,'Con il filtro sulla coppia, INSIEME supera MEDIA_D su Calmar e Sortino in 23 metà e peggiora entrambi in 59. Contro PARI prevale in 46. Su TR il peso medio effettivo è 69,47% per INSIEME e 69,51% per PARI.',396,10)
title(413,'TR  /  INSIEME con lo stesso piano di investimento')
sc=[('Volume positivo','positivo'),('Ritardo di una seduta','ritardo'),('Limite del 10%','vol10'),('Limite e ritardo','cap_rit'),('Ulteriore rinvio','rinvio'),('Rinuncia','rinuncia'),('Stress 1% e costi alti','vol1')]
perf(430,[(l,row('TR','INSIEME',s)) for l,s in sc],'Condizione',20)
wrap(611,'Con limite e ritardo si prova a differire di altre due sedute al massimo gli acquisti troppo grandi rispetto alla capienza storica, oppure ad abbandonarli. Il rinvio migliora i due rapporti in 21/30 metà TR con INSIEME e 27/30 con RELATIVA. In EU diventano 10/30 e 13/30. Nelle metà USA il conto resta invariato.',683,9.9)
box(694,'La disponibilità all’apertura resta sconosciuta','I volumi giornalieri servono a simulare il riempimento. Mancano quotazioni denaro/lettera con quantità e orari della sede, oltre agli eseguiti del broker. Nessun risultato è un eseguito reale.',83)
end()
frame(7,'VERIFICA','Cosa possiamo concludere')
wrap(115,'Dal 2 gennaio 2020 a ottobre 2026 con saldo all’apertura del 2 novembre prima degli ordini. TR ha 1.848 ETF in euro nominali con dividendi separati. USA ed EU hanno 76 e 159 ETF su serie rettificate in dollari ed euro. Capitale 10.000, 95% investibile, quote intere e liquidità infruttifera.',183,10)
title(202,'Scarto di Calmar di INSIEME e intervallo simultaneo al 95%')
ic=read('intervalli').query("mesi==6 and metrica=='Calmar' and ambito=='catalogo'").set_index(['area','base'])
def ints(m,k):
    t=ic.loc[m,k]
    return num(t.scarto,True)+'   ['+num(t.sim_inf,True)+'  /  '+num(t.sim_sup,True)+']'
table(220,['Area','Rispetto a BP','Rispetto a RELATIVA'],[[m,ints(m,'BP'),ints(m,'RELATIVA')] for m in areas],[48,312,544],22)
wrap(329,'10.000 ricampionamenti appaiati per blocchi di sei mesi senza riaddestramento. Correzione congiunta per 24 confronti. Anche a tre e dodici mesi gli intervalli del Calmar sui cataloghi includono zero.',381,9.9)
def note(y,l,t):
    txt(40,y,l,10,'b',sea);assert par(y,t,9.8,150,403,13.4)<=y+43
note(408,'Annidamento','6.913 cicli mensili. Almeno 26 settimane mature, poi da 13 a 52 errori passati per selezionare la configurazione. Il modello principale separa la data del segnale e la stima di almeno 21 + 5 sedute.')
note(468,'Esecuzione','1 per ordine, 15 punti base per lato, 10 extra sugli stop. Stress con ritardo, limite dell’1%, 30 punti per lato e 50 extra. Il limite del 10% considera volume mediano passato e volume del giorno per i riempimenti.')
note(527,'Controlli','13.392 conti tra W36 e W36B. Replicati 1.860 confronti congelati e controllati 558 prefissi di conto principali. Nessuna anticipazione rilevata nei controlli. Universi retrospettivi e fonti U109/F7/U76 in parte verificabili.')
note(585,'Esclusioni','7.212 ricalcoli distinti senza singole modifiche, revisioni, mesi o trimestri. Delle 27 metà che battono RELATIVA su entrambi i rapporti, 8 restano superiori dopo ogni esclusione di una revisione.')
box(649,'Decisione e prove ancora aperte','Nessuna delle 19 nuove regole W36 supera tutti i criteri rispetto a BP. Il rinvio selettivo su TR merita una prova con dati di sede. Per Chronos-2, TimesFM 2.5 e Tiny Time Mixer sono fissate le versioni. Il campione termina prima del congelamento, quindi manca una prova prospettica dei pesi esterni.',112)
end()
frame(8,'W36C   /   DIPENDENZE','Un layer, una domanda')
wrap(114,'Una stima più prudente può pesare due volte. Una coda sinistra più negativa incoraggia a ridurre l’ETF. Un intervallo più ampio alza invece la soglia per intervenire. Per separare questi effetti ho cambiato un solo uso della stima alla volta, poi ho rivalutato gli altri layer in ciascun ramo.',177,10.3)
title(190,'TR  /  Le tre correzioni con soglia fissa o dinamica a scelta')
ccc=read('cataloghiC');cc=read('panieriC')
def cr(m,k,r,period='intero'):
    return ccc.query('area==@m and domanda==@k and variante==@r and periodo==@period').iloc[0]
def csum(k,r,period='intero'):
    return cc.query('domanda==@k and metodo==@r and periodo==@period')
perf(207,[(name,cr('TR','tre_libera',r)) for name,r in [('Senza correzioni','base'),('Scelte ereditate','trasferito'),('Scelte rivalutate','rivalutato')]],'Configurazione',23)
wrap(321,'Le correzioni riguardano il rischio di coda, l’ampiezza usata nella soglia dinamica e la probabilità di recupero. Nel secondo conto mantengo le altre scelte del primo. Nel terzo le ricalcolo dal passato. In 25 dei 57 mesi di selezione le impostazioni del secondo e del terzo conto divergono.',395,10)
title(407,'Differenza di Calmar dopo la rivalutazione dei due rami')
rows=[]
for k,lab in [('coda','Solo coda'),('ampiezza','Solo ampiezza'),('recupero','Solo recupero'),('tre','Tre, soglia dinamica'),('tre_libera','Tre, soglia a scelta'),('coppia','Rischio di coppia'),('stop','Stop più stretto'),('rinvio','Rinvio acquisti'),('soglia','Dinamica vs fissa'),('azioni','Azioni attive'),('tempi','TEMPI vs BP'),('relativa','RELATIVA vs TEMPI')]:
    v=csum(k,'rivalutato').set_index('area')
    rows.append([lab,*[num(v.loc[m,'Calmar'],True) for m in areas],str(v.entrambi.sum()),str(v.peggio.sum())])
table(424,['Funzione','TR','USA','EU','Meglio','Peggio'],rows,[48,257,327,398,474,545],17)
wrap(663,'Meglio e Peggio contano le metà su 90 in cui Calmar e Sortino si muovono insieme. Ogni riga ha un proprio riferimento. Le differenze non si sommano.',689,9.5)
box(699,'Su TR il giudizio cambia segno','Con soglia a scelta le tre correzioni tolgono 0,062 di Calmar con le impostazioni ereditate e aggiungono 0,023 dopo il riesame. Sulle 90 metà, 12 passano da un peggioramento di entrambi i rapporti a un miglioramento di entrambi. In 7 accade il contrario.',79)
end()
frame(9,'W36C   /   CONTROLLI','Quanto regge il vantaggio su TR?')
wrap(116,'Per gli acquisti oltre la capacità prevista confronto i parziali immediati con un rinvio massimo di altre due sedute. Mantengo la stessa regola per le vendite. La tabella mostra il confronto con scelte rivalutate in entrambi i rami e il riferimento storico RELATIVA con impostazioni fisse.',176,10.1)
title(193,'TR  /  Limite del 10% e una seduta di ritardo di base')
perf(208,[(l,cr('TR','rinvio',r)) for l,r in [('RELATIVA, parziali','fisso0'),('RELATIVA, rinvio','fisso1'),('Riesame, parziali','base'),('Riesame, rinvio','rivalutato')]],'Piano',22)
title(351,'Rinvio  /  Metà con entrambi i rapporti migliori su 30')
def wc(m,method,per='intero'):
    a=csum('rinvio',method,per).set_index('area')
    return str(a.loc[m,'entrambi'])
table(368,['Area','Fisse','Ereditate','Rivalutate','Da feb. 2022¹'],[[m,wc(m,'fisso'),wc(m,'trasferito'),wc(m,'rivalutato'),wc(m,'rivalutato','dopo25')] for m in areas],[48,193,298,410,545],21)
wrap(472,'¹ Rami rivalutati. I primi 25 mesi inizializzano il confronto. Dal febbraio 2022 ogni selezione mensile usa da 24 a 36 mesi e lascia fuori l’intero mese precedente. Il saldo prosegue senza riavvio ai cambi. Negli USA i saldi dei due rami del catalogo sono uguali.',533,9.9)
title(550,'Controllo con tutte le scelte libere')
perf(565,[(m,cr(m,'scelta','libera')) for m in areas],'Catalogo',20)
wrap(665,'La selezione libera valuta 312 configurazioni per universo e massimizza il Calmar più metà Sortino, entrambi limitati a ±5. Mantiene fissi il ranking BP, gli input e i costi. Rivaluta la base, gli stop, le azioni, le correzioni, la soglia, la coppia e il rinvio.',715,9.5)
box(723,'Il riesame serve a misurare le interazioni','Il ramo libero perde CAGR rispetto a BP in tutte le aree. Verificati 3.441 percorsi esterni anche dopo il taglio dei dati futuri. W36C riusa lo storico e resta esplorativo.',59)
end()
c.save()
