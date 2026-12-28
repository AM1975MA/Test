from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W35')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W35.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W35 | Valore delle scelte e capienza')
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
    txt(40,39,'PERSEO   /   ETF      +      W35     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W35      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
    txt(555,810,str(n)+'  /  6',8.7,'b',sea,True)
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
full=read('cataloghi');base=full.query("scenario=='positivo'").set_index(['area','metodo'])
pan=read('panieri')
curves=read('percorsi')
areas=['TR','USA','EU']
def pct(x):return fmt(x)+'%'
def line(x,y,x1,y1,color=rule,width=.65):
    c.setLineWidth(width);c.setStrokeColor(HexColor(color));c.line(x,h-y,x1,h-y1)
def box(y,label,t,height=72):
    rect(40,y,515,height,light);rect(40,y,3,height,sea)
    txt(53,y+19,label,10.5,'b',sea)
    assert par(y+37,t,9.9,53,489,14)<=y+height-5
def wrap(y,t,limit,sz=10.4):assert par(y,t,sz)<=limit,t
base=full.query("scenario=='positivo' and periodo=='intero'").set_index(['area','metodo'])
sub=pan.query("scenario=='positivo' and periodo=='intero'").set_index(['area','metodo'])
def delta(v):return fmt(v,True) if abs(v)>=.005 else '0,00'
def num(x,sg=False):return format(x,'+.3f' if sg else '.3f').replace('.',',').replace('-','−')
def end():c.showPage()
def bullet(y,label,t):
    txt(40,y,label,10,'b',sea)
    assert par(y,t,10,151,404,14)<=y+32
allm=pd.concat([full.query("periodo=='intero'"),read('cataloghiB')],ignore_index=True).set_index(['area','metodo','scenario'])
def tab(y,keys,sc='positivo',markets=areas):
    rows=[]
    for m in markets:
        for k in keys:
            v=allm.loc[m,k,sc]
            rows.append([m+'  /  '+k,pct(v.CAGR),pct(v.maxDD),num(v.Calmar),num(v.Sortino)])
    table(y,['Paniere e regola','CAGR','MaxDD','Calmar','Sortino'],rows,[48,281,372,458,544],22)
frame(1,'DECISIONE','Vale la pena cambiare ETF?')
wrap(115,'Mantengo BP come riferimento. QUATTRO confronta mantenimento, riduzione, liquidità e sostituzione. Migliora il rapporto rendimento/rischio negli USA e lo peggiora su TR ed EU. Il dato più interessante su TR emerge dalla verifica esplorativa REL_R, che riduce il peso in pochi casi.',172)
title(190,'Intero periodo con limite al volume del 10% e una seduta di ritardo')
tab(205,['BP','RELATIVA','QUATTRO','REL_R'],'cap_rit')
wrap(516,'Ho messo in evidenza questa prova perché nel conto principale alcuni ordini superano il volume giornaliero registrato. Qui la quantità eseguita è limitata al 10% sia del volume storico mediano sia del volume del giorno. Il ritardo sposta il segnale di una seduta.',569,10)
box(582,'TR   /   Quanto aggiunge la nuova protezione','REL_R guadagna 3,04 punti di CAGR rispetto a BP e riduce il drawdown di 3,72 punti. Rispetto alla sua base RELATIVA, però, aggiunge solo 0,47 punti di CAGR e riduce il drawdown di 0,02 punti. La maggior parte del vantaggio viene dalla strategia preesistente.',92)
wrap(706,'Cataloghi completi, 82 mesi. Il Calmar divide il CAGR per il valore assoluto del MaxDD sulle aperture dello stesso intervallo. Il Sortino usa i ribassi rispetto a zero. Nessun tetto al 20%. I dati sono simulati al netto dei costi ipotizzati e prima delle imposte. La prova principale e il supplemento sono distinti a pagina 2.',775,9.9)
end()
frame(2,'CONFRONTI','Come cambia il risultato nei 90 panieri')
title(121,'Conto principale   /   volume positivo senza limite percentuale')
tab(135,['BP','TEMPI','QUATTRO','RELATIVA','REL_R'])
wrap(512,'TEMPI è la base della regola principale. RELATIVA usa una soglia di rimbalzo storica. REL_R aggiunge un taglio selettivo su deterioramento osservato, introdotto nel supplemento W35B dopo la lettura di W35. La prova senza limiti percentuali è un riferimento teorico.',569,10)
title(587,'Calmar e Sortino entrambi superiori a BP')
pa=pd.concat([pan.query("periodo=='intero'"),read('panieriB')]).set_index(['area','metodo','scenario'])
def wins(k,s):return [int(pa.loc[m,k,s].entrambi) for m in areas]
rr=[]
for k in ['TEMPI','RELATIVA','QUATTRO','LENTO_U','REL_R']:
    a=wins(k,'positivo')
    rr.append([k]+[str(v)+'/30' for v in a]+[str(sum(a))+'/90',str(sum(wins(k,'cap_rit')))+'/90'])
table(601,['Regola','TR','USA','EU','Totale','10% e ritardo'],rr,[48,190,260,327,420,544],20)
wrap(743,'Prime quattro colonne numeriche sul conto principale. Ultima sullo scenario di pagina 1. Le 15 ripartizioni per area producono 30 metà che condividono titoli fra diverse ripartizioni.',773,9.6)
end()
frame(3,'PUNTI 1 – 3','Che cosa riesce a prevedere il modello?')
wrap(117,'Su ogni ETF stimo il rendimento netto ipotizzando un’entrata e un’uscita su 4.750 unità. Stimo poi separatamente il guadagno e la perdita, assegnando zero al lato opposto. Confronto gli errori con quelli della media storica disponibile al momento della previsione.',169)
title(189,'Panieri su 90 con errore quadratico medio inferiore')
quality=read('qualita').query("gruppo!='FULL'").groupby(['griglia','giorni','stima']).meglio.sum()
table(202,['Orizzonte','Netto','Guadagno','Perdita','Differenza','Netto dist.'],[[str(hh)+' sedute']+[str(quality.loc['tutte',hh,k]) for k in ['netto','rialzo','perdita','differenza']]+[str(quality.loc['distanziate',hh,'netto'])] for hh in [2,5,10,21]],[48,193,288,363,451,544],24)
wrap(347,'La differenza sottrae la perdita prevista al guadagno previsto. L’ultima colonna distanzia le revisioni dello stesso ETF di almeno un orizzonte. A 21 sedute il rendimento netto batte la media in 68 panieri su 90. Sui cataloghi completi l’errore scende soltanto dell’1,53% su TR, 0,33% negli USA e 0,46% in EU.',415,10)
title(444,'Dopo una flessione osservata di almeno il 3%')
wrap(466,'Il modello stima la probabilità di recuperare entro le cinque chiusure successive il prezzo che l’ETF aveva cinque sedute prima della vigilia. Su 380 casi valutabili nei cataloghi completi la probabilità stimata resta sempre sotto il 50%.',519,10)
cp=read('coperturaB').query("gruppo=='FULL'").set_index(['area','fascia'])
def rec(m,k):
    v=cp.loc[m,k]
    return str(int(v.recuperi))+' / '+str(int(v.validi))+'    '+pct(v.quota*100)
table(536,['Mercato','Sotto la media','Sopra la media'],[[m,rec(m,'lento'),rec(m,'rapido')] for m in areas],[48,340,544],23)
box(657,'Verifica esplorativa W35B','Uso come soglia la frequenza di recupero osservata nei soli dati maturi. Escludo le previsioni pari alla soglia dalla tabella. Negli USA i recuperi sono più frequenti nel gruppo atteso in ripresa. Su TR la differenza è minore. In EU la relazione si inverte, con soli 15 casi sopra la media.',105)
end()
frame(4,'PUNTI 4 – 5','Dove si perde il vantaggio')
wrap(115,'QUATTRO usa le previsioni sui quattro orizzonti per stimare il rendimento del mantenimento, corretto per la perdita attesa rispetto alla media. La posizione debole viene ridotta o chiusa. La sostituzione richiede che un altro ETF superi sia una soglia di convenienza sia i costi del cambio.',172)
title(191,'Decisioni sulle singole posizioni attive')
ct=read('interventi').query("gruppo=='FULL' and metodo=='QUATTRO'").set_index('area')
table(204,['Area','Revisioni','Mantiene','Dimezza','Vende','Sostituisce'],[[m]+[str(int(v)) for v in ct.loc[m,['revisioni','mantiene','dimezza','vende','sostituisce']]] for m in areas],[48,186,280,368,440,545],23)
title(327,'Vantaggio medio delle sostituzioni fino alla revisione successiva')
aa=read('azioni').query("gruppo=='FULL' and orizzonte=='revisione' and azione=='scambio'").set_index('area')
line(369,342,369,444,ink)
for j,m in enumerate(areas):
    v=aa.loc[m];y=352+32*j;u=v.vantaggio_pp;col=sea if u>0 else rust
    txt(40,y+11,m,10,'b')
    txt(150,y+11,str(int(v.utili))+' utili su '+str(int(v.validi)),9,'i',grey,True)
    rect(min(369,369+u*39),y,abs(u)*39,13,col)
    txt(540,y+11,fmt(u,True)+' pp',10,'b',col,True)
wrap(471,'Confronto teorico con il mantenimento della quota iniziale, addebitando il cambio e il ritorno. Il conto effettivo comprende anche stop, arrotondamenti e cambi successivi. La regola LIBERA consente di sostituire anche un titolo senza segnale di debolezza. Su TR genera 280 sostituzioni programmate, 1.180 eseguiti e un MaxDD del −63,49%.',536,10)
title(562,'Calmar sul conto principale   /   pesi e regole')
def ratio(y,ks):
    table(y,['Regola','TR','USA','EU'],[[k]+[num(allm.loc[m,k,'positivo'].Calmar) for m in areas] for k in ks],[48,260,404,545],19)
ratio(574,['TEMPI','META','CASSA','CONTINUA','ADATTA','CRESCITA'])
wrap(730,'META dimezza e CASSA vende la quota debole. CONTINUA modula il peso e consente il cambio. ADATTA sceglie sul passato combinando Calmar e Sortino. CRESCITA usa il CAGR. In TR e USA la scelta sul solo CAGR dà un Calmar superiore a quella combinata.',775,9.5)
end()
frame(5,'PUNTO 6','Quanta liquidità era davvero disponibile?')
wrap(117,'Il volume positivo impedisce un eseguito su una giornata priva di scambi registrati. Rimane possibile simulare più quote di quelle scambiate. Per questo confronto il conto principale con capienza, ritardo e maggiori costi.',169)
title(193,'Singoli eseguiti superiori all’intero volume giornaliero')
cap=pd.concat([read('capienza'),read('capienzaB')]).query("gruppo=='FULL'").set_index(['area','metodo'])
def orders(m,k):
    a=cap.loc[m,k];return str(int(a.oltre100))+' su '+str(int(a.ordini))
table(205,['Metodo','TR','USA','EU'],[[k]+[orders(m,k) for m in areas] for k in ['BP','QUATTRO','REL_R']],[48,258,399,545],24)
title(336,'Sensibilità su TR   /   Calmar')
labels=['Volume positivo','Ritardo di una seduta','Limite 10%','Limite 10% e ritardo','Limite 1% e costi alti¹']
table(350,['Scenario','BP','TEMPI','RELATIVA','QUATTRO','REL_R'],[[lab]+[num(allm.loc['TR',k,sc].Calmar) for k in ['BP','TEMPI','RELATIVA','QUATTRO','REL_R']] for sc,lab in zip(['positivo','ritardo','vol10','cap_rit','vol1'],labels)],[48,238,306,395,479,545],23)
wrap(509,'¹ Anche una seduta di ritardo, 30 punti base per lato e 50 extra sugli stop. Con questo stress il CAGR TR di REL_R scende al 9,19% e il MaxDD arriva a −29,22%. Il volume giornaliero da solo non prova la disponibilità all’apertura.',559,9.9)
title(588,'La verifica più severa per la nuova regola')
wrap(612,'LENTO_U dimezza dopo un ribasso già osservato se la probabilità di recupero è sotto la media storica e il valore economico è negativo. REL_R applica lo stesso limite a RELATIVA. Cambiano dieci decisioni su TR, tre negli USA e una in EU.',661,10)
box(676,'Un solo intervento può cambiare il giudizio','Con il solo limite del 10%, il vantaggio TR di REL_R rispetto a BP è +0,064 di Calmar. Escludendo il taglio del 16 dicembre 2024 scende a −0,003. Con limite e ritardo, l’esclusione di un singolo intervento può annullare il vantaggio rispetto a RELATIVA.',97)
end()
frame(6,'METODO','Controlli e decisione finale')
wrap(116,'Dal 2 gennaio 2020 a ottobre 2026 con saldo all’apertura del 2 novembre prima degli ordini. Cataloghi di 1.848 ETF TR, 76 USA e 159 EU, più 90 metà. Capitale 10.000, impiego obiettivo al 95%, quote intere calcolate alla vigilia. TR nominale con dividendi separati in euro, USA ed EU rettificati in dollari ed euro.',181,10)
title(202,'Walk forward annidato e contabilità')
bullet(227,'Stime','13 obiettivi per area e partizione, 90.465 stime mensili. Almeno 26 settimane mature, poi da 13 a 52 errori interni per scegliere fra tre penalità Ridge e la media. Distacco minimo di cinque sedute dopo ciascun esito.')
bullet(290,'Decisioni','Selezione su 24–36 mesi di percorsi già simulati, inclusa la versione ritardata. Distacco minimo di 18 sedute. Verificate 10.602 scelte e ricostruite separatamente le azioni QUATTRO.')
bullet(351,'Esecuzione','1 per ordine e 15 punti base per lato, più 10 sugli stop. Verifica delle capienze per giorno e titolo. Il volume corrente interviene solo nella simulazione dei riempimenti. Saldi alle aperture, liquidità a rendimento zero.')
bullet(413,'Repliche','18.228 simulazioni principali e 4.557 supplementari. Verificati 627 prefissi di saldi e ordini e 1.395 confronti con W34 sotto limiti di volume. Ricalcolo separato identico su tre cataloghi e sei metà per W35.')
title(484,'Quanto è stabile il risultato?')
wrap(508,'Su TR il Calmar di QUATTRO supera BP nel 2020–23 (0,475 contro 0,423) e scende sotto BP nel 2024–26 (2,426 contro 2,605). Il miglioramento congiunto di Calmar e Sortino ricorre in 20 finestre di 36 mesi su 47 su TR, 39 negli USA e 36 in EU. Le finestre si sovrappongono.',573,10)
wrap(589,'10.000 ricampionamenti sincronizzati su blocchi di sei mesi senza ristima. Gli intervalli simultanei al 95% includono lo zero per QUATTRO contro BP in ogni area. Anche il beneficio di REL_R su TR è incerto, da −0,453 a +0,694 di Calmar nel supplemento analizzato separatamente.',648,10)
box(663,'La prossima verifica richiede nuove osservazioni','Nessuna anticipazione rilevata nei controlli svolti. Restano storico riutilizzato, universi ricostruiti, fonti U109, F7 e U76 parzialmente verificabili e disponibilità del broker ignota. Mantenere BP come riferimento e confrontare REL_R con RELATIVA su date intatte e con dati di esecuzione.',106)
end()
c.save()
