from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from pathlib import Path
import pandas as pd
p=Path('W40')
for f,t in [('i','Inter_400Regular'),('b','Inter_700Bold')]:
    pdfmetrics.registerFont(TTFont(f,'/usr/share/fonts/truetype/artifacts/inter/'+t+'.ttf'))
w,h=A4
c=canvas.Canvas('Perseo_W40.pdf',pagesize=A4,invariant=1)
c.setTitle('Perseo ETF | W40 | Qualità del nuovo ingresso')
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
    txt(40,39,'PERSEO   /   ETF      +      W40     /     '+tag,9,'b',sea)
    txt(555,39,'28 DIC 2026',9,'b',grey,True)
    txt(40,83,title,22,'b')
    rect(40,790,515,1,rule)
    txt(40,810,'PERSEO    /    W40      •      Simulazione storica, gennaio 2020 – ottobre 2026',8.4,'i',grey)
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

B=read('cataloghiB').set_index(['area','metodo'])
C=read('cataloghiC').set_index(['area','metodo','scenario'])
def nome(t):
    return {'BP':'BP','RELATIVA':'Relativa','QUALITA':'Qualità','SOLO_E':'Solo ingresso','NUOVI':'Nuovi','PRUDENTE':'Prudente','NEUTRA':'Neutra','ZERO':'Zero','GIORNO':'Solo attesa','RIENTRO':'Attesa + Qualità'}[t]
def slide(n,tag,head,lead):
    frame(n,tag,head)
    wrap(115,lead,161)
def punti(v):return f'{int(v):,}'.replace(',','.')
assert len(read('verdetto'))==7 and not read('verdetto').superato.any()
slide(1,'DECISIONE','Quale nuovo ingresso conviene?','BP resta il riferimento. Rispetto a Relativa, W40 aumenta di poco il Calmar in EU, lo lascia quasi invariato su TR e lo riduce negli USA. Il vantaggio di W39 su TR dipende molto dagli ETF disponibili.')
title(185,'Cataloghi completi   /   2 gennaio 2020 – fine ottobre 2026')
perf(200,[(m+'   /   '+nome(k),row(m,k)) for m in areas for k in ['BP','RELATIVA','SOLO_E','QUALITA']],ht=20)
wrap(481,'Relativa è il piano che W40 può modificare. Solo ingresso è la variante E di W39. Qualità aggiunge correzione delle stime, soglia legata all’errore e possibilità di aspettare. Il Calmar divide il CAGR per il valore assoluto del MaxDD. Il Sortino penalizza i rendimenti negativi.',534,9.8)
title(556,'Qualità   /   confronto di Calmar e Sortino nelle 90 metà')
for i,(k,t) in enumerate([('BP','BP'),('RELATIVA','Relativa'),('SOLO_E','Solo ingresso')]):bars(572+23*i,'Rispetto a '+t,win('QUALITA',k))
legend(652)
box(690,'Indicazione per la ricerca','Sul catalogo TR una seduta in più dopo lo stop porta Qualità al 27,33% di CAGR con MaxDD del −21,77%. A parità di rientro, il beneficio degli ingressi si ritrova solo in 12 delle 30 metà TR. Vedi pagina 7.',78)
end()
slide(2,'01    /    AFFIDABILITÀ','Quanto vale la correzione delle stime?','Si osservano solo posizioni assenti sul conto di riferimento alla vigilia. E stima il vantaggio netto dell’alternativa sul titolo originale. L stima quello della cassa sul titolo originale. L meno E confronta la cassa con l’alternativa.')
title(184,'Errore sulle date con calibrazione attiva   /   punti base del conto')
a=read('affidabilita').query('campione=="calibrate"')
d=a[a.gruppo=='FULL'].set_index(['area','confronto'])
rows=[]
for m in areas:
    for k in ('E','L','L-E'):
        q=d.loc[m,k]
        rows.append([m+'   /   '+k,str(int(q.date)),fmt(q.RMSE_grezzo),fmt(q.RMSE_corretto),fmt(q.RMSE_zero)])
table(200,['Confronto','Date','Grezza','Corretta','Sempre zero'],rows,[48,210,312,418,544],22)
wrap(445,'Radice dell’errore quadratico medio, con pari peso per data. Più basso è meglio. Nella scelta E la correzione supera la stima grezza in 47 metà su 90 e la semplice previsione di vantaggio nullo in 17. Sui tre cataloghi l’errore corretto di E supera quello della previsione nulla.',505)
title(530,'Quando la stima grezza vale zero   /   W40B esplorativa')
o=read('origine').set_index(['area','gruppo','metodo'])
rows=[]
for m in areas:
    v=o.loc[m,'FULL','QUALITA']
    rows.append([m,str(int(v.segnali)),str(int(v.zero)),pct(row(m,'QUALITA').CAGR),pct(B.loc[(m,'ZERO')].CAGR)])
table(548,['Area','Scelte','Da zero','CAGR Qualità','CAGR Zero'],rows,[48,182,285,421,544],23)
box(677,'Una correzione può creare un ordine','Negli USA 21 segnali su 22 nascono dal termine costante. Lasciando a zero la stima nulla, resta un solo intervento. Dopo il riesame delle altre impostazioni, Zero migliora entrambi i rapporti in 64 metà contro Qualità e in 30 contro Relativa, a impostazioni di Relativa fisse.',87)
end()
slide(3,'02    /    MARGINE','Quanto vantaggio richiedere?','I costi sono già inclusi nell’esito da prevedere. Il margine richiede un vantaggio ulteriore per modificare l’ingresso. La soglia variabile vale il 10% dell’errore storico di E, con un minimo di 5 punti base del conto.')
title(182,'Stessa calibrazione e stessa regola di liquidità')
rows=[]
for m in areas:
    for k,t in [('FISSA5','5 pb'),('FISSA20','20 pb'),('QUALITA','Variabile')]:
        v=row(m,k)
        rows.append([m+'   /   '+t,str(int(v.E)),str(int(v.L)),pct(v.CAGR),pct(v.maxDD),num(v.Calmar)])
table(198,['Area / soglia','Cambi¹','Rinvii','CAGR','MaxDD','Calmar'],rows,[48,221,287,374,461,544],22)
wrap(442,'¹ Scelte dell’alternativa quando manca il titolo originale. Non tutte producono un acquisto. Sulle date calibrate la soglia variabile media per le opportunità di base è 24,22 pb in TR, 28,14 negli USA e 12,42 in EU.',498,9.8)
title(517,'Entrambi i rapporti migliori   /   numero di metà su 90')
t=[]
for k,l in [('soglia20','20 pb rispetto a 5 pb'),('errore','Variabile rispetto a 5 pb'),('errore20','Variabile rispetto a 20 pb')]:
    t.append([l]+[str(int(cmp(k,kind).entrambi.sum())) for kind in ['fisso','trasferito','riesame']])
table(534,['Confronto','Fisso','Trasferito','Riesame'],t,[48,326,437,544],25)
box(677,'La soglia elimina segnali deboli','Rispetto a 5 pb la soglia variabile migliora 64 metà a parametri fissi e 54 dopo riesame. Rispetto a 20 pb il vantaggio è meno frequente. Il confronto con Relativa resta il criterio per giudicare se conviene intervenire.',84)
end()
slide(4,'03    /    LIQUIDITÀ','Quando conviene rinviare l’acquisto?','La regola rigorosa richiede alla cassa un vantaggio su entrambi gli ETF superiore alla soglia. Neutra richiede solo un vantaggio positivo. Prudente aspetta anche quando nessun acquisto supera la cassa del margine richiesto.')
title(183,'Effetto sul conto completo   /   la regola neutra è esplorativa')
rows=[]
for m in areas:
    for k in ['QUALITA','NEUTRA','PRUDENTE']:
        v=B.loc[(m,k)]
        rows.append([m+'   /   '+('Rigorosa' if k=='QUALITA' else nome(k)),str(int(v.L)),pct(v.CAGR),pct(v.maxDD),num(v.Calmar),num(v.Sortino)])
table(200,['Area / regola','Rinvii','CAGR','MaxDD','Calmar','Sortino'],rows,[48,211,297,389,467,544],22)
title(454,'Prudente   /   un rinvio alla volta, poi si ricalcolano le decisioni')
r=read('interventi').query('gruppo=="FULL" and azione=="L" and metodo=="PRUDENTE"').set_index('area')
rows=[]
for m in areas:
    v=r.loc[m];rows.append([m,str(int(v.segnali)),str(int(v.evitati)),str(int(v.maturi)),str(int(v.positivi)),fmt(v.beneficio_pb,True)])
table(470,['Area','Rinvii','Evitati¹','Maturi','Positivi','Media pb'],rows,[48,166,255,339,428,544],22)
wrap(580,'¹ Acquisti dell’originale assenti con il rinvio e presenti senza. La media considera gli esiti maturi a otto sedute e include i costi. Le finestre si sovrappongono, quindi gli effetti non si possono sommare.',642,9.8)
box(667,'Il costo dell’attesa','Su TR 85 rinvii su 156 sono favorevoli, ma la perdita media è di 9,73 punti base. Il MaxDD diminuisce, il Sortino scende. Sulle 90 metà Prudente migliora entrambi i rapporti contro la regola rigorosa in 14 casi e li peggiora in 72.',88)
end()

slide(5,'04    /    TR COMPLETO','Cosa si perde dimezzando il catalogo?','Per isolare la disponibilità degli ETF ho mantenuto fissi il piano di partenza e gli stop del catalogo completo. Ho poi ristretto le alternative alle 30 metà TR. L’ultimo passaggio usa le 30 strategie interamente locali.')
title(185,'Solo ingresso di W39   /   variazione media rispetto a Relativa')
a=read('decomposizione').query('area=="TR"').set_index(['metodo','livello'])
labels=['Catalogo completo','Solo proposte ammesse','Nuova scelta e stima','Tutto locale']
levels=['intero','vincolo','nuovo','meta']
x0=395
line(x0,211,x0,344)
for i,(l,k) in enumerate(zip(labels,levels)):
    s=a.loc['SOLO_E',k].Calmar
    y=220+i*33
    txt(40,y+12,l,10,'b')
    rect(min(x0,x0+s*1440),y,abs(s)*1440,16,sea if s>0 else rust)
    txt(550,y+12,num(s,True),10,'b',right=True)
wrap(366,'Scarto di Calmar. Nel secondo passaggio manca un sostituto quando l’ETF preferito non è disponibile. Nel terzo si ricalcolano candidato, esiti e modello con le sole alternative ammesse. Nel quarto cambiano anche coppia, pesi, stop e stime locali.',422,10)
title(445,'Stesso esercizio   /   entrambi i modelli su TR')
rows=[]
for k,t in [('SOLO_E','Solo ingresso'),('QUALITA','Qualità')]:
    for level,name in zip(levels,labels):
        z=a.loc[k,level]
        rows.append([t+'   /   '+name,fmt(z.segnali),fmt(z.CAGR,True),num(z.Calmar,True),num(z.Sortino,True)])
table(459,['Modello / restrizione','Segnali','Δ CAGR pp','Δ Calmar','Δ Sortino'],rows,[48,285,377,462,544],21)
box(675,'Quanto spesso si sta facendo la stessa scelta?','Nei 720 confronti fra i 24 segnali TR di Solo ingresso e le 30 metà, 225 coincidono per data, 53 anche per titolo iniziale e 27 anche per alternativa. Il divario riguarda sia i titoli disponibili sia il percorso del conto.',86)
end()
slide(6,'05    /    DIPENDENZE','Quali effetti sopravvivono al riesame?','Ogni riga isola una modifica. Si contano le metà in cui aumentano sia Calmar sia Sortino. Nella selezione interna ogni ramo usa soltanto lo storico maturato nel proprio universo.')
title(174,'Numero di metà migliori su 90')
names=[('attiva','Attivare il sistema'),('calibra','Correggere le stime'),('errore','Soglia variabile anziché 5 pb'),('attesa','Aggiungere l’attesa rigorosa'),('prudenza','Estendere l’attesa'),('ingresso','Aggiungere la scelta alternativa'),('rango','Aggiungere la forza a 63 sedute'),('esposizione','Esposizione Relativa rispetto a BP'),('stop','Stringere lo stop nello stato 1'),('rientro','Rientrare una seduta dopo')]
rows=[[name]+[str(int(cmp(k,kind).entrambi.sum())) for kind in ['fisso','trasferito','riesame','solo_riesame']] for k,name in names]
table(191,['Modifica','Fisso','Trasferito','Riesame','Solo riesame'],rows,[48,294,370,449,544],22)
bullet(471,'Fisso','Si modifica una componente sulla configurazione centrale. Le stime riflettono il relativo percorso di base.')
bullet(516,'Trasferito','Si mantengono le altre impostazioni scelte nel controllo sul passato. Il nuovo ramo parte dai valori principali per le opzioni prima assenti.')
bullet(561,'Riesame','Le due varianti scelgono le proprie impostazioni separatamente. La colonna finale confronta la variante riadattata con quella trasferita.')
title(623,'Attivazione del sistema rispetto al piano intatto')
bars(638,'Riesame separato',cmp('attiva','riesame'))
legend(666)
box(700,'Se si lascia scegliere anche la struttura','Con la selezione libera entrambi i rapporti salgono in 17 metà e scendono in 65 rispetto a Relativa. Sul catalogo TR il CAGR scende al 15,81%. Selezionare tra molte combinazioni può rendere instabile la scelta.',70)
end()
slide(7,'W40C    /    ESPLORAZIONE','Quanto conta il rientro dopo lo stop?','Dopo i risultati iniziali ho isolato il giorno extra dopo lo stop. La prima tabella separa l’attesa dalla scelta del nuovo ETF. La seconda varia il momento di esecuzione degli ordini, mantenendo la stessa regola di rientro.')
title(183,'Una seduta extra   /   a esposizione Relativa e stop ordinario')
perf(200,[(m+'   /   '+nome(k),C.loc[m,k,pri]) for m in areas for k in ['RELATIVA','GIORNO','RIENTRO']],ht=21)
wrap(432,'Con il solo giorno aggiuntivo migliorano entrambi i rapporti in 21 metà TR, 7 USA e 20 EU. Una volta fissato il rientro, aggiungere Qualità migliora 12 metà TR, 11 USA e 4 EU. Sui tre cataloghi l’effetto è molto diverso.',487,10)
title(509,'Solo attesa   /   mediana degli scarti di Calmar contro Relativa')
rt=read('rientro').query('metodo=="GIORNO" and base=="RELATIVA"').set_index(['area','scenario'])
rows=[]
for k,l in [('cap_rit','Centrale, ritardo e limite 10%'),('positivo','Senza ritardo né limite percentuale'),('vol10','Senza ritardo, limite 10%'),('ritardo','Ritardo senza limite percentuale'),('vol1','Ritardo, limite 1% e costi maggiori')]:
    rows.append([l]+[num(rt.loc[m,k].med_Calmar,True) for m in areas])
table(525,['Scenario di esecuzione','TR','USA','EU'],rows,[48,346,441,544],22)
box(686,'Il segno dipende dall’esecuzione','Con il limite del 10%, eseguire a t anziché a t+1 rende negativa la mediana delle differenze sia su TR sia in EU. Gli USA hanno mediana negativa in tutti e cinque gli scenari. Nessuna regola specifica per mercato viene adottata.',82)
end()
slide(8,'PROTOCOLLO    /    VERIFICHE','Quali conclusioni reggono ai controlli?','W40 usa 82 mesi e 93 universi separati. Le 15 divisioni in due per area condividono titoli e date. Gli intervalli simultanei al 95% includono zero sui tre cataloghi. Le finestre mobili di 36 mesi si sovrappongono.')
title(179,'Qualità rispetto a Relativa   /   intero periodo')
ci=read('intervalli').query('mesi==6 and metrica=="Calmar" and ambito=="catalogo" and base=="RELATIVA"').set_index('area')
mob=read('mobili').query('metodo=="QUALITA" and base=="RELATIVA"').set_index('area')
rows=[]
for m in areas:
    v=ci.loc[m];z=win('QUALITA').loc[m]
    rows.append([m,num(v.scarto,True),num(v.sim_inf,True)+'  /  '+num(v.sim_sup,True),str(int(z.entrambi))+' / 30',str(int(mob.loc[m].entrambi))+' / 47'])
table(195,['Area','Δ Calmar','Limiti simultanei','Metà migliori','Finestre migliori'],rows,[48,189,335,427,544],23)
wrap(311,'Le due ultime colonne richiedono anche un Sortino migliore. Intervalli da 10.000 ricampionamenti circolari appaiati per 36 confronti, blocchi di 6 mesi, sensibilità 3 e 12. Nessuna ristima nel ricampionamento.',369,9.7)
bullet(389,'Calendario','Dati e posizione alla chiusura t−1, istruzione t e ordine centrale t+1. Valorizzazione finale all’apertura del 2 novembre 2026 prima degli ordini. La fase di avvio è inclusa.')
bullet(449,'Stima','Ridge, media o zero su almeno 26 date. Validazione e correzione mensili su 13–52 date già previste con esiti conclusi da almeno 5 sedute. Selezione dei piani dopo 25 mesi, ultimo mese escluso.')
bullet(509,'Ordini','Capitale 10.000, 95% investibile, quote intere, 1 per ordine, 15 pb per lato più 10 sugli stop. Limite 10%, cassa infruttifera e valori prima delle imposte. Drawdown alle aperture.')
bullet(569,'Controlli','Ricostruiti 558.248 casi sugli otto conti base. Verificati 5.673 prefissi a 48 mesi e 1.860 impronte W39. Nessun prezzo di inizializzazione nei 3.273.491 ordini verificati.')
bullet(629,'Correzione','Nella prima prova di ampiezza cambiavano anche gli stop. Prova scartata. Ripetendo con le sole maschere di appartenenza coincidono tutti i 68.010 confronti sugli esiti comuni.')
box(683,'Perimetro dell’evidenza','Nessuna anticipazione rilevata nei passaggi controllati. Restano storico già esplorato, cataloghi ricostruiti e provenienza parziale di U109, F7 e U76. Senza book ed eseguiti TR la verifica dell’esecuzione è solo simulata.',84)
end()
c.save()
