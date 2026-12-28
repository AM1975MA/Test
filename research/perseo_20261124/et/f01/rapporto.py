from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('F01')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_F01.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | F01 | Audit della selezione')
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
    txt(40,39,'PERSEO   /   ETF      +      F01     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    F01      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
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
pri='cap_rit'
def row(m,k,s=pri):
    return S.loc[m,k,s]
def perf(y,entries,orig='Mercato / strategia',ht=22):
    d=[]
    for label,v in entries:
        d.append([label,pct(v.CAGR),pct(v.maxDD),num(v.Calmar),num(v.Sortino)])
    table(y,[orig,'CAGR','MaxDD','Calmar','Sortino'],d,[48,285,371,458,544],ht)


T=read('confronti')
PB=read('pbo')
MM=read('multipli')
B=read('budget').query("gruppo=='FULL'").set_index(['area','mesi'])
D=read('probabilita').query("famiglia=='conto' and mesi==82 and metodo=='BP'").set_index('area')
def per(x):return ('%.1f'%(x*100)).replace('.',',')+'%'
def top(i,tag,t,s):
    frame(i,tag,t)
    wrap(113,s,157)
def pb(m,k='conto',s='CSCV',metric='Economico',b=8):
    return PB.query('area==@m and famiglia==@k and tecnica==@s and criterio==@metric and blocchi==@b').iloc[0].sotto
def mult(m,k='conto',ref='BP',l=6):
    return MM.query('area==@m and famiglia==@k and base==@ref and L==@l').iloc[0]
def bar(y,label,val,col=sea):
    txt(40,y+11,label,10,'b')
    rect(162,y,325,15,'#EAF0F2');rect(162,y,325*val,15,col)
    rect(324,y-2,1,19,ink)
    txt(547,y+11,per(val),10.5,'b',col,True)
def comp(k,r='riesame'):
    return T[(T.domanda==k)&(T.regola==r)].set_index('area')
top(1,'DECISIONE','Che cosa resta dopo tanti tentativi?','BP resta il riferimento. Nei tre cataloghi nessuna famiglia completa dimostra un rendimento medio mensile superiore a BP una volta considerata la ricerca tra molte alternative. La scelta dei pesi merita una prova su date nuove.')
title(179,'Il conto BP   /   82 mesi, dopo i costi simulati')
perf(195,[(m,row(m,'BP')) for m in areas],'Catalogo',25)
wrap(321,'Il Calmar divide il CAGR per il valore assoluto del drawdown massimo. Il Sortino misura il rendimento rispetto alla variabilità al ribasso. Per giudicare i layer controllo entrambi.',359,10)
title(387,'Quante volte il vincitore interno finisce sotto la mediana esterna?')
for i,m in enumerate(areas):bar(412+i*32,m,pb(m),rust)
wrap(534,'Scelta con il criterio di Perseo, su tutte le configurazioni e i conti recuperati da W31 a F01. La linea indica il 50%. Le 70 suddivisioni riutilizzano gli stessi mesi. Una percentuale alta indica una scelta instabile e non misura il rischio di perdere denaro.',599,10.4)
bullet(620,'Dove indagare','Su TR pesi uguali migliorano insieme i due rapporti in 24 metà su 30 nel 2020–23 e in 3 nel 2024–26, dopo il riesame delle altre impostazioni.')
box(683,'Conseguenza pratica','Evitare di sostituire BP con il vincitore storico. Conservare il controllo 50/50 e misurare separatamente il contributo del secondo ETF, con identici costi e calendario. Il periodo futuro resta intatto.',81)
end()
top(2,'01   /   REGISTRO      +      02   /   SHARPE','Quanto pesa la selezione ripetuta?','Ho censito 80 voci di ricerca con riferimenti al repository. La matrice confrontabile parte da W31, che ricostruisce BP dal 2020. Ogni universo contiene 569 percorsi archiviati, 393 configurazioni W40 e 66 prove di composizione F01.')
cens=read('censimento').query("gruppo=='FULL'").set_index('area')
title(181,'Repliche eliminate per identità di tutti i saldi giornalieri')
table(196,['Catalogo','W31–40','Distinti','Totale F01','Distinti','N eff.','N attivo'],[[m,'569',str(cens.loc[m].distinti),'1.028',str(cens.loc[m].distinti_F01),fmt(D.loc[m].N_eff),fmt(D.loc[m].N_eff_attivo)] for m in areas],[48,183,250,333,408,476,544],23)
wrap(311,'Il numero effettivo deriva dalle correlazioni tra percorsi mensili. N attivo usa le differenze da BP. La componente comune è ampia. Nessuno dei due numeri ricostruisce quante idee siano state considerate prima di vedere i risultati.',364,10)
title(391,'Sharpe di BP   /   rendimento mensile, annualizzato in tabella')
rows=[]
for m in areas:
    d=D.loc[m]
    rows.append([m,num(d.Sharpe),per(d.PSR),per(d.DSR_eff),per(d.DSR_attivo),per(d.DSR_nom),per(B.loc[m,82].DSR_budget)])
table(407,['Area','Sharpe','PSR','DSR eff.','DSR attivo','1.028','3.064'],rows,[48,165,233,314,402,474,544],24)
wrap(527,'PSR confronta lo Sharpe con zero. DSR alza la soglia per tenere conto della selezione. Le ultime due colonne trattano tutte le varianti nominali come indipendenti e aggiungono poi altre 2.036 configurazioni documentate in griglie precedenti. Sono prove di sensibilità, con dispersione degli Sharpe invariata.',596,10)
bullet(616,'Dopo l’avvio','Con 57 mesi e 1.028 tentativi nominali il DSR di BP passa a 87,8% su TR, 89,2% negli USA e 52,0% in EU. I periodi brevi pesano sul giudizio.')
box(682,'Come leggere il dato','Sul periodo intero, con 1.028 tentativi e correzione per autocorrelazione, le stime sono 97,5%, 99,1% e 78,1%. Queste probabilità riguardano lo Sharpe. Non stimano la quota di CAGR riproducibile.',81)
end()
top(3,'03   /   PROBABILITÀ DI OVERFITTING','Quanto è stabile il vincitore?','Per ciascuna divisione scelgo il migliore nella parte interna e ne misuro il rango nei periodi complementari. I pari merito interni hanno lo stesso peso. All’esterno conto solo i ranghi inferiori alla mediana e tengo separate le parità.')
title(179,'Frequenza sotto la mediana   /   criterio economico, 8 blocchi')
names=[('storico','Conti archiviati W31–40'),('griglia','Griglia W40'),('portafogli','Composizione F01'),('primo','Presenza del primo ETF'),('secondo','Presenza del secondo ETF'),('pesi','Pesi della coppia'),('esposizione','Esposizione'),('stop','Distanza dello stop'),('rientro','Rientro con W40'),('calibra','Correzione delle stime'),('liquidita','Attesa in liquidità'),('conto','Tutto il confronto F01')]
table(194,['Famiglia','TR','USA','EU'],[[label]+[per(pb(m,k)) for m in areas] for k,label in names],[48,332,438,544],20.5)
wrap(483,'Il criterio economico somma Calmar e metà Sortino. Ciascun rapporto è limitato tra −5 e +5. Una scelta stabile in una piccola famiglia può coincidere con il mantenimento della regola di controllo.',526,10)
title(554,'Conto complessivo   /   sensibilità al criterio e alle suddivisioni')
pm=read('pbo_meta').query("famiglia=='conto' and criterio=='Economico' and blocchi==8 and tecnica=='CSCV'").set_index('area')
table(569,['Area','Sharpe, 8','Economico, 8','Economico, 10','Mediana 30¹'],[[m,per(pb(m,metric='Sharpe')),per(pb(m)),per(pb(m,b=10)),per(pm.loc[m].mediana)] for m in areas],[48,198,312,439,544],22)
wrap(681,'¹ Mediana della frequenza sotto la mediana esterna nelle 30 metà di ciascuna area, con 8 blocchi e criterio economico. Le suddivisioni simmetriche sono 70 con 8 blocchi e 252 con 10. Ciascun blocco conserva l’ordine dei mesi e delle sedute. Questi confronti diagnostici non producono ordini.',761,10.2)
end()
top(4,'04   /   CONTROLLO TEMPORALE','Quali informazioni erano disponibili?','L’audit ripete la formazione delle coppie, le stime, la selezione mensile e la simulazione dei conti. Separare le date di segnale, esecuzione e maturazione impedisce di utilizzare rendimenti ancora sconosciuti.')
bullet(180,'Segnali','Le informazioni provengono dalla chiusura t−1. Istruzione a t ed esecuzione centrale a t+1. Tutti i 93 universi sono separati.')
bullet(237,'Ranking','Ridge usa un esito a 21 sedute con cinque ulteriori di distacco. Il minimo osservato è 17 sedute tra ultimo esito e stima. Le altre proposte coprono l’avvio prima che Ridge sia disponibile.')
bullet(300,'Nuovi ingressi','Orizzonte di otto sedute e distanza minima di cinque dall’ultimo esito. Su 558.248 casi di base le previsioni grezze confrontabili coincidono in tutti i 1.335.762 valori.')
bullet(365,'Selezione','Dopo i primi 25 mesi ciascun ramo usa i precedenti 24–36 mesi con esclusione del mese più recente. Nessun azzeramento di cassa, inventario o stop al cambio di configurazione.')
bullet(429,'Verifiche','Confermati 5.673 conti W40 con ordini e saldi, 1.674 verifiche di portafoglio al mese 48 e 168 confronti aggregati con W40. Nessun prezzo di inizializzazione usato negli ordini controllati.')
title(508,'CPCV   /   due blocchi esterni su otto, 28 combinazioni')
table(524,['Criterio economico','TR','USA','EU'],[['Vincitore sotto la mediana']+[per(pb(m,s='CPCV')) for m in areas]],[48,333,438,544],25)
wrap(597,'Ho tolto anche i due mesi adiacenti su ciascun lato dei blocchi esterni. Rimangono almeno 53 mesi interni e una separazione minima di 39 sedute. In 27 combinazioni ci sono anche dati di formazione successivi a una parte del test. La CPCV valuta soltanto il selettore sulle serie già prodotte.',666,10)
box(690,'Limite del controllo','Non ho rilevato anticipazioni nei passaggi verificati. Rimangono la composizione ricostruita dei cataloghi, la provenienza parziale di U109, F7 e U76 e lo storico già esplorato. Le 90 metà condividono date e titoli.',80)
end()

top(5,'05   /   CONFRONTI MULTIPLI','Esiste un vantaggio rispetto a BP?','Il Reality Check di White e lo SPA di Hansen confrontano il rendimento medio mensile netto delle alternative con il controllo. Lo SPA tiene conto anche della variabilità dei differenziali. La soglia fissata è 0,05 per entrambi.')
title(179,'Valori p   /   bootstrap stazionario, durata media 6 mesi')
rows=[]
for m in areas:
    for k,t,base in [('conto','Tutto F01','BP'),('storico','Archivio','BP'),('griglia','Griglia W40','BP'),('portafogli','Composizione','BP'),('ingressi','Ingressi','RELATIVA')]:
        r=mult(m,k,base);rows.append([m+'   /   '+t,base,str(int(r.distinti)),num(r.p_RC),num(r.p_SPA)])
table(195,['Famiglia','Controllo','Alternative¹','White','Hansen'],rows,[48,244,360,451,544],19.5)
wrap(533,'¹ Percorsi distinti rispetto al controllo con varianza stimabile. Per gli ingressi contro SOLO_E il minimo tra i due test e le tre aree è superiore a 0,40. Con durata media 3 o 12 mesi il giudizio complessivo contro BP resta invariato.',581,10)
bullet(608,'90 metà','Contro BP il confronto complessivo supera entrambi i test in 0 metà con blocchi medi di 6 mesi, 0 con 3 e 2 con 12. Le metà sono dipendenti.')
box(674,'Calmar e Sortino   /   intervalli al 95%','Tutti i 348 intervalli simultanei includono zero. Ho ricomposto i saldi alle aperture su 4.999 percorsi appaiati per 29 confronti, 3 aree, cataloghi e mediane delle metà. Intervalli ampi lasciano possibili sia un beneficio sia un danno.',91)
end()
top(6,'06   /   COMPOSIZIONE','Quanto aggiunge il secondo ETF?','Conservo la coppia proposta da BP. «Solo primo» lascia libera la quota del secondo. «Tutto al primo» trasferisce la quota quando entrambi sono attivi. «Pari» divide il capitale obiettivo a metà. Le esposizioni eseguite possono differire.')
title(178,'Regole fisse   /   stesso stop e stesso rientro di BP')
perf(193,[(m+'   /   '+l,row(m,k)) for m in areas for k,l in [('BP','BP'),('SOLO1_F','Solo primo'),('TUTTO1_F','Tutto al primo'),('TUTTO2_F','Tutto al secondo'),('PARI_F','Pari')]],ht=19.5)
title(534,'Rendimento lordo medio a 21 sedute   /   osservazioni complete')
loc=read('repliche').query("gruppo=='FULL'").set_index('area')
table(549,['Area','Coppie','Primo','Secondo','Primo migliore'],[[m,str(int(loc.loc[m].completi))+' / '+str(int(loc.loc[m].casi)),pct(100*loc.loc[m].r1),pct(100*loc.loc[m].r2),per(loc.loc[m].vince1)] for m in areas],[48,183,283,390,544],22)
wrap(657,'Prezzi di chiusura rettificati, dalla chiusura precedente la revisione mensile. Le finestre possono sovrapporsi. Il rendimento locale non include gli attriti e non è il rendimento del conto.',702,9.7)
box(713,'Il ruolo del secondo cambia con il mercato','La concentrazione sul primo aiuta il CAGR di TR e EU, ma negli USA porta il MaxDD al 35,33%. Su TR l’esposizione media effettiva passa dal 70,38% di BP al 61,53% concentrando il capitale.',63)
end()
top(7,'06   /   TRASFERIBILITÀ','Il 50/50 regge nel tempo?','Per ciascun ramo ho riaperto esposizione, distanza dello stop e rientro. Il confronto isola i pesi con una selezione storica separata sui due lati. Le scelte restano fissate fino al successivo riesame mensile.')
title(178,'Conti con parametri ricalcolati separatamente')
perf(193,[(m+'   /   '+l,row(m,k)) for m in areas for k,l in [('COPPIA_R','Pesi originali'),('PARI_R','Pesi uguali'),('TUTTO1_R','Tutto al primo')]],ht=21)
title(438,'Pesi uguali   /   Calmar e Sortino migliori su 30 metà')
pdati=read('periodi')
def nperiod(m,per):
    return int(pdati[(pdati.domanda=='PARI')&(pdati.regola=='riesame')&(pdati.periodo==per)&(pdati.area==m)].entrambi.iloc[0])
for i,m in enumerate(areas):
    y=468+i*40
    txt(40,y+13,m,10.3,'b')
    for j,(pr,clr) in enumerate([('2020-23',sea),('2024-26',rust)]):
        a=nperiod(m,pr);r=y+14*j
        rect(112,r,357,10,'#EAF0F2');rect(112,r,357*a/30,10,clr)
        txt(529,r+9,str(a)+' / 30',9,'b',clr,True)
for x,col,label in [(112,sea,'2020–2023'),(276,rust,'2024–ottobre 2026')]:
    rect(x,599,10,10,col);txt(x+16,608,label,9,'b',col)
wrap(640,'Nell’intero periodo i casi favorevoli sono 54 su 90. Diventano 38 con costi maggiori e capienza all’1%, e 47, 54 o 51 togliendo sei mesi dall’inizio, dal centro o dalla fine della sola finestra di selezione.',685,10)
box(708,'Scelta per la prossima verifica','Tenere il 50/50 come confronto fisso. Il calo su TR da 24 a 3 metà favorevoli è un motivo per evitare di adottarlo sulla sola evidenza aggregata.',65)
end()
top(8,'06   /   DIPENDENZE','Quali layer meritano un’altra prova?','Conto le metà in cui aumentano sia Calmar sia Sortino. Nella colonna trasferita uso le impostazioni del controllo, nel riesame riapro le scelte dipendenti per ciascun ramo. L’ultima colonna conta le metà in cui entrambi scendono dopo riesame.')
title(175,'Uso dei layer   /   esiti appaiati su 90 metà')
rows=[]
for k,label in [('PARI','Pesi uguali'),('SOLO1','Eliminare il secondo'),('TUTTO1','Trasferire al primo'),('SOLO2','Eliminare il primo'),('esposizione','Esposizione relativa con W40'),('stop','Stop più stretto con W40'),('giorno','Rientro +1 su Relativa'),('rientro','Rientro +1 con W40'),('rango','Forza a 63 sedute'),('calibra','Correzione delle stime'),('errore','Margine variabile contro 5 pb'),('attesa','Facoltà di aspettare'),('ingresso','Scelta alternativa'),('attiva','Attivare W40')]:
    rows.append([label]+[str(comp(k,h).entrambi.sum()) for h in ['fisso','trasferito','riesame']]+[str(comp(k).peggio.sum())])
table(189,['Modifica','Fissa','Trasferita','Riesame','Peggiori'],rows,[48,276,371,459,544],19.5)
bullet(509,'Ingressi','La correzione del vantaggio a 8 sedute batte la previsione nulla in 17 metà e in nessun catalogo. Il margine più selettivo aiuta contro 5 pb, ma il sistema completo peggiora entrambi i rapporti in 60 metà.')
bullet(569,'Rientro','Una seduta extra dopo lo stop su Relativa aiuta dopo riesame in 22 metà TR, 8 USA e 20 EU. Con esecuzione senza ritardo, a parità di limite del 10%, il conteggio complessivo scende da 50 a 34.')
bullet(628,'Esecuzione','Su TR BP genera 565 ordini e 4.520 euro di costi cumulati. Pesi uguali con riesame arrivano a 580 ordini e 4.837 euro. Senza book o eseguiti del broker la capienza reale resta ignota.')
box(693,'Decisione per Perseo','Mantenere BP come riferimento. Sulle date prospettiche confrontare prima i pesi e la quota destinata al secondo ETF, isolando il rientro. Il registro, i criteri e i risultati per universo sono nell’archivio F01.',79)
end()
c.save()
