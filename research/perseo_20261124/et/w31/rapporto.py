from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W31')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W31.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W31 | Esposizione e liquidità')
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
    txt(40,39,'PERSEO   /   ETF      +      W31     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W31      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  8',8.7,'b',sea,True)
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
full=read('cataloghi');base=full.query("scenario=='vigilia'").set_index(['area','metodo'])
pan=read('panieri')
curves=read('percorsi')
areas=['TR','USA','EU'];focus=dict(TR='CODA',USA='RECUP',EU='GRADI')
def pct(x):return fmt(x)+'%'
def line(x,y,x1,y1,color=rule,width=.65):
    c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,h-y,x1,h-y1)
def box(y,label,t,height=72):
    rect(40,y,515,height,light);rect(40,y,3,height,sea)
    txt(53,y+19,label,10.5,'b',sea)
    assert par(y+37,t,9.9,53,489,14)<=y+height-5
def wrap(y,t,limit,sz=10.4):assert par(y,t,sz)<=limit,t
from sintesi import metodi
base=full.query("scenario=='vigilia' and periodo=='intero'").set_index(['area','metodo'])
sub=pan.query("scenario=='vigilia' and periodo=='intero'").set_index(['area','metodo'])
def delta(v):return fmt(v,True) if abs(v)>=.005 else '0,00'
def textblock(y,k,msg,offset=113):
    txt(40,y,k,10.3,'b',sea)
    return par(y,msg,10.3,40+offset,515-offset,14)
def getcell(m,k,periodo='intero',scenario='vigilia'):
    return full[(full.area==m)&(full.metodo==k)&(full.periodo==periodo)&(full.scenario==scenario)].iloc[0]
frame(1,'ESITO','Quando vale la pena restare liquidi?')
wrap(114,'Su TR il filtro più selettivo migliora la crescita su 82 mesi. Quasi tutto il suo vantaggio deriva da una sola settimana. Il filtro che scatta a ogni previsione negativa perde invece numerosi rimbalzi.',153,11.1)
title(188,'Dal 2 gennaio 2020 alla chiusura del test di ottobre 2026')
rows=[]
for m in areas:
    for k in ['BP','DIRETTA','TEMPI','STOP','COSTO']:
        s=base.loc[m,k]
        rows.append([m+'   '+k,pct(s.CAGR),pct(s.maxDD),fmt(s.Sharpe),str(int(s.ordini)),format(s.saldo,',.0f').replace(',','.')+(' $' if m=='USA' else ' €')])
table(204,['Regola','CAGR','MaxDD','Sharpe','Ordini','Saldo'],rows,[48,217,300,382,455,545],21.5)
wrap(573,'10.000 unità iniziali per mercato. Importi simulati prima delle imposte, al netto degli attriti ipotizzati. MaxDD sul patrimonio alle aperture. Il CAGR annualizza il rendimento composto. Il saldo termina il 2 novembre 2026 prima degli ordini.',620,10)
wrap(643,'TEMPI modifica il rientro. STOP interviene anche sulla distanza dello stop. COSTO è la variante esplorativa che aggiunge a STOP una previsione a cinque sedute per ogni ETF. DIRETTA è la candidata di W30.',680,10)
box(699,'Decisione di ricerca','Mantenere BP come riferimento. Tra le prove di W31, TEMPI migliora il CAGR dei tre cataloghi e le due mediane appaiate di ciascuna area. Il calo massimo peggiora su TR ed EU. Nessuna promozione.',76)
c.showPage()
frame(2,'ORIZZONTE','Il periodo lungo cambia il giudizio')
wrap(113,'Lo storico operativo comune comprende 82 mesi. Con il conto TR avviato nel 2020, BP cresce del 10,40% annuo fino a fine 2023. Nei 34 mesi successivi il CAGR raggiunge il 65,41%.',154,10.9)
title(169,'Rendimento di BP per anno solare')
an=read('anni');rows=[]
for yr in range(2020,2027):
    rows.append([str(yr)+('  gen–ott' if yr==2026 else '')]+[pct(an.query("gruppo=='FULL' and area==@m and metodo=='BP' and anno==@yr").rendimento.iloc[0]) for m in areas])
table(186,['Anno','TR','USA','EU'],rows,[48,292,418,545],21)
title(392,'CAGR di BP per data di partenza')
rows=[]
for key,lab in [('intero','Gennaio 2020'),('base22','Gennaio 2022'),('base24','Gennaio 2024'),('senza26','2020–25 senza 2026')]:
    rows.append([lab]+[pct(getcell(m,'BP',key).CAGR) for m in areas])
table(407,['Periodo','TR','USA','EU'],rows,[48,292,418,545],23)
wrap(546,'Le prime tre righe ripartono ciascuna da 10.000, con lo stato dei segnali già maturato. Per questo il 65,34% su TR nella replica W30 differisce di poco dal 65,41% dello stesso tratto su conto continuo. I lotti interi e il patrimonio di partenza cambiano gli ordini.',589,10.1)
textblock(618,'Avvio','Nel 2020 votano soltanto le proposte storiche disponibili. I nove modelli Ridge entrano il 2 febbraio 2021 su TR e USA e il 2 marzo in EU. Lo stop è fisso al 5,5% prima del 2022. La previsione S11 interviene dal 2024.')
box(693,'Il drawdown europeo più profondo precede W30','BP tocca −27,10% il 30 ottobre 2020. Con una partenza da gennaio 2024 si osserva soltanto −11,41%. DIRETTA riduce questo calo recente al 9,70%, mentre sul periodo intero raggiunge −29,64%.',80)
c.showPage()
frame(3,'LIQUIDITÀ   /   21 SEDUTE','Una stima debole può precedere un rialzo')
wrap(114,'CASSA valuta ogni settimana il rendimento atteso del conto BP per le successive 21 sedute, costi ordinari inclusi. Riduce a metà l’obiettivo di REGOLA con previsione non positiva. Sotto −0,5% esce del tutto se anche la coppia e la partecipazione del mercato sono deboli.',159)
title(193,'Esiti successivi alle previsioni non positive')
t=read('previsioni');rows=[]
for m in areas:
    s=t.query("gruppo=='FULL' and classe=='non_positive' and area==@m").iloc[0]
    rows.append([m,str(int(s.settimane)),str(int(s.positive)),str(int(s.negative)),pct(s.previsione) if s.settimane else '—',pct(s.media) if s.settimane else '—'])
table(209,['Area','Segnali','Rialzi','Cali','Stima media','Esito medio'],rows,[48,167,241,308,427,545],24)
wrap(331,'Ogni catalogo ha 296 settimane di previsione con esito completo. Le osservazioni a 21 sedute si sovrappongono. Sui 38 segnali di TR il rendimento successivo mediano è +5,31%. Negli USA il filtro rimane sempre inattivo sul catalogo completo.',373,10.2)
title(410,'Costo della liquidità rispetto alla stessa base investita')
rows=[]
for m in areas:
    for k,r in [('CASSA_BP','BP'),('CASSA','REGOLA')]:
        u=base.loc[m,k];ref=base.loc[m,r]
        rows.append([m+'   '+r,pct(ref.CAGR),pct(u.CAGR),delta(u.effetto_CAGR),delta(u.effetto_maxDD)])
table(424,['Base','CAGR base','Con filtro','Δ CAGR','Δ MaxDD'],rows,[48,247,351,446,545],22)
wrap(604,'Scarti in punti percentuali contro la strategia indicata in prima colonna. Un Δ MaxDD positivo indica una perdita meno profonda. Su TR, dimezzamento ed esclusione durano rispettivamente 185 e 5 sedute. In EU il dimezzamento interessa 59 sedute.',649,10)
box(684,'Cosa indica il confronto','Applicare il filtro direttamente a BP su TR costa 6,92 punti di CAGR per 0,08 punti di perdita evitata. La previsione sul conto fatica a separare una fase di debolezza da una rotazione imminente verso posizioni più forti.',85)
c.showPage()
frame(4,'LIQUIDITÀ   /   5 SEDUTE','Uscire solo se tutti gli ETF sono deboli')
wrap(115,'W31B è una prova esplorativa successiva ai primi risultati. La variante COSTO richiede per ogni ETF attivo un rendimento stimato fra aperture inferiore a −0,35% a cinque sedute. Riesamina il veto ogni settimana e al cambio della coppia.',160)
title(190,'Quanto aggiunge il solo veto rispetto a STOP')
rows=[]
for m in areas:
    s=base.loc[m,'COSTO'];a=read('omissioni').query("scenario=='vigilia' and area==@m")
    rows.append([m,str(len(a)),str(int(a.giorni.sum())),delta(s.effetto_CAGR),delta(s.effetto_maxDD),delta(getcell(m,'COSTO','intero','ritardo').effetto_CAGR)])
table(205,['Area','Episodi','Sedute','Δ CAGR','Δ MaxDD','Δ CAGR rit.'],rows,[48,163,242,331,428,545],23)
wrap(321,'La colonna finale ritarda entrambe le strategie di una seduta. Gli episodi contano le finestre di veto con un obiettivo attivo. I giorni effettivamente senza posizioni dipendono anche dagli stop e dalla possibilità di eseguire gli ordini.',369,10)
title(402,'Un episodio rimosso alla volta, stato del conto invariato fino al segnale')
textblock(431,'TR  /  5 sedute','Dal 26 gennaio al 2 febbraio 2026, −0,15% con uscita e −8,50% senza. Eliminando solo questo veto il CAGR scende da 32,54% a 30,87%. Il guadagno del filtro dipende quasi tutto da quella settimana.')
textblock(501,'USA  /  7 casi','Sei finestre limitano le perdite. La settima, dal 27 aprile al 4 maggio 2026, fa perdere un rialzo del 5,90%. Con una seduta di ritardo il contributo annuale del veto scende da +3,63 a −0,05 punti.')
textblock(572,'EU  /  86 sedute','Un solo episodio dal 3 agosto al 1° dicembre 2020. La posizione liquida perde lo 0,17% per i costi. Restando investito, il conto guadagna il 19,56%. La regola rinnova l’uscita per quasi quattro mesi.')
box(676,'Il confronto corretto','Negli USA il MaxDD di COSTO è 3,07 punti migliore di BP. Tutto il miglioramento è già presente in STOP. Attribuirlo alla liquidità porterebbe alla conclusione sbagliata. In TR il veto aggiunge appena 0,01 punti di protezione.',90)
c.showPage()
frame(5,'GESTIONE DEL RISCHIO','Quali interventi aiutano davvero')
wrap(114,'Le regole osservano i prezzi fino alla chiusura precedente. FERMO mantiene i pesi se i nomi attivi e il budget non cambiano. Le altre modifiche di questa pagina partono da FERMO. Le differenze riportate includono anche il suo effetto rispetto a BP.',161)
title(182,'Rendimento mediano degli ETF nei cinque giorni dopo il segnale')
r=read('regimi').query("gruppo=='FULL' and sedute==5").set_index(['area','stato'])
rows=[]
for k in ['ritracciamento','inversione','capitolazione']:
    rows.append([k.capitalize()]+[pct(r.loc[(m,k),'mediana'])+'  ('+str(int(r.loc[(m,k),'casi']))+')' for m in areas])
table(198,['Stato ipotizzato','TR','USA','EU'],rows,[48,285,416,545],23)
wrap(313,'Fra parentesi il numero di osservazioni, anche sovrapposte. Un’inversione ipotizzata richiede debolezza a 21 sedute con conferma a 63 o scarsa partecipazione. In EU il 65% di questi casi precede un rialzo. La distinzione preventiva è ancora insufficiente.',353,10.1)
title(389,'Tre modi di reagire al rischio')
textblock(420,'Esposizione','COPPIA limita il capitale secondo la debolezza ponderata dei due titoli. Riduce il MaxDD di 2,18 punti TR, 1,42 USA e 1,67 EU. In EU costa 2,50 punti di crescita. Il taglio per ETF, SEPARA, peggiora il calo europeo di 0,13 punti.')
textblock(498,'Rientro','TEMPI anticipa di una seduta il rientro dopo ritracciamento o capitolazione e lo ritarda di una in inversione. Su TR dopo gli stop in ritracciamento, 5 casi su 6 rimbalzano fra la prima e la quinta apertura successiva. Sono pochi eventi.')
textblock(572,'Ingresso','GRADI2 rinvia un terzo degli aumenti deboli per due sedute, salvo recupero già avviato. In EU il MaxDD peggiora di 3,15 punti. In tutte le aree i due scarti mediani sui panieri sono negativi.')
box(670,'L’effetto della combinazione','REGOLA unisce FERMO, tagli separati, rientro dinamico e frazionamento. In TR il MaxDD passa dal 24,96% al 22,76% in valore assoluto, ma il CAGR scende dal 30,55% al 28,51%. In EU peggiorano entrambe le misure.',91)
c.showPage()
frame(6,'ROBUSTEZZA','Come cambia il risultato nei 90 panieri')
wrap(113,'Ogni barra conta quanti dei 30 panieri di un’area migliorano contemporaneamente CAGR e MaxDD rispetto a BP. Le 15 partizioni in due condividono sedute e strumenti. I risultati sono descrittivi e dipendenti.',155)
colors=[sea,'#326285',rust]
for j,m in enumerate(areas):
    x=166+137*j;txt(x,177,m,10,'b',colors[j])
for i,k in enumerate(['DIRETTA','TEMPI','STOP','REGOLA','CASSA','COSTO']):
    y=198+27*i;txt(42,y+9,k,9.7,'b')
    for j,m in enumerate(areas):
        x=166+137*j;num=int(sub.loc[m,k].entrambi)
        rect(x,y,86,10,'#E6EDEF');rect(x,y,86*num/30,10,colors[j]);txt(x+111,y+9,str(num),9.5,'b',ink,True)
title(392,'Mediana degli scarti appaiati rispetto a BP, in punti')
rows=[]
for k in ['DIRETTA','TEMPI','STOP','REGOLA','CASSA','COSTO']:
    rows.append([k]+[delta(sub.loc[m,k].dCAGR)+' / '+delta(sub.loc[m,k].dmaxDD) for m in areas])
table(409,['Regola','TR','USA','EU'],rows,[48,283,415,545],23)
wrap(595,'Il primo numero misura la crescita annua, il secondo la riduzione del calo massimo. Un valore positivo è favorevole. TEMPI è l’unica fra queste sei regole con entrambi gli scarti mediani positivi in tutte le aree. I benefici sono piccoli.',642,10.2)
box(678,'La robustezza di TR rimane il limite','Il catalogo TR completo di BP raggiunge il 30,55% annuo contro una mediana del 12,52% nelle metà. Per COSTO le mediane rispetto a BP sono −1,15 punti di CAGR e +0,78 punti di protezione. Solo 6 panieri TR su 30 migliorano entrambe le misure.',90)
c.showPage()
frame(7,'TUTTE LE PROVE','Quanto cambia rispetto a BP')
wrap(110,'Punti percentuali sull’intero periodo dei cataloghi. Valori positivi indicano più crescita annua o un calo meno profondo. Gli ultimi otto metodi sono esplorativi. Dettagli delle regole nel pacchetto.',144,10)
xx=[48,206,270,341,406,478,546];height=17.15
for i,k in enumerate(['']+metodi[1:]):
    y=154+i*height
    rect(40,y,515,height,ink if not i else '#F0F5F6' if i%2 else '#FFFFFF')
    if k in ['CASSA','CASSA_BP','TEMPI','STOP','COSTO']:rect(40,y,3,height,sea)
    if i and k=='FUORI':line(40,y,555,y,grey,.8)
    if i:
        a0=[base.loc[m,k][key] for m in areas for key in ('dCAGR','dmaxDD')]
        cells=[k]+list(map(delta,a0))
    else:cells=['Regola','TR ann.','TR DD','USA ann.','USA DD','EU ann.','EU DD']
    for j,s in enumerate(cells):
        color=('#FFFFFF' if not i else ink if not j else sea if a0[j-1]>.005 else rust if a0[j-1]<-.005 else grey)
        txt(xx[j],y+11.5,s,8.5,'b' if not i or not j else 'i',color,j>0)
wrap(729,'CASSA_BP e CASSA_DIRETTA applicano lo stesso filtro di CASSA alle rispettive basi. NOVANTA mantiene il 90% degli obiettivi di REGOLA. I nomi SENZA indicano la componente sottratta a REGOLA. Variazioni sotto 0,005 punti in valore assoluto sono visualizzate come 0,00.',774,9.8)
c.showPage()
frame(8,'PROTOCOLLO','Causalità, esecuzione e limiti')
title(125,'Due previsioni con validazione interna cronologica')
textblock(155,'21 sedute','Stima del conto BP su segnali settimanali del singolo paniere. Minimo 52 esempi maturi. Ogni mese si sceglie fra tre penalità Ridge e media storica valutando fino a 78 previsioni precedenti con esito disponibile.')
textblock(229,'5 sedute','Previsione degli ETF con peso uguale per settimana. Almeno 26 settimane mature. Fino a 52 settimane di validazione interna. Per entrambi gli orizzonti si lasciano altre cinque sedute fra fine del bersaglio e stima. Senza modello nessun veto.')
textblock(310,'Verifiche','Due implementazioni delle stime, troncamento dei dati, controllo dei titoli ammessi, delle quantità e dei saldi. I 558 confronti con W30 coincidono. In un secondo ambiente di replica sono stati confrontati 45 file sui tre cataloghi e dodici panieri.')
title(402,'Quanto conta il prezzo di esecuzione')
rows=[]
for m in areas:
    rows.append([m]+[delta(getcell(m,'COSTO','intero',sc).dCAGR) for sc in ['vigilia','ritardo','vol10','cap_rit','vol1']])
table(418,['Δ CAGR','Base','Ritardo','Limite 10%','10% e rit.','1% stress'],rows,[48,173,256,355,451,544],22)
wrap(529,'COSTO contro BP nelle stesse condizioni. Quantità intere dimensionate sul 95% alla vigilia. Un’unità per ordine, 15 punti base per lato, più 10 sugli stop. Stress all’1% con ritardo, 30 punti per lato e 50 extra sugli stop. Cassa a tasso zero. TR nominale con dividendi separati. USA ed EU rettificati.',587,10.1)
wrap(617,'32 metodi, 93 universi, 23.808 conti. Le 10.000 repliche a blocchi sincronizzati di sei mesi senza ristima coprono 600 confronti simultanei. Nessun vantaggio robusto al 95%. Le ipotesi nascono su uno storico già studiato e W31B segue la lettura dei primi esiti.',662,10.1)
box(690,'Cosa non è verificato','Nessuna anticipazione rilevata nei controlli svolti. Gli universi retrospettivi, i segnali comuni a monte, la liquidità e gli orari reali del broker limitano la generalizzazione. Nessun ordine reale. I dati non costituiscono una conferma prospettica.',84)
c.showPage()
c.save()
