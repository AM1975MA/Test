from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('F02')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_F02.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | F02 | Qlib e i primi due ETF')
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
    txt(40,39,'PERSEO   /   ETF      +      F02     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    F02      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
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
pri='centrale'
def row(m,k,s=pri):
    return S.loc[m,k,s]
def perf(y,entries,orig='Mercato / strategia',ht=22):
    d=[]
    for label,v in entries:
        d.append([label,pct(v.CAGR),pct(v.maxDD),num(v.Calmar),num(v.Sortino)])
    table(y,[orig,'CAGR','MaxDD','Calmar','Sortino'],d,[48,285,371,458,544],ht)

T=read('confronti');summ=read('ranking');q=summ[summ.periodo=='tutto'].set_index(['area','metodo'])
a=read('replica');b=read('prefissi');v=read('verifica');ee=read('intervalli')
li=read('liquidita');li=li[li.gruppo=='FULL'].set_index(['area','metodo'])
rankmeta=read('rank_meta');rankmeta=rankmeta[rankmeta.periodo=='tutto'].set_index(['area','metodo'])
def nth(x):return format(int(x),',').replace(',','.')
def rem(k,r,frame=T):
    u=frame[(frame.metodo==k)&(frame.base==r)].set_index('area').loc[areas]
    assert len(u)==3
    return [*map(int,u.entrambi),int(u.entrambi.sum()),int(u.peggio.sum())]
def count(y,lines,height=24):
    table(y,['Confronto','TR','USA','EU','Meglio','Peggio'],[[lab,*map(str,rem(i,j))] for lab,i,j in lines],[48,275,335,393,471,544],height)
def intro(n,sub,tit,t):
    frame(n,sub,tit)
    wrap(115,t,159,10.6)
def pct1(v):
    return ('%.1f'%(v*100)).replace('.',',')+'%'
intro(1,'DECISIONE','Quanto vale un ranking migliore?','BP resta il riferimento. Su TR LightGBM ordina meglio il catalogo nel suo insieme, ma Ridge sceglie una coppia con rendimenti medi a 21 sedute più alti. Il confronto sui conti include i pesi, le uscite, la liquidità e i costi di esecuzione.')
title(185,'BP replicato con Qlib   /   82 mesi, dopo i costi simulati')
perf(202,[(m,row(m,'R_C_F')) for m in areas],'Catalogo',25)
title(340,'TR   /   dalla qualità della graduatoria alla coppia')
wrap(363,'Il Rank IC misura la correlazione fra l’ordine previsto e quello osservato. Per la coppia conta il rendimento lordo medio dei soli due titoli in testa, a pesi uguali. Qui le date comuni sono 61.',402)
for jj,(name,k) in enumerate([('Ridge','R'),('Ridge + Alpha','RA'),('LightGBM','L'),('LightGBM + Alpha','LA')]):
    y=443+jj*36
    r=q.loc['TR',k];txt(40,y,name,9.3,'b')
    rect(162,y-10,115,11,'#EAF0F2');rect(162,y-10,115*r.RankIC/.1,11,grey)
    txt(319,y,num(r.RankIC),9.2,'b',grey,True)
    rect(358,y-10,142,11,'#EAF0F2');rect(358,y-10,142*r.coppia/3.3,11,sea)
    txt(554,y,pct(r.coppia),9.2,'b',sea,True)
txt(162,418,'Rank IC',9,'b',grey);txt(358,418,'Coppia a 21 sedute',9,'b',sea)
bullet(593,'Sul conto TR','Con gestione BP fissa, LightGBM arricchito riduce il MaxDD al 20,08% e migliora Calmar e Sortino. Il CAGR scende al 20,55%. Il vantaggio cambia quando si ricalibra anche il controllo.')
box(670,'Decisione per Perseo','Mantenere BP e misurare separatamente il contributo dei primi due ETF. Le date del 2020–2026 hanno già orientato la ricerca. Un confronto su date future è necessario per una conferma indipendente.',88)
end()
intro(2,'01   /   REPLICA','Come è stato verificato Qlib?','Ho riprodotto il contributo delle tre Ridge al voto di BP usando Microsoft Qlib 0.9.7. Calendario, ammissibilità, altre quattro proposte, conto e regole di esecuzione rimangono quelli di Perseo.')
title(182,'Previsioni di ranking   /   31 universi per area')
rows=[]
for m in areas:
    y=a[a.area==m]
    rows.append([m,nth(y.stime.sum()),nth(y.ETF_test.sum()),nth(y.ETF_densi.sum()),nth(y.gap.min()),nth(y.scambi.sum())])
table(201,['Area','Revisioni','ETF valutati¹','Densi¹','Distacco²','Scarti³'],rows,[48,193,289,380,472,544],24)
wrap(321,'¹ Presenze ETF per data, ripetute fra universi. ² Minimo in sedute dall’ultimo esito di training. ³ Differenze di ordinamento fra le tre Ridge di Perseo e le repliche Qlib.',370,9.7)
bullet(393,'Calendario','Conto dal 2 gennaio 2020 fino all’apertura del 2 novembre 2026 prima degli ordini. Dati di chiusura fino a t−1, istruzione t e ordine centrale t+1. Tutti gli ETF della data restano insieme.')
bullet(454,'Stima','Rendimento a 21 sedute più cinque di distacco, almeno 12 date mature. Pesi uguali fra date. Regressori centrati per data di stima. Le osservazioni più rade sono proiettate sui ranghi del gruppo denso.')
bullet(516,'Nuovo calcolo',f'Ho tolto tutti i prezzi dal 2024 in avanti e ripetuto i fit fino al 2023. Coincidono {nth(b.punteggi.sum())} punteggi sui quattro modelli. Sono invariati anche i segnali passati modificando le coppie future.')
bullet(579,'Ordini e saldi',f'BP coincide nei 93 universi in cinque scenari di esecuzione. Riconciliati {nth(v.ordini.sum())} ordini dei rami operativi centrali. Superate {nth(v.prefissi.sum())} verifiche di saldo e ordini al taglio di 48 mesi.')
box(670,'Limiti residui','Nessuna anticipazione rilevata nei passaggi controllati. Restano cataloghi ricostruiti, provenienza parziale di U109, F7 e U76, storia già esplorata e mancanza di denaro, lettera ed eseguiti reali per TR.',88)
end()
intro(3,'02–03   /   MODELLO E INFORMAZIONI','Quali modelli scelgono i primi due ETF?','Confronto fattoriale fra Ridge e LightGBM, con le nove variabili di partenza e con altre nove formule Alpha158. La copertura degli ETF resta identica nei quattro confronti. Tutte le medie della tabella usano finestre comuni complete.')
title(183,'Previsione a 21 sedute   /   prima specifica prima del voto')
models=[('R','Ridge'),('RA','Ridge + Alpha'),('L','LightGBM'),('LA','LightGBM + Alpha')]
rows=[]
for m in areas:
    for k,title0 in models:
        x=q.loc[m,k]
        rows.append([m+'   /   '+title0,nth(x.date),num(x.RankIC),pct(x.primo),pct(x.secondo),pct(x.coppia),str(int(rankmeta.loc[m,k].meglio))+'/30' if k!='R' else '—'])
table(200,['Area e modello','Date','Rank IC','Primo','Secondo','Coppia','Meglio¹'],rows,[48,228,288,348,416,480,544],22)
wrap(510,'¹ Metà con rendimento di coppia superiore a Ridge sul proprio insieme di date comuni. Le finestre possono sovrapporsi. I rendimenti sono lordi, senza stop o costi.',552,9.8)
bullet(565,'Alpha158','Media e deviazione standard dei prezzi divise per la chiusura più recente, più quota degli aumenti sulla variazione assoluta totale. Ogni statistica è calcolata a 10, 30 e 60 sedute.')
bullet(623,'Apprendimento','Gli alberi riducono l’errore interno. Su TR con Alpha158 passa da 0,993 alla prima iterazione a 0,948 alla ventiquattresima. Le iterazioni del voto sono state fissate prima del confronto.')
box(686,'Sensibilità USA','Con Alpha158, LightGBM guadagna 0,15 punti per finestra rispetto a Ridge. Togliendo il mese migliore il divario diventa −0,11 punti. Il risultato dipende dalla data.',74)
end()
intro(4,'02–03   /   CONTO','Che cosa arriva al conto?','Ogni ramo ricalcola pesi, voti e banda. Capitale 10.000, 95% investibile, quote intere, costo di 1 per ordine e 15 pb per lato, più 10 pb sugli stop. Limite di volume 10%. Risultati prima delle imposte, cassa a rendimento zero.')
title(181,'Gestione BP fissa   /   medesime regole su ogni ramo')
perf(199,[(m+'   /   '+t,row(m,k+'_C_F')) for m in areas for k,t in models],ht=21)
title(508,'Riesame separato   /   Ridge contro LightGBM arricchito')
perf(526,[(m+'   /   '+t,row(m,k+'_C_R')) for m in areas for k,t in [models[0],models[3]]],ht=20)
box(690,'Lettura di TR','Con gestione fissa LightGBM arricchito migliora i due rapporti rispetto a BP. Dopo riesame il suo Calmar scende sotto quello di Ridge e il Sortino rimane più alto. Il vantaggio dipende dalla gestione.',76)
end()

intro(5,'04   /   PRIMO E SECONDO ETF','Dove conviene cambiare il modello?','Ogni mese si sceglie fra quattro modelli per ciascun posto del voto. Contano i ranghi realizzati sulle ultime 36 revisioni ammissibili. Servono almeno 12 esiti comuni maturi. Prima di quel momento resta Ridge.')
title(185,'Gestione fissa   /   effetto sul conto rispetto a BP')
methods=[('R','Ridge'),('PRIMO','Solo primo variabile'),('SECONDO','Solo secondo variabile'),('DUE','Entrambi in sequenza')]
perf(201,[(m+'   /   '+t,row(m,k+'_C_F')) for m in areas for k,t in methods],ht=20)
title(495,'Dopo il riesame   /   entrambe le metriche migliorano?')
count(512,[(n,k+'_C_R','R_C_R') for k,n in methods[1:]],22)
wrap(619,'TR, USA ed EU riportano i casi favorevoli su 30 metà per area. Le ultime due colonne contano le metà su 90 in cui Calmar e Sortino cambiano insieme. Le restanti hanno esiti misti o pari.',660,10)
box(686,'Il posto nel ranking e il posto sul conto','Nei confronti isolati tengo l’altro nome Ridge e impongo due ETF diversi. Dopo il voto i pesi possono cambiare l’ordine. Il guadagno del primo variabile nei cataloghi USA ed EU si ritrova solo in 13 e 10 metà dopo riesame.',82)
end()
intro(6,'05   /   LIQUIDITÀ','Quando conviene lasciare libera la quota?','Per ciascuna configurazione due conti paralleli misurano il contributo della seconda posizione dopo i costi. Dal mese 26 la regola lascia libera la quota se la differenza mensile media osservata nella finestra interna è nulla o negativa.')
title(184,'Ridge   /   seconda posizione sempre ammessa o condizionata')
perf(201,[(m+'   /   '+lab,row(m,k)) for m in areas for k,lab in [('R_C_F','Coppia fissa'),('R_G_F','Filtro fisso¹'),('R_C_R','Coppia ritarata'),('R_G_R','Filtro ritarato')]],ht=20)
wrap(485,'¹ La gestione rimane quella di BP. Il filtro continua ad aggiornarsi ogni mese. I segnali sono a livello del secondo posto risultante dal voto.',521,9.7)
title(545,'Gestione BP   /   mesi di esclusione e costo dell’attesa')
rows=[]
for m in areas:
    x=li.loc[m,'R']
    rows.append([m,nth(x.veto)+'/57',nth(x.perdite_evitate),nth(x.rialzi_persi),pct(x.somma_perdite_evitate),pct(x.somma_rialzi_persi)])
table(561,['Area','Esclusi','Favorevoli','Sfavorevoli','Perdite evitate','Rialzi persi'],rows,[48,165,251,349,457,544],21)
wrap(666,'Somme aritmetiche delle differenze fra i due conti paralleli nei mesi esclusi. Le traiettorie successive possono divergere. I CAGR includono il percorso effettivo del conto con filtro.',704,9.7)
box(713,'Trasferibilità','Il beneficio iniziale in EU scompare dopo la ritaratura. Il filtro Ridge migliora insieme i due rapporti in 26 metà, li peggiora in 43 e dà esiti misti o pari nelle restanti 21.',67)
end()
intro(7,'06   /   DIPENDENZE','Quali scelte resistono al riesame?','La configurazione scelta su BP viene prima trasferita, poi ristimata in ogni ramo. La selezione usa 24–36 mesi precedenti lasciando fuori il mese più vicino. Ogni conto porta avanti cassa, inventario e stop quando cambia la regola.')
title(182,'TR   /   LightGBM con Alpha158 rispetto a Ridge')
perf(198,[(n,row('TR',k)) for k,n in [('R_C_F','Ridge fisso'),('LA_C_F','Alberi fissi'),('R_C_R','Ridge ritarato'),('LA_C_T','Alberi con gestione Ridge'),('LA_C_R','Alberi ritarati')]],ht=22)
title(366,'Ridge   /   una domanda alla volta, riesame su entrambi i lati')
count(382,[(t,'R_'+k+'1','R_'+k+'0') for k,t in zip('WESD',['Pesi pari','Esposizione al 75%','Stop più stretto','Rientro +1 seduta'])],22)
wrap(517,'Ogni riga impone una scelta e riapre le altre tre. Le prime tre colonne contano i casi favorevoli su 30, le ultime due gli esiti concordi sui 90 sottopanieri.',552,10)
title(581,'Tenuta delle due regole più frequenti   /   casi favorevoli su 90')
sens=read('stress_layer')
layers=[]
for k,t in [('W','Pesi pari'),('D','Rientro +1 seduta')]:
    layers.append([t]+[str(rem('R_'+k+'1','R_'+k+'0',sens[sens.scenario==s])[3]) for s in ['centrale','vol10','vol1','mesi_tolti']])
table(598,['Modifica','Centrale','Ordine a t','Stress 1%','Sei mesi tolti'],layers,[48,255,353,437,544],22)
box(690,'Lettura del rientro','Su TR una seduta in più porta il CAGR dal 18,84% al 20,67% e il MaxDD da −22,20% a −24,05%. Anticipando gli ordini da t+1 a t, la differenza di CAGR passa da +1,84 a −5,29 punti. Il risultato dipende dal momento di esecuzione.',82)
end()
intro(8,'06   /   AUDIT F01','Il vantaggio supera la selezione ripetuta?','La griglia comprende 336 configurazioni e 90 percorsi operativi per universo. Raggruppo le repliche identiche su tutte le aperture prima del confronto. Le 90 metà condividono titoli e date. I loro conteggi descrivono la sensibilità alla composizione.')
title(184,'Tutte le alternative   /   rendimento medio mensile contro BP')
mult=read('multipli');pb=read('pbo')
rows=[]
for m in areas:
    xx=mult.query("area==@m and L==6 and famiglia=='tutti'").iloc[0]
    yy=pb.query("area==@m and famiglia=='tutti' and tecnica=='CSCV' and criterio=='Economico'").iloc[0]
    rows.append([m,nth(yy.distinti),num(xx.p_RC),num(xx.p_SPA),pct1(yy.sotto)])
table(201,['Area','Distinti','White','Hansen','Sotto mediana'],rows,[48,211,313,413,544],23)
wrap(317,'White e Hansen riportano valori p con 4.999 repliche e blocchi medi di sei mesi. In nessun catalogo e in nessuna metà entrambi scendono al 5%, anche con blocchi di tre e dodici mesi.',357,10.1)
bullet(381,'Instabilità','L’ultima colonna misura quante volte il vincitore interno per Calmar più metà Sortino finisce sotto la mediana esterna in 70 divisioni. La CPCV a blocchi con distacco è solo diagnostica.')
title(448,'Sharpe di BP   /   sensibilità al numero di ipotesi')
prob=read('probabilita')
rows=[]
for m in areas:
    xx=prob.query("area==@m and metodo=='R_C_F' and famiglia=='tutti' and mesi==82").iloc[0]
    rows.append([m,num(xx.Sharpe),pct1(xx.PSR),pct1(xx.DSR_attivo),pct1(xx.DSR_nom),pct1(xx.DSR_con_F01)])
table(463,['Area','Sharpe','PSR','DSR attivo','DSR 426','DSR 1.454'],rows,[48,180,260,357,448,544],22)
wrap(573,'Lo Sharpe è annualizzato dai rendimenti mensili. Il PSR lo confronta con zero. Il DSR attivo stima la dipendenza dalle differenze rispetto a BP. Gli ultimi due scenari ipotizzano indipendenza, aggiungendo nell’ultimo le 1.028 etichette F01 a dispersione invariata. Il registro storico rimane incompleto.',635,9.9)
assert len(ee)==564 and (ee.sim_inf<=0).all() and (ee.sim_sup>=0).all()
box(661,'Conclusione','Tutti i 564 intervalli simultanei al 95% sulle variazioni di Calmar e Sortino includono zero. Le stime consentono anche effetti importanti nei due sensi. Conservare BP come riferimento e separare, sulle prossime date, il ranking dalla decisione di rientro.',95)
end()
c.save()
