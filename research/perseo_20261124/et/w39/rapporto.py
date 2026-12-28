from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W39')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W39.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W39 | Vendita e nuovo ingresso')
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
    txt(40,39,'PERSEO   /   ETF      +      W39     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W39      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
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
    d=T[(T.domanda=="riferimento")&(T.metodo==k)&(T.base==ref)]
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
B=read('cataloghiB')
S=pd.concat([A,B[~((B.metodo=='SOLO_E')&(B.scenario==pri))]]).set_index(['area','metodo','scenario'])
def block(m,k):
    return {'SOGLIA20':'Soglia 20','RELATIVA':'Relativa','STATO':'Stato','SOLO_E':'Solo ingresso','NUOVI':'Nuovi','DETENUTI':'Detenuti','COMUNE':'Comune','PARI':'Pari'}.get(k,k)
frame(1,'DECISIONE','Vendere e comprare sono decisioni diverse')
wrap(115,'BP resta il riferimento comune. STATO, che decide in base alle posizioni note alla vigilia, peggiora il Calmar di RELATIVA in tutti e tre i cataloghi. Su TR ed EU la variante esplorativa NUOVI migliora il risultato intervenendo solo sugli ETF assenti. La prova sui sottopanieri è insufficiente.',165)
title(182,'Intero periodo   /   2 gennaio 2020 – fine ottobre 2026')
perf(196,[(m+'   /   '+block(m,k),row(m,k)) for m in areas for k in ['BP','RELATIVA','STATO','NUOVI']],ht=21)
wrap(492,'Il Calmar divide il CAGR per il valore assoluto del massimo drawdown alle aperture. Il Sortino misura il rendimento medio rispetto al rischio delle sedute negative. Entrambi sono migliori quando aumentano. NUOVI è stato definito dopo i primi risultati.',537,9.7)
title(561,'STATO   /   confronto sui 90 sottopanieri')
for i,k in enumerate(['BP','RELATIVA','COMUNE','VITA']):bars(578+21*i,'Rispetto a '+k,win('STATO',k))
legend(667)
box(692,'La domanda successiva','Quando manca il titolo, quanto vale deviare un acquisto verso un altro ETF? Conviene separare questa scelta da quella di liquidare una posizione già aperta. La prova fin qui è storica e gli eseguiti TR sono simulati.',82)
end()
frame(2,'METODO','Quale posizione era nota alla vigilia?')
wrap(115,'W38 generava 24 segnali di cambio su TR, ma solo 9 incontravano il titolo in portafoglio al momento dell’ordine. W39 distingue i due casi prima di formulare la proposta e permette di valutarla anche quando un ETF compare per la prima volta nella coppia BP.',168)
title(187,'Quattro domande sullo stesso conto')
table(204,['Layer','ETF alla vigilia','Azione rispetto al piano'],[
    ['V   Vendita','Presente','Azzerare il peso temporaneamente'],
    ['E   Ingresso','Assente','Scegliere l’alternativa al candidato'],
    ['C   Sostituzione','Presente','Ruotare verso un altro ETF'],
    ['L   Liquidità','Assente','Sospendere l’acquisto previsto']],[48,279,544],25)
wrap(354,'Ogni decisione considera il peso pianificato e i costi della scelta. Il piano attuale vale zero. STATO ammette una sola variazione per revisione se il beneficio previsto supera 5 punti base del conto. La modifica scade alla prossima revisione, al massimo dopo cinque sedute.',408)
title(430,'Dove può cambiare l’inventario')
av=read('attivazioni').query('gruppo=="FULL" and metodo=="STATO"').set_index('area')
rows=[]
for m in areas:
    v=av.loc[m];rows.append([m,str(v.casi),str(v.detenuti),str(v.casi-v.detenuti),str(v.cambi_prima_apertura),str(v.scarti_inventario)])
table(446,['Area','Casi','Detenuti','Assenti','Cambio prima ordine','Percorso diverso'],rows,[48,121,203,278,430,545],23)
wrap(562,'Ogni caso è uno slot attivo e valutabile. Le prime quattro colonne numeriche riguardano il piano RELATIVA. L’ultima conta le differenze di possesso alla vigilia tra RELATIVA e STATO. Nella replica centrale si decide con dati fino a t−1 e si esegue a t+1.',620,10)
box(642,'Come si evita di imparare dall’esecuzione futura','Il motore legge le quantità prima di aprire la seduta t. Uno stop o un ordine pendente può modificare il possesso nel frattempo. Lo stato successivo serve al controllo. In 117 casi sui tre cataloghi l’ETF cambia stato tra la vigilia e l’apertura prevista. Il segnale originale resta invariato.',108)
end()
frame(3,'PREVISIONE','La stima separata è più precisa?')
wrap(115,'COMUNE usa una sola popolazione. STATO separa ETF detenuti e assenti. Entrambi vedono gli stessi prezzi, le stesse opportunità e gli stessi costi. Per isolare la differenza di avvio, PARI applica la stima comune solo se lo stimatore del relativo stato dispone già di storia sufficiente.',168)
title(187,'Confronto fra i tre conti')
perf(202,[(m+'   /   '+block(m,k),row(m,k)) for m in areas for k in ['COMUNE','PARI','STATO']],ht=21)
wrap(437,'Su TR il drawdown si riduce rispetto a COMUNE. Il vantaggio sopravvive al controllo PARI nel catalogo completo. Negli Stati Uniti STATO peggiora il risultato e in Europa la differenza è piccola. Sulle 90 metà STATO batte COMUNE in 33 casi e PARI in 36.',493,10.1)
title(513,'Minore errore di previsione sui casi confrontabili')
er=read('errori');rows=[]
for code,label in [('V','Vendita'),('E','Ingresso'),('C','Sostituzione'),('L','Liquidità')]:
    v=er[er.azione==code].set_index('area')
    rows.append([label,*[str(int(v.loc[m].migliora_comune)) for m in areas],str(int(v.migliora_comune.sum())),str(int(v.migliora_zero.sum()))])
table(529,['STATO','TR / 30','USA / 30','EU / 30','vs Comune / 90','vs zero / 90'],rows,[48,193,271,347,457,545],22)
wrap(666,'Si contano i sottopanieri con errore quadratico medio inferiore sul beneficio a otto sedute. Ogni data ha peso totale uno. Zero è una previsione di nessun beneficio. Per E si valuta l’alternativa contro il candidato, per L l’attesa contro il candidato. Invertendo il segno di L si ottiene il valore di acquistare il candidato anziché attendere.',744,10.1)
end()
frame(4,'CONTO CONTINUO','Quanto rende ogni tipo di intervento?')
wrap(115,'Per ogni decisione di STATO ricostruisco il conto omettendo solo quella revisione. Le scelte successive reagiscono alle nuove posizioni. Confronto i saldi a otto sedute e, separatamente, alla fine dello storico. Un punto base vale 1 su 10.000 di patrimonio.',170)
title(188,'Beneficio a otto sedute   /   punti base del conto')
dg=read('decisioni').query('ambito=="catalogo" and metodo=="STATO"').set_index(['area','azione'])
rows=[]
for m in areas:
    for code,label in zip('VECL',['Vendita','Ingresso','Cambio','Attesa']):
        if (m,code) in dg.index:
            a=dg.loc[m,code]
            rows.append([m+'   /   '+label,str(int(a.segnali)),str(int(a.positivi)),fmt(a.previsto_pb,True),fmt(a.beneficio_pb,True),fmt(a.spese_pb,True)])
        else:rows.append([m+'   /   '+label,'0','—','—','—','—'])
table(205,['Stato','Segnali','Positivi','Stima','Esito netto','Δ spese'],rows,[48,232,300,378,468,545],21)
wrap(503,'Le spese incrementali sono già incluse nell’esito. I confronti locali possono sovrapporsi e non sono additivi. Su TR la media di tutti i segnali a otto sedute è positiva, ma il conto completo perde 2,47 punti di CAGR rispetto a RELATIVA.',558,10.1)
title(582,'Il segnale non garantisce l’esecuzione')
wrap(605,'Su TR le 12 sostituzioni di una posizione detenuta producono 12 vendite dell’originale e 10 acquisti del sostituto. I 23 ingressi alternativi generano 20 acquisti dell’alternativa. Gli ordini possono essere limitati, rinviati dal piano o bloccati per cassa.',653,10.1)
box(671,'Poche osservazioni sulla liquidità','Nel sistema completo L si attiva una sola volta in EU e mai nei cataloghi TR e USA. L’assenza di segnali lascia aperta la domanda su quando restare liquidi. La prova separata di L migliora entrambi i rapporti in 34 metà e li peggiora in 33, con 23 pareggi.',96)
end()
frame(5,'DIPENDENZE','Le altre impostazioni cambiano il risultato?')
wrap(115,'Ogni cella conta quante delle 90 metà migliorano insieme Calmar e Sortino. Nelle prime quattro righe si aggiunge al sistema una sola azione mancante. Per valutare una singola azione da sola, il controllo lascia il piano intatto.',165)
title(181,'Fisso, trasferimento e riesame simmetrico')
rows=[]
for k,tag in [('V','Vendita nel sistema completo'),('E','Ingresso nel sistema completo'),('C','Cambio nel sistema completo'),('L','Attesa nel sistema completo'),('soloE','Solo ingresso alternativo'),('separa','Separare gli stati'),('rango','Aggiungere forza a 63 sedute'),('esposizione','Esposizione RELATIVA vs BP'),('stop','Stop più stretto nello stato 1'),('rientro','Una seduta extra al rientro'),('soglia','Soglia di 20 pb invece di 5'),('attiva','Attivare il sistema completo')]:
    rows.append([tag,*[str(int(cmp(k,t).entrambi.sum())) for t in ['fisso','trasferito','riesame']]])
table(199,['Effetto misurato','Fisso','Trasferito','Riesame'],rows,[48,361,456,545],21)
bullet(499,'Fisso','Si modifica una componente sulla configurazione di riferimento, mantenendo le stime coerenti con il contesto.')
bullet(542,'Trasferito','L’altra variante eredita le impostazioni del controllo selezionate sui soli dati interni, modificando il solo elemento in esame.')
bullet(586,'Riesame','I due rami scelgono separatamente. L’attivazione completa migliora 26 metà e ne peggiora 61. La mediana del Calmar relativo è negativa in ogni area.')
box(650,'La soglia filtra interventi costosi','Con le altre scelte fisse, salire da 5 a 20 pb migliora entrambi i rapporti in 58 metà. Su TR il CAGR passa dal 23,44% al 26,66%. Eliminando il segnale del 2 giugno 2026 scende al 24,80%, sotto RELATIVA al 25,91%. La variante resta sensibile a singole date.',107)
end()
frame(6,'W39B  /  ESPLORAZIONE','Intervenire solo sui nuovi ingressi')
wrap(115,'Dopo i risultati iniziali ho raggruppato E e L in NUOVI, che può modificare solo gli ingressi. DETENUTI riunisce V e C. Il confronto esplora una nuova ipotesi sullo stesso storico ed è separato dalla prova primaria.',164)
perf(182,[(m+'   /   '+block(m,k),row(m,k)) for m in areas for k in ['RELATIVA','NUOVI','DETENUTI']],ht=21)
Btest=read('panieriB').query('scenario=="cap_rit"')
def bw(k,r):return Btest[(Btest.metodo==k)&(Btest.base==r)]
title(422,'Quante metà migliorano entrambi i rapporti?')
for i,(l,k,r) in enumerate([('Nuovi vs Stato','NUOVI','STATO'),('Nuovi vs Relativa','NUOVI','RELATIVA'),('Nuovi, riesame¹','NUOVI_R','attiva_0'),('Detenuti vs Relativa','DETENUTI','RELATIVA')]):
    bars(441+22*i,l,bw(k,r))
legend(537)
wrap(569,'¹ Riesame simmetrico della configurazione, con il piano privo di interventi come controllo. In EU il vantaggio di NUOVI su RELATIVA si inverte in tre dei quattro scenari di esecuzione alternativi. In USA resta negativo in tutti gli scenari.',617,9.9)
box(639,'Il segnale più interessante rimane circoscritto a TR','SOLO_E produce lo stesso risultato di NUOVI sul catalogo TR. I 24 segnali cadono nel 2022, 2025 e 2026. Togliendo a turno tutte le proposte di ciascun anno o di ciascuna delle 17 alternative, Calmar e Sortino rimangono superiori a RELATIVA. Sulle 30 metà TR, SOLO_E migliora 10 volte e peggiora 20 volte.',120)
end()
frame(7,'VERIFICHE','Quale evidenza rimane?')
title(120,'STATO rispetto a RELATIVA   /   differenza di Calmar')
ci=read('intervalli').query('mesi==6 and metrica=="Calmar" and ambito=="catalogo" and base=="RELATIVA"').set_index('area')
mob=read('mobili').query('metodo=="STATO" and base=="RELATIVA"').set_index('area')
rows=[]
for m in areas:
    a=ci.loc[m];v=win('STATO').loc[m]
    rows.append([m,num(a.scarto,True),num(a.sim_inf,True)+'  /  '+num(a.sim_sup,True),num(v.med_Calmar,True),str(int(v.entrambi))+' / 30',str(int(mob.loc[m].entrambi))+' / 47'])
table(138,['Area','Scarto','Limiti simultanei 95%','Mediana 30','Metà +','Finestre +'],rows,[48,156,307,407,470,545],24)
wrap(258,'Le ultime due colonne richiedono anche un Sortino migliore. Finestre di 36 mesi sovrapposte. Intervalli per 36 confronti con 10.000 ricampionamenti sincronizzati su blocchi circolari di 6 mesi, anche 3 e 12 in archivio. I modelli restano fissi nel ricampionamento.',313,9.9)
title(331,'Come ho verificato la sequenza delle decisioni')
bullet(358,'Calendario','Ogni universo è autonomo. Le prime 26 date mature servono alla stima, gli esiti a otto sedute hanno altre cinque sedute di distacco. I mesi iniziali restano nel conto.')
bullet(411,'Modelli','Ogni mese, standardizzazione interna e scelta per bersaglio fra Ridge 10, 100, 1000, media e zero sulle ultime 13–52 date già previste. All’avvio si usa Ridge 100.')
bullet(465,'Portafoglio','328 combinazioni e 64 aggiuntive per universo. Dopo 25 mesi iniziali, scelta su 24–36 mesi con ultimo mese escluso. Calmar più metà Sortino, ciascun rapporto limitato tra −5 e +5.')
bullet(518,'Riproducibilità','7.626 conti primari ricalcolati, 930 impronte concordi con W38 e 5.859 verifiche a 48 mesi. Separatamente 1.488 conti W39B e 465 per l’avvio delle stime, inclusi i controlli ripetuti.')
bullet(576,'Esecuzione','Capitale 10.000, 95% investibile, quote intere. Costo 1 per ordine, 15 pb per lato, 10 extra sugli stop. Limite 10%, ritardo di una seduta. Cassa infruttifera e valori prima delle imposte.')
box(643,'Limiti della verifica','Nessuna anticipazione rilevata nei passaggi controllati. I cataloghi sono ricostruiti, le fonti pregresse U109, F7 e U76 sono verificabili in parte e mancano book ed eseguiti TR. Il ricampionamento non corregge la selezione delle idee su uno storico già usato. I risultati restano esplorativi.',115)
end()
c.save()
